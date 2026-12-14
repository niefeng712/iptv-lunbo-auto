# iptv-lunbo-auto · 每日轮播节目与有效直播源自动抓取

本仓库通过 GitHub Actions 每天定时抓取多份公开 IPTV / 轮播节目单，**先逐条检测播放流真实有效性（有效/无效过滤），再生成可用订阅链接**。

## 中国大陆加速订阅链接（基于 https://github.niefeng.eu.org）

- **轮播节目 M3U**：`https://github.niefeng.eu.org/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.m3u`
- **轮播节目 TXT（TVBox）**：`https://github.niefeng.eu.org/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.txt`
- **全频道有效源 M3U**：`https://github.niefeng.eu.org/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.m3u`
- **全频道有效源 TXT**：`https://github.niefeng.eu.org/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.txt`

## GitHub 直连订阅链接

- **轮播节目 M3U**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.m3u`
- **轮播节目 TXT**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.txt`
- **每日有效性检测报告**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/report.json`

> 首次创建后 GitHub Actions 会立即执行第一次抓取与有效性检测，约 1–2 分钟后即可通过上方加速链接直接订阅播放。
