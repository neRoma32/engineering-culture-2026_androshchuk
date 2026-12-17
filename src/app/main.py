"""HTTP-шар сервісу."""

import logging
import re
from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.observability import Metrics, events, requests
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

events.setLevel(logging.getLevelNamesMapping().get(settings.log_level.upper(), logging.INFO))
request_metrics = Metrics()
app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def observe(request: Request, call_next):
    request_id = uuid4().hex
    request.state.request_id = request_id
    started = perf_counter()
    status = 500
    fields = {}
    try:
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        status = response.status_code
        return response
    except Exception as exc:
        fields["exception"] = type(exc).__name__
        raise
    finally:
        duration = round((perf_counter() - started) * 1000, 3)
        request_metrics.record(status, duration)
        # Не записуємо довільний текст із URL, параметри пошуку чи тіло.
        path = getattr(request.scope.get("route"), "path", "<unmatched>")
        if re.fullmatch(r"/items/[0-9]{1,9}", request.scope["path"]):
            path = request.scope["path"]
            if status == 404:
                fields["reason"] = "item_not_found"
        if hasattr(request.state, "validation_error"):
            fields["reason"] = request.state.validation_error
        fields.update(
            request_id=request_id,
            method=request.method,
            path=path,
            status=status,
            duration_ms=duration,
        )
        level = (
            logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
        )
        requests.log(level, "request", extra={"fields": fields})


@app.exception_handler(Exception)
async def server_error(request: Request, exc: Exception):
    return PlainTextResponse(
        "Internal Server Error",
        status_code=500,
        headers={"X-Request-ID": request.state.request_id},
    )


@app.get("/metrics")
def metrics():
    return request_metrics.snapshot()


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    messages = {
        "missing": "Обов'язкове поле.",
        "string_too_short": "Поле не може бути порожнім.",
        "string_too_long": "Введений текст занадто довгий.",
        "string_type": "Потрібно ввести текст.",
        "int_parsing": "Потрібно ввести ціле число.",
        "enum": "Вибрано недопустиме значення.",
        "json_invalid": "Некоректний формат JSON.",
    }

    request.state.validation_error = exc.errors()[0]["type"] if exc.errors() else "invalid"
    errors = []

    for error in exc.errors():
        field = ".".join(str(part) for part in error["loc"][1:])
        message = messages.get(error["type"], "Перевірте правильність введених даних.")

        errors.append(
            {
                "field": field or "body",
                "message": message,
            }
        )

    return JSONResponse(
        status_code=422,
        content={"errors": errors},
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    sort: str = "created_at",
    q: str | None = None,
) -> list[Item]:
    items = storage.list_all()

    # фільтрація за статусом
    if status is not None:
        items = [item for item in items if item.status == status]

    if q:
        query = q.casefold()
        items = [item for item in items if query in item.title.casefold()]

    # сортування за датою створення
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")

    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate, request: Request) -> Item:
    item = storage.add(payload)
    events.info(
        "item.created",
        extra={"fields": {"request_id": request.state.request_id, "item_id": item.id}},
    )
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")

    return Response(status_code=204)
