# douyin_fetcher

> 一个可独立运行的抖音视频抓取工具：输入分享文案或链接，用 Playwright 捕获视频流地址，下载为本地 `mp4`，并输出统一的结构化结果 JSON，适合作为脚本化/批处理的下载后端。

## 功能特性

- 从整段分享文案中自动提取抖音链接，支持 `v.douyin.com`、`www.douyin.com`、`www.iesdouyin.com`
- 自动跟随短链跳转得到真实页面 URL，并从中提取 `video_id`
- 用 Playwright（Chromium）监听网络响应捕获 `douyinvod` 视频流地址，失败时回退到页面 HTML 正则匹配
- 用 `urllib` 以 8 KB 分块流式写盘，不整段载入内存
- 成功/失败都返回统一的 `FetchResult`，CLI 与 Python API 行为一致
- 两种调用形态：命令行入口 `douyin-fetcher`，以及可 `import` 的 SDK
- 根目录 `main.py` 提供一条端到端自测入口

## 目录结构

```text
douyin_fetcher/
├── main.py                    # 端到端自测入口（不装包也能跑）
├── pyproject.toml             # 打包配置 + console_scripts
├── requirements.txt           # playwright / pyyaml
├── docs/                      # quickstart / cli_reference / output_schema / troubleshooting
├── examples/sample_share_text.txt
├── scripts/download.py        # 直接调用 cli.main() 的薄封装
└── src/douyin_fetcher/
    ├── __init__.py            # 导出 FetchOptions / fetch_text / fetch_text_file
    ├── __main__.py            # python -m douyin_fetcher 入口
    ├── cli.py                 # argparse 定义与四步主流程
    ├── api.py                 # FetchOptions + fetch_text / fetch_text_file
    ├── errors.py              # 错误类型与 error_code 映射
    ├── models/result.py       # FetchResult dataclass
    ├── parser/                # share_text.py 提链/提 ID，shortlink.py 短链解析
    ├── downloader/            # browser_capture.py 抓流，file_writer.py 落盘
    └── logging/console.py     # 极简 Logger（quiet 开关）
```

## 工作流程

`cli.py::_run_one` 把一次抓取拆成四步（日志即 `[1/4]`~`[4/4]`）：

1. **解析**：`extract_douyin_url()` 按三条正则依次匹配输入文本，命中后去掉尾部 `.,;)]}`；`resolve_short_url()` 用带 Chrome UA 的 `urllib` 请求并取 `resp.url` 作为真实地址（异常时静默回退原 URL，不报错）；最后由 `extract_video_id()` 依次尝试 `video/(\d+)`、`modal_id=(\d+)`、`douyin.com/([A-Za-z0-9]+)`。
2. **抓流**：`capture_stream_url()` 启动 Chromium（默认 headless），注册 `response` 回调，只收 URL 含 `douyinvod`、状态 200、且 `content-type` 含 `video` 或 URL 含 `.mp4` 的响应；`goto(wait_until="domcontentloaded")` 后再固定等 5000 ms；未捕获到则用页面 HTML 正则兜底，仍为空抛 `StreamUrlNotFoundError`。
3. **下载**：`download_binary()` 带固定 UA 与 `Referer: https://www.douyin.com/`，`urllib` 超时 180 s，8 KB 一块写入磁盘。
4. **结果**：组装 `FetchResult` 并打印 JSON；给了 `--save-result-json` 时同时落盘。

**命名规则**：有 `-o/--output-file` 就用其绝对路径；否则输出到 `--output-dir`（默认 `outputs`），文件名为 `<video_id>.mp4`，取不到 `video_id` 时退化为 `douyin_<unix时间戳>.mp4`。

**关于去重**：仓库中未见显式去重或"已下载则跳过"逻辑，实际是以 `video_id` 撞名后被 `wb` 模式直接覆盖；如需去重请在调用方按 `video_id` 自行判重。

## 安装

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
pip install -e .
```

要求 Python `>=3.9`（`pyproject.toml` 的 `requires-python`）。依赖为 `playwright>=1.40.0` 与 `pyyaml>=6.0`（后者在依赖里声明，但源码中未见 import）。

## CLI 用法

安装后入口为 `douyin-fetcher`（`[project.scripts]` 指向 `douyin_fetcher.cli:main`）。参数与 `cli.py::_parse_args` 逐项对应：

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `text` | 位置参数，可选 | 无 | 分享文案或 URL |
| `--text` | str | 无 | 显式传入文案，避免位置参数被 shell 拆分 |
| `--text-file` | str | 无 | 从 UTF-8 文件读取文案 |
| `-d`, `--output-dir` | str | `outputs` | 输出目录，未给 `-o` 时生效 |
| `-o`, `--output-file` | str | 无 | 输出文件全路径，优先级高于 `--output-dir` |
| `--save-result-json` | str | 无 | 结果 JSON 落盘路径 |
| `--timeout-ms` | int | `35000` | 页面打开超时，使用时被夹到 `>=5000` |
| `--headed` | flag | 关闭 | 显示浏览器窗口（默认 headless） |
| `--quiet` | flag | 关闭 | 静音过程日志，最终 JSON 仍打印 |

输入优先级：`--text-file` > `--text` > 位置参数 `text`。

```bash
# 读取示例文案，输出到默认 outputs 目录
douyin-fetcher --text-file examples/sample_share_text.txt

# 指定链接 + 输出目录 + 保存结果 JSON
douyin-fetcher --text "https://v.douyin.com/x1McMCWcosI/" -d outputs --save-result-json outputs/result.json

# 指定输出文件，并用可视化浏览器排查
douyin-fetcher --text-file examples/sample_share_text.txt -o outputs/my_video.mp4 --headed

# 不安装包，直接用 src 源码运行
$env:PYTHONPATH="src"; python -m douyin_fetcher --text-file examples/sample_share_text.txt
set PYTHONPATH=src && python -m douyin_fetcher --text-file examples/sample_share_text.txt
```

`scripts/download.py` 只是 `from douyin_fetcher.cli import main` 的薄封装，需包已安装（或设好 `PYTHONPATH=src`）后运行：`python scripts/download.py --text-file examples/sample_share_text.txt`。

## 端到端自测入口 main.py

`main.py` 不依赖安装：先把 `src/` 插到 `sys.path` 首位再 import，自带一套独立 argparse 参数（参数名与 CLI 不同，是 `--result-json` 而非 `--save-result-json`）：

| 参数 | 默认值 |
| --- | --- |
| `--text-file` | `examples/sample_share_text.txt` |
| `--output-file` | `outputs/selftest.mp4` |
| `--result-json` | `outputs/selftest_result.json` |
| `--timeout-ms` | `35000` |
| `--headed` / `--quiet` | 关闭 |

行为：调用 `fetch_text_file()`，**无论成败**都把结果 JSON 写入 `--result-json`（自动建父目录）并打印到 stdout；成功打印 `[PASS] output_file=...`、`[PASS] result_json=...` 并退出码 0，失败打印 `[FAIL] error_code=...` 到 stderr 并退出码 1。也可 `from main import run_e2e_test` 在代码中调用。

```bash
# 全用默认值：examples 文案 -> outputs/selftest.mp4 + outputs/selftest_result.json
python main.py

# 显式指定产物
python main.py --text-file examples/sample_share_text.txt --output-file outputs/selftest.mp4 --result-json outputs/selftest_result.json
```

## Python API 模式（SDK）

这里的 "API" 指**进程内可 import 的函数接口**，不是 HTTP 服务；仓库中没有 `FastAPI`/`Flask` 之类的服务端实现，也无需启动端口。

```python
from douyin_fetcher import FetchOptions, fetch_text, fetch_text_file

# 直接传文案/链接
result = fetch_text(
    "https://v.douyin.com/x1McMCWcosI/",
    options=FetchOptions(output_dir="outputs", quiet=True),
)
print(result.success, result.output_file, result.error_code)

# 从文件读取，指定输出文件
result = fetch_text_file(
    "examples/sample_share_text.txt",
    options=FetchOptions(output_file="outputs/from_api.mp4", timeout_ms=45000),
)
print(result.to_dict())
```

`options` 是 keyword-only 参数（`fetch_text(text, *, options=None)`）。`FetchOptions` 字段：

| 字段 | 类型 | 默认值 |
| --- | --- | --- |
| `output_dir` | `str` | `outputs` |
| `output_file` | `Optional[str]` | `None` |
| `timeout_ms` | `int` | `35000` |
| `headed` | `bool` | `False` |
| `quiet` | `bool` | `False` |
| `referer` | `str` | `https://www.douyin.com/` |

两个函数都**不抛业务异常**，失败通过 `success=False` + `error_code` 表达。

## 结果结构 FetchResult

`models/result.py` 中的 dataclass，`to_dict()` 即 `dataclasses.asdict`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `success` | `bool` | 是否成功 |
| `input_text` | `str` | 原始输入文本 |
| `input_url` | `Optional[str]` | 从文本提取到的 URL |
| `resolved_url` | `Optional[str]` | 短链解析后的真实 URL |
| `output_file` | `Optional[str]` | 落地文件绝对路径 |
| `elapsed_ms` | `int` | 总耗时（毫秒） |
| `error_code` / `error_message` | `Optional[str]` | 失败错误码与信息 |

错误码来自 `errors.py` 的类属性：`PARSE_FAILED`、`NO_STREAM_FOUND`、`DOWNLOAD_FAILED`、基类 `FETCHER_ERROR`，另有 CLI/API 自造的 `EMPTY_INPUT` 与兜底 `UNEXPECTED_ERROR`。

## 退出码（CLI）

| 退出码 | 含义 |
| --- | --- |
| `0` | 下载成功 |
| `1` | 抓取失败（`FetcherError` 或其它异常） |
| `2` | 输入为空（`EMPTY_INPUT`） |

## 已知限制

- 单次只处理一条输入，无批量/并发；Playwright 用的是同步 API
- 抓到流地址后固定 `wait_for_timeout(5000)`，无重试与退避
- 失败分支把 `input_url` / `resolved_url` 写成 `None`，即使前面已解析成功，排查需看日志
- `resolve_short_url()` 对异常静默回退，短链失效时下游才报 `NO_STREAM_FOUND`
- 无 tests 目录、无 CI、无日志文件输出（仅 stdout）
