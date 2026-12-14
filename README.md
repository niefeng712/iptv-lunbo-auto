# iptv-lunbo-auto · 每日轮播节目与有效直播源自动抓取

自动聚合多份公开 IPTV / 轮播节目单，**先逐条检测播放流真实有效性（剔除 404、HTML 错误页、死链与失效切片），再生成可用订阅列表**。

## 中国大陆加速订阅链接（基于 https://github.niefeng.eu.org）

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

## 最新每日有效性检测统计

- **最近更新时间（北京时间）**：2026-12-14 12:26:06 CST
- **抓取候选流总数（去重后）**：16713
- **轮播候选检测数**：2800
- **有效轮播节目数**：40（已剔除无效 2760 条）
- **全部有效频道数**：40（平均响应延迟 2195 ms）

### 有效轮播分类分布

| 分类 | 有效频道数 |
| :--- | ---: |
| 综合频道 | 40 |
