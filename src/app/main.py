"""HTTP-шар сервісу: чотири ендпойнти і нічого зайвого."""

import logging
import time
import uuid

from fastapi import FastAPI, HTTPException, Request

from app import __version__, metrics
from app.config import settings
from app.logging_config import configure_logging
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.reports import router as reports_router
from app.storage import ItemLimitReached, storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)
logger = configure_logging()

logger.info(
    "service.start",
    extra={"fields": {"app_name": settings.app_name, "app_env": settings.app_env}},
)
app.include_router(reports_router)
app.include_router(summary_router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = uuid.uuid4().hex[:8]
    start = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = round((time.perf_counter() - start) * 1000, 2)
        metrics.record(500, duration_ms)
        logger.error(
            "request",
            extra={
                "fields": {
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status": 500,
                    "duration_ms": duration_ms,
                    "error": type(exc).__name__,
                }
            },
        )
        raise

    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    status = response.status_code
    metrics.record(status, duration_ms)

    if status >= 500:
        level = logging.ERROR
    elif status >= 400:
        level = logging.WARNING
    else:
        level = logging.INFO

    logger.log(
        level,
        "request",
        extra={
            "fields": {
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": status,
                "duration_ms": duration_ms,
            }
        },
    )

    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def get_metrics() -> dict:
    """Повертає поточний знімок метрик у пам'яті."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    sort: str = "created_at",
) -> list[Item]:
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    try:
        item = storage.add(payload)
    except ItemLimitReached as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    logger.info("item.created", extra={"fields": {"item_id": item.id}})
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload.model_dump(exclude_unset=True, exclude_none=True))
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
