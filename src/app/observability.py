"""Події сервісу та метрики одного процесу."""

import json
import logging
import sys
from collections import Counter, deque
from datetime import UTC, datetime
from threading import Lock


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps(
            {
                "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
                "level": record.levelname.lower(),
                "event": record.getMessage(),
                **record.fields,
            },
            ensure_ascii=False,
        )


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
events = logging.Logger("app.events", logging.INFO)
events.addHandler(handler)
# Усі запити потрібні для SLI навіть за високого порога APP_LOG_LEVEL.
requests = logging.Logger("app.requests", logging.INFO)
requests.addHandler(handler)


class Metrics:
    def __init__(self):
        self._lock = Lock()
        self._codes = Counter()
        self._durations = deque(maxlen=10_000)

    def record(self, status: int, duration_ms: float):
        with self._lock:
            self._codes[status] += 1
            self._durations.append(duration_ms)

    def snapshot(self):
        with self._lock:
            codes = self._codes.copy()
            durations = list(self._durations)
        durations.sort()
        index = round(0.95 * (len(durations) - 1))
        return {
            "requests_total": codes.total(),
            "errors_total": sum(n for status, n in codes.items() if 500 <= status < 600),
            "status_codes": dict(codes),
            "duration_ms_p95": durations[index] if durations else 0.0,
        }
