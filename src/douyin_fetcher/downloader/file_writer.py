from __future__ import annotations

import os
import urllib.request

from douyin_fetcher.errors import DownloadError


def download_binary(url: str, output_file: str, referer: str | None = None) -> str:
    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            with open(output_file, "wb") as f:
                while True:
                    chunk = resp.read(8192)
                    if not chunk:
                        break
                    f.write(chunk)
    except Exception as e:
        raise DownloadError(f"下载失败: {e}") from e
    return output_file
