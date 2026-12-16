"""Перевірка /health без переходу за перенаправленнями."""

import sys
from http.client import HTTPConnection, HTTPException, HTTPSConnection
from urllib.parse import urlsplit


def healthy(base: str) -> bool:
    try:
        url = urlsplit(base)
        if url.scheme not in ("http", "https") or not url.hostname:
            return False
        connection = HTTPSConnection if url.scheme == "https" else HTTPConnection
        client = connection(url.hostname, url.port, timeout=3)
        try:
            client.request("GET", url.path.rstrip("/") + "/health")
            return client.getresponse().status == 200
        finally:
            client.close()
    except (OSError, ValueError, HTTPException):
        return False


if __name__ == "__main__":
    sys.exit(0 if len(sys.argv) == 2 and healthy(sys.argv[1]) else 1)
