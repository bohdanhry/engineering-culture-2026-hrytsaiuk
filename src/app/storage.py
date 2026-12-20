"""Сховище записів.

Дані живуть у пам'яті процесу і зникають після перезапуску. Для стартового
сервісу цього достатньо. Якщо ви візьмете з беклогу фічу, якій потрібне
справжнє сховище, замініть цей клас, а не розтягуйте роботу з даними по
всьому коду.
"""

from datetime import UTC, datetime
from typing import Any

from app.config import settings
from app.models import Item, ItemCreate


class ItemLimitReached(Exception):
    """Підіймається, коли досягнуто ліміт записів у сховищі."""


class ItemStorage:
    def __init__(self, max_items: int) -> None:
        self._items: dict[int, Item] = {}
        self._next_id = 1
        self.max_items = max_items

    def add(self, payload: ItemCreate) -> Item:
        if len(self._items) >= self.max_items:
            raise ItemLimitReached(f"Досягнуто ліміт записів: {self.max_items}")
        item = Item(
            id=self._next_id,
            created_at=datetime.now(UTC),
            **payload.model_dump(),
        )
        self._items[item.id] = item
        self._next_id += 1
        return item

    def list_all(self) -> list[Item]:
        return list(self._items.values())

    def get(self, item_id: int) -> Item | None:
        return self._items.get(item_id)

    def update(self, item_id: int, updates: dict[str, Any]) -> Item | None:
        item = self._items.get(item_id)
        if item is None:
            return None
        safe_updates = {
            k: v for k, v in updates.items() if k not in {"id", "created_at"} and v is not None
        }
        updated_item = item.model_copy(update=safe_updates)
        self._items[item_id] = updated_item
        return updated_item

    def delete(self, item_id: int) -> bool:
        return self._items.pop(item_id, None) is not None

    def clear(self) -> None:
        self._items.clear()
        self._next_id = 1


storage = ItemStorage(settings.max_items)
