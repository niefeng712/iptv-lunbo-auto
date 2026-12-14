# iptv-lunbo-auto · 每日高 Star 轮播源动态抓取与 Top 3 实测选优

每天定时自动抓取内置源 + **GitHub 高 Star 最近更新仓库（按最近推送时间与 Star 排序）**，全量收录**斗鱼、虎牙、B站、影视轮播与历年春晚**；剔除无效流与无画面非标流，科学分类排序，每个节目保留最稳最快的 3 条线路。

## GitHub 原始订阅直链（可配合自己的 Cloudflare Workers 域名反代）

- **轮播节目 M3U（PotPlayer / VLC / TiviMate / APTV）**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.m3u`
- **轮播节目 TXT（TVBox / DIYP / 电视家）**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.txt`
- **全频道有效源 M3U（电视台在前 + 轮播在后）**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.m3u`
- **全频道有效源 TXT**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.txt`
- **每日检测报告 JSON**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/report.json`
- **多线路测速详情 JSON**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/mirrors.json`

## 最新每日实测统计

- **最近更新时间（北京时间）**：2026-12-14 17:28:47 CST
- **抓取候选线路总数**：25301
- **本次实际测速数**：4571（轮播候选线路 3188）
- **有效轮播条数（每节目保留最快前 3 条）**：556（共 500 个不同节目，已剔除失效/卡顿 2568 条，折叠多余重复 64 条）
- **全部有效条数**：993（平均响应延迟 818 ms · 平均下载速度 2049.6 KB/s）

### 有效轮播分类分布

| 分类 | 有效线路数 |
| :--- | ---: |
| 电影轮播 | 27 |
| 电视剧轮播 | 14 |
| 经典剧场 | 16 |
| 少儿动漫 | 13 |
| 历年春晚 | 37 |
| 斗鱼轮播 | 94 |
| 虎牙轮播 | 333 |
| 相声小品与音乐 | 15 |
| 综合轮播 | 7 |

### 本次动态发现的 GitHub 活跃源仓库

- `akiralereal/iptv`（⭐ 3333 · 最近推送 2026-12-14）
- `hujingguang/ChinaIPTV`（⭐ 2188 · 最近推送 2026-12-14）
- `LITUATUI/M3UPT`（⭐ 694 · 最近推送 2026-12-14）
- `CCSH/IPTV`（⭐ 614 · 最近推送 2026-12-14）
- `kakaxi-1/IPTV`（⭐ 541 · 最近推送 2026-12-14）
- `niubihu1/tvbox`（⭐ 381 · 最近推送 2026-12-14）
- `fxfall/ZWRT`（⭐ 350 · 最近推送 2026-12-14）
- `doms9/iptv`（⭐ 309 · 最近推送 2026-12-14）
- `atsushi444/iptv`（⭐ 308 · 最近推送 2026-12-14）
- `fk0u/once-home`（⭐ 211 · 最近推送 2026-12-14）
- `KuchiSofts/vlc-redesign`（⭐ 165 · 最近推送 2026-12-14）
- `peterHchina/iptv`（⭐ 163 · 最近推送 2026-12-14）
