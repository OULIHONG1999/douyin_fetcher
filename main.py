from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


# Allow running from repo root without requiring `pip install -e .`.
REPO_ROOT = Path(__file__).resolve().parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from douyin_fetcher import FetchOptions, fetch_text_file  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Douyin fetcher online self-test.")
    parser.add_argument(
        "--text-file",
        type=str,
        default="examples/sample_share_text.txt",
        help="Input share-text file path.",
    )
    parser.add_argument(
        "--output-file",
        type=str,
        default="outputs/selftest.mp4",
        help="Output mp4 file path.",
    )
    parser.add_argument(
        "--result-json",
        type=str,
        default="outputs/selftest_result.json",
        help="Output result json path.",
    )
    parser.add_argument(
        "--timeout-ms",
        type=int,
        default=35000,
        help="Page timeout in milliseconds.",
    )
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run browser in headed mode.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Reduce runtime logs.",
    )
    return parser.parse_args()


def run_e2e_test(args: argparse.Namespace | None = None) -> int:
    ns = args or parse_args()

    options = FetchOptions(
        output_file=ns.output_file,
        timeout_ms=ns.timeout_ms,
        headed=ns.headed,
        quiet=ns.quiet,
    )
    result = fetch_text_file(ns.text_file, options=options)

    result_path = Path(ns.result_json)
    result_path.parent.mkdir(parents=True, exist_ok=True)
    doc = json.dumps(result.to_dict(), ensure_ascii=False, indent=2)
    result_path.write_text(doc + "\n", encoding="utf-8")

    print(doc, flush=True)
    if result.success:
        print(f"[PASS] output_file={result.output_file}")
        print(f"[PASS] result_json={result_path.resolve()}")
        return 0

    print(f"[FAIL] error_code={result.error_code}", file=sys.stderr)
    print(f"[FAIL] error_message={result.error_message}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(run_e2e_test())
