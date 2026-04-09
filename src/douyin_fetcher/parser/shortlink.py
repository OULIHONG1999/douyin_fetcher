from __future__ import annotations

import urllib.request


def resolve_short_url(url: str, timeout_sec: int = 12) -> str:
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                )
            },
        )
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            return resp.url or url
    except Exception:
        return url
