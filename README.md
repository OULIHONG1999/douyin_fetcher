# douyin_fetcher

一个可复制、可独立运行的抖音视频抓取工具包。  
输入分享文案或 URL，输出本地 `mp4` 文件与结构化执行结果 JSON。

---

## 1. 功能说明

- 从整段分享文案中自动提取抖音链接（支持 `v.douyin.com` / `www.douyin.com` / `www.iesdouyin.com`）
- 自动解析短链到真实页面 URL
- 使用 Playwright 捕获视频流地址并下载
- 输出统一 `FetchResult` JSON，便于脚本化集成

---

## 2. 快速开始

### 2.1 安装

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
pip install -e .
```

### 2.2 最小可用命令

```bash
douyin-fetcher --text-file examples/sample_share_text.txt
```

如果你不想 `pip install -e .`，也可以直接模块运行：

```bash
set PYTHONPATH=src
python -m douyin_fetcher --text-file examples/sample_share_text.txt
```

---

## 3. 命令与参数

命令格式：

```bash
douyin-fetcher [text] [options]
```

参数说明：

| 参数 | 作用 | 默认值 | 备注 |
|------|------|--------|------|
| `text` | 位置参数，分享文案或 URL | 无 | 与 `--text-file` 二选一即可 |
| `--text` | 显式传入分享文案或 URL | 无 | 推荐在 shell 中使用，避免位置参数误拆分 |
| `--text-file` | 从文件读取分享文案 | 无 | 推荐，避免 shell 转义问题 |
| `-d`, `--output-dir` | 输出目录 | `outputs` | 未指定 `--output-file` 时生效 |
| `-o`, `--output-file` | 指定输出文件完整路径 | 无 | 优先级高于 `--output-dir` |
| `--save-result-json` | 保存结构化结果 JSON | 无 | 适合自动化验收 |
| `--timeout-ms` | 浏览器页面加载超时（毫秒） | `35000` | 页面慢时可调大 |
| `--headed` | 使用可视化浏览器 | `false` | 默认 headless |
| `--quiet` | 减少过程日志 | `false` | 仍会输出最终 JSON |

---

## 4. 使用示例

### 4.1 直接传链接文本

```bash
douyin-fetcher "https://v.douyin.com/xxxx/"
```

### 4.1.1 PowerShell 传整段文案（推荐 `--text`）

```bash
douyin-fetcher --text "6.94 JiP:/ 12/15 r@R.kP # K90Max... https://v.douyin.com/hujTdT59Fz4/ 复制此链接..."
```

注意：
- 在 PowerShell 中，整段文案必须放在引号里；
- 未加引号时，空格会拆分参数，`#` 还可能被当成注释；
- 最稳妥方式仍是 `--text-file`。

### 4.2 读取整段分享文案文件并输出到目录

```bash
douyin-fetcher --text-file examples/sample_share_text.txt -d outputs
```

### 4.3 指定输出文件并保存结果 JSON

```bash
douyin-fetcher --text-file examples/sample_share_text.txt ^
  -o outputs\my_video.mp4 ^
  --save-result-json outputs\result.json
```

### 4.4 自测命令（一条即可）

```bash
python -m douyin_fetcher --text-file examples/sample_share_text.txt --output-file outputs\selftest.mp4 --save-result-json outputs\selftest_result.json
```

成功标准：
- 生成 `outputs\selftest.mp4`
- `outputs\selftest_result.json` 中 `success` 为 `true`

---

## 5. 作为 Python 包 import 使用（SDK）

### 5.1 最小示例

```python
from douyin_fetcher import FetchOptions, fetch_text

text = "https://v.douyin.com/hujTdT59Fz4/"
opts = FetchOptions(output_dir="outputs", quiet=True)
result = fetch_text(text, options=opts)

print(result.success, result.output_file, result.error_code)
```

### 5.2 从文本文件读取

```python
from douyin_fetcher import FetchOptions, fetch_text_file

result = fetch_text_file(
    "examples/sample_share_text.txt",
    options=FetchOptions(output_file="outputs/from_api.mp4", timeout_ms=45000),
)
print(result.to_dict())
```

### 5.3 API 说明

`FetchOptions` 字段：

| 字段 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `output_dir` | `str` | `outputs` | 未指定 `output_file` 时的输出目录 |
| `output_file` | `str \| None` | `None` | 指定完整输出文件路径 |
| `timeout_ms` | `int` | `35000` | 页面加载超时（毫秒） |
| `headed` | `bool` | `False` | 是否可视化浏览器 |
| `quiet` | `bool` | `False` | 是否减少日志输出 |
| `referer` | `str` | `https://www.douyin.com/` | 下载请求 Referer |

`fetch_text(...)` / `fetch_text_file(...)` 返回 `FetchResult`，失败时不抛业务异常，统一通过 `success=False` 与 `error_code` 表达。

---

## 6. 输出结果格式（FetchResult）

工具结束时会打印 JSON（可选落盘），字段如下：

| 字段 | 类型 | 说明 |
|------|------|------|
| `success` | `bool` | 是否成功 |
| `input_text` | `str` | 原始输入文本 |
| `input_url` | `str \| null` | 从文本提取到的 URL |
| `resolved_url` | `str \| null` | 短链解析后的真实 URL |
| `output_file` | `str \| null` | 输出视频路径 |
| `elapsed_ms` | `int` | 耗时（毫秒） |
| `error_code` | `str \| null` | 失败时的错误码 |
| `error_message` | `str \| null` | 失败时的错误信息 |

示例：

```json
{
  "success": true,
  "input_text": "...",
  "input_url": "https://v.douyin.com/xxx/",
  "resolved_url": "https://www.douyin.com/video/123...",
  "output_file": "D:\\...\\outputs\\123.mp4",
  "elapsed_ms": 12345,
  "error_code": null,
  "error_message": null
}
```

---

## 7. 真实测试样例

### 样例 A（装修）

- 输入文案含链接：`https://v.douyin.com/x1McMCWcosI/`
- 测试结果：成功下载到 `outputs/7624083136867267519.mp4`

### 样例 B（K90Max）

- 输入文案含链接：`https://v.douyin.com/hujTdT59Fz4/`
- 测试结果：成功下载到 `outputs/7625956279932030223.mp4`

---

## 8. 故障排查

### 8.1 无法启动浏览器

- 执行：`python -m playwright install chromium`
- 检查系统权限与安全软件拦截

### 8.2 `PARSE_FAILED`

- 确认输入中包含抖音链接（`v.douyin.com` / `www.douyin.com`）
- 优先使用 `--text-file`，避免命令行转义导致链接丢失

### 8.3 `NO_STREAM_FOUND`

- 用 `--headed` 观察页面是否正常跳转
- 短链可能临时异常，重试一次

### 8.4 `DOWNLOAD_FAILED`

- 检查网络和目标目录写权限
- 视频流地址可能过期，重跑命令重新抓取

---

## 9. 退出码

- `0`：下载成功
- `1`：运行失败（解析、抓流或下载失败）
- `2`：输入参数或输入内容无效（如空输入）
