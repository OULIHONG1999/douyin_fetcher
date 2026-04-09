from __future__ import annotations

import re
from typing import Optional

from douyin_fetcher.errors import ParseError

_URL_PATTERNS = [
    r"https?://v\.douyin\.com/\S+",
    r"https?://www\.douyin\.com/\S+",
    r"https?://www\.iesdouyin\.com/\S+",
]


def extract_douyin_url(text: str) -> str:
    s = (text or "").strip()
    if not s:
        raise ParseError("输入为空，无法提取抖音链接")
    for p in _URL_PATTERNS:
        m = re.search(p, s)
        if m:
            return m.group(0).rstrip(".,;)]}")
    raise ParseError("未找到抖音链接（支持 v.douyin.com / www.douyin.com / iesdouyin.com）")


def extract_video_id(url: str) -> Optional[str]:
    m = re.search(r"video/(\d+)", url)
    if m:
        return m.group(1)
    m = re.search(r"modal_id=(\d+)", url)
    if m:
        return m.group(1)
    m = re.search(r"douyin\.com/([A-Za-z0-9]+)", url)
    if m:
        return m.group(1)
    return None
