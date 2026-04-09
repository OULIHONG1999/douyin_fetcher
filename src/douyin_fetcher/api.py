from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from douyin_fetcher.downloader.browser_capture import capture_stream_url
from douyin_fetcher.downloader.file_writer import download_binary
from douyin_fetcher.errors import FetcherError
from douyin_fetcher.logging.console import Logger
from douyin_fetcher.models.result import FetchResult
from douyin_fetcher.parser.share_text import extract_douyin_url, extract_video_id
from douyin_fetcher.parser.shortlink import resolve_short_url


@dataclass
class FetchOptions:
    output_dir: str = "outputs"
    output_file: Optional[str] = None
    timeout_ms: int = 35000
    headed: bool = False
    quiet: bool = False
    referer: str = "https://www.douyin.com/"


def _resolve_output_path(video_id: Optional[str], opts: FetchOptions) -> str:
    if opts.output_file:
        return str(Path(opts.output_file).resolve())
    out_dir = Path(opts.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = video_id or f"douyin_{int(time.time())}"
    return str((out_dir / f"{stem}.mp4").resolve())


def fetch_text(text: str, *, options: Optional[FetchOptions] = None) -> FetchResult:
    """
    通过分享文案或 URL 下载抖音视频，返回结构化结果。
    失败时不抛异常，统一返回 FetchResult(success=False, error_code=...)。
    """
    opts = options or FetchOptions()
    log = Logger(quiet=opts.quiet)
    start = time.time()
    raw = (text or "").strip()
    if not raw:
        return FetchResult(
            success=False,
            input_text=raw,
            input_url=None,
            resolved_url=None,
            output_file=None,
            elapsed_ms=0,
            error_code="EMPTY_INPUT",
            error_message="请提供分享文案或 URL",
        )

    try:
        log.info("[api] 解析分享文案...")
        input_url = extract_douyin_url(raw)
        resolved_url = resolve_short_url(input_url)
        video_id = extract_video_id(resolved_url) or extract_video_id(input_url)

        log.info("[api] 抓取视频流地址...")
        stream_url, _title = capture_stream_url(
            resolved_url,
            timeout_ms=max(5000, int(opts.timeout_ms)),
            headless=not opts.headed,
        )

        out = _resolve_output_path(video_id, opts)
        log.info("[api] 下载视频...")
        download_binary(stream_url, out, referer=opts.referer)

        return FetchResult(
            success=True,
            input_text=raw,
            input_url=input_url,
            resolved_url=resolved_url,
            output_file=out,
            elapsed_ms=int((time.time() - start) * 1000),
        )
    except FetcherError as e:
        return FetchResult(
            success=False,
            input_text=raw,
            input_url=None,
            resolved_url=None,
            output_file=None,
            elapsed_ms=int((time.time() - start) * 1000),
            error_code=getattr(e, "code", "FETCHER_ERROR"),
            error_message=str(e),
        )
    except Exception as e:
        return FetchResult(
            success=False,
            input_text=raw,
            input_url=None,
            resolved_url=None,
            output_file=None,
            elapsed_ms=int((time.time() - start) * 1000),
            error_code="UNEXPECTED_ERROR",
            error_message=str(e),
        )


def fetch_text_file(path: str, *, options: Optional[FetchOptions] = None) -> FetchResult:
    """
    从文本文件读取分享文案并下载视频。
    """
    txt = Path(path).read_text(encoding="utf-8").strip()
    return fetch_text(txt, options=options)
