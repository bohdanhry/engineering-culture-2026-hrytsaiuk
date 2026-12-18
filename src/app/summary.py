"""Текстове зведення записів для внутрішньої розсилки.

Ендпойнт службовий: його викликає скрипт розсилки, а не людина, тому він
закритий ключем у заголовку X-Internal-Key.
"""

import os
import secrets

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import PlainTextResponse
from jinja2 import Template

from app.storage import storage

TEMPLATE = Template(
    "Записів: {{ items | length }}\n"
    "{% for item in items %}"
    "#{{ item.id }} [{{ item.status.value }}] {{ item.title }}\n"
    "{% endfor %}"
)

router = APIRouter()


def internal_key() -> str:
    """Читає ключ внутрішнього API зі змінної оточення при кожному запиті."""
    return os.environ.get("INTERNAL_API_KEY", "").strip()


@router.get("/summary", response_class=PlainTextResponse)
def summary(x_internal_key: str = Header(default="")) -> str:
    """Зведення для розсилки. Без ключа або без налаштування не віддається."""
    expected_key = internal_key()
    if not expected_key:
        raise HTTPException(
            status_code=503,
            detail="Внутрішній ключ не налаштовано",
        )
    if not secrets.compare_digest(
        x_internal_key.encode("utf-8"),
        expected_key.encode("utf-8"),
    ):
        raise HTTPException(status_code=401, detail="Потрібен внутрішній ключ")
    return TEMPLATE.render(items=storage.list_all())
