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

- **最近更新时间（北京时间）**：2026-12-26 08:04:30 CST
- **抓取候选线路总数**：61583
- **本次实际测速数**：4041（轮播候选线路 3147）
- **有效轮播条数（每节目保留最快前 3 条）**：530（共 492 个不同节目，已剔除失效/卡顿 2561 条，折叠多余重复 56 条）
- **全部有效条数**：755（平均响应延迟 836 ms · 平均下载速度 3414.3 KB/s）

### 有效轮播分类分布

| 分类 | 有效线路数 |
| :--- | ---: |
| 电影轮播 | 20 |
| 电视剧轮播 | 11 |
| 经典剧场 | 17 |
| 少儿动漫 | 20 |
| 历年春晚 | 38 |
| 斗鱼轮播 | 86 |
| 虎牙轮播 | 303 |
| B站轮播 | 5 |
| 相声小品与音乐 | 14 |
| 综合轮播 | 16 |

### 本次动态发现的 GitHub 活跃源仓库

- `akiralereal/iptv`（⭐ 3587 · 最近推送 2026-12-25）
- `zilong7728/Collect-IPTV`（⭐ 2943 · 最近推送 2026-12-25）
- `hujingguang/ChinaIPTV`（⭐ 2208 · 最近推送 2026-12-25）
- `best-fan/iptv-sources`（⭐ 1224 · 最近推送 2026-12-25）
- `Supprise0901/TVBox_live`（⭐ 1081 · 最近推送 2026-12-25）
- `cluntop/tvbox`（⭐ 836 · 最近推送 2026-12-25）
- `xiongjian83/TvBox`（⭐ 726 · 最近推送 2026-12-25）
- `CCSH/IPTV`（⭐ 643 · 最近推送 2026-12-25）
- `lubin776/tvbox-api-backup`（⭐ 625 · 最近推送 2026-12-25）
- `iptv-ch/iptv-ch.github.io`（⭐ 363 · 最近推送 2026-12-25）
- `neffex97/Tiwee`（⭐ 330 · 最近推送 2026-12-25）
- `doms9/iptv`（⭐ 310 · 最近推送 2026-12-25）
