"""Звіти за записами: зведення за статусами і експорт у CSV."""

import csv
import io
from collections import Counter
from pathlib import Path, PureWindowsPath
from tempfile import TemporaryDirectory

from fastapi import APIRouter, HTTPException, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = Path("exports")


def _as_row(item: Item) -> list[str]:
    return [str(item.id), item.title, item.status.value, item.created_at.isoformat()]


def build_csv(items: list[Item]) -> str:
    """Збирає CSV: рядок заголовків і по рядку на запис."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        writer.writerow(_as_row(item))
    return buffer.getvalue()


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: str = "items.csv") -> Response:
    """Віддає CSV і лишає копію у теці експорту."""
    if (
        not filename
        or filename in {".", ".."}
        or PureWindowsPath(filename).name != filename
        or "\x00" in filename
        or len(filename.encode("utf-8")) > 255
    ):
        raise HTTPException(status_code=400, detail="Вкажіть назву файла без шляху.")

    target = EXPORT_DIR / filename
    if EXPORT_DIR.is_symlink() or target.is_symlink() or target.is_dir():
        raise HTTPException(status_code=400, detail="Недопустимий шлях експорту.")

    content = build_csv(storage.list_all())
    EXPORT_DIR.mkdir(exist_ok=True)
    # Замінюємо файл цілком, щоб не писати через посилання або в частково готовий CSV.
    with TemporaryDirectory(dir=EXPORT_DIR) as tmp:
        copy = Path(tmp) / "report.csv"
        copy.write_text(content, encoding="utf-8", newline="")
        copy.replace(target)
    return Response(content=content, media_type="text/csv")
