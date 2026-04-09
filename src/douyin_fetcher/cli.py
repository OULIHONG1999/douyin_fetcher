from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from douyin_fetcher.downloader.browser_capture import capture_stream_url
from douyin_fetcher.downloader.file_writer import download_binary
from douyin_fetcher.errors import FetcherError
from douyin_fetcher.logging.console import Logger
from douyin_fetcher.models.result import FetchResult
from douyin_fetcher.parser.share_text import extract_douyin_url, extract_video_id
from douyin_fetcher.parser.shortlink import resolve_short_url


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Standalone Douyin video fetcher")
    p.add_argument("text", nargs="?", help="抖音分享文案或 URL")
    p.add_argument("--text", dest="text_arg", type=str, help="显式传入分享文案或 URL")
    p.add_argument("--text-file", type=str, help="从文件读取分享文案")
    p.add_argument("--output-dir", "-d", type=str, default="outputs", help="输出目录")
    p.add_argument("--output-file", "-o", type=str, default=None, help="输出文件路径（优先于 output-dir）")
    p.add_argument("--save-result-json", type=str, default=None, help="保存 result.json 路径")
    p.add_argument("--timeout-ms", type=int, default=35000, help="浏览器打开页面超时")
    p.add_argument("--headed", action="store_true", help="可视化浏览器模式（默认 headless）")
    p.add_argument("--quiet", action="store_true", help="减少输出")
    return p.parse_args()


def _load_text(args: argparse.Namespace) -> str:
    if args.text_file:
        return Path(args.text_file).read_text(encoding="utf-8").strip()
    if args.text_arg:
        return args.text_arg.strip()
    return (args.text or "").strip()


def _target_output(args: argparse.Namespace, video_id: str | None) -> str:
    if args.output_file:
        return os.path.abspath(args.output_file)
    os.makedirs(args.output_dir, exist_ok=True)
    stem = video_id or f"douyin_{int(time.time())}"
    return os.path.abspath(os.path.join(args.output_dir, f"{stem}.mp4"))


def _print_and_maybe_save_result(result: FetchResult, args: argparse.Namespace) -> None:
    doc = json.dumps(result.to_dict(), ensure_ascii=False, indent=2)
    print(doc, flush=True)
    if args.save_result_json:
        p = Path(args.save_result_json)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(doc + "\n", encoding="utf-8")


def _run_one(text: str, args: argparse.Namespace, log: Logger) -> FetchResult:
    start = time.time()
    log.info("[1/4] 解析分享文案...")
    url = extract_douyin_url(text)
    resolved = resolve_short_url(url)
    video_id = extract_video_id(resolved) or extract_video_id(url)

    log.info(f"  URL: {url}")
    log.info(f"  解析后: {resolved}")
    if video_id:
        log.info(f"  Video ID: {video_id}")

    log.info("[2/4] 浏览器抓取视频流地址...")
    stream_url, title = capture_stream_url(
        resolved,
        timeout_ms=max(5000, int(args.timeout_ms)),
        headless=not args.headed,
    )
    if title:
        log.info(f"  页面标题: {title}")

    out = _target_output(args, video_id)
    log.info(f"[3/4] 下载视频到: {out}")
    download_binary(stream_url, out, referer="https://www.douyin.com/")

    elapsed = int((time.time() - start) * 1000)
    log.info("[4/4] 完成")
    return FetchResult(
        success=True,
        input_text=text,
        input_url=url,
        resolved_url=resolved,
        output_file=out,
        elapsed_ms=elapsed,
    )


def main() -> None:
    args = _parse_args()
    log = Logger(quiet=args.quiet)
    start = time.time()
    text = _load_text(args)
    if not text:
        r = FetchResult(
            success=False,
            input_text=text,
            input_url=None,
            resolved_url=None,
            output_file=None,
            elapsed_ms=0,
            error_code="EMPTY_INPUT",
            error_message="请提供分享文案或 URL",
        )
        _print_and_maybe_save_result(r, args)
        raise SystemExit(2)

    try:
        result = _run_one(text, args, log)
        _print_and_maybe_save_result(result, args)
    except FetcherError as e:
        elapsed = int((time.time() - start) * 1000)
        result = FetchResult(
            success=False,
            input_text=text,
            input_url=None,
            resolved_url=None,
            output_file=None,
            elapsed_ms=elapsed,
            error_code=getattr(e, "code", "FETCHER_ERROR"),
            error_message=str(e),
        )
        _print_and_maybe_save_result(result, args)
        raise SystemExit(1)
    except Exception as e:
        elapsed = int((time.time() - start) * 1000)
        result = FetchResult(
            success=False,
            input_text=text,
            input_url=None,
            resolved_url=None,
            output_file=None,
            elapsed_ms=elapsed,
            error_code="UNEXPECTED_ERROR",
            error_message=str(e),
        )
        _print_and_maybe_save_result(result, args)
        raise SystemExit(1)
