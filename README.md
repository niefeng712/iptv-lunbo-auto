# iptv-lunbo-auto · 每日轮播节目连续播放实测与 Top 3 极速选优

每天定时抓取多份公开影视/剧场/轮播源：**优先通过 ffmpeg 连续解码 3.5 秒实测不卡顿（剔除只播 2–3 秒就卡住的伪快流与报错占位视频），自动解析纯数字房间真实节目名，规范合并同类别节目顺序（历年春晚连续按年份排列），并为每个节目保留最稳最快的 3 条线路**。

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

## 最新每日连续播放实测统计

- **最近更新时间（北京时间）**：2026-12-14 13:29:32 CST
- **抓取候选线路总数**：7834
- **本次实际测速数**：1976（轮播候选线路 1695）
- **有效轮播条数（每节目保留稳播最快前 3 条）**：260（共 216 个不同节目，已剔除卡顿/失效 1360 条，折叠多余重复 75 条）
- **全部有效条数**：359（平均响应延迟 846 ms · 平均下载速度 1759.4 KB/s）

### 有效轮播规范分类分布

| 分类 | 有效线路数 |
| :--- | ---: |
| 电影轮播 | 74 |
| 电视剧轮播 | 74 |
| 经典剧场 | 15 |
| 少儿动漫 | 18 |
| 纪录片 | 30 |
| 历年春晚 | 37 |
| 音乐与曲艺 | 2 |
| 综合轮播 | 10 |
