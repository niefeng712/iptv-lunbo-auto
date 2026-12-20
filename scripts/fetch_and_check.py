#!/usr/bin/env python3
# TEMPLATE_VERSION: 20
"""Daily IPTV & Carousel (轮播) scraper: dynamic GitHub high-star & recently-updated discovery, Douyu/Huya/Bilibili/Carousel full crawl, short-VOD & overseas 0%-buffer VPS filtering, FLV H.264/HEVC CodecID=12 filter, per-host rate-limited ffmpeg verification, scientific sorting, and top-3 fastest mirror selection."""

import asyncio
import html
import json
import os
import re
import shutil
import subprocess
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, urljoin, urlparse

import aiohttp

ROOT = Path(__file__).resolve().parent.parent
SOURCES_FILE = ROOT / "sources.json"
DIST_DIR = ROOT / "dist"
README_FILE = ROOT / "README.md"

PLAYER_USER_AGENT = "Lavf/58.76.100"
FETCH_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36"

EXTINF_ATTR_RE = re.compile(r'([a-zA-Z0-9_-]+)="([^"]*)"')
EXTINF_DUR_RE = re.compile(r"#EXTINF:\s*([\d.]+)")
HTML_MARKER_RE = re.compile(rb"<!doctype\s+html|<html|<head|<title>404|access denied|not found|unauthorized", re.I)
DATE_LINE_RE = re.compile(r"^\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}(?:[\sT]\d{1,2}:\d{2}(?::\d{2})?)?$")
PURE_NUM_RE = re.compile(r"^[\d\s\-_.:/#+]+$")
EMOJI_RE = re.compile(r"[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]", flags=re.UNICODE)
BRACKET_TAG_RE = re.compile(r"(\[[^\]]*\]|\([^\)]*\)|【[^】]*】|「[^」]*」|『[^』]*』)")
CJK_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")

OVERSEAS_FAST_DOMAINS = (
    "jmp2.uk",
    "wurl.tv",
    "wurl.com",
    "amagi.tv",
    "rakuten.tv",
    "dai.google.com",
    "frequency.stream",
    "shd-amg-fast",
    "abnvideos.com",
    "tangotv.in",
    "nuvemplay.live",
    "streamhispanatv.net",
    "bozztv.com",
    "xumo",
    "pluto",
    "plex.tv",
    "tubi",
    "stirr",
    "rsc.cdn77.org",
    "cdnvideo.ru",
    "3catdirectes.cat",
    "siliconweb.com",
    "lamhas.net",
    "wayanadvision.in",
    "edgenextcdn.net",
    "wns.live",
    "30a-tv.com",
    "cdn.omxx.net",
)

FAKE_URL_MARKERS = (
    "feiyang666999",
    "testvideo",
    "error_unauthorized",
    "error_account_pirated",
    "darwinchow.com",
    "status/error",
    "playad",
    "time.mp4",
    "nosignal",
    "no_signal",
    "placeholder",
    "offline.mp4",
    "offline.m3u8",
    "/offline/",
    "cdn.jsdelivr.net",
    "maintain",
    "404.mp4",
    "403.mp4",
    "error.mp4",
    "blocked.mp4",
    "yximgs.com",
    "t2.live2.dpdns.org",
    "sailei.",
    ":35455/",
    ":54321/",
    "astar.cc.cd/huya/",
    "astar.cc.cd/migu/",
    "4gtv.cnlive.club",
    "nctv.top",
    "lxajh.top",
    "ttvb.eu.org",
    "yiandrive.com",
)

KEEP_MOVIE_SUFFIX_ROOTS = {
    "湖南", "龙华", "天映", "星空", "美亚", "东森", "凤凰", "纬来",
    "chc动作", "chc家庭", "chc影迷", "cctv", "cctv6", "亚洲", "香港",
}

PROGRAM_ALIASES = {
    "周星星": "周星驰",
    "cgtn记录": "cgtn纪录",
    "cctv6": "cctv6",
    "cctv8": "cctv8",
}

GROUP_ORDER = {
    "电影轮播": 1,
    "电视剧轮播": 2,
    "经典剧场": 3,
    "少儿动漫": 4,
    "历年春晚": 5,
    "斗鱼轮播": 6,
    "虎牙轮播": 7,
    "B站轮播": 8,
    "相声小品与音乐": 9,
    "综合轮播": 10,
}

TV_GROUP_ORDER = {
    "央视频道": 1,
    "卫视频道": 2,
    "影视与特色台": 3,
    "港澳台频道": 4,
    "地方台频道": 5,
}

MAJOR_WEISHI_ORDER = {
    "湖南卫视": 1, "浙江卫视": 2, "江苏卫视": 3, "东方卫视": 4, "北京卫视": 5,
    "广东卫视": 6, "深圳卫视": 7, "安徽卫视": 8, "山东卫视": 9, "河南卫视": 10,
    "湖北卫视": 11, "四川卫视": 12, "重庆卫视": 13, "黑龙江卫视": 14, "辽宁卫视": 15,
    "东南卫视": 16, "云南卫视": 17, "陕西卫视": 18, "天津卫视": 19, "广西卫视": 20,
    "河北卫视": 21, "山西卫视": 22, "吉林卫视": 23, "江西卫视": 24, "贵州卫视": 25,
    "甘肃卫视": 26, "宁夏卫视": 27, "青海卫视": 28, "新疆卫视": 29, "西藏卫视": 30,
    "内蒙古卫视": 31, "海南卫视": 32, "海峡卫视": 33, "三沙卫视": 34, "兵团卫视": 35,
    "大湾区卫视": 36, "厦门卫视": 37, "延边卫视": 38, "农林卫视": 39, "康巴卫视": 40,
}

TV_NOISE_SUFFIX_RE = re.compile(
    r"(?:超高清|超清|高清|标清|蓝光|hevc|h265|h264|hdr\d*|hlg源?|fhd|uhd|1080p?|720p?|480p?|50fps|60fps|25p|30p|60p|\d+m(?:bps)?|咪咕|央视频|移动|电信|联通|广电|组播|单播|ipv[46]|备用\d*|备\d*|线路\d*|频道|测试\d*|源\d*|hd\d*|sd\d*)+$",
    re.I,
)

TV_WEISHI_ALIASES = {
    "上海卫视": "东方卫视",
    "福建卫视": "东南卫视",
    "福建东南卫视": "东南卫视",
    "内蒙卫视": "内蒙古卫视",
    "新疆兵团卫视": "兵团卫视",
}

PRESERVED_URL_QUERY_KEYS = frozenset({
    "id", "channel", "ch", "vid", "stream", "room", "cid", "tv", "name", "code", "playid",
})

PREFERRED_TV_SOURCES = (
    "best-fan",
    "hujingguang",
    "vbskycn",
    "fanmingming",
    "herberthe",
    "yuechan",
    "ngo5",
)

PREFERRED_TV_HOST_HINTS = (
    "cztv.com",
    "bestv.cn",
    "cgtn.com",
    "kcdnvip.com",
    "myalicdn.com",
    "aliplus",
    "gslb",
    "zohi.tv",
    "cntv.cn",
    "cctv.com",
    "miguvideo.com",
    "snrtv.com",
    "sztv.com",
    "gdtv.cn",
    "jstv.com",
    "hntv.tv",
    "ahtv.cn",
    "jxntv.cn",
    "hljtv.com",
    "hebtv.com",
    "nmtv.cn",
    "sxrtv.com",
)

LOW_PRIORITY_TV_HOST_HINTS = (
    ".edu.cn",
    ":35455",
    ":54321",
    "101.35.240.114",
    "175.8.28.207",
)

PINNED_TVB_XINGHE_MIRRORS = (
    "http://cdn5.163189.xyz/163189/tvbxh",
    "https://cdn6.cc.cd/163189/tvbxh",
    "http://cdn5.163189.xyz/163189/tvbxh2",
    "https://cdn3.indevs.in/stream/live/tvbxh/",
    "http://r.jdshipin.com/Voac4",
)
PINNED_TVB_XINGHE_LOGO = "https://epg.112114.xyz/logo/TVB%E6%98%9F%E6%B2%B3.png"

MULTILIVE_CAROUSEL_GROUPS = {
    "一起看", "互动点播", "主机一起看", "影视", "轮播", "放映", "影音",
    "电影", "电视剧", "动漫", "纪录片",
}
MULTILIVE_EXTRA_GROUPS = {
    "原创", "原创ip", "二次元", "人文社科", "怀旧游戏",
}
MULTILIVE_NOISE_KEYWORDS = (
    "王者荣耀", "和平精英", "英雄联盟", "第五人格", "三角洲", "绝地求生",
    "穿越火线", "魔兽世界", "炉石传说", "原神", "无畏契约", "金铲铲",
    "云顶之弈", "陪玩", "上分", "代练", "排位", "带粉", "吃鸡", "助眠",
    "钓鱼", "车祸", "车圈", "颜值", "星秀", "热舞", "舞蹈", "团播",
    "舞见", "唱见", "coser", "点唱", "歌厅", "女主播", "新主播", "美女",
    "妹妹", "小姐姐", "御姐", "萝莉", "甜妹", "清纯", "傻妞", "恋爱脑",
    "交友", "交个朋友", "附近的人", "亲密度", "牌子", "魔盒", "喂狗", "刷点",
    "关注一下", "粉丝团", "连麦", "语音", "电台", "聊天", "闲聊", "唠嗑",
    "asmr", "户外", "带货", "才艺", "烟嗓", "歌手", "唱歌", "纯聊",
    "初来报道", "虫棍", "手撕", "生化", "cs_2", "cs2", "斗地主", "麻将",
)
CAROUSEL_STRONG_TITLE_KEYWORDS = (
    "一起看", "点播", "天使点播", "天使轮播", "电影", "影视", "剧场",
    "剧集", "电视剧", "动漫", "动画", "怀旧", "经典", "港剧", "港片",
    "武侠", "科幻", "纪录", "春晚", "相声", "小品", "戏剧", "戏曲",
    "梨园", "老歌", "放映", "轮播", "解说", "影院", "大片", "合集",
    "连续剧", "僵尸", "林正英", "周星驰", "刘德华", "成龙", "洪金宝",
    "梁家辉", "周润发", "狄仁杰", "燕双鹰", "西游", "三国", "水浒",
    "红楼", "武林外传", "新白娘子", "倚天", "射雕", "封神", "大时代",
    "纪晓岚", "上海滩", "爱情公寓", "闯关东", "甄嬛", "狂飙", "仙剑",
)
ANCHOR_ONLY_GROUPS = {
    "颜值", "星秀", "舞蹈", "热舞", "团播", "舞见", "唱见", "才艺",
    "交友", "户外", "萌宅coser", "虚拟主播", "生活", "电台", "美食",
    "音乐",
}

CAROUSEL_PLATFORM_HINTS = (
    "huya", "douyu", "yy/", "yy.com", "bilibili", "astar.cc.cd",
    "metshop", "ottiptv", "goodiptv", "lbds.us.ci",
)

BROADCAST_TV_KEYWORDS = (
    "cctv", "cgtn", "卫视", "chc", "东森", "纬来", "龙华", "天映",
    "凤凰", "星空", "美亚", "tvbs", "tvbj2", "tvbplus", "翡翠", "明珠",
    "中视", "华视", "民视", "公视", "台视", "三立", "年代",
    "discovery", "国家地理", "动物星球", "动物世界", "rt doc", "rt documentary",
    "卡酷", "金鹰卡通", "炫动", "优漫", "嘉佳", "西部电影", "陕西",
    "少儿科教", "少儿家庭", "内蒙少儿", "浙江少儿", "深圳少儿", "江西少儿", "河北少儿",
    "之江纪录", "南宁影视", "东丰", "九台", "双辽", "吉林", "长春", "四平",
    "通化", "白山", "松原", "白城", "延边", "福建", "广东", "广西",
    "安徽", "四川", "江苏", "浙江", "山西", "河北", "河南", "湖南", "湖北",
    "山东", "辽宁", "黑龙江", "新疆", "内蒙古", "新闻综合", "都市生活", "公共频道",
)


def clean_display_name(raw_name: str) -> str:
    s = html.unescape(raw_name)
    s = EMOJI_RE.sub("", s).strip()
    s = re.sub(r"\s+", " ", s).strip(" -|•·_")
    return s


def has_cjk(text: str) -> bool:
    return bool(text and CJK_CHAR_RE.search(text))


def is_overseas_fast_url(url: str) -> bool:
    low = url.lower()
    return any(dom in low for dom in OVERSEAS_FAST_DOMAINS)


def is_numeric_label(name: str) -> bool:
    return bool(name and PURE_NUM_RE.match(name.strip()))


def is_maintenance_name(name: str) -> bool:
    if not name or len(name.strip()) < 2:
        return True
    return bool(DATE_LINE_RE.match(name.strip()))


def extract_platform_room(url: str) -> tuple[str, str] | None:
    low = url.lower()
    m = re.search(r"/(huya|douyu|bilibili|yy)/(\d+)", low)
    if m:
        return m.group(1), m.group(2)
    m2 = re.search(r"/(huya|douyu|bilibili|yy)\.php", low)
    if m2:
        qs = parse_qs(urlparse(url).query)
        rid = (qs.get("id") or qs.get("room") or [""])[0].strip()
        if rid.isdigit():
            return m2.group(1), rid
    return None


def canonical_program_key(name: str) -> str:
    s = EMOJI_RE.sub("", name).lower().strip()
    s = BRACKET_TAG_RE.sub("", s)
    chunwan_match = re.match(r"^(\d{4})年?春晚.*$", s)
    if chunwan_match:
        s = f"春晚{chunwan_match.group(1)}"
    s = re.sub(r"^(?:cctv-?(?=[^\d])|newtv-?|ihot-?|cibn-?|咪咕-?|虎牙-?|斗鱼-?)", "", s)
    for _ in range(2):
        s = re.sub(
            r"(?:超清|高清|蓝光|标清|4k|8k|1080p|720p|fhd|uhd|hevc|h265|h264|hdr|hd|sd|备用\d*|备\d*|线路\d*|频道|轮播|影视|合集|专场|剧场版)$",
            "",
            s,
        )
    if s.startswith("电影") and len(s) > 3:
        s = re.sub(r"^电影[\s_·•-]*", "", s)
    if (s.endswith("电影") or s.endswith("片")) and len(s) > 3:
        stem = re.sub(r"(?:电影|片)$", "", s).strip(" -_·•")
        if stem and stem not in KEEP_MOVIE_SUFFIX_ROOTS:
            s = stem
    s = re.sub(r"[\s\-_·•/\\|:：,，.。!！?？]+", "", s)
    s = PROGRAM_ALIASES.get(s, s)
    return s or name.lower()


def canonical_tv_key(name: str) -> str:
    s = EMOJI_RE.sub("", name).lower().strip()
    s = BRACKET_TAG_RE.sub("", s)
    s_compact = re.sub(r"[\s\-_·•/\\|:：,，.。!！?？]+", "", s)

    if re.match(r"^cctv0?4k(?:[\da-z\u4e00-\u9fff]*)?$", s_compact) and "16" not in s_compact:
        return "cctv4k"
    if re.match(r"^cctv0?8k(?:[\da-z\u4e00-\u9fff]*)?$", s_compact):
        return "cctv8k"
    m_euro_amer = re.match(r"^cctv0?4.*?(欧洲|美洲).*$", s_compact)
    if m_euro_amer:
        return f"cctv4{m_euro_amer.group(1)}"
    if re.match(r"^cctv0?5(?:\+|plus|体育赛事)", s_compact):
        return "cctv5+"
    m_cctv_num = re.match(r"^cctv0*(1[0-7]|[1-9])(.*)$", s_compact)
    if m_cctv_num:
        num = int(m_cctv_num.group(1))
        tail = m_cctv_num.group(2) or ""
        if not tail or re.match(r"^(?:综合|财经|综艺|中文国际|国际|体育|电影|国防军事|军事|电视剧|纪录|记录|科教|戏曲|社会与法|法制|新闻|少儿|音乐|奥林匹克|农业农村|4k|超高清|高清|标清|蓝光|hevc|h26[45]|hdr\d*|hlg源?|fhd|uhd|1080p?|720p?|50fps|60fps|25p|30p|\d+m|咪咕|央视频|备用|备|线路|频道|源|hd|sd)", tail):
            return f"cctv{num}"

    if "cctv" in s_compact:
        cleaned_cctv = TV_NOISE_SUFFIX_RE.sub("", s_compact)
        return cleaned_cctv or s_compact

    if s_compact.startswith("cgtn"):
        cleaned_cgtn = TV_NOISE_SUFFIX_RE.sub("", s_compact)
        if cleaned_cgtn in ("cgtn", "cgtnenglish", "cgtn英语", "cgtn新闻", "cgtnnews"):
            return "cgtn"
        if "纪录" in cleaned_cgtn or "记录" in cleaned_cgtn or "doc" in cleaned_cgtn:
            return "cgtn纪录"
        return cleaned_cgtn or "cgtn"

    if "卫视" in s_compact:
        m_ws = re.match(r"^(.+?卫视)(.*)$", s_compact)
        if m_ws:
            ws_base = m_ws.group(1)
            ws_tail = m_ws.group(2) or ""
            stripped_tail = TV_NOISE_SUFFIX_RE.sub("", re.sub(r"(?:4k|8k)", "", ws_tail))
            if not stripped_tail:
                return TV_WEISHI_ALIASES.get(ws_base, ws_base)

    if s_compact in ("tvb星河", "tvb星河台", "tvb无线星河", "无线星河", "无线星河台", "星河台", "星河频道"):
        return "tvb星河"

    return canonical_program_key(name)


def is_broadcast_tv_channel(name: str, raw_group: str, url: str) -> bool:
    u_low = url.lower()
    if any(p in u_low for p in CAROUSEL_PLATFORM_HINTS):
        return False
    n_low = name.lower()
    g_low = raw_group.lower()
    if any(k in n_low or k in g_low for k in ("轮播", "一起看", "春晚", "点播", "newtv", "ihot", "cibn", "重温经典", "怀旧剧场", "第一剧场", "风云剧场", "欢笑剧场", "都市剧场")):
        return False
    if re.search(r"\b4k\b|\b8k\b", n_low) and not any(k in n_low for k in ("电影", "影院", "春晚")):
        return True
    return any(k in n_low or k in g_low for k in BROADCAST_TV_KEYWORDS)


def normalize_tv_group(name: str, raw_group: str) -> str:
    n = name.lower()
    g = raw_group.lower()
    if any(k in n or k in g for k in ("tvb", "翡翠", "明珠", "凤凰", "港澳台", "中视", "华视", "民视", "公视", "台视", "三立", "年代", "东森", "龙华", "天映", "美亚", "星空")):
        return "港澳台频道"
    if "cctv" in n or "cgtn" in n or "央视" in n:
        return "央视频道"
    if "卫视" in n:
        return "卫视频道"
    if any(k in n for k in ("chc", "西部电影", "影视频道", "卡酷", "金鹰卡通", "炫动", "优漫", "嘉佳", "少儿", "纪录", "记录", "discovery", "动物", "rt doc", "4k", "8k")) or "4k" in g:
        return "影视与特色台"
    return "地方台频道"


def normalize_carousel_group(name: str, raw_group: str, url: str = "") -> str:
    n = name.lower()
    g = raw_group.lower()
    u = url.lower()
    if "春晚" in n or "春晚" in g:
        return "历年春晚"
    if "douyu" in u or "斗鱼" in n or "斗鱼" in g:
        return "斗鱼轮播"
    if "huya" in u or "虎牙" in n or "虎牙" in g:
        return "虎牙轮播"
    if "bilibili" in u or "b站" in n or "哔哩" in n or "b站" in g:
        return "B站轮播"
    if any(k in n or k in g for k in ("少儿", "儿童", "动画", "动漫", "二次元", "哆啦", "喜羊羊", "小当家", "灌篮高手", "猫和老鼠", "圣斗士", "七龙珠", "蜡笔小新", "柯南", "海贼", "火影")):
        return "少儿动漫"
    if any(k in n or k in g for k in ("相声", "小品", "戏剧", "戏曲", "曲艺", "梨园", "老歌", "经典音乐", "演唱会", "mtv")):
        return "相声小品与音乐"
    if any(k in n or k in g for k in ("剧场", "重温经典", "newtv", "ihot", "cibn")):
        return "经典剧场"
    if any(k in n or k in g for k in (
        "电视剧", "剧集", "埋堆堆", "港剧", "倚天", "创世纪", "大时代", "寻秦记",
        "封神", "射雕", "鹿鼎记", "陀枪", "鉴证", "金枝", "法政", "洗冤", "妙手",
        "大唐", "刑事侦缉", "无心法师", "楚汉", "天龙八部", "神雕侠侣", "新白娘子",
        "少年包青天", "扫黄先锋", "三国", "西游记", "水浒传", "士兵突击", "闯关东",
        "与凤行", "仙剑", "唐诡", "上海滩", "乌龙闯情关", "燕双鹰", "四合院", "葛二蛋",
        "雍正", "火蓝刀锋", "鹊刀门", "范闲", "你是我的荣耀",
    )):
        return "电视剧轮播"
    if any(k in n or k in g for k in (
        "电影", "影院", "大片", "解说", "点播", "天使", "八点档", "周星驰", "刘德华",
        "成龙", "林正英", "李连杰", "甄子丹", "周润发", "吴孟达", "沈腾", "洪金宝",
        "梁家辉", "古天乐", "王晶", "黄渤", "功夫", "科幻", "动作", "喜剧", "战争",
        "谍战", "枪战", "怪兽", "武侠", "强森", "漫威", "丧尸", "倩女幽魂", "放映",
    )):
        return "电影轮播"
    return "综合轮播"


def program_sort_key(item: dict[str, Any]) -> tuple[int, int, str, int, float]:
    group = item["group"]
    group_pri = GROUP_ORDER.get(group, 99)
    pkey = item.get("program_key") or canonical_program_key(item["name"])
    year_num = 9999
    if group == "历年春晚":
        m = re.search(r"(19\d{2}|20\d{2})", item["name"])
        if m:
            year_num = int(m.group(1))
    route_rank = int(item.get("route_rank") or 1)
    return (group_pri, year_num, pkey, route_rank, -float(item.get("speed_score") or 0.0))


def tv_sort_key(item: dict[str, Any]) -> tuple[int, int, int, str, int]:
    group = item["group"]
    group_pri = TV_GROUP_ORDER.get(group, 99)
    pkey = item.get("program_key") or canonical_tv_key(item["name"])
    sub_num = 999
    sub_tie = 0
    if group == "央视频道":
        if pkey == "cctv4k":
            sub_num = 18
        elif pkey == "cctv8k":
            sub_num = 19
        elif pkey.startswith("cgtn"):
            sub_num = 20
        elif pkey == "cctv5+":
            sub_num = 5
            sub_tie = 1
        elif pkey == "cctv4欧洲":
            sub_num = 4
            sub_tie = 1
        elif pkey == "cctv4美洲":
            sub_num = 4
            sub_tie = 2
        else:
            m_cctv = re.search(r"cctv[^\d]*(\d+)", pkey, re.I)
            if m_cctv:
                sub_num = int(m_cctv.group(1))
    elif group == "卫视频道":
        sub_num = MAJOR_WEISHI_ORDER.get(pkey, 999)
    route_rank = int(item.get("route_rank") or 1)
    return (group_pri, sub_num, sub_tie, pkey, route_rank)


def tv_mirror_priority(item: dict[str, Any]) -> tuple[int, int, int, int]:
    url_low = (item.get("url") or "").lower()
    src_low = (item.get("source") or "").lower()
    is_low_host = 1 if any(h in url_low for h in LOW_PRIORITY_TV_HOST_HINTS) else 0
    is_pref_src = 0 if any(s in src_low for s in PREFERRED_TV_SOURCES) else 1
    is_pref_host = 0 if any(h in url_low for h in PREFERRED_TV_HOST_HINTS) else 1
    is_https = 0 if url_low.startswith("https://") else 1
    is_hls = 0 if ".m3u8" in url_low else 1
    return (is_low_host, is_pref_src, is_pref_host, is_https + is_hls)


def pick_best_display_name(items: list[dict[str, Any]]) -> str:
    non_numeric = [it["name"] for it in items if not is_numeric_label(it["name"])]
    pool = non_numeric or [it["name"] for it in items]

    def name_rank(n: str) -> tuple[int, int, str]:
        has_noise = 1 if any(t in n for t in ("[", "(", "线路", "备用", "_")) else 0
        return (has_noise, len(n), n)

    return min(pool, key=name_rank)


def pick_best_tv_display_name(items: list[dict[str, Any]]) -> str:
    non_numeric = [it["name"] for it in items if not is_numeric_label(it["name"])]
    pool = non_numeric or [it["name"] for it in items]
    tv_noise_tokens = (
        "[", "(", "【", "线路", "备用", "备", "_",
        "咪咕", "央视频", "超清", "高清", "标清", "蓝光",
        "50fps", "60fps", "25p", "hlg", "8m", "10m", "hdr", "hevc", "源",
    )

    def tv_name_rank(n: str) -> tuple[int, int, str]:
        n_low = n.lower()
        noise_score = sum(1 for tok in tv_noise_tokens if tok in n_low)
        return (noise_score, len(n), n)

    return min(pool, key=tv_name_rank)


def safe_urlparse(url: str):
    try:
        return urlparse(url)
    except ValueError:
        return None


def is_valid_http_url(url: str) -> bool:
    parsed = safe_urlparse(url)
    return bool(parsed and parsed.scheme in ("http", "https") and parsed.netloc)


def normalize_final_url(url: str) -> str:
    parsed = safe_urlparse(url)
    if not parsed:
        return url.lower()
    base = f"{parsed.scheme}://{parsed.netloc}{parsed.path}".lower()
    if parsed.query:
        qs = parse_qs(parsed.query, keep_blank_values=False)
        kept = []
        for k in sorted(qs.keys(), key=str.lower):
            k_low = k.lower()
            if k_low in PRESERVED_URL_QUERY_KEYS and qs[k]:
                kept.append(f"{k_low}={qs[k][0].strip().lower()}")
        if kept:
            return f"{base}?{'&'.join(kept)}"
    return base


def has_fake_marker(url: str) -> bool:
    low = url.lower()
    return any(marker in low for marker in FAKE_URL_MARKERS)


def parse_m3u(raw: str, source_name: str) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    chunks = raw.split("#EXTINF:")
    if len(chunks) <= 1:
        return items

    for chunk in chunks[1:]:
        lines = [ln.strip() for ln in chunk.replace("\r\n", "\n").replace("\r", "\n").splitlines() if ln.strip()]
        if not lines:
            continue

        header_line = lines[0]
        stream_url = ""
        for ln in lines[1:]:
            if ln.startswith("#"):
                continue
            if ln.startswith("http://") or ln.startswith("https://"):
                stream_url = html.unescape(ln.split()[0].split("$", 1)[0].strip())
                break

        if not stream_url:
            last_quote = header_line.rfind('"')
            search_start = last_quote + 1 if last_quote != -1 else 0
            comma_idx = header_line.find(",", search_start)
            if comma_idx == -1:
                comma_idx = header_line.rfind(",")
            if comma_idx != -1:
                tail = header_line[comma_idx + 1 :]
                url_match = re.search(r"(https?://[^\s#<>\'$]+?)\s*$", tail)
                if url_match:
                    stream_url = html.unescape(url_match.group(1).strip())
                    header_line = header_line[: comma_idx + 1] + tail[: url_match.start()].strip()

        if not stream_url or not is_valid_http_url(stream_url):
            continue

        last_quote = header_line.rfind('"')
        search_start = last_quote + 1 if last_quote != -1 else 0
        comma_idx = header_line.find(",", search_start)
        if comma_idx == -1:
            comma_idx = header_line.rfind(",")

        attr_part = header_line[:comma_idx] if comma_idx != -1 else header_line
        title = header_line[comma_idx + 1 :].strip() if comma_idx != -1 else ""
        attrs = dict(EXTINF_ATTR_RE.findall(attr_part))

        cleaned_candidates = [
            clean_display_name(c)
            for c in (title, attrs.get("tvg-name", ""), attrs.get("tvg-id", ""))
            if clean_display_name(c) and not is_maintenance_name(clean_display_name(c))
        ]
        if not cleaned_candidates:
            continue
        non_num = [c for c in cleaned_candidates if not is_numeric_label(c)]
        name = non_num[0] if non_num else cleaned_candidates[0]

        group = clean_display_name(attrs.get("group-title") or "综合频道") or "综合频道"
        logo = html.unescape((attrs.get("tvg-logo") or "").strip())
        ua = (attrs.get("http-user-agent") or "").strip()

        items.append({
            "name": name,
            "group": group,
            "logo": logo,
            "source": source_name,
            "url": stream_url,
            "ua": ua,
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
            current_group = clean_display_name(line.split(",#genre#", 1)[0]) or "综合频道"
            continue
        if "," in line:
            raw_name, raw_urls = line.split(",", 1)
            name = clean_display_name(raw_name)
            if is_maintenance_name(name):
                continue
            for part in raw_urls.split("#"):
                url = html.unescape(part.split("$", 1)[0].strip())
                if is_valid_http_url(url):
                    items.append({
                        "name": name,
                        "group": current_group,
                        "logo": "",
                        "source": source_name,
                        "url": url,
                        "ua": "",
                    })
    return items


def is_anchor_or_noise_room(name: str, raw_group: str, url: str) -> bool:
    n_low = name.lower()
    g_low = raw_group.lower()
    u_low = url.lower()
    has_strong_carousel = any(kw in n_low for kw in CAROUSEL_STRONG_TITLE_KEYWORDS)
    if g_low in ANCHOR_ONLY_GROUPS and not has_strong_carousel:
        return True
    if any(nk in n_low for nk in MULTILIVE_NOISE_KEYWORDS) and not has_strong_carousel:
        return True
    if ("的直播间" in n_low or "直播间" in n_low) and not has_strong_carousel:
        return True
    # Raw YY / Bilibili / Douyu anchor URLs from random lists must carry real carousel/VOD cues
    if ("astar.cc.cd/yy/" in u_low or "astar.cc.cd/bilibili/" in u_low) and not has_strong_carousel and g_low not in MULTILIVE_CAROUSEL_GROUPS:
        return True
    return False


def is_excluded(item: dict[str, str], exclude_keywords: list[str]) -> bool:
    haystack = f"{item['group']} {item['name']} {item['url']}".lower()
    if has_fake_marker(item["url"]):
        return True
    if not has_cjk(item["name"]) and is_overseas_fast_url(item["url"]):
        return True
    if is_anchor_or_noise_room(item["name"], item["group"], item["url"]):
        return True
    return any(kw.lower() in haystack for kw in exclude_keywords)


def is_carousel_item(item: dict[str, str], carousel_keywords: list[str]) -> bool:
    if is_broadcast_tv_channel(item["name"], item["group"], item["url"]):
        return False
    if is_anchor_or_noise_room(item["name"], item["group"], item["url"]):
        return False
    if is_overseas_fast_url(item["url"]):
        return False
    # Exclude foreign/English-only overseas channels from lunbo.m3u (allow numeric room IDs pending live title resolution)
    if not has_cjk(item["name"]) and not is_numeric_label(item["name"]):
        return False
    haystack = f"{item['group']} {item['name']}".lower()
    if any(kw.lower() in haystack for kw in carousel_keywords):
        return True
    url_lower = item["url"].lower()
    if "astar.cc.cd/yy/" in url_lower or "astar.cc.cd/bilibili/" in url_lower:
        return any(kw in haystack for kw in CAROUSEL_STRONG_TITLE_KEYWORDS) or item["group"].lower() in MULTILIVE_CAROUSEL_GROUPS
    return any(p in url_lower for p in CAROUSEL_PLATFORM_HINTS + ("lunbo", "movie", "cinema", "juchang"))


def verify_binary_media_header(chunk: bytes) -> bool:
    if len(chunk) < 512:
        return False
    if chunk.startswith(b"FLV\x01"):
        return (chunk[4] & 0x01) != 0
    if chunk[0] == 0x47 and len(chunk) >= 377 and chunk[188] == 0x47 and chunk[376] == 0x47:
        return True
    if len(chunk) >= 12 and (chunk[4:8] in (b"ftyp", b"styp", b"moof", b"sidx")):
        return True
    printable_sample = chunk[:256]
    if HTML_MARKER_RE.search(printable_sample):
        return False
    non_ascii = sum(1 for b in printable_sample if b < 9 or b > 126)
    return non_ascii >= 16


def inspect_flv_codecs(buf: bytes) -> tuple[bool, str]:
    """Reject audio-only FLV streams and non-standard CodecID=12 HEVC-in-FLV that give black screen in PotPlayer."""
    if not buf.startswith(b"FLV\x01"):
        return True, "ok"
    pos = 9
    video_tags = 0
    keyframes = 0
    vcodecs: set[int] = set()
    while pos + 15 <= len(buf):
        pos += 4
        if pos + 11 > len(buf):
            break
        tag_type = buf[pos]
        data_size = int.from_bytes(buf[pos + 1 : pos + 4], "big")
        pos += 11
        if pos + data_size > len(buf):
            break
        if tag_type == 9 and data_size > 0:
            video_tags += 1
            frame_type = (buf[pos] >> 4) & 0x0F
            codec_id = buf[pos] & 0x0F
            vcodecs.add(codec_id)
            if frame_type == 1:
                keyframes += 1
        pos += data_size
    if video_tags == 0:
        return False, "Audio-only FLV (no video track)"
    if keyframes == 0:
        return False, "No FLV video keyframes in buffer"
    if 12 in vcodecs and 7 not in vcodecs:
        return False, "Non-standard FLV HEVC (CodecID=12, black screen on PotPlayer)"
    return True, "ok"


async def resolve_live_room_name(
    session: aiohttp.ClientSession,
    platform: str,
    room_id: str,
) -> tuple[bool, str | None]:
    try:
        if platform == "douyu":
            async with session.get(
                f"https://open.douyucdn.cn/api/RoomApi/room/{room_id}",
                headers={"User-Agent": FETCH_USER_AGENT},
                timeout=aiohttp.ClientTimeout(total=5),
            ) as r:
                if r.status == 200:
                    payload = await r.json(content_type=None)
                    data = payload.get("data") or {}
                    if str(data.get("room_status")) != "1":
                        return False, None
                    rname = clean_display_name(str(data.get("room_name") or ""))
                    return True, rname or None

        elif platform == "bilibili":
            async with session.get(
                f"https://api.live.bilibili.com/room/v1/Room/get_info?room_id={room_id}",
                headers={"User-Agent": FETCH_USER_AGENT},
                timeout=aiohttp.ClientTimeout(total=5),
            ) as r:
                if r.status == 200:
                    payload = await r.json(content_type=None)
                    data = payload.get("data") or {}
                    if int(data.get("live_status") or 0) != 1:
                        return False, None
                    rname = clean_display_name(str(data.get("title") or ""))
                    return True, rname or None

        elif platform == "huya":
            async with session.get(
                f"https://www.huya.com/{room_id}",
                headers={"User-Agent": FETCH_USER_AGENT},
                timeout=aiohttp.ClientTimeout(total=5),
            ) as r:
                if r.status == 200:
                    html_txt = await r.text(errors="ignore")
                    m_title = re.search(r"<title>(.*?)</title>", html_txt, re.S | re.I)
                    if m_title:
                        part = m_title.group(1).strip().split("_", 1)[0].strip()
                        cleaned = clean_display_name(part)
                        if cleaned and not is_numeric_label(cleaned):
                            return True, cleaned
                    m_intro = re.search(r'"introduction"\s*:\s*"([^"]+)"', html_txt)
                    if m_intro:
                        cleaned = clean_display_name(m_intro.group(1))
                        if cleaned and not is_numeric_label(cleaned):
                            return True, cleaned
    except Exception:
        pass
    return True, None


async def fetch_source_text(session: aiohttp.ClientSession, source: dict[str, str]) -> list[dict[str, str]]:
    url = source["url"]
    name = source.get("name", url)
    try:
        async with session.get(
            url,
            headers={"User-Agent": FETCH_USER_AGENT},
            timeout=aiohttp.ClientTimeout(total=20),
        ) as resp:
            if resp.status != 200:
                print(f"[WARN] Source HTTP {resp.status}: {url}")
                return []
            text = await resp.text(errors="ignore")
            if "#EXTM3U" in text or "#EXTINF:" in text:
                parsed = parse_m3u(text, name)
                if parsed:
                    return parsed
            return parse_txt(text, name)
    except Exception as exc:
        print(f"[WARN] Failed to fetch source {url}: {exc}")
        return []


async def probe_hls_playlist_and_segment(
    session: aiohttp.ClientSession,
    base_url: str,
    playlist_text: str,
    user_agent: str,
    probe_bytes: int,
    depth: int = 0,
) -> tuple[bool, str, float, str, bool]:
    lines = [ln.strip() for ln in playlist_text.splitlines() if ln.strip()]
    media_lines = [ln for ln in lines if not ln.startswith("#")]
    if not media_lines:
        return False, "Empty M3U8 playlist", 0.0, base_url, False

    has_endlist = "#EXT-X-ENDLIST" in playlist_text
    durations = [float(d) for d in EXTINF_DUR_RE.findall(playlist_text)]
    total_dur = sum(durations)

    if has_endlist and (len(media_lines) <= 2 or (total_dur > 0 and total_dur < 180.0)):
        return False, f"Short error-loop HLS ({int(total_dur)}s < 3m)", 0.0, base_url, True

    try:
        first_entry_url = urljoin(base_url, media_lines[0])
    except ValueError:
        return False, "Invalid segment URL", 0.0, base_url, has_endlist
    if not is_valid_http_url(first_entry_url) or has_fake_marker(first_entry_url):
        return False, "Fake or dead segment URL", 0.0, first_entry_url, has_endlist

    if ("#EXT-X-STREAM-INF" in playlist_text or ".m3u8" in first_entry_url.lower()) and depth == 0:
        try:
            async with session.get(
                first_entry_url,
                headers={"User-Agent": user_agent, "Accept": "*/*", "Accept-Encoding": "identity"},
                timeout=aiohttp.ClientTimeout(total=6.5, sock_connect=3.0, sock_read=4.5),
                allow_redirects=True,
            ) as sub_resp:
                if sub_resp.status not in (200, 206):
                    return False, f"Variant HTTP {sub_resp.status}", 0.0, str(sub_resp.url), has_endlist
                sub_url = str(sub_resp.url)
                if has_fake_marker(sub_url):
                    return False, "Fake or dead variant URL", 0.0, sub_url, has_endlist
                sub_text = (await sub_resp.content.read(524288)).decode("utf-8", errors="ignore")
                if "#EXTM3U" not in sub_text:
                    return False, "Invalid variant M3U8", 0.0, sub_url, has_endlist
                return await probe_hls_playlist_and_segment(
                    session, sub_url, sub_text, user_agent, probe_bytes, depth=1
                )
        except Exception as exc:
            return False, f"Variant error: {type(exc).__name__}", 0.0, first_entry_url, has_endlist

    if len(media_lines) < 2 and has_endlist:
        return False, "Single-segment static playlist", 0.0, first_entry_url, True

    try:
        seg_start = time.monotonic()
        async with session.get(
            first_entry_url,
            headers={"User-Agent": user_agent, "Accept": "*/*", "Accept-Encoding": "identity"},
            timeout=aiohttp.ClientTimeout(total=6.5, sock_connect=3.0, sock_read=4.5),
            allow_redirects=True,
        ) as seg_resp:
            if seg_resp.status not in (200, 206):
                return False, f"Segment HTTP {seg_resp.status}", 0.0, str(seg_resp.url), has_endlist
            final_seg_url = str(seg_resp.url)
            if has_fake_marker(final_seg_url):
                return False, "Fake or dead segment redirect", 0.0, final_seg_url, has_endlist

            collected = bytearray()
            while len(collected) < probe_bytes:
                piece = await seg_resp.content.read(32768)
                if not piece:
                    break
                collected.extend(piece)
                if time.monotonic() - seg_start > 3.5:
                    break

            dl_elapsed = max(0.02, time.monotonic() - seg_start)
            if len(collected) < 8192:
                return False, "Segment too small", 0.0, final_seg_url, has_endlist
            if HTML_MARKER_RE.search(bytes(collected[:512])):
                return False, "HTML segment response", 0.0, final_seg_url, has_endlist

            speed_kbps = (len(collected) / 1024.0) / dl_elapsed
            return True, "ok", speed_kbps, base_url, has_endlist
    except Exception as exc:
        return False, f"Segment {type(exc).__name__}", 0.0, first_entry_url, has_endlist


def get_host_semaphore(
    host_sems: dict[str, asyncio.Semaphore],
    url: str,
    redirect_limit: int,
    default_limit: int,
) -> asyncio.Semaphore:
    parsed = safe_urlparse(url)
    host = (parsed.hostname or "_default").lower() if parsed else "_default"
    if host not in host_sems:
        is_redirector = any(h in host for h in ("astar.cc.cd", "metshop", "ottiptv", "goodiptv", "lbds.us.ci"))
        host_sems[host] = asyncio.Semaphore(redirect_limit if is_redirector else default_limit)
    return host_sems[host]


async def check_stream(
    session: aiohttp.ClientSession,
    semaphore: asyncio.Semaphore,
    host_sems: dict[str, asyncio.Semaphore],
    item: dict[str, Any],
    timeout_sec: float,
    max_ttfb_ms: int,
    min_speed_kbps: float,
    probe_bytes: int,
) -> dict[str, Any]:
    url = item["url"]
    ua = item.get("ua") or PLAYER_USER_AGENT
    if has_fake_marker(url):
        return {**item, "valid": False, "reason": "Blacklisted dead/placeholder URL"}

    is_redir_host = any(h in url.lower() for h in ("astar.cc.cd", "metshop", "ottiptv", "goodiptv", "lbds.us.ci"))
    max_attempts = 2 if is_redir_host else 1
    host_sem = get_host_semaphore(host_sems, url, redirect_limit=4, default_limit=14)
    async with host_sem:
        async with semaphore:
            last_err = "Request failed"
            for attempt in range(max_attempts):
                started = time.monotonic()
                try:
                    timeout = aiohttp.ClientTimeout(total=timeout_sec, sock_connect=3.5, sock_read=4.5)
                    async with session.get(
                        url,
                        headers={"User-Agent": ua, "Accept": "*/*", "Accept-Encoding": "identity"},
                        timeout=timeout,
                        allow_redirects=True,
                    ) as resp:
                        final_url = str(resp.url)
                        if has_fake_marker(final_url):
                            return {**item, "valid": False, "reason": "Fake or dead redirect target"}
                        if resp.status not in (200, 206):
                            last_err = f"HTTP {resp.status}"
                            if attempt + 1 < max_attempts and resp.status >= 500:
                                await asyncio.sleep(0.35)
                                continue
                            return {**item, "valid": False, "reason": last_err}

                        ctype = (resp.headers.get("Content-Type") or "").lower()
                        clen_raw = resp.headers.get("Content-Length")
                        redirects = len(resp.history)

                        first_chunk = await resp.content.read(32768)
                        ttfb_ms = int((time.monotonic() - started) * 1000)

                        if not first_chunk:
                            return {**item, "valid": False, "reason": "Empty body"}
                        if HTML_MARKER_RE.search(first_chunk[:512]):
                            return {**item, "valid": False, "reason": "HTML or error text"}
                        if ttfb_ms > max_ttfb_ms:
                            return {**item, "valid": False, "reason": f"Slow TTFB ({ttfb_ms} ms)"}

                        text_head = first_chunk.decode("utf-8", errors="ignore")
                        is_vod_file = False
                        is_hls_stream = False
                        if "#EXTM3U" in text_head:
                            is_hls_stream = True
                            rest = await resp.content.read(524288)
                            playlist_text = text_head + rest.decode("utf-8", errors="ignore")
                            seg_ok, seg_reason, seg_kbps, resolved_m3u, is_endlist = await probe_hls_playlist_and_segment(
                                session, final_url, playlist_text, ua, probe_bytes
                            )
                            if not seg_ok:
                                return {**item, "valid": False, "reason": seg_reason}
                            if seg_kbps < min_speed_kbps:
                                return {**item, "valid": False, "reason": f"Slow HLS segment ({int(seg_kbps)} KB/s)"}
                            dl_kbps = round(seg_kbps, 1)
                            final_norm = normalize_final_url(resolved_m3u)
                            is_vod_file = is_endlist
                        else:
                            if "text/html" in ctype or "application/json" in ctype or "text/plain" in ctype:
                                return {**item, "valid": False, "reason": f"Non-media type: {ctype}"}
                            is_mp4 = "mp4" in final_url.lower() or "mp4" in url.lower() or "video/mp4" in ctype
                            if is_mp4:
                                is_vod_file = True
                                if clen_raw and clen_raw.isdigit() and int(clen_raw) < 15_000_000:
                                    return {**item, "valid": False, "reason": "Tiny MP4 error file (<15MB)"}

                            if not verify_binary_media_header(first_chunk):
                                return {**item, "valid": False, "reason": "Unrecognized media container"}

                            probe_buf = bytearray(first_chunk)
                            burst_start = time.monotonic()
                            while len(probe_buf) < probe_bytes:
                                piece = await resp.content.read(32768)
                                if not piece:
                                    break
                                probe_buf.extend(piece)
                                if time.monotonic() - burst_start > 2.5:
                                    break

                            if len(probe_buf) < 40960:
                                return {**item, "valid": False, "reason": "Stalled after initial header"}

                            flv_ok, flv_reason = inspect_flv_codecs(bytes(probe_buf))
                            if not flv_ok:
                                return {**item, "valid": False, "reason": flv_reason}

                            steady_start = time.monotonic()
                            steady_bytes = 0
                            while time.monotonic() - steady_start < 2.0 and steady_bytes < 524288:
                                piece = await resp.content.read(32768)
                                if not piece:
                                    break
                                steady_bytes += len(piece)

                            steady_elapsed = max(0.05, time.monotonic() - steady_start)
                            steady_kbps = round((steady_bytes / 1024.0) / steady_elapsed, 1)
                            if steady_bytes < 16384 or steady_kbps < min_speed_kbps:
                                return {**item, "valid": False, "reason": f"Post-burst stall or slow steady rate ({int(steady_kbps)} KB/s)"}

                            dl_kbps = steady_kbps
                            final_norm = normalize_final_url(final_url)

                        return {
                            **item,
                            "valid": True,
                            "latency_ms": ttfb_ms,
                            "speed_kbps": dl_kbps,
                            "redirects": redirects,
                            "final_norm": final_norm,
                            "is_vod_file": is_vod_file,
                            "is_hls": is_hls_stream,
                        }
                except Exception as exc:
                    last_err = type(exc).__name__
                    if attempt + 1 < max_attempts:
                        await asyncio.sleep(0.35)
                        continue
                    return {**item, "valid": False, "reason": last_err}
            return {**item, "valid": False, "reason": last_err}


async def probe_mp4_duration_sec(url: str, ua: str) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    try:
        proc = await asyncio.create_subprocess_exec(
            "ffprobe",
            "-v", "quiet",
            "-user_agent", ua,
            "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1",
            url,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=7.5)
        txt = stdout.decode("utf-8", errors="ignore").strip()
        if txt:
            return float(txt.splitlines()[0])
    except Exception:
        return None
    return None


def detect_ffmpeg_hls_info() -> tuple[str, list[str]]:
    if not shutil.which("ffmpeg"):
        return "", []
    ver = ""
    hls_args: list[str] = []
    try:
        vp = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, timeout=5)
        if vp.stdout:
            ver = vp.stdout.splitlines()[0].strip()[:120]
    except Exception:
        pass
    try:
        hp = subprocess.run(["ffmpeg", "-h", "demuxer=hls"], capture_output=True, text=True, timeout=5)
        help_txt = (hp.stdout or "") + "\n" + (hp.stderr or "")
        if "allowed_extensions" in help_txt:
            hls_args.extend(["-allowed_extensions", "ALL"])
        if "allowed_segment_extensions" in help_txt:
            hls_args.extend(["-allowed_segment_extensions", "ALL"])
        if "extension_picky" in help_txt:
            hls_args.extend(["-extension_picky", "0"])
    except Exception:
        pass
    return ver, hls_args


FFMPEG_VERSION_STR = ""
FFMPEG_HLS_ARGS: list[str] = []


async def verify_sustained_playback(
    semaphore: asyncio.Semaphore,
    host_sems: dict[str, asyncio.Semaphore],
    item: dict[str, Any],
) -> dict[str, Any]:
    """Decode 4.5s of live/VOD video with per-host concurrency throttling so 4-vCPU runners & CDN redirectors stay stable."""
    url = item["url"]
    ua = item.get("ua") or PLAYER_USER_AGENT
    is_vod_file = bool(item.get("is_vod_file"))
    host_sem = get_host_semaphore(host_sems, url, redirect_limit=3, default_limit=8)

    async with host_sem:
        async with semaphore:
            if is_vod_file and ".mp4" in url.lower():
                mp4_dur = await probe_mp4_duration_sec(url, ua)
                if mp4_dur is not None and 0 < mp4_dur < 180.0:
                    return {**item, "valid": False, "reason": f"Short error-loop MP4 ({int(mp4_dur)}s < 3m)"}

            last_fail_reason = "ffmpeg decode error"
            for attempt in range(2):
                started = time.monotonic()
                try:
                    is_hls_stream = (
                        bool(item.get("is_hls"))
                        or ".m3u8" in url.lower()
                        or ".m3u8" in str(item.get("final_norm") or "").lower()
                    )
                    hls_args = (["-f", "hls"] + FFMPEG_HLS_ARGS) if (is_hls_stream and FFMPEG_HLS_ARGS) else (["-f", "hls"] if item.get("is_hls") else [])
                    proc = await asyncio.create_subprocess_exec(
                        "ffmpeg",
                        "-v", "error",
                        "-nostats",
                        "-threads", "1",
                        "-progress", "pipe:1",
                        *hls_args,
                        "-user_agent", ua,
                        "-rw_timeout", "6000000",
                        "-i", url,
                        "-t", "4.5",
                        "-f", "null",
                        "-",
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE,
                    )
                    try:
                        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=13.0)
                    except asyncio.TimeoutError:
                        proc.kill()
                        await proc.wait()
                        last_fail_reason = "Stalled during 4.5s continuous playback"
                        if attempt == 0:
                            await asyncio.sleep(0.5)
                            continue
                        return {**item, "valid": False, "reason": last_fail_reason}

                    elapsed = max(0.1, time.monotonic() - started)
                    err_raw = stderr.decode("utf-8", errors="ignore").strip().replace("\n", " ")
                    err_text = err_raw.lower()
                    if proc.returncode != 0:
                        last_fail_reason = f"ffmpeg decode error: {err_raw[:220]}" if err_raw else f"ffmpeg decode error (rc={proc.returncode})"
                        if attempt == 0 and ("prematurely" in err_text or "input/output error" in err_text):
                            await asyncio.sleep(0.6)
                            continue
                        return {**item, "valid": False, "reason": last_fail_reason}

                    out_text = stdout.decode("utf-8", errors="ignore")
                    out_us = 0
                    frames = 0
                    for ln in out_text.splitlines():
                        if ln.startswith("out_time_us="):
                            try:
                                out_us = int(ln.split("=", 1)[1].strip())
                            except ValueError:
                                pass
                        elif ln.startswith("frame="):
                            try:
                                frames = int(ln.split("=", 1)[1].strip())
                            except ValueError:
                                pass

                    decoded_sec = out_us / 1_000_000.0
                    if decoded_sec < 2.5 or frames < 20:
                        last_fail_reason = f"Short/no-video playback ({decoded_sec:.1f}s, {frames} frames)"
                        if attempt == 0 and "prematurely" in err_text:
                            await asyncio.sleep(0.6)
                            continue
                        return {**item, "valid": False, "reason": last_fail_reason}

                    play_ratio = decoded_sec / elapsed
                    if play_ratio < 0.35:
                        return {**item, "valid": False, "reason": f"Playback stalled/buffering ({play_ratio:.2f}x)"}

                    dl_kbps = float(item.get("speed_kbps") or 0.0)
                    ttfb_ms = int(item.get("latency_ms") or 1000)
                    redirects = int(item.get("redirects") or 0)
                    url_low = url.lower()
                    final_low = str(item.get("final_norm") or "").lower()
                    is_hls = ".m3u8" in url_low or ".m3u8" in final_low
                    is_long_mp4 = ("kwimgs.com" in url_low or "bdstatic.com" in url_low) and is_vod_file
                    hls_bonus = 24.0 if (is_hls and not is_vod_file) else 0.0
                    long_mp4_bonus = 16.0 if is_long_mp4 else 0.0
                    yy_bonus = 12.0 if ("yy.com" in final_low or "/yy/" in url_low) else 0.0
                    douyu_bonus = 10.0 if ("douyu" in final_low or "/douyu/" in url_low) else 0.0
                    live_flv_bonus = 4.0 if (not is_vod_file and not is_hls) else 0.0
                    vod_penalty = 0.0 if is_long_mp4 else (10.0 if is_vod_file else 0.0)
                    relay_penalty = (
                        25.0 if "lbds.us.ci" in url_low else
                        (16.0 if "ottiptv.cc" in url_low else
                        (10.0 if any(k in url_low for k in (":8181/", ":8686/")) else 0.0))
                    )
                    speed_score = round(
                        (min(play_ratio, 2.5) * 20.0)
                        + (min(dl_kbps, 6000.0) / 100.0)
                        + (1500.0 / max(ttfb_ms, 80))
                        + hls_bonus
                        + long_mp4_bonus
                        + yy_bonus
                        + douyu_bonus
                        + live_flv_bonus
                        - (redirects * 1.5)
                        - vod_penalty
                        - relay_penalty,
                        2,
                    )
                    return {
                        **item,
                        "play_ratio": round(play_ratio, 2),
                        "decoded_frames": frames,
                        "speed_score": speed_score,
                    }
                except Exception as exc:
                    return {**item, "valid": False, "reason": f"ffmpeg {type(exc).__name__}"}
            return {**item, "valid": False, "reason": last_fail_reason}


HUYA_ROOM_RE = re.compile(r"/huya/\d+(?:\.flv|\.m3u8)?(?:\?|$)", re.IGNORECASE)


def wrap_stream_url(url: str, accelerator_base: str = "") -> str:
    raw = (url or "").strip()
    if not raw or "/__stream" in raw:
        return raw
    base = (accelerator_base or "").strip().rstrip("/")
    if not base:
        return raw
    if not HUYA_ROOM_RE.search(raw):
        return raw
    return f"{base}/__stream?u={quote(raw, safe='')}"


def write_m3u(path: Path, items: list[dict[str, Any]], accelerator_base: str = "") -> None:
    lines = ["#EXTM3U"]
    for item in items:
        group = item["group"].replace('"', "'")
        name = item["name"].replace(",", " ").strip()
        logo = item["logo"].replace('"', "'").strip()
        attrs = f'tvg-name="{name}"'
        if logo and logo.lower().startswith(("http://", "https://")):
            attrs += f' tvg-logo="{logo}"'
        attrs += f' group-title="{group}"'
        lines.append(f"#EXTINF:-1 {attrs},{name}")
        lines.append(wrap_stream_url(item["url"], accelerator_base))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_txt(path: Path, items: list[dict[str, Any]], accelerator_base: str = "") -> None:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        grouped[item["group"]].append(item)

    lines: list[str] = []
    for group, group_items in grouped.items():
        lines.append(f"{group},#genre#")
        for item in group_items:
            safe_name = item["name"].replace(",", " ").strip()
            lines.append(f"{safe_name},{wrap_stream_url(item['url'], accelerator_base)}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


async def discover_github_sources(
    session: aiohttp.ClientSession,
    own_full_name: str,
    existing_urls: set[str],
    max_repos: int = 18,
) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    """Discover high-star, recently-updated GitHub IPTV/carousel repos sorted by pushed_at & stars."""
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    headers = {
        "User-Agent": FETCH_USER_AGENT,
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    cutoff_45d = (datetime.now(timezone.utc) - timedelta(days=45)).strftime("%Y-%m-%d")
    cutoff_90d = (datetime.now(timezone.utc) - timedelta(days=90)).strftime("%Y-%m-%d")
    queries = [
        f"iptv 直播源 m3u pushed:>={cutoff_45d} stars:>=20",
        f"轮播 OR 一起看 OR 点播 m3u pushed:>={cutoff_90d} stars:>=5",
        f"斗鱼 OR 虎牙 OR 影视轮播 iptv OR m3u pushed:>={cutoff_90d} stars:>=5",
        f"tvbox live.txt OR result.m3u OR iptv.m3u pushed:>={cutoff_45d} stars:>=15",
    ]

    skip_repo_hints = (
        "iptvnator", "cliamp", "player", "extension", "client", "banner", "books",
        "mall", "dictator", "translate", "wallpaper", "silicon", "101movies",
        "m3upt", "zwrt", "patina", "meow", "xingchen", "nexonic", "iptv-org",
    )
    candidates_by_repo: dict[str, dict[str, Any]] = {}
    for q in queries:
        api_url = f"https://api.github.com/search/repositories?q={quote(q)}&sort=updated&order=desc&per_page=15"
        try:
            async with session.get(api_url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status != 200:
                    print(f"[WARN] GitHub discovery query HTTP {resp.status} for '{q}'")
                    continue
                data = await resp.json(content_type=None)
                for repo in data.get("items") or []:
                    full_name = str(repo.get("full_name") or "")
                    if not full_name or full_name.lower() == own_full_name.lower():
                        continue
                    if any(sk in full_name.lower() for sk in skip_repo_hints):
                        continue
                    prev = candidates_by_repo.get(full_name)
                    if not prev or repo.get("stargazers_count", 0) > prev.get("stars", 0):
                        candidates_by_repo[full_name] = {
                            "full_name": full_name,
                            "stars": int(repo.get("stargazers_count") or 0),
                            "pushed_at": str(repo.get("pushed_at") or ""),
                            "default_branch": str(repo.get("default_branch") or "main"),
                        }
        except Exception as exc:
            print(f"[WARN] GitHub search failed: {exc}")

    sorted_repos = sorted(
        candidates_by_repo.values(),
        key=lambda r: (r["pushed_at"][:10], r["stars"]),
        reverse=True,
    )[:max_repos]

    discovered_sources: list[dict[str, str]] = []
    repo_summaries: list[dict[str, Any]] = []
    skip_name_tokens = (
        "readme", "blacklist", "whitelist", "invalid", "ipv6", "radio",
        "log.txt", "requirements", "license", "status", "corrections",
        "template", "epg", "test.txt", "urls.txt", "cmakelists",
        "notice", "changelog", "contributing", "robots.txt", "agents", "claude",
        "overseas", "foreign", "english", "global", "world", "nsfw", "adult",
        "chnroute", "benchmark", "prompt", "audit", "manifest", "keys.txt",
        "sources.txt", "note.txt", "ofl.txt", "release", "sha256", "top_level",
        "spell", "device_table",
    )
    skip_dir_prefixes = ("src/", "app/", "docs/", "assets/", "test/", "tests/", "node_modules/", ".github/")
    prefer_tokens = ("lunbo", "轮播", "douyu", "huya", "bili", "gather", "result", "live", "iptv", "all", "tv", "cn")

    for repo_info in sorted_repos:
        full_name = repo_info["full_name"]
        branch = repo_info["default_branch"]
        tree_url = f"https://api.github.com/repos/{full_name}/git/trees/{branch}?recursive=1"
        try:
            async with session.get(tree_url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status != 200:
                    continue
                tree_data = await resp.json(content_type=None)
                playlist_paths = [
                    str(item.get("path") or "")
                    for item in (tree_data.get("tree") or [])
                    if item.get("type") == "blob"
                    and str(item.get("path") or "").lower().endswith((".m3u", ".m3u8", ".txt"))
                    and not str(item.get("path") or "").lower().startswith(skip_dir_prefixes)
                    and not any(tok in str(item.get("path") or "").lower() for tok in skip_name_tokens)
                ]
                playlist_paths.sort(
                    key=lambda p: (
                        0 if any(pt in p.lower() for pt in prefer_tokens) else 1,
                        p.count("/"),
                        len(p),
                    )
                )
                added_files: list[str] = []
                for p in playlist_paths[:4]:
                    raw_url = f"https://raw.githubusercontent.com/{full_name}/{branch}/{quote(p, safe='/')}"
                    if raw_url in existing_urls:
                        continue
                    existing_urls.add(raw_url)
                    discovered_sources.append({
                        "name": f"GitHub动态:{full_name}({repo_info['stars']}★)",
                        "url": raw_url,
                        "type": "txt" if p.lower().endswith(".txt") else "m3u",
                    })
                    added_files.append(p)
                if added_files:
                    repo_summaries.append({
                        "repo": full_name,
                        "stars": repo_info["stars"],
                        "pushed_at": repo_info["pushed_at"][:10],
                        "files": added_files,
                    })
        except Exception:
            continue

    print(
        f"[INFO] GitHub dynamic discovery found {len(discovered_sources)} playlist files across {len(repo_summaries)} active repos"
    )
    return discovered_sources, repo_summaries


def build_readme(config: dict[str, Any], report: dict[str, Any]) -> str:
    owner = config["repo_owner"]
    repo = config["repo_name"]
    accel = (config.get("accelerator_base") or "").strip().rstrip("/")
    raw_base = f"https://raw.githubusercontent.com/{owner}/{repo}/main"
    accel_base = f"{accel}/{raw_base}" if accel else ""

    top_groups_md = "\n".join(
        f"| {g['group']} | {g['count']} |" for g in report.get("top_carousel_groups", [])[:14]
    ) or "| 暂无分类 | 0 |"

    discovered_md = "\n".join(
        f"- `{d['repo']}`（⭐ {d['stars']} · 最近推送 {d['pushed_at']}）"
        for d in report.get("discovered_github_repos", [])[:12]
    ) or "- 暂无额外动态发现仓库"

    accel_section = ""
    if accel_base:
        accel_section = f"""## 自定义加速订阅链接（基于 {accel}）

- **轮播节目 M3U**：`{accel_base}/dist/lunbo.m3u`
- **轮播节目 TXT**：`{accel_base}/dist/lunbo.txt`
- **全频道有效源 M3U**：`{accel_base}/dist/all.m3u`
- **全频道有效源 TXT**：`{accel_base}/dist/all.txt`

"""

    return f"""# {repo} · 每日高 Star 轮播源动态抓取与 Top 3 实测选优

每天定时自动抓取内置源 + **GitHub 高 Star 最近更新仓库（按最近推送时间与 Star 排序）**，全量收录**斗鱼、虎牙、B站、影视轮播与历年春晚**；剔除无效流与无画面非标流，科学分类排序，每个节目保留最稳最快的 3 条线路。

{accel_section}## GitHub 原始订阅直链（可配合自己的 Cloudflare Workers 域名反代）

- **轮播节目 M3U（PotPlayer / VLC / TiviMate / APTV）**：`{raw_base}/dist/lunbo.m3u`
- **轮播节目 TXT（TVBox / DIYP / 电视家）**：`{raw_base}/dist/lunbo.txt`
- **全频道有效源 M3U（电视台在前 + 轮播在后）**：`{raw_base}/dist/all.m3u`
- **全频道有效源 TXT**：`{raw_base}/dist/all.txt`
- **每日检测报告 JSON**：`{raw_base}/dist/report.json`
- **多线路测速详情 JSON**：`{raw_base}/dist/mirrors.json`

## 最新每日实测统计

- **最近更新时间（北京时间）**：{report['updated_at_cst']}
- **抓取候选线路总数**：{report['total_candidates']}
- **本次实际测速数**：{report['checked_count']}（轮播候选线路 {report['carousel_candidates']}）
- **有效轮播条数（每节目保留最快前 3 条）**：{report['valid_carousel_count']}（共 {report.get('unique_carousel_programs', 0)} 个不同节目，已剔除失效/卡顿 {report['invalid_carousel_count']} 条，折叠多余重复 {report.get('merged_duplicates_count', 0)} 条）
- **全部有效条数**：{report['valid_all_count']}（平均响应延迟 {report['avg_latency_ms']} ms · 平均下载速度 {report.get('avg_speed_kbps', 0)} KB/s）

### 有效轮播分类分布

| 分类 | 有效线路数 |
| :--- | ---: |
{top_groups_md}

### 本次动态发现的 GitHub 活跃源仓库

{discovered_md}
"""


async def main() -> None:
    config = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    connector = aiohttp.TCPConnector(limit=140, ssl=False)

    async with aiohttp.ClientSession(connector=connector) as session:
        all_sources = list(config["sources"])
        discovered_repos_summary: list[dict[str, Any]] = []
        if config.get("enable_github_discovery", True):
            existing_src_urls = {s["url"] for s in all_sources}
            own_repo = f"{config['repo_owner']}/{config['repo_name']}"
            extra_srcs, discovered_repos_summary = await discover_github_sources(
                session,
                own_repo,
                existing_src_urls,
                max_repos=int(config.get("max_discovered_repos", 14)),
            )
            all_sources.extend(extra_srcs)

        fetched_lists = await asyncio.gather(
            *(fetch_source_text(session, src) for src in all_sources)
        )

        room_name_map: dict[tuple[str, str], str] = {}
        for lst in fetched_lists:
            for item in lst:
                if not is_numeric_label(item["name"]):
                    plat = extract_platform_room(item["url"])
                    if plat and plat not in room_name_map:
                        room_name_map[plat] = item["name"]

        exclude_kws = config.get("exclude_keywords", [])
        carousel_kws = config.get("carousel_keywords", [])
        max_mirrors = int(config.get("max_mirrors_per_program", 10))
        max_keep_per_program = int(config.get("max_keep_per_program", 3))
        max_other_programs = int(config.get("max_other_programs", 450))
        max_total = int(config.get("max_check_channels", 6500))

        seen_urls: set[str] = set()
        carousel_by_key: dict[str, list[dict[str, Any]]] = defaultdict(list)
        other_by_key: dict[str, list[dict[str, Any]]] = defaultdict(list)

        for src, lst in zip(all_sources, fetched_lists):
            print(f"[INFO] Source '{src.get('name')}' parsed {len(lst)} entries")
            filter_mode = src.get("filter_mode", "")
            is_multilive_platform = filter_mode in ("multilive_platform", "multilive_carousel")
            for item in lst:
                url = item["url"].strip()
                if url in seen_urls or is_excluded(item, exclude_kws):
                    continue
                seen_urls.add(url)

                display_name = item["name"]
                if is_numeric_label(display_name):
                    plat = extract_platform_room(url)
                    if plat and plat in room_name_map:
                        display_name = room_name_map[plat]

                if is_multilive_platform:
                    g_low = item["group"].lower()
                    n_low = display_name.lower()
                    if is_anchor_or_noise_room(display_name, item["group"], url):
                        continue
                    in_primary_group = g_low in MULTILIVE_CAROUSEL_GROUPS
                    has_carousel_hint = any(kw in n_low for kw in CAROUSEL_STRONG_TITLE_KEYWORDS)
                    if not (in_primary_group or (g_low in MULTILIVE_EXTRA_GROUPS and has_carousel_hint) or has_carousel_hint):
                        continue

                is_carousel = is_carousel_item({**item, "name": display_name}, carousel_kws)
                norm_group = (
                    normalize_carousel_group(display_name, item["group"], url)
                    if is_carousel
                    else normalize_tv_group(display_name, item["group"])
                )
                enriched_item = {**item, "name": display_name, "group": norm_group}
                prog_key = canonical_program_key(display_name) if is_carousel else canonical_tv_key(display_name)
                bucket = carousel_by_key if is_carousel else other_by_key
                existing = bucket[prog_key]

                parsed_url = safe_urlparse(url)
                if not parsed_url or not parsed_url.netloc:
                    continue
                existing_hosts = {
                    (safe_urlparse(x["url"]).netloc if safe_urlparse(x["url"]) else "")
                    for x in existing
                }
                new_host = parsed_url.netloc
                bucket_cap = max_mirrors if is_carousel else max(max_mirrors * 6, 48)
                same_host_cap = 5 if is_carousel else 12
                if len(existing) < bucket_cap:
                    if new_host not in existing_hosts or len(existing) < same_host_cap:
                        bucket[prog_key].append({
                            **enriched_item,
                            "program_key": prog_key,
                            "is_carousel": is_carousel,
                        })

        carousel_candidates = [m for mirrors in carousel_by_key.values() for m in mirrors][:max_total]

        tv_buckets_by_group: dict[str, list[tuple[str, dict[str, Any], list[dict[str, Any]]]]] = defaultdict(list)
        for k, mirrors in other_by_key.items():
            sorted_mirrors = sorted(mirrors, key=tv_mirror_priority)
            rep_name = pick_best_tv_display_name(sorted_mirrors)
            rep_group = normalize_tv_group(rep_name, sorted_mirrors[0]["group"])
            rep_item = {**sorted_mirrors[0], "name": rep_name, "group": rep_group, "program_key": k}
            tv_buckets_by_group[rep_group].append((k, rep_item, sorted_mirrors))

        for grp, entries in tv_buckets_by_group.items():
            entries.sort(
                key=lambda entry: (
                    0 if (has_cjk(entry[1]["name"]) or "cctv" in entry[1]["name"].lower() or "cgtn" in entry[1]["name"].lower()) else 1,
                    tv_sort_key(entry[1]),
                )
            )

        tv_group_quotas = {
            "央视频道": 55,
            "卫视频道": 75,
            "影视与特色台": 45,
            "港澳台频道": 45,
            "地方台频道": max_other_programs,
        }
        selected_tv_entries: list[tuple[str, str, list[dict[str, Any]]]] = []
        selected_tv_keys: set[str] = set()

        for grp in ("央视频道", "卫视频道", "影视与特色台", "港澳台频道", "地方台频道"):
            quota = tv_group_quotas.get(grp, 40)
            for k, _rep_item, sorted_mirrors in tv_buckets_by_group.get(grp, [])[:quota]:
                if len(selected_tv_entries) >= max_other_programs:
                    break
                if k not in selected_tv_keys:
                    selected_tv_keys.add(k)
                    selected_tv_entries.append((k, grp, sorted_mirrors))

        if len(selected_tv_entries) < max_other_programs:
            for grp in ("央视频道", "卫视频道", "港澳台频道", "影视与特色台", "地方台频道"):
                for k, _rep_item, sorted_mirrors in tv_buckets_by_group.get(grp, []):
                    if len(selected_tv_entries) >= max_other_programs:
                        break
                    if k not in selected_tv_keys:
                        selected_tv_keys.add(k)
                        selected_tv_entries.append((k, grp, sorted_mirrors))

        existing_xinghe_urls = {m["url"].strip() for m in other_by_key.get("tvb星河", [])}
        pinned_xinghe_items: list[dict[str, Any]] = []
        for xh_url in PINNED_TVB_XINGHE_MIRRORS:
            if xh_url not in existing_xinghe_urls:
                existing_xinghe_urls.add(xh_url)
                pinned_xinghe_items.append({
                    "name": "TVB星河",
                    "group": "港澳台频道",
                    "logo": PINNED_TVB_XINGHE_LOGO,
                    "source": "pinned-tvb-xinghe",
                    "url": xh_url,
                    "ua": "",
                    "program_key": "tvb星河",
                    "is_carousel": False,
                })

        other_keys = [k for k, _, _ in selected_tv_entries]
        other_candidates = [
            m
            for _, grp, sorted_mirrors in selected_tv_entries
            for m in sorted_mirrors[: (8 if grp in ("央视频道", "卫视频道") else 4)]
        ]
        # Ensure TVB星河 is always checked with its verified mirrors (deduplicated) without affecting any other channel's selection
        checked_xinghe_urls: set[str] = set()
        other_candidates_clean: list[dict[str, Any]] = []
        for m in other_candidates:
            if m.get("program_key") == "tvb星河":
                mu = m["url"].strip()
                if mu in checked_xinghe_urls:
                    continue
                checked_xinghe_urls.add(mu)
            other_candidates_clean.append(m)
        other_candidates = other_candidates_clean
        extra_xinghe_pool = pinned_xinghe_items + sorted(other_by_key.get("tvb星河", []), key=tv_mirror_priority)
        for m in extra_xinghe_pool:
            m_url = m["url"].strip()
            if m_url not in checked_xinghe_urls:
                checked_xinghe_urls.add(m_url)
                other_candidates.append(m)
                if len(checked_xinghe_urls) >= 10:
                    break
        if "tvb星河" not in selected_tv_keys and extra_xinghe_pool:
            other_keys.append("tvb星河")

        candidates = carousel_candidates + other_candidates
        print(
            f"[INFO] Distinct carousel programs={len(carousel_by_key)}, distinct TV channels={len(other_keys)}, total checks={len(candidates)}"
        )

        semaphore = asyncio.Semaphore(int(config.get("concurrency", 85)))
        check_host_sems: dict[str, asyncio.Semaphore] = {}
        timeout_sec = float(config.get("timeout_seconds", 6.0))
        max_ttfb_ms = int(config.get("max_ttfb_ms", 2800))
        min_speed_kbps = float(config.get("min_speed_kbps", 35))
        probe_bytes = int(config.get("probe_bytes", 229376))

        results = await asyncio.gather(
            *(
                check_stream(
                    session, semaphore, check_host_sems, item, timeout_sec, max_ttfb_ms, min_speed_kbps, probe_bytes
                )
                for item in candidates
            )
        )

        target_programs: dict[str, set[str]] = defaultdict(set)
        for r in results:
            if r.get("valid") and r.get("final_norm"):
                target_programs[r["final_norm"]].add(r["program_key"])

        shared_fallback_urls = {
            norm_url
            for norm_url, pkeys in target_programs.items()
            if len(pkeys) >= 3 and not all("星河" in pk for pk in pkeys)
        }
        if shared_fallback_urls:
            print(f"[INFO] Blacklisted {len(shared_fallback_urls)} shared fallback placeholder URLs")
            for r in results:
                if r.get("valid") and r.get("final_norm") in shared_fallback_urls:
                    r["valid"] = False
                    r["reason"] = "Shared offline/error fallback video"

        room_resolve_sem = asyncio.Semaphore(20)

        async def _resolve_one(row: dict[str, Any]) -> None:
            plat = extract_platform_room(row["url"])
            if not plat:
                return
            async with room_resolve_sem:
                is_live, real_title = await resolve_live_room_name(session, plat[0], plat[1])
            if not is_live:
                row["valid"] = False
                row["reason"] = "Platform room offline"
            elif real_title:
                row["name"] = real_title
                row["program_key"] = canonical_program_key(real_title)
                if row["is_carousel"]:
                    row["group"] = normalize_carousel_group(real_title, row["group"], row["url"])

        to_resolve = [r for r in results if r.get("valid") and is_numeric_label(r["name"])]
        if to_resolve:
            await asyncio.gather(*(_resolve_one(r) for r in to_resolve), return_exceptions=True)

    # Sustained 4.5-second real video decode verification via ffmpeg (with per-host throttling):
    global FFMPEG_VERSION_STR, FFMPEG_HLS_ARGS
    ffmpeg_path = shutil.which("ffmpeg")
    surviving = [r for r in results if r.get("valid")]
    if ffmpeg_path and surviving:
        FFMPEG_VERSION_STR, FFMPEG_HLS_ARGS = detect_ffmpeg_hls_info()
        print(f"[INFO] Running 4.5s continuous ffmpeg playback test ({FFMPEG_VERSION_STR}, hls_args={FFMPEG_HLS_ARGS}) on {len(surviving)} surviving streams...")
        ff_sem = asyncio.Semaphore(int(config.get("ffmpeg_concurrency", 14)))
        ff_host_sems: dict[str, asyncio.Semaphore] = {}
        verified = await asyncio.gather(*(verify_sustained_playback(ff_sem, ff_host_sems, r) for r in surviving))
        verified_by_url = {v["url"]: v for v in verified}
        results = [verified_by_url.get(r["url"], r) for r in results]
    else:
        for r in results:
            if r.get("valid"):
                dl_kbps = float(r.get("speed_kbps") or 0.0)
                ttfb_ms = int(r.get("latency_ms") or 1000)
                redirects = int(r.get("redirects") or 0)
                r["speed_score"] = round((min(dl_kbps, 6000.0) / 100.0) + (1500.0 / max(ttfb_ms, 80)) - (redirects * 1.5), 2)

    valid_carousel_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    valid_other_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for r in results:
        if not r.get("valid"):
            continue
        if r["is_carousel"] and has_cjk(r["name"]) and not is_overseas_fast_url(r["url"]):
            valid_carousel_groups[r["program_key"]].append(r)
        elif not r["is_carousel"]:
            valid_other_groups[r["program_key"]].append(r)

    valid_carousel: list[dict[str, Any]] = []
    mirrors_summary: list[dict[str, Any]] = []
    folded_extra_count = 0

    for pkey, mirrors in valid_carousel_groups.items():
        ranked = sorted(
            mirrors,
            key=lambda m: (-m.get("speed_score", 0.0), m.get("latency_ms", 9999)),
        )
        chosen: list[dict[str, Any]] = []
        seen_final_norms: set[str] = set()
        for m in ranked:
            fn = m.get("final_norm") or m["url"]
            if fn in seen_final_norms and len(chosen) >= 1:
                continue
            seen_final_norms.add(fn)
            chosen.append(m)
            if len(chosen) >= max_keep_per_program:
                break

        folded_extra_count += max(0, len(ranked) - len(chosen))
        base_display_name = pick_best_display_name(ranked)
        unified_group = normalize_carousel_group(base_display_name, ranked[0]["group"], ranked[0]["url"])

        for idx, item in enumerate(chosen):
            entry = dict(item)
            entry["group"] = unified_group
            entry["route_rank"] = idx + 1
            entry["name"] = base_display_name if idx == 0 else f"{base_display_name} [线路{idx + 1}]"
            valid_carousel.append(entry)

        mirrors_summary.append({
            "program": base_display_name,
            "group": unified_group,
            "program_key": pkey,
            "total_valid_mirrors": len(ranked),
            "kept_top_mirrors": [
                {
                    "rank": i + 1,
                    "url": m["url"],
                    "source": m["source"],
                    "latency_ms": m["latency_ms"],
                    "speed_kbps": m["speed_kbps"],
                    "play_ratio": m.get("play_ratio", 1.0),
                    "speed_score": m.get("speed_score", 0.0),
                }
                for i, m in enumerate(chosen)
            ],
        })

    # Canonical ordering: group priority -> chronological year (for 历年春晚) -> program key -> route rank
    valid_carousel.sort(key=program_sort_key)

    valid_other: list[dict[str, Any]] = []
    for pkey, mirrors in valid_other_groups.items():
        if pkey in valid_carousel_groups:
            continue
        ranked = sorted(
            mirrors,
            key=lambda m: (-m.get("speed_score", 0.0), m.get("latency_ms", 9999)),
        )
        base_display_name = "TVB星河" if pkey == "tvb星河" else pick_best_tv_display_name(ranked)
        unified_group = "港澳台频道" if pkey == "tvb星河" else normalize_tv_group(base_display_name, ranked[0]["group"])
        chosen_other: list[dict[str, Any]] = []
        seen_other_final_norms: set[str] = set()
        for m in ranked:
            fn = m.get("final_norm") or m["url"]
            if fn in seen_other_final_norms and len(chosen_other) >= 1:
                continue
            seen_other_final_norms.add(fn)
            chosen_other.append(m)
            if len(chosen_other) >= max_keep_per_program:
                break
        for idx, item in enumerate(chosen_other):
            entry = dict(item)
            entry["group"] = unified_group
            entry["route_rank"] = idx + 1
            entry["name"] = base_display_name if idx == 0 else f"{base_display_name} [线路{idx + 1}]"
            valid_other.append(entry)

    # Keep all Broadcast TV channels grouped together first (央视频道 -> 卫视频道 -> 影视与特色台 -> 港澳台频道 -> 地方台频道),
    # followed immediately by all pure Carousel channels grouped together by type.
    valid_other.sort(key=tv_sort_key)
    valid_all = valid_other + valid_carousel

    invalid_carousel = [r for r in results if not r.get("valid") and r["is_carousel"]]
    invalid_all = [r for r in results if not r.get("valid")]

    accel = (config.get("accelerator_base") or "").strip().rstrip("/")
    write_m3u(DIST_DIR / "lunbo.m3u", valid_carousel, accelerator_base=accel)
    write_txt(DIST_DIR / "lunbo.txt", valid_carousel, accelerator_base=accel)
    write_m3u(DIST_DIR / "all.m3u", valid_all, accelerator_base=accel)
    write_txt(DIST_DIR / "all.txt", valid_all, accelerator_base=accel)

    avg_latency = (
        int(sum(r.get("latency_ms", 0) for r in valid_all) / len(valid_all))
        if valid_all
        else 0
    )
    avg_speed_kbps = (
        round(sum(r.get("speed_kbps", 0.0) for r in valid_all) / len(valid_all), 1)
        if valid_all
        else 0.0
    )
    group_counts = Counter(r["group"] for r in valid_carousel)
    top_carousel_groups = sorted(
        [{"group": g, "count": c} for g, c in group_counts.items()],
        key=lambda x: GROUP_ORDER.get(x["group"], 99),
    )

    cst_tz = timezone(timedelta(hours=8))
    now_cst = datetime.now(cst_tz).strftime("%Y-%m-%d %H:%M:%S CST")

    owner = config["repo_owner"]
    repo = config["repo_name"]
    raw_base = f"https://raw.githubusercontent.com/{owner}/{repo}/main"
    accel_base = f"{accel}/{raw_base}" if accel else ""

    tvb_xinghe_debug = [
        {
            "url": r.get("url", ""),
            "valid": bool(r.get("valid")),
            "reason": str(r.get("reason") or "ok"),
            "latency_ms": r.get("latency_ms"),
            "speed_kbps": r.get("speed_kbps"),
            "final_norm": r.get("final_norm", ""),
        }
        for r in results
        if r.get("program_key") == "tvb星河"
    ]
    print(f"[INFO] TVB星河 check summary: {json.dumps(tvb_xinghe_debug, ensure_ascii=False)}")

    report = {
        "updated_at_cst": now_cst,
        "total_candidates": len(seen_urls),
        "checked_count": len(results),
        "carousel_candidates": len([r for r in results if r["is_carousel"]]),
        "unique_carousel_programs": len(valid_carousel_groups),
        "valid_carousel_count": len(valid_carousel),
        "invalid_carousel_count": len(invalid_carousel),
        "merged_duplicates_count": folded_extra_count,
        "valid_all_count": len(valid_all),
        "invalid_all_count": len(invalid_all),
        "avg_latency_ms": avg_latency,
        "avg_speed_kbps": avg_speed_kbps,
        "top_carousel_groups": top_carousel_groups,
        "discovered_github_repos": discovered_repos_summary,
        "ffmpeg_version": FFMPEG_VERSION_STR,
        "ffmpeg_hls_args": FFMPEG_HLS_ARGS,
        "tvb_xinghe_debug": tvb_xinghe_debug,
        "links": {
            "accelerated_lunbo_m3u": f"{accel_base}/dist/lunbo.m3u" if accel_base else "",
            "accelerated_lunbo_txt": f"{accel_base}/dist/lunbo.txt" if accel_base else "",
            "accelerated_all_m3u": f"{accel_base}/dist/all.m3u" if accel_base else "",
            "accelerated_all_txt": f"{accel_base}/dist/all.txt" if accel_base else "",
            "raw_lunbo_m3u": f"{raw_base}/dist/lunbo.m3u",
            "raw_lunbo_txt": f"{raw_base}/dist/lunbo.txt",
            "raw_all_m3u": f"{raw_base}/dist/all.m3u",
            "raw_all_txt": f"{raw_base}/dist/all.txt",
        },
    }

    (DIST_DIR / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (DIST_DIR / "mirrors.json").write_text(
        json.dumps(
            sorted(mirrors_summary, key=lambda x: (GROUP_ORDER.get(x["group"], 99), x["program"])),
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    README_FILE.write_text(build_readme(config, report), encoding="utf-8")

    print(
        f"[DONE] Kept {len(valid_carousel)} continuous-play top-3 streams across {len(valid_carousel_groups)} programs (rejected={len(invalid_carousel)}), avg_ttfb={avg_latency}ms, avg_speed={avg_speed_kbps}KB/s"
    )


if __name__ == "__main__":
    asyncio.run(main())
