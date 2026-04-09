# Quickstart

1. 创建虚拟环境并安装依赖：`pip install -r requirements.txt`
2. 安装浏览器：`python -m playwright install chromium`
3. 安装本地包：`pip install -e .`
4. 运行：`douyin-fetcher --text-file examples/sample_share_text.txt`

如果不安装本地包，也可以：

```bash
set PYTHONPATH=src
python -m douyin_fetcher --text-file examples/sample_share_text.txt
```
