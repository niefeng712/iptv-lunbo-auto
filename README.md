# iptv-lunbo-auto · 每日高 Star 轮播源动态抓取与 Top 3 实测选优

每天定时自动抓取内置源 + **GitHub 高 Star 最近更新仓库（按最近推送时间与 Star 排序）**，全量收录**斗鱼、虎牙、B站、影视轮播与历年春晚**；剔除无效流与无画面非标流，科学分类排序，每个节目保留最稳最快的 3 条线路。

## 自定义加速订阅链接（基于 https://lb.lym.loc.cc）

- **轮播节目 M3U**：`https://lb.lym.loc.cc/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.m3u`
- **轮播节目 TXT**：`https://lb.lym.loc.cc/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.txt`
- **全频道有效源 M3U**：`https://lb.lym.loc.cc/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.m3u`
- **全频道有效源 TXT**：`https://lb.lym.loc.cc/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.txt`

## GitHub 原始订阅直链（可配合自己的 Cloudflare Workers 域名反代）

- **轮播节目 M3U（PotPlayer / VLC / TiviMate / APTV）**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.m3u`
- **轮播节目 TXT（TVBox / DIYP / 电视家）**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.txt`
- **全频道有效源 M3U（电视台在前 + 轮播在后）**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.m3u`
- **全频道有效源 TXT**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.txt`
- **每日检测报告 JSON**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/report.json`
- **多线路测速详情 JSON**：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/mirrors.json`

## 最新每日实测统计

- **最近更新时间（北京时间）**：2026-12-20 09:37:07 CST
- **抓取候选线路总数**：40357
- **本次实际测速数**：3461（轮播候选线路 2567）
- **有效轮播条数（每节目保留最快前 3 条）**：567（共 505 个不同节目，已剔除失效/卡顿 1953 条，折叠多余重复 47 条）
- **全部有效条数**：802（平均响应延迟 839 ms · 平均下载速度 2627.6 KB/s）

### 有效轮播分类分布

| 分类 | 有效线路数 |
| :--- | ---: |
| 电影轮播 | 28 |
| 电视剧轮播 | 26 |
| 经典剧场 | 22 |
| 少儿动漫 | 20 |
| 历年春晚 | 38 |
| 斗鱼轮播 | 96 |
| 虎牙轮播 | 308 |
| B站轮播 | 4 |
| 相声小品与音乐 | 13 |
| 综合轮播 | 12 |

### 本次动态发现的 GitHub 活跃源仓库

- `Free-TV/IPTV`（⭐ 22728 · 最近推送 2026-12-20）
- `hujingguang/ChinaIPTV`（⭐ 2196 · 最近推送 2026-12-20）
- `Supprise0901/TVBox_live`（⭐ 1075 · 最近推送 2026-12-20）
- `cluntop/tvbox`（⭐ 822 · 最近推送 2026-12-20）
- `CCSH/IPTV`（⭐ 627 · 最近推送 2026-12-20）
- `doms9/iptv`（⭐ 309 · 最近推送 2026-12-20）
- `adminouyang/231006`（⭐ 266 · 最近推送 2026-12-20）
- `fk0u/once-home`（⭐ 224 · 最近推送 2026-12-20）
- `abusaeeidx/Mrgify-BDIX-IPTV`（⭐ 156 · 最近推送 2026-12-20）
- `yaolin-dev/OKVideoMac`（⭐ 137 · 最近推送 2026-12-20）
- `4yt1k/m3u-autoupdate`（⭐ 44 · 最近推送 2026-12-20）
- `saeidrahmanbd/BDIX-IPTV`（⭐ 33 · 最近推送 2026-12-20）
