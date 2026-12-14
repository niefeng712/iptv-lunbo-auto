#!/usr/bin/env python3
"""Daily IPTV & Carousel (轮播) scraper, real-stream validator, and playlist generator."""

import asyncio
import json
import re
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import aiohttp

ROOT = Path(__file__).resolve().parent.parent
SOURCES_FILE = ROOT / "sources.json"
DIST_DIR = ROOT / "dist"
README_FILE = ROOT / "README.md"

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36"
EXTINF_ATTR_RE = re.compile(r'([a-zA-Z0-9_-]+)="([^"]*)"')
HTML_MARKER_RE = re.compile(rb"<!doctype\s+html|<html|<head|<title>404|access denied", re.I)


def normalize_m3u_text(raw: str) -> list[str]:
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    # Handle concatenated single-line M3U files (#EXTM3U#EXTINF:-1 ...,Namehttp://...)
    text = re.sub(r"(?<!\n)(#EXTINF:)", r"\n\1", text)
    text = re.sub(r"([^\n\s])(https?://)", lambda m: m.group(1) + "\n" + m.group(2) if "," in m.string[max(0, m.start() - 120):m.start()] else m.group(0), text)
    lines: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        # If #EXTINF line still ends directly with an http(s) URL after comma+name, split cleanly
        if s.startswith("#EXTINF:") and ("http://" in s or "https://" in s):
            comma_idx = s.find(",")
            if comma_idx != -1:
                tail = s[comma_idx + 1 :]
                url_match = re.search(r"(https?://\S+)$", tail)
                if url_match:
                    name_part = tail[: url_match.start()].strip()
                    lines.append(s[: comma_idx + 1] + name_part)
                    lines.append(url_match.group(1).strip())
                    continue
        lines.append(s)
    return lines


def parse_m3u(raw: str, source_name: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    current_meta: dict[str, str] | None = None
    for line in normalize_m3u_text(raw):
        if line.startswith("#EXTINF:"):
            attrs = dict(EXTINF_ATTR_RE.findall(line))
            comma_idx = line.rfind(",")
            title = line[comma_idx + 1 :].strip() if comma_idx != -1 else ""
            name = title or attrs.get("tvg-name") or "未命名频道"
            group = attrs.get("group-title") or "综合频道"
            logo = attrs.get("tvg-logo") or ""
            current_meta = {
                "name": name.strip(),
                "group": group.strip() or "综合频道",
                "logo": logo.strip(),
                "source": source_name,
            }
        elif line.startswith("#"):
            continue
        elif line.startswith("http://") or line.startswith("https://"):
            if current_meta:
                items.append({**current_meta, "url": line})
                current_meta = None
            else:
                items.append({
                    "name": line.rsplit("/", 1)[-1][:40] or "未命名频道",
                    "group": "综合频道",
                    "logo": "",
                    "source": source_name,
                    "url": line,
                })
    return items


def parse_txt(raw: str, source_name: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    current_group = "综合频道"
    for raw_line in raw.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ",#genre#" in line:
            current_group = line.split(",#genre#", 1)[0].strip() or "综合频道"
            continue
        if "," in line:
            name, url = line.split(",", 1)
            url = url.strip()
            if url.startswith("http://") or url.startswith("https://"):
                items.append({
                    "name": name.strip() or "未命名频道",
                    "group": current_group,
                    "logo": "",
                    "source": source_name,
                    "url": url,
                })
    return items


def is_excluded(item: dict[str, str], exclude_keywords: list[str]) -> bool:
    haystack = f"{item['group']} {item['name']} {item['url']}".lower()
    return any(kw.lower() in haystack for kw in exclude_keywords)


def is_carousel_item(item: dict[str, str], carousel_keywords: list[str]) -> bool:
    haystack = f"{item['group']} {item['name']}".lower()
    if any(kw.lower() in haystack for kw in carousel_keywords):
        return True
    url_lower = item["url"].lower()
    return any(p in url_lower for p in ("bilibili", "huya", "douyu", "lunbo", "movie", "cinema"))


async def fetch_source_text(session: aiohttp.ClientSession, source: dict[str, str]) -> list[dict[str, str]]:
    url = source["url"]
    name = source.get("name", url)
    try:
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=20)) as resp:
            if resp.status != 200:
                print(f"[WARN] Source HTTP {resp.status}: {url}")
                return []
            text = await resp.text(errors="ignore")
            if "#EXTM3U" in text or "#EXTINF:" in text:
                return parse_m3u(text, name)
            return parse_txt(text, name)
    except Exception as exc:
        print(f"[WARN] Failed to fetch source {url}: {exc}")
        return []


async def probe_hls_segment(session: aiohttp.ClientSession, base_url: str, playlist_text: str) -> bool:
    candidate_line = ""
    for line in playlist_text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        candidate_line = s
        break

    if not candidate_line:
        return False

    target_url = urljoin(base_url, candidate_line)
    try:
        async with session.get(target_url, timeout=aiohttp.ClientTimeout(total=4.5)) as sub_resp:
            if sub_resp.status not in (200, 206):
                return False
            chunk = await sub_resp.content.read(1024)
            if not chunk or HTML_MARKER_RE.search(chunk[:256]):
                return False
            # If variant master playlist, ensure nested playlist also looks like M3U8
            if ".m3u8" in target_url.lower() and b"#EXTM3U" not in chunk:
                return False
            return True
    except Exception:
        return False


async def check_stream(
    session: aiohttp.ClientSession,
    semaphore: asyncio.Semaphore,
    item: dict[str, Any],
    timeout_sec: float,
) -> dict[str, Any]:
    url = item["url"]
    async with semaphore:
        started = time.monotonic()
        try:
            timeout = aiohttp.ClientTimeout(total=timeout_sec, sock_connect=3.5, sock_read=4.0)
            async with session.get(url, timeout=timeout, allow_redirects=True) as resp:
                if resp.status not in (200, 206):
                    return {**item, "valid": False, "reason": f"HTTP {resp.status}"}

                ctype = (resp.headers.get("Content-Type") or "").lower()
                raw_chunk = await resp.content.read(16384)
                if not raw_chunk:
                    return {**item, "valid": False, "reason": "Empty body"}

                if HTML_MARKER_RE.search(raw_chunk[:512]) and "text/html" in ctype:
                    return {**item, "valid": False, "reason": "HTML error page"}

                text_head = raw_chunk.decode("utf-8", errors="ignore")
                if "#EXTM3U" in text_head:
                    if not ("#EXTINF" in text_head or "#EXT-X-STREAM-INF" in text_head or ".ts" in text_head or ".m3u8" in text_head):
                        return {**item, "valid": False, "reason": "Empty M3U8 playlist"}
                    seg_ok = await probe_hls_segment(session, str(resp.url), text_head)
                    if not seg_ok:
                        return {**item, "valid": False, "reason": "Dead HLS segment"}
                elif len(raw_chunk) < 256 and ("text/plain" in ctype or "text/html" in ctype):
                    return {**item, "valid": False, "reason": "Non-media short text"}

                latency_ms = int((time.monotonic() - started) * 1000)
                return {**item, "valid": True, "latency_ms": latency_ms}
        except Exception as exc:
            return {**item, "valid": False, "reason": type(exc).__name__}


def write_m3u(path: Path, items: list[dict[str, Any]]) -> None:
    lines = ["#EXTM3U"]
    for item in items:
        group = item["group"].replace('"', "'")
        name = item["name"].replace(",", " ").strip()
        logo = item["logo"].replace('"', "'")
        attrs = f'tvg-name="{name}"'
        if logo:
            attrs += f' tvg-logo="{logo}"'
        attrs += f' group-title="{group}"'
        lines.append(f"#EXTINF:-1 {attrs},{name}")
        lines.append(item["url"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_txt(path: Path, items: list[dict[str, Any]]) -> None:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        grouped[item["group"]].append(item)

    lines: list[str] = []
    for group, group_items in grouped.items():
        lines.append(f"{group},#genre#")
        for item in group_items:
            safe_name = item["name"].replace(",", " ").strip()
            lines.append(f"{safe_name},{item['url']}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def build_readme(config: dict[str, Any], report: dict[str, Any]) -> str:
    owner = config["repo_owner"]
    repo = config["repo_name"]
    accel = config["accelerator_base"].rstrip("/")
    raw_base = f"https://raw.githubusercontent.com/{owner}/{repo}/main"
    accel_base = f"{accel}/{raw_base}"

    top_groups_md = "\n".join(
        f"| {g['group']} | {g['count']} |" for g in report.get("top_carousel_groups", [])[:12]
    ) or "| 暂无分类 | 0 |"

    return f"""# {repo} · 每日轮播节目与有效直播源自动抓取

自动聚合多份公开 IPTV / 轮播节目单，**先逐条检测播放流真实有效性（剔除 404、HTML 错误页、死链与失效切片），再生成可用订阅列表**。

## 中国大陆加速订阅链接（基于 {accel}）

- **轮播节目 M3U（PotPlayer / VLC / TiviMate / APTV）**
  `{accel_base}/dist/lunbo.m3u`
- **轮播节目 TXT（TVBox / DIYP / 电视家）**
  `{accel_base}/dist/lunbo.txt`
- **全频道有效源 M3U（含轮播 + 央视/卫视等）**
  `{accel_base}/dist/all.m3u`
- **全频道有效源 TXT**
  `{accel_base}/dist/all.txt`

## GitHub 直连订阅链接（海外或直连环境）

- 轮播 M3U：`{raw_base}/dist/lunbo.m3u`
- 轮播 TXT：`{raw_base}/dist/lunbo.txt`
- 全频道 M3U：`{raw_base}/dist/all.m3u`
- 全频道 TXT：`{raw_base}/dist/all.txt`
- 每日检测报告 JSON：`{raw_base}/dist/report.json`

## 最新每日有效性检测统计

- **最近更新时间（北京时间）**：{report['updated_at_cst']}
- **抓取候选流总数（去重后）**：{report['total_candidates']}
- **轮播候选检测数**：{report['carousel_candidates']}
- **有效轮播节目数**：{report['valid_carousel_count']}（已剔除无效 {report['invalid_carousel_count']} 条）
- **全部有效频道数**：{report['valid_all_count']}（平均响应延迟 {report['avg_latency_ms']} ms）

### 有效轮播分类分布

| 分类 | 有效频道数 |
| :--- | ---: |
{top_groups_md}
"""


async def main() -> None:
    config = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    headers = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    connector = aiohttp.TCPConnector(limit=100, ssl=False)

    async with aiohttp.ClientSession(headers=headers, connector=connector) as session:
        fetched_lists = await asyncio.gather(
            *(fetch_source_text(session, src) for src in config["sources"])
        )

        exclude_kws = config.get("exclude_keywords", [])
        carousel_kws = config.get("carousel_keywords", [])

        seen_urls: set[str] = set()
        carousel_candidates: list[dict[str, Any]] = []
        other_candidates: list[dict[str, Any]] = []

        for lst in fetched_lists:
            for item in lst:
                url = item["url"].strip()
                if url in seen_urls or is_excluded(item, exclude_kws):
                    continue
                seen_urls.add(url)
                is_carousel = is_carousel_item(item, carousel_kws)
                entry = {**item, "is_carousel": is_carousel}
                if is_carousel:
                    carousel_candidates.append(entry)
                else:
                    other_candidates.append(entry)

        max_total = int(config.get("max_check_channels", 2800))
        # Prioritize carousel programs first so we maximize valid carousel channels
        candidates = (carousel_candidates + other_candidates)[:max_total]
        print(
            f"[INFO] Unique candidates: {len(seen_urls)}, carousel={len(carousel_candidates)}, checking={len(candidates)}"
        )

        semaphore = asyncio.Semaphore(int(config.get("concurrency", 75)))
        timeout_sec = float(config.get("timeout_seconds", 5.5))

        results = await asyncio.gather(
            *(check_stream(session, semaphore, item, timeout_sec) for item in candidates)
        )

    valid_carousel = sorted(
        [r for r in results if r["valid"] and r["is_carousel"]],
        key=lambda x: (x["group"], x.get("latency_ms", 9999), x["name"]),
    )
    valid_other = sorted(
        [r for r in results if r["valid"] and not r["is_carousel"]],
        key=lambda x: (x["group"], x.get("latency_ms", 9999), x["name"]),
    )
    valid_all = valid_carousel + valid_other

    invalid_carousel = [r for r in results if not r["valid"] and r["is_carousel"]]
    invalid_all = [r for r in results if not r["valid"]]

    write_m3u(DIST_DIR / "lunbo.m3u", valid_carousel)
    write_txt(DIST_DIR / "lunbo.txt", valid_carousel)
    write_m3u(DIST_DIR / "all.m3u", valid_all)
    write_txt(DIST_DIR / "all.txt", valid_all)

    avg_latency = (
        int(sum(r.get("latency_ms", 0) for r in valid_all) / len(valid_all))
        if valid_all
        else 0
    )
    group_counts = Counter(r["group"] for r in valid_carousel)
    top_carousel_groups = [
        {"group": g, "count": c} for g, c in group_counts.most_common(15)
    ]

    cst_tz = timezone(timedelta(hours=8))
    now_cst = datetime.now(cst_tz).strftime("%Y-%m-%d %H:%M:%S CST")

    owner = config["repo_owner"]
    repo = config["repo_name"]
    accel = config["accelerator_base"].rstrip("/")
    raw_base = f"https://raw.githubusercontent.com/{owner}/{repo}/main"
    accel_base = f"{accel}/{raw_base}"

    report = {
        "updated_at_cst": now_cst,
        "total_candidates": len(seen_urls),
        "checked_count": len(results),
        "carousel_candidates": len([r for r in results if r["is_carousel"]]),
        "valid_carousel_count": len(valid_carousel),
        "invalid_carousel_count": len(invalid_carousel),
        "valid_all_count": len(valid_all),
        "invalid_all_count": len(invalid_all),
        "avg_latency_ms": avg_latency,
        "top_carousel_groups": top_carousel_groups,
        "links": {
            "accelerated_lunbo_m3u": f"{accel_base}/dist/lunbo.m3u",
            "accelerated_lunbo_txt": f"{accel_base}/dist/lunbo.txt",
            "accelerated_all_m3u": f"{accel_base}/dist/all.m3u",
            "accelerated_all_txt": f"{accel_base}/dist/all.txt",
            "raw_lunbo_m3u": f"{raw_base}/dist/lunbo.m3u",
            "raw_lunbo_txt": f"{raw_base}/dist/lunbo.txt",
        },
    }

    (DIST_DIR / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    README_FILE.write_text(build_readme(config, report), encoding="utf-8")

    print(
        f"[DONE] Valid carousel={len(valid_carousel)} (invalid={len(invalid_carousel)}), total valid={len(valid_all)}"
    )


if __name__ == "__main__":
    asyncio.run(main())
