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

- **最近更新时间（北京时间）**：2026-12-27 07:55:39 CST
- **抓取候选线路总数**：69032
- **本次实际测速数**：6677（轮播候选线路 5755）
- **有效轮播条数（每节目保留最快前 3 条）**：1563（共 1499 个不同节目，已剔除失效/卡顿 4097 条，折叠多余重复 95 条）
- **全部有效条数**：1807（平均响应延迟 1112 ms · 平均下载速度 3957.3 KB/s）

### 有效轮播分类分布

| 分类 | 有效线路数 |
| :--- | ---: |
| 电影轮播 | 83 |
| 电视剧轮播 | 46 |
| 经典剧场 | 27 |
| 少儿动漫 | 24 |
| 历年春晚 | 39 |
| 斗鱼轮播 | 99 |
| 虎牙轮播 | 1032 |
| B站轮播 | 3 |
| 相声小品与音乐 | 20 |
| 综合轮播 | 190 |

### 本次动态发现的 GitHub 活跃源仓库

- `imDazui/Tvlist-awesome-m3u-m3u8`（⭐ 30713 · 最近推送 2026-12-26）
- `akiralereal/iptv`（⭐ 3609 · 最近推送 2026-12-26）
- `zilong7728/Collect-IPTV`（⭐ 2956 · 最近推送 2026-12-26）
- `hujingguang/ChinaIPTV`（⭐ 2209 · 最近推送 2026-12-26）
- `best-fan/iptv-sources`（⭐ 1228 · 最近推送 2026-12-26）
- `Supprise0901/TVBox_live`（⭐ 1083 · 最近推送 2026-12-26）
- `cluntop/tvbox`（⭐ 843 · 最近推送 2026-12-26）
- `xiongjian83/TvBox`（⭐ 725 · 最近推送 2026-12-26）
- `CCSH/IPTV`（⭐ 644 · 最近推送 2026-12-26）
- `lubin776/tvbox-api-backup`（⭐ 630 · 最近推送 2026-12-26）
- `adminouyang/231006`（⭐ 268 · 最近推送 2026-12-26）
- `fk0u/once-home`（⭐ 238 · 最近推送 2026-12-26）
