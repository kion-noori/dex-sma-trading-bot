"""Small HTTP helpers used by feeds and quote adapters."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

UA = "dex-sma-trading-bot/0.1"


def get_json(url: str, headers: dict | None = None, timeout: int = 20, retries: int = 2):
    last: Exception | None = None
    for i in range(retries + 1):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": UA, "Accept": "application/json", **(headers or {})},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code == 429:
                time.sleep(5 * (i + 1))
                continue
            if exc.code in (400, 401, 403, 404):
                try:
                    body = exc.read().decode()[:300]
                except Exception:
                    body = ""
                raise RuntimeError(f"HTTP {exc.code} {body}") from exc
            time.sleep(2)
        except Exception as exc:
            last = exc
            time.sleep(2)
    raise RuntimeError(f"request failed: {last}")


def get_text(url: str, timeout: int = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")
