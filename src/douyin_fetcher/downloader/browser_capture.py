from __future__ import annotations

import re

from playwright.sync_api import sync_playwright

from douyin_fetcher.errors import StreamUrlNotFoundError


def _extract_video_url_from_html(html: str) -> str | None:
    matches = re.findall(r'https?://[^\s"]*douyinvod[^\s"]*', html)
    for m in matches:
        if "video" in m or ".mp4" in m:
            return m.replace("\\u002F", "/")
    if matches:
        return matches[0].replace("\\u002F", "/")
    return None


def capture_stream_url(real_url: str, timeout_ms: int = 35000, headless: bool = True) -> tuple[str, str]:
    captured_urls: list[str] = []
    page_title = ""

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        )
        page = context.new_page()

        def on_response(resp):
            u = resp.url
            if "douyinvod" in u and resp.status == 200:
                ct = resp.headers.get("content-type", "")
                if "video" in ct or "mp4" in u:
                    captured_urls.append(u)

        page.on("response", on_response)
        page.goto(real_url, wait_until="domcontentloaded", timeout=timeout_ms)
        page.wait_for_timeout(5000)

        stream = captured_urls[0] if captured_urls else None
        if not stream:
            stream = _extract_video_url_from_html(page.content())
        try:
            page_title = page.title()
        except Exception:
            page_title = ""
        browser.close()

    if not stream:
        raise StreamUrlNotFoundError("未捕获到抖音视频流地址（douyinvod）")
    return stream, page_title
