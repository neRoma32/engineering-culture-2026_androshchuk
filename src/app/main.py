"""HTTP-шар сервісу."""

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

print(f"Стартує {settings.app_name}, оточення {settings.app_env}")
app.include_router(summary_router)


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
) -> list[Item]:
    items = storage.list_all()

    # фільтрація за статусом
    if status is not None:
        items = [item for item in items if item.status == status]

    # сортування за датою створення
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")

    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    print(f"Створено запис {item.id}")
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
