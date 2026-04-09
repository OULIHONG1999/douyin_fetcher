# Troubleshooting

## 1. 无法启动浏览器

- 执行：`python -m playwright install chromium`
- 检查系统权限与安全软件拦截。

## 2. 解析失败 `PARSE_FAILED`

- 确认输入中包含 `https://v.douyin.com/...` 或 `https://www.douyin.com/...`
- 先把分享文案粘贴到文本文件，再用 `--text-file` 读取，避免 shell 转义问题。

## 3. 未抓到视频流 `NO_STREAM_FOUND`

- 使用 `--headed` 查看页面是否跳转异常。
- 重试（短链可能短时不可用）。

## 4. 下载失败 `DOWNLOAD_FAILED`

- 检查网络与目标磁盘可写权限。
- 可能是临时链接过期，重跑命令重新抓流。
