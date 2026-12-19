"""Лічильники метрик запитів у пам'яті процесу."""

import math
import threading
from collections import deque
from typing import Any

DURATION_WINDOW_SIZE = 5000

_lock = threading.Lock()
_requests_total = 0
_errors_total = 0
_status_codes: dict[str, int] = {}
_durations_ms: deque[float] = deque(maxlen=DURATION_WINDOW_SIZE)


def record(status: int, duration_ms: float) -> None:
    """Фіксує завершений запит, код відповіді та тривалість."""
    global _requests_total, _errors_total

    status_key = str(status)
    with _lock:
        _requests_total += 1
        _status_codes[status_key] = _status_codes.get(status_key, 0) + 1
        if status >= 500:
            _errors_total += 1
        _durations_ms.append(float(duration_ms))


def _compute_p95(values: list[float]) -> float:
    """Обчислює p95 через індекс ceil(0.95 * n) - 1; для порожнього списку повертає 0."""
    n = len(values)
    if n == 0:
        return 0
    ordered = sorted(values)
    index = max(0, math.ceil(0.95 * n) - 1)
    return round(ordered[index], 2)


def snapshot() -> dict[str, Any]:
    """Повертає потоковий знімок метрик."""
    with _lock:
        return {
            "requests_total": _requests_total,
            "errors_total": _errors_total,
            "status_codes": dict(_status_codes),
            "duration_ms_p95": _compute_p95(list(_durations_ms)),
        }
