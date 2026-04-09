# CLI Reference

## 命令

`douyin-fetcher [text] [options]`

## 参数

- `text`：位置参数，分享文案或 URL
- `--text-file`：从文件读取分享文案
- `-d, --output-dir`：输出目录（默认 `outputs`）
- `-o, --output-file`：输出文件路径（优先于 output-dir）
- `--save-result-json`：保存结构化结果 JSON
- `--timeout-ms`：页面加载超时（默认 35000）
- `--headed`：可视化浏览器模式
- `--quiet`：减少日志
