# iptv-lunbo-auto · 智能测速与多源去重轮播订阅

自动聚合多份公开影视/剧场/轮播源：**自动剔除纯数字无意义房间号、错误占位视频与卡顿慢流；同一节目全网多线路后台并发测速，仅保留最快的一条流输出到订阅列表**。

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

## 最新智能测速与有效性统计

- **最近更新时间（北京时间）**：2026-12-14 12:55:23 CST
- **抓取候选线路总数**：7835
- **本次实际测速数**：1822（轮播候选线路 1541）
- **去重后有效轮播节目数**：187（已剔除无效/慢流 1239 条，同名合并 115 条）
- **全部有效节目数**：254（平均响应延迟 710 ms · 平均下载速度 1321.2 KB/s）

### 有效轮播分类分布

| 分类 | 有效节目数 |
| :--- | ---: |
| 电影频道 | 47 |
| 电视剧频道 | 22 |
| 春晚频道 | 21 |
| 历年春晚 | 17 |
| 电影 | 15 |
| 电视剧 | 11 |
| 儿童频道 | 9 |
| 纪录频道 | 9 |
| 纪录片 | 5 |
| 经典剧场 | 5 |
| 央视付费频道 | 3 |
| 电视剧轮播 | 3 |
