# iptv-lunbo-auto · 每日轮播节目抓取、真实节目名解析与 Top 3 极速测速

每天定时聚合多份公开影视/剧场/轮播源：**自动校验播放流真实有效性并剔除错误占位视频与卡顿慢流，为仅带房间号的流自动解析真实节目名称，并按测速成绩为每个节目保留速度最快的 3 条线路**。

## 中国大陆加速订阅链接（基于 https://github.niefeng.eu.org，PotPlayer / TVBox 请使用此处链接）

- **轮播节目 M3U（PotPlayer / VLC / TiviMate / APTV）**
  `https://github.niefeng.eu.org/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.m3u`
- **轮播节目 TXT（TVBox / DIYP / 电视家）**
  `https://github.niefeng.eu.org/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.txt`
- **全频道有效源 M3U（含轮播 + 央视/卫视等）**
  `https://github.niefeng.eu.org/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.m3u`
- **全频道有效源 TXT**
  `https://github.niefeng.eu.org/https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.txt`

## GitHub 直连订阅链接（海外或直连环境）

- 轮播 M3U：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.m3u`
- 轮播 TXT：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/lunbo.txt`
- 全频道 M3U：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.m3u`
- 全频道 TXT：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/all.txt`
- 每日检测报告 JSON：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/report.json`
- 多线路测速详情 JSON：`https://raw.githubusercontent.com/niefeng712/iptv-lunbo-auto/main/dist/mirrors.json`

## 最新每日测速与有效性统计

- **最近更新时间（北京时间）**：2026-12-14 13:09:28 CST
- **抓取候选线路总数**：7837
- **本次实际测速数**：1822（轮播候选线路 1541）
- **有效轮播条数（每节目保留最快前 3 条）**：235（共 190 个不同节目，已剔除无效/慢流 1226 条，折叠多余重复 80 条）
- **全部有效条数**：285（平均响应延迟 634 ms · 平均下载速度 4058.2 KB/s）

### 有效轮播分类分布

| 分类 | 有效线路数 |
| :--- | ---: |
| 电影频道 | 53 |
| 电视剧频道 | 31 |
| 电影 | 28 |
| 春晚频道 | 20 |
| 电视剧 | 19 |
| 历年春晚 | 17 |
| 电视剧轮播 | 8 |
| 经典剧场 | 7 |
| 儿童频道 | 6 |
| 央视付费频道 | 6 |
| 纪录片 | 5 |
| 湖南频道 | 4 |
