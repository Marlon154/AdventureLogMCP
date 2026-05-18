import os
import httpx
from typing import Any

_BASE_URL = os.environ.get("ADVENTURELOG_URL", "http://localhost:8000").rstrip("/")
_API_KEY = os.environ.get("ADVENTURELOG_API_KEY", "")


def _headers() -> dict[str, str]:
    if not _API_KEY:
        raise ValueError(
            "ADVENTURELOG_API_KEY environment variable is not set. "
            "Create an API key at Settings → Security in AdventureLog."
        )
    return {"X-API-Key": _API_KEY}


def _raise_for_status(r: httpx.Response) -> None:
    if r.is_error:
        try:
            body = r.json()
        except Exception:
            body = r.text
        raise httpx.HTTPStatusError(
            f"HTTP {r.status_code} from {r.url}: {body}",
            request=r.request,
            response=r,
        )


def get(path: str, params: dict | None = None) -> Any:
    url = f"{_BASE_URL}{path}"
    with httpx.Client(timeout=30) as c:
        r = c.get(url, headers=_headers(), params=params or {})
        _raise_for_status(r)
        return r.json()


def post(path: str, data: dict) -> Any:
    url = f"{_BASE_URL}{path}"
    with httpx.Client(timeout=30) as c:
        r = c.post(url, headers=_headers(), json=data)
        _raise_for_status(r)
        return r.json()


def patch(path: str, data: dict) -> Any:
    url = f"{_BASE_URL}{path}"
    with httpx.Client(timeout=30) as c:
        r = c.patch(url, headers=_headers(), json=data)
        _raise_for_status(r)
        return r.json()


def delete(path: str) -> None:
    url = f"{_BASE_URL}{path}"
    with httpx.Client(timeout=30) as c:
        r = c.delete(url, headers=_headers())
        _raise_for_status(r)
