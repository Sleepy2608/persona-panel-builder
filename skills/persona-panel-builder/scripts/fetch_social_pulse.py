#!/usr/bin/env python3
"""Standalone public social & web review fetcher for persona-panel-builder."""

from __future__ import annotations

import argparse
import html as html_lib
import json
import math
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

USER_AGENT = "persona-panel-builder/1.1.1 (read-only research helper)"
TAG_RE = re.compile(r"<[^>]+>")
SCRIPT_STYLE_RE = re.compile(r"<(script|style|noscript)[^>]*>.*?</\1>", re.DOTALL | re.IGNORECASE)
BOILERPLATE_BLOCK_RE = re.compile(
    r"<(nav|header|footer|aside|form|svg|iframe)[^>]*>.*?</\1>",
    re.DOTALL | re.IGNORECASE,
)
MAIN_ARTICLE_RE = re.compile(r"<(article|main)\b[^>]*>(.*?)</\1>", re.DOTALL | re.IGNORECASE)
YT_INITIAL_DATA_RE = re.compile(r"var\s+ytInitialData\s*=\s*(\{.*?\})\s*;\s*</script>", re.DOTALL)
YT_CAPTION_TRACKS_RE = re.compile(r'"captionTracks"\s*:\s*(\[.*?\])', re.DOTALL)
RETRYABLE_HTTP_CODES = {429, 500, 502, 503, 504}

LOCALE_DEFAULTS: dict[str, tuple[str, str]] = {
    "vi": ("vi", "VN"),
    "en": ("en-US", "US"),
    "ja": ("ja", "JP"),
    "ko": ("ko", "KR"),
    "zh": ("zh-CN", "CN"),
    "th": ("th", "TH"),
    "id": ("id", "ID"),
}


def _polite_sleep(delay: float) -> None:
    """Sleep for delay seconds plus a small random jitter when delay > 0."""
    if delay > 0:
        time.sleep(delay + random.uniform(0.0, min(0.5, delay * 0.25)))


def fetch_url_text(
    url: str,
    timeout: int = 12,
    accept: str = "text/html,application/json",
    retries: int = 2,
    backoff: float = 1.5,
) -> str:
    """Fetch UTF-8 text from a public URL using stdlib urllib with retry/backoff."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": accept,
            "Accept-Language": "en-US,en;q=0.9,vi;q=0.8",
        },
    )
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in RETRYABLE_HTTP_CODES and attempt < retries:
                time.sleep(backoff * (2 ** attempt))
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(backoff * (2 ** attempt))
                continue
            raise
    if last_exc:
        raise last_exc
    return ""


def strip_html_text(raw_html: str, max_chars: int = 1200) -> str:
    """Remove scripts/styles/tags and normalize whitespace from HTML."""
    cleaned = SCRIPT_STYLE_RE.sub(" ", raw_html)
    cleaned = TAG_RE.sub(" ", cleaned)
    cleaned = html_lib.unescape(cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_chars]


def extract_main_html_text(raw_html: str, max_chars: int = 2500) -> str:
    """Extract main article/body text while dropping nav/header/footer/aside boilerplate."""
    cleaned = SCRIPT_STYLE_RE.sub(" ", raw_html)
    cleaned = BOILERPLATE_BLOCK_RE.sub(" ", cleaned)
    article_matches = MAIN_ARTICLE_RE.findall(cleaned)
    if article_matches:
        focused = " ".join(m[1] for m in article_matches)
        focused_text = strip_html_text(focused, max_chars=max_chars)
        if len(focused_text) >= 80:
            return focused_text
    return strip_html_text(cleaned, max_chars=max_chars)


EMAIL_PII_RE = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")
PHONE_PII_RE = re.compile(r"(?<!\d)(?:\+?\d[\d\s().-]{7,}\d)(?!\d)")


def redact_pii(text: str) -> str:
    """Mask accidental email addresses and 9+ digit phone numbers in scraped text."""
    if not text:
        return text
    masked = EMAIL_PII_RE.sub("[redacted-email]", text)

    def _mask_phone(match: re.Match[str]) -> str:
        candidate = match.group(0)
        digit_count = sum(ch.isdigit() for ch in candidate)
        # Require >= 9 digits so dates like 2026-12-11 (8 digits) are preserved.
        return "[redacted-phone]" if digit_count >= 9 else candidate

    return PHONE_PII_RE.sub(_mask_phone, masked)


def sanitize_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Redact accidental PII across title, text, comments, and table cells."""
    for item in items:
        if item.get("title"):
            item["title"] = redact_pii(str(item["title"]))
        if item.get("text"):
            item["text"] = redact_pii(str(item["text"]))
        if isinstance(item.get("comments"), list):
            item["comments"] = [redact_pii(str(c)) for c in item["comments"]]
        if isinstance(item.get("tables"), list):
            for tbl in item["tables"]:
                for row in tbl.get("rows", []):
                    for k, v in list(row.items()):
                        row[k] = redact_pii(str(v))
    return items


def _utc_to_date(ts: Any) -> str:
    """Convert a Unix timestamp to YYYY-MM-DD UTC string if valid."""
    try:
        if ts is None or ts == "":
            return ""
        return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%d")
    except (TypeError, ValueError, OSError):
        return ""


def parse_reddit_search_json(raw_json: str, limit: int = 5) -> list[dict[str, Any]]:
    """Parse Reddit search.json payload into normalized post records."""
    data = json.loads(raw_json)
    children = data.get("data", {}).get("children", [])
    posts: list[dict[str, Any]] = []
    for child in children[:limit]:
        post = child.get("data", {})
        permalink = str(post.get("permalink", "")).strip()
        url = f"https://www.reddit.com{permalink}" if permalink.startswith("/") else str(post.get("url", ""))
        posts.append({
            "platform": "reddit",
            "title": str(post.get("title", "")).strip(),
            "url": url,
            "permalink": permalink,
            "author": str(post.get("author", "")),
            "published_at": _utc_to_date(post.get("created_utc")),
            "score": int(post.get("score", 0) or 0),
            "num_comments": int(post.get("num_comments", 0) or 0),
            "text": str(post.get("selftext", "")).strip()[:1000],
            "comments": [],
        })
    return posts


def parse_reddit_comments_json(raw_json: str, max_comments: int = 5) -> list[str]:
    """Extract top non-deleted comment bodies from a Reddit thread .json response."""
    payload = json.loads(raw_json)
    if not isinstance(payload, list) or len(payload) < 2:
        return []
    children = payload[1].get("data", {}).get("children", [])
    comments: list[str] = []
    for child in children:
        if child.get("kind") != "t1":
            continue
        body = str(child.get("data", {}).get("body", "")).strip()
        if not body or body in {"[deleted]", "[removed]"}:
            continue
        comments.append(re.sub(r"\s+", " ", body)[:400])
        if len(comments) >= max_comments:
            break
    return comments


def parse_google_news_rss(raw_xml: str, limit: int = 5) -> list[dict[str, Any]]:
    """Parse Google News RSS XML into normalized web/news records."""
    root = ET.fromstring(raw_xml)
    items: list[dict[str, Any]] = []
    for elem in root.findall("./channel/item")[:limit]:
        title = (elem.findtext("title") or "").strip()
        link = (elem.findtext("link") or "").strip()
        pub_date = (elem.findtext("pubDate") or "").strip()
        desc = strip_html_text(elem.findtext("description") or "", max_chars=500)
        items.append({
            "platform": "web_news",
            "title": title,
            "url": link,
            "published_at": pub_date,
            "text": desc,
            "comments": [],
        })
    return items


def parse_youtube_search_html(raw_html: str, limit: int = 4) -> list[dict[str, Any]]:
    """Extract video metadata from YouTube search HTML ytInitialData."""
    match = YT_INITIAL_DATA_RE.search(raw_html)
    if not match:
        return []
    data = json.loads(match.group(1))
    videos: list[dict[str, Any]] = []

    def walk(node: Any) -> None:
        if len(videos) >= limit:
            return
        if isinstance(node, dict):
            if "videoRenderer" in node:
                vr = node["videoRenderer"]
                vid = vr.get("videoId", "")
                runs = vr.get("title", {}).get("runs", [])
                title = "".join(r.get("text", "") for r in runs).strip()
                snippet_runs = vr.get("detailedMetadataSnippets", [{}])[0].get("snippetText", {}).get("runs", []) if vr.get("detailedMetadataSnippets") else []
                snippet = "".join(r.get("text", "") for r in snippet_runs).strip()
                pub_text = str(vr.get("publishedTimeText", {}).get("simpleText", "")).strip()
                if vid and title:
                    videos.append({
                        "platform": "youtube",
                        "video_id": vid,
                        "title": title,
                        "url": f"https://www.youtube.com/watch?v={vid}",
                        "published_at": pub_text,
                        "text": snippet[:500],
                        "comments": [],
                    })
                return
            for val in node.values():
                walk(val)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    return videos


def parse_youtube_transcript_xml(raw_xml: str, max_chars: int = 1200) -> str:
    """Parse YouTube timedtext XML captions into plain text."""
    root = ET.fromstring(raw_xml)
    parts = [html_lib.unescape((el.text or "").strip()) for el in root.findall(".//text") if (el.text or "").strip()]
    return re.sub(r"\s+", " ", " ".join(parts)).strip()[:max_chars]


def fetch_reddit_items(
    query: str,
    limit: int = 5,
    comments_per_post: int = 3,
    pages: int = 1,
    time_filter: str = "all",
    delay: float = 0.0,
) -> tuple[list[dict[str, Any]], str]:
    """Query Reddit public search JSON with optional pagination and fetch top comments."""
    posts: list[dict[str, Any]] = []
    after_token = ""
    last_status = "empty"

    for page_idx in range(max(1, pages)):
        if page_idx > 0:
            _polite_sleep(delay)
        params = [
            f"q={urllib.parse.quote(query)}",
            "sort=relevance",
            f"t={urllib.parse.quote(time_filter)}",
            f"limit={limit}",
        ]
        if after_token:
            params.append(f"after={urllib.parse.quote(after_token)}")
        url = f"https://www.reddit.com/search.json?{'&'.join(params)}"
        try:
            raw = fetch_url_text(url, accept="application/json")
            page_posts = parse_reddit_search_json(raw, limit=limit)
            posts.extend(page_posts)
            after_token = str(json.loads(raw).get("data", {}).get("after") or "")
            last_status = "ok" if posts else "empty"
            if not after_token or not page_posts:
                break
        except urllib.error.HTTPError as exc:
            status = "rate_limited" if exc.code == 429 else "blocked" if exc.code in {401, 403} else f"http_{exc.code}"
            return (posts, "partial_" + status) if posts else ([], status)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            return (posts, "partial_error") if posts else ([], "error")

    for post in posts[:comments_per_post]:
        permalink = post.get("permalink", "")
        if not permalink:
            continue
        _polite_sleep(delay)
        try:
            c_raw = fetch_url_text(f"https://www.reddit.com{permalink}.json?limit=15&sort=top", accept="application/json")
            post["comments"] = parse_reddit_comments_json(c_raw, max_comments=6)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            continue

    return posts, last_status


def fetch_news_items(query: str, lang: str = "en", country: str | None = None, limit: int = 5) -> tuple[list[dict[str, Any]], str]:
    """Query Google News RSS localized to the inferred language and country."""
    hl, default_gl = LOCALE_DEFAULTS.get(lang.lower(), ("en-US", "US"))
    gl = (country or default_gl).upper()
    ceid = f"{gl}:{lang.lower()}"
    url = (
        "https://news.google.com/rss/search?"
        f"q={urllib.parse.quote(query)}&hl={urllib.parse.quote(hl)}&gl={urllib.parse.quote(gl)}&ceid={urllib.parse.quote(ceid)}"
    )
    try:
        raw = fetch_url_text(url, accept="application/rss+xml,application/xml,text/xml")
        items = parse_google_news_rss(raw, limit=limit)
        return items, "ok" if items else "empty"
    except urllib.error.HTTPError as exc:
        return [], "rate_limited" if exc.code == 429 else f"http_{exc.code}"
    except (urllib.error.URLError, TimeoutError, ET.ParseError):
        return [], "error"


def fetch_youtube_items(
    query: str,
    limit: int = 4,
    max_transcripts: int = 2,
    delay: float = 0.0,
) -> tuple[list[dict[str, Any]], str]:
    """Search YouTube public results and extract available caption snippets."""
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
    try:
        raw = fetch_url_text(url)
        videos = parse_youtube_search_html(raw, limit=limit)
    except urllib.error.HTTPError as exc:
        return [], "rate_limited" if exc.code == 429 else f"http_{exc.code}"
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return [], "error"

    for video in videos[:max(0, max_transcripts)]:
        _polite_sleep(delay)
        try:
            watch_html = fetch_url_text(video["url"])
            cap_match = YT_CAPTION_TRACKS_RE.search(watch_html)
            if not cap_match:
                continue
            tracks = json.loads(cap_match.group(1))
            if tracks and isinstance(tracks[0], dict) and tracks[0].get("baseUrl"):
                cap_xml = fetch_url_text(tracks[0]["baseUrl"], accept="application/xml,text/xml")
                transcript = parse_youtube_transcript_xml(cap_xml, max_chars=1200)
                if transcript:
                    video["text"] = transcript
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ET.ParseError):
            continue

    return videos, "ok" if videos else "empty"


def parse_hn_search_json(raw_json: str, limit: int = 4) -> list[dict[str, Any]]:
    """Parse Hacker News Algolia search JSON into normalized story records."""
    data = json.loads(raw_json)
    items: list[dict[str, Any]] = []
    for hit in data.get("hits", [])[:limit]:
        obj_id = str(hit.get("objectID", "")).strip()
        title = str(hit.get("title") or hit.get("story_title") or "").strip()
        story_url = str(hit.get("url") or f"https://news.ycombinator.com/item?id={obj_id}").strip()
        text = strip_html_text(str(hit.get("story_text") or ""), max_chars=800)
        if title:
            items.append({
                "platform": "hackernews",
                "title": title,
                "url": story_url,
                "hn_url": f"https://news.ycombinator.com/item?id={obj_id}" if obj_id else "",
                "published_at": str(hit.get("created_at", ""))[:10],
                "score": int(hit.get("points", 0) or 0),
                "num_comments": int(hit.get("num_comments", 0) or 0),
                "text": text,
                "comments": [],
            })
    return items


def fetch_hn_items(query: str, limit: int = 4) -> tuple[list[dict[str, Any]], str]:
    """Query Hacker News Algolia public JSON API."""
    url = (
        "https://hn.algolia.com/api/v1/search?"
        f"query={urllib.parse.quote(query)}&tags=story&hitsPerPage={limit}"
    )
    try:
        raw = fetch_url_text(url, accept="application/json")
        items = parse_hn_search_json(raw, limit=limit)
        return items, "ok" if items else "empty"
    except urllib.error.HTTPError as exc:
        return [], "rate_limited" if exc.code == 429 else f"http_{exc.code}"
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return [], "error"


def extract_title_from_html(raw_html: str) -> str:
    """Extract the HTML <title> text safely."""
    match = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.IGNORECASE | re.DOTALL)
    return html_lib.unescape(re.sub(r"\s+", " ", match.group(1)).strip()) if match else ""


def extract_published_at_from_html(raw_html: str) -> str:
    """Extract publication date from common meta/time HTML tags if available."""
    patterns = [
        r'<meta[^>]+property=["\']article:published_time["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+name=["\'](?:date|pubdate|publishdate)["\'][^>]+content=["\']([^"\']+)["\']',
        r'<time[^>]+datetime=["\']([^"\']+)["\']',
    ]
    for pat in patterns:
        match = re.search(pat, raw_html, re.IGNORECASE)
        if match:
            return match.group(1).strip()[:25]
    return ""


class _HTMLTableParser(HTMLParser):
    """Lightweight stdlib parser for extracting data tables from HTML pages."""

    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self._table_depth = 0
        self._in_row = False
        self._in_cell = False
        self._current_table: list[list[str]] = []
        self._current_row: list[str] = []
        self._current_cell: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t == "table":
            self._table_depth += 1
            if self._table_depth == 1:
                self._current_table = []
        elif self._table_depth == 1:
            if t == "tr":
                self._in_row = True
                self._current_row = []
            elif t in {"th", "td"} and self._in_row:
                self._in_cell = True
                self._current_cell = []

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "table":
            if self._table_depth == 1 and self._current_table:
                self.tables.append(self._current_table)
                self._current_table = []
            self._table_depth = max(0, self._table_depth - 1)
        elif self._table_depth == 1:
            if t in {"th", "td"} and self._in_cell:
                cell_text = re.sub(r"\s+", " ", "".join(self._current_cell)).strip()
                self._current_row.append(html_lib.unescape(cell_text))
                self._in_cell = False
                self._current_cell = []
            elif t == "tr" and self._in_row:
                if any(c for c in self._current_row):
                    self._current_table.append(self._current_row)
                self._in_row = False
                self._current_row = []

    def handle_data(self, data: str) -> None:
        if self._table_depth == 1 and self._in_cell:
            self._current_cell.append(data)


def extract_tables_from_html(raw_html: str, max_tables: int = 10) -> list[dict[str, Any]]:
    """Extract non-trivial HTML tables into structured header/row objects."""
    parser = _HTMLTableParser()
    parser.feed(raw_html)
    results: list[dict[str, Any]] = []
    for raw_rows in parser.tables:
        if len(raw_rows) < 2:
            continue
        headers = raw_rows[0]
        if len(headers) < 2:
            continue
        data_rows = raw_rows[1:]
        structured_rows: list[dict[str, str]] = []
        for row in data_rows:
            if len(row) == len(headers):
                structured_rows.append(dict(zip(headers, row)))
            else:
                padded = row + [""] * max(0, len(headers) - len(row))
                structured_rows.append(dict(zip(headers, padded[:len(headers)])))
        results.append({
            "table_index": len(results) + 1,
            "headers": headers,
            "row_count": len(structured_rows),
            "rows": structured_rows,
        })
        if len(results) >= max_tables:
            break
    return results


def fetch_direct_url(url: str, extract_tables: bool = False) -> tuple[dict[str, Any] | None, str]:
    """Read a public web page or Reddit thread URL directly into a normalized item."""
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc.endswith("reddit.com") and "/comments/" in parsed.path:
        json_url = url.rstrip("/") + ".json?limit=15&sort=top"
        try:
            raw = fetch_url_text(json_url, accept="application/json")
            payload = json.loads(raw)
            post_data = payload[0]["data"]["children"][0]["data"]
            return {
                "platform": "reddit",
                "title": str(post_data.get("title", "")).strip(),
                "url": url,
                "published_at": _utc_to_date(post_data.get("created_utc")),
                "text": str(post_data.get("selftext", "")).strip()[:1200],
                "comments": parse_reddit_comments_json(raw, max_comments=8),
            }, "ok"
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError, IndexError):
            return None, "error"

    try:
        raw_html = fetch_url_text(url)
        title = extract_title_from_html(raw_html) or url
        body_text = extract_main_html_text(raw_html, max_chars=2500)
        pub_at = extract_published_at_from_html(raw_html)
        tables = extract_tables_from_html(raw_html) if extract_tables else []
        if not body_text and not tables:
            return None, "empty"
        item: dict[str, Any] = {
            "platform": "web_page",
            "title": title,
            "url": url,
            "published_at": pub_at,
            "text": body_text,
            "comments": [],
        }
        if extract_tables:
            item["tables"] = tables
        return item, "ok"
    except urllib.error.HTTPError as exc:
        return None, "rate_limited" if exc.code == 429 else "blocked" if exc.code in {401, 403} else f"http_{exc.code}"
    except (urllib.error.URLError, TimeoutError):
        return None, "error"


POSITIVE_HINTS = {
    "love", "great", "worth", "helpful", "fast", "clean", "reliable", "recommend",
    "amazing", "satisfied", "smooth", "fair", "good", "tuyệt", "thích", "ổn", "tốt",
    "hài lòng", "đáng tiền", "nhanh", "tiện", "chất lượng", "rẻ",
}
NEGATIVE_HINTS = {
    "hate", "overpriced", "scam", "slow", "bug", "broken", "regret", "disappointed",
    "terrible", "worst", "avoid", "spam", "frustrated", "bad", "tệ", "đắt", "lỗi",
    "chậm", "thất vọng", "phí tiền", "rác", "khó chịu", "bực", "không đáng",
}
NEGATION_WORDS = {
    "not", "never", "no", "dont", "doesn", "didnt", "isn", "wasn", "cant",
    "cannot", "hardly", "không", "chưa", "chẳng", "đừng", "hết",
}
PROMO_PATTERNS = (
    "sponsored", "promo code", "use code", "affiliate link", "paid partnership",
    "discount code", "bài viết được tài trợ", "liên hệ quảng cáo",
    "link mua ở mô tả", "voucher độc quyền", "deal hời",
)
STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "have", "your", "about",
    "they", "their", "what", "when", "where", "which", "would", "could", "should",
    "just", "very", "more", "some", "than", "into", "over", "also", "been", "were",
    "của", "và", "các", "những", "cho", "với", "trong", "được", "không", "này",
    "khi", "như", "nhưng", "tại", "về", "đang", "rất", "một", "người", "bạn",
}


def classify_item_sentiment(item: dict[str, Any]) -> str:
    """Classify an item as positive, negative, or neutral_mixed with negation handling."""
    blob = " ".join([
        str(item.get("title", "")),
        str(item.get("text", "")),
        " ".join(str(c) for c in item.get("comments", [])),
    ]).lower()
    raw_tokens = re.findall(r"[a-zA-ZÀ-ỹ0-9_]+", blob)

    pos_hits = 0
    neg_hits = 0

    # Handle multi-word phrases first, checking if preceded by negation.
    for phrase in (h for h in POSITIVE_HINTS if " " in h):
        idx = blob.find(phrase)
        if idx != -1:
            prefix = blob[max(0, idx - 20):idx].split()[-2:]
            if any(w in NEGATION_WORDS for w in prefix):
                neg_hits += 1
            else:
                pos_hits += 1
    for phrase in (h for h in NEGATIVE_HINTS if " " in h):
        idx = blob.find(phrase)
        if idx != -1:
            prefix = blob[max(0, idx - 20):idx].split()[-2:]
            if any(w in NEGATION_WORDS for w in prefix):
                pos_hits += 1
            else:
                neg_hits += 1

    # Single-word hints with 2-token negation lookback.
    single_pos = {h for h in POSITIVE_HINTS if " " not in h}
    single_neg = {h for h in NEGATIVE_HINTS if " " not in h}
    for i, tok in enumerate(raw_tokens):
        window = raw_tokens[max(0, i - 2):i]
        negated = any(w in NEGATION_WORDS for w in window)
        if tok in single_pos:
            if negated:
                neg_hits += 1
            else:
                pos_hits += 1
        elif tok in single_neg:
            if negated:
                pos_hits += 1
            else:
                neg_hits += 1

    if pos_hits > neg_hits and pos_hits > 0:
        return "positive"
    if neg_hits > pos_hits and neg_hits > 0:
        return "negative"
    return "neutral_mixed"


def is_promotional_item(item: dict[str, Any]) -> bool:
    """Return True if an item matches common sponsored/promo/affiliate patterns."""
    blob = f"{item.get('title', '')} {item.get('text', '')}".lower()
    return any(pat in blob for pat in PROMO_PATTERNS)


def _parse_iso_date(value: str) -> datetime | None:
    """Parse YYYY-MM-DD prefix into UTC datetime if available."""
    if not value:
        return None
    match = re.search(r"(\d{4}-\d{2}-\d{2})", str(value))
    if not match:
        return None
    try:
        return datetime.strptime(match.group(1), "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def compute_item_weight(item: dict[str, Any], now: datetime | None = None) -> float:
    """Compute a source weight combining engagement (score/comments) and recency."""
    now = now or datetime.now(timezone.utc)
    score = max(0, int(item.get("score", 0) or 0))
    comments_n = max(len(item.get("comments", []) or []), int(item.get("num_comments", 0) or 0))
    engagement_factor = 1.0 + math.log1p(score + comments_n * 2) * 0.25

    pub_dt = _parse_iso_date(str(item.get("published_at", "")))
    recency_factor = 1.0
    if pub_dt:
        age_days = max(0, (now - pub_dt).days)
        if age_days <= 365:
            recency_factor = 1.2
        elif age_days <= 730:
            recency_factor = 1.0
        else:
            recency_factor = 0.7

    return round(engagement_factor * recency_factor, 3)


def filter_and_score_items(
    items: list[dict[str, Any]],
    min_text_len: int = 0,
    max_age_days: int = 0,
    exclude_promo: bool = True,
    now: datetime | None = None,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Filter promo/stub/stale items and attach recency+engagement weight."""
    now = now or datetime.now(timezone.utc)
    kept: list[dict[str, Any]] = []
    dropped = {"promo": 0, "short_stub": 0, "stale": 0}

    for item in items:
        if exclude_promo and is_promotional_item(item):
            dropped["promo"] += 1
            continue

        text_len = len(str(item.get("text", "")).strip())
        has_comments = bool(item.get("comments"))
        has_tables = bool(item.get("tables"))
        if min_text_len > 0 and text_len < min_text_len and not has_comments and not has_tables:
            dropped["short_stub"] += 1
            continue

        if max_age_days > 0:
            pub_dt = _parse_iso_date(str(item.get("published_at", "")))
            if pub_dt and (now - pub_dt) > timedelta(days=max_age_days):
                dropped["stale"] += 1
                continue

        item["weight"] = compute_item_weight(item, now=now)
        kept.append(item)

    return kept, dropped


def analyze_section_coverage(items: list[dict[str, Any]], schema: dict[str, Any]) -> dict[str, Any]:
    """Map collected items to survey sections and flag sections lacking evidence."""
    section_keywords: dict[str, set[str]] = {}
    section_titles: dict[str, str] = {}
    for idx, sec in enumerate(schema.get("sections", []), start=1):
        sid = str(sec.get("section_id") or f"S{idx}")
        title = str(sec.get("title") or sid)
        section_titles[sid] = title
        text_parts = [title] + [str(q.get("text", "")) for q in sec.get("questions", [])]
        tokens = {
            tok for tok in re.findall(r"[a-zA-ZÀ-ỹ0-9_]{3,}", " ".join(text_parts).lower())
            if tok not in STOPWORDS
        }
        section_keywords[sid] = tokens

    coverage_counts = {sid: 0 for sid in section_keywords}
    for item in items:
        item_blob = " ".join([
            str(item.get("title", "")),
            str(item.get("text", "")),
            " ".join(str(c) for c in item.get("comments", [])),
        ]).lower()
        item_tokens = set(re.findall(r"[a-zA-ZÀ-ỹ0-9_]{3,}", item_blob))
        matched: list[str] = []
        for sid, kw_set in section_keywords.items():
            if len(item_tokens & kw_set) >= 1:
                matched.append(sid)
                coverage_counts[sid] += 1
        item["matched_sections"] = matched

    missing = [sid for sid, cnt in coverage_counts.items() if cnt == 0]
    return {
        "sections": [
            {"section_id": sid, "title": section_titles[sid], "matched_items": coverage_counts[sid]}
            for sid in section_keywords
        ],
        "missing_sections": missing,
    }


def compute_corroborated_themes(items: list[dict[str, Any]], min_platforms: int = 2, top_k: int = 8) -> list[dict[str, Any]]:
    """Identify recurring non-stopword themes corroborated across >= min_platforms independent sources."""
    term_platforms: dict[str, set[str]] = {}
    term_counts: dict[str, int] = {}
    for item in items:
        plat = str(item.get("platform", "web")).lower()
        blob = " ".join([
            str(item.get("title", "")),
            str(item.get("text", "")),
            " ".join(str(c) for c in item.get("comments", [])),
        ]).lower()
        unique_tokens = {
            t for t in re.findall(r"[a-zA-ZÀ-ỹ]{4,}", blob)
            if t not in STOPWORDS
        }
        for tok in unique_tokens:
            term_platforms.setdefault(tok, set()).add(plat)
            term_counts[tok] = term_counts.get(tok, 0) + 1

    corroborated = [
        {"term": term, "platforms": sorted(plats), "item_count": term_counts[term]}
        for term, plats in term_platforms.items()
        if len(plats) >= min_platforms
    ]
    corroborated.sort(key=lambda x: (len(x["platforms"]), x["item_count"], x["term"]), reverse=True)
    return corroborated[:top_k]


def compute_sentiment_breakdown(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute counts, raw percentages, and engagement/recency weighted percentages."""
    counts = {"positive": 0, "negative": 0, "neutral_mixed": 0}
    weighted = {"positive": 0.0, "negative": 0.0, "neutral_mixed": 0.0}
    for item in items:
        label = item.get("sentiment") or classify_item_sentiment(item)
        item["sentiment"] = label
        w = float(item.get("weight", 1.0) or 1.0)
        counts[label] = counts.get(label, 0) + 1
        weighted[label] = weighted.get(label, 0.0) + w
    total = len(items) or 1
    w_total = sum(weighted.values()) or 1.0
    percentages = {k: round((v / total) * 100, 1) for k, v in counts.items()} if items else {k: 0.0 for k in counts}
    weighted_pcts = {k: round((v / w_total) * 100, 1) for k, v in weighted.items()} if items else {k: 0.0 for k in weighted}
    return {"counts": counts, "percentages": percentages, "weighted_percentages": weighted_pcts}


def deduplicate_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Deduplicate collected items by normalized URL while preserving order."""
    seen: dict[str, dict[str, Any]] = {}
    ordered: list[dict[str, Any]] = []
    for item in items:
        raw_url = str(item.get("url", "")).strip()
        key = raw_url.rstrip("/").lower() if raw_url else f"title:{str(item.get('title', '')).strip().lower()}"
        if key in seen:
            existing = seen[key]
            existing_comments = existing.setdefault("comments", [])
            for c in item.get("comments", []):
                if c not in existing_comments:
                    existing_comments.append(c)
            continue
        cloned = dict(item)
        seen[key] = cloned
        ordered.append(cloned)
    return ordered


def _render_table_preview_md(tbl: dict[str, Any], max_rows: int = 5) -> list[str]:
    """Render up to max_rows of an extracted HTML table as Markdown."""
    headers = [str(h).replace("|", "/") for h in tbl.get("headers", [])]
    rows = tbl.get("rows", [])[:max_rows]
    if not headers or not rows:
        return []
    md_lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join([":---"] * len(headers)) + " |",
    ]
    for row in rows:
        vals = [str(row.get(h, "")).replace("|", "/").replace("\n", " ") for h in tbl.get("headers", [])]
        md_lines.append("| " + " | ".join(vals) + " |")
    return md_lines


def _generate_followup_questions(query: str, lang: str) -> list[str]:
    """Generate topic-aware follow-up interview questions in the survey language."""
    topic = query.strip() or "this product/service"
    if lang.lower() == "vi":
        return [
            f"1. Điểm bất tiện hoặc chi phí ẩn nào liên quan đến \"{topic}\" khiến bạn cân nhắc ngừng sử dụng hoặc chuyển sang lựa chọn khác?",
            f"2. Khi đánh giá \"{topic}\", bạn ưu tiên yếu tố nào hơn trong thực tế: giá hợp lý, độ ổn định hay sự minh bạch thông tin?",
            f"3. Hiện tại bạn đang dùng giải pháp thay thế nào và trải nghiệm thực tế khác gì so với \"{topic}\"?",
        ]
    return [
        f"1. What specific friction or hidden cost around \"{topic}\" would make you stop using or switch away from it?",
        f"2. When evaluating \"{topic}\", which trade-off matters most to you in practice: lower price, higher reliability, or clearer transparency?",
        f"3. How does your current workaround compare to \"{topic}\" in day-to-day use?",
    ]


def render_research_markdown(brief: dict[str, Any]) -> str:
    """Render a human-readable research-result.md draft from evidence-brief data."""
    lang = brief.get("locale", {}).get("lang", "en")
    sentiment = brief.get("sentiment_breakdown", {})
    counts = sentiment.get("counts", {})
    pcts = sentiment.get("percentages", {})
    lines: list[str] = [
        f"# Research Result: {brief.get('query', '')}",
        "",
        f"- **Fetched At (UTC):** `{brief.get('fetched_at', '')}`",
        f"- **Inferred Locale:** `{lang}` / `{brief.get('locale', {}).get('country', 'US')}`",
        f"- **Total Collected Items:** {len(brief.get('items', []))}",
        "",
        "## Platform Coverage Status",
        "",
        "| Platform | Status |",
        "| :--- | :--- |",
    ]
    for platform, status in brief.get("source_status", {}).items():
        lines.append(f"| {platform} | `{status}` |")

    if counts:
        wpcts = sentiment.get("weighted_percentages", pcts)
        lines.extend([
            "",
            "## Sentiment Breakdown",
            "",
            "| Sentiment | Count | Raw Share | Weighted Share |",
            "| :--- | :--- | :--- | :--- |",
            f"| Positive | {counts.get('positive', 0)} | {pcts.get('positive', 0.0)}% | {wpcts.get('positive', 0.0)}% |",
            f"| Negative | {counts.get('negative', 0)} | {pcts.get('negative', 0.0)}% | {wpcts.get('negative', 0.0)}% |",
            f"| Neutral / Mixed | {counts.get('neutral_mixed', 0)} | {pcts.get('neutral_mixed', 0.0)}% | {wpcts.get('neutral_mixed', 0.0)}% |",
        ])

    corroborated = brief.get("corroborated_themes", [])
    if corroborated:
        lines.extend([
            "",
            "## Cross-Source Corroborated Themes (>= 2 Platforms)",
            "",
            "| Theme Keyword | Platforms | Mentioned Items |",
            "| :--- | :--- | :--- |",
        ])
        for th in corroborated:
            lines.append(f"| `{th.get('term', '')}` | {', '.join(th.get('platforms', []))} | {th.get('item_count', 0)} |")

    coverage = brief.get("section_coverage", {})
    if coverage and coverage.get("sections"):
        lines.extend([
            "",
            "## Survey Section Coverage",
            "",
            "| Section | Title | Matched Items |",
            "| :--- | :--- | :--- |",
        ])
        for sec in coverage["sections"]:
            lines.append(f"| `{sec.get('section_id', '')}` | {sec.get('title', '')} | {sec.get('matched_items', 0)} |")
        if coverage.get("missing_sections"):
            lines.append("")
            lines.append(f"> **Coverage Gap Warning:** Sections with 0 matched items: `{', '.join(coverage['missing_sections'])}`. Run a targeted follow-up query for these sections.")

    lines.extend(["", "## Collected Public Discussions & Reviews", ""])
    items = brief.get("items", [])
    if not items:
        lines.append("_No public items were retrieved by the automated fetcher. Run web/browser fallback or trigger the No-Data Decision Gate._")
    else:
        for idx, item in enumerate(items, start=1):
            pub_note = f" | {item['published_at']}" if item.get("published_at") else ""
            sent_note = f" | `{item['sentiment']}`" if item.get("sentiment") else ""
            lines.append(f"### {idx}. [{item.get('title', 'Untitled')}]({item.get('url', '')}) ({item.get('platform', 'web')}{pub_note}{sent_note})")
            if item.get("text"):
                lines.append(f"- **Summary / Excerpt:** {item['text']}")
            for c_idx, comment in enumerate(item.get("comments", []), start=1):
                lines.append(f"  - Comment {c_idx}: {comment}")
            for tbl in item.get("tables", []):
                lines.append(f"  - Extracted Table #{tbl.get('table_index')} ({tbl.get('row_count', 0)} rows): headers={', '.join(tbl.get('headers', []))}")
                preview = _render_table_preview_md(tbl, max_rows=5)
                if preview:
                    lines.append("")
                    lines.extend(preview)
            lines.append("")

    lines.extend([
        "## Recommended Follow-up Interview Questions",
        "",
        *_generate_followup_questions(str(brief.get("query", "")), str(lang)),
        "",
        "_Note: Review and refine this draft alongside any additional browser/search findings before generating personas._",
        "",
    ])
    return "\n".join(lines)


def _build_brief(
    queries: list[str],
    urls: list[str],
    lang: str,
    country: str,
    source_status: dict[str, str],
    raw_items: list[dict[str, Any]],
    min_text_len: int = 0,
    max_age_days: int = 0,
    exclude_promo: bool = True,
    schema: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble a sanitized, deduplicated, weighted evidence-brief payload."""
    deduped = sanitize_items(deduplicate_items(raw_items))
    filtered, filter_stats = filter_and_score_items(
        deduped,
        min_text_len=min_text_len,
        max_age_days=max_age_days,
        exclude_promo=exclude_promo,
    )
    sentiment_breakdown = compute_sentiment_breakdown(filtered)
    corroborated_themes = compute_corroborated_themes(filtered)
    section_coverage = analyze_section_coverage(filtered, schema) if schema else {}

    brief: dict[str, Any] = {
        "fetched_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "query": " | ".join(queries) if queries else ", ".join(urls),
        "queries": queries,
        "locale": {
            "lang": lang.lower(),
            "country": (country or LOCALE_DEFAULTS.get(lang.lower(), ("en-US", "US"))[1]).upper(),
        },
        "source_status": source_status,
        "filter_stats": filter_stats,
        "sentiment_breakdown": sentiment_breakdown,
        "corroborated_themes": corroborated_themes,
        "items": filtered,
        "sources": [
            {
                "title": item.get("title", ""),
                "platform": item.get("platform", ""),
                "url": item.get("url", ""),
                "published_at": item.get("published_at", ""),
                "sentiment": item.get("sentiment", ""),
                "weight": item.get("weight", 1.0),
            }
            for item in filtered
            if item.get("url")
        ],
        "segments": [],
    }
    if section_coverage:
        brief["section_coverage"] = section_coverage
    return brief


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch public social & news discussions for survey grounding.")
    parser.add_argument("query", nargs="?", default="", help="Primary search query derived from the survey topic.")
    parser.add_argument("--extra-query", action="append", default=[], help="Additional research angle query (repeatable).")
    parser.add_argument("--url", action="append", default=[], help="Optional public URL to read directly (repeatable).")
    parser.add_argument("--lang", default="en", help="Inferred survey language code (e.g., en, vi, ja, ko).")
    parser.add_argument("--country", default="", help="Optional 2-letter country code (e.g., US, VN, JP).")
    parser.add_argument(
        "--platforms",
        default="reddit,youtube,news",
        help="Comma-separated platforms to query: reddit,youtube,news,hn",
    )
    parser.add_argument("--limit", type=int, default=4, help="Max items per platform per page.")
    parser.add_argument("--pages", type=int, default=1, help="Number of Reddit search pages to paginate.")
    parser.add_argument("--time-filter", default="all", choices=["all", "year", "month", "week"], help="Reddit time filter.")
    parser.add_argument("--comments-per-post", type=int, default=3, help="Number of Reddit threads to fetch top comments for.")
    parser.add_argument("--yt-transcripts", type=int, default=2, help="Number of YouTube videos to fetch captions for.")
    parser.add_argument("--delay", type=float, default=1.0, help="Polite delay in seconds between requests (0 to disable).")
    parser.add_argument("--min-text-len", type=int, default=0, help="Drop stub posts shorter than this with 0 comments/tables.")
    parser.add_argument("--max-age-days", type=int, default=0, help="Drop posts older than N days when published_at is known (0 = no limit).")
    parser.add_argument("--include-promo", action="store_true", help="Keep promotional/sponsored items instead of filtering them.")
    parser.add_argument("--schema", type=Path, help="Optional survey-schema.json to compute section coverage gaps.")
    parser.add_argument("--extract-tables", action="store_true", help="Extract structured HTML tables from --url pages.")
    parser.add_argument("--merge", action="store_true", help="Merge with existing --out-json items and deduplicate by URL.")
    parser.add_argument("--out-json", type=Path, default=Path("evidence-brief.json"), help="Output JSON path.")
    parser.add_argument("--out-md", type=Path, default=Path("research-result.md"), help="Output Markdown path.")
    args = parser.parse_args()

    queries = [q.strip() for q in [args.query, *args.extra_query] if q and q.strip()]
    if not queries and not args.url:
        parser.error("Provide a search query, --extra-query, or at least one --url.")

    schema = None
    if args.schema and args.schema.exists():
        try:
            schema = json.loads(args.schema.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"WARN: Could not read --schema {args.schema}: {exc}", file=sys.stderr)

    platforms = [p.strip().lower() for p in args.platforms.split(",") if p.strip()]
    all_items: list[dict[str, Any]] = []
    source_status: dict[str, str] = {}

    if args.merge and args.out_json.exists():
        try:
            prev = json.loads(args.out_json.read_text(encoding="utf-8"))
            if isinstance(prev.get("items"), list):
                all_items.extend(prev["items"])
        except (OSError, json.JSONDecodeError):
            pass

    def _checkpoint() -> dict[str, Any]:
        brief_data = _build_brief(
            queries=queries,
            urls=args.url,
            lang=args.lang,
            country=args.country,
            source_status=source_status,
            raw_items=all_items,
            min_text_len=args.min_text_len,
            max_age_days=args.max_age_days,
            exclude_promo=not args.include_promo,
            schema=schema,
        )
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(brief_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return brief_data

    for q_idx, q in enumerate(queries):
        if q_idx > 0:
            _polite_sleep(args.delay)
        if "reddit" in platforms:
            r_items, r_status = fetch_reddit_items(
                q,
                limit=args.limit,
                comments_per_post=args.comments_per_post,
                pages=args.pages,
                time_filter=args.time_filter,
                delay=args.delay,
            )
            all_items.extend(r_items)
            source_status["reddit"] = r_status

        if "youtube" in platforms:
            _polite_sleep(args.delay)
            y_items, y_status = fetch_youtube_items(
                q,
                limit=args.limit,
                max_transcripts=args.yt_transcripts,
                delay=args.delay,
            )
            all_items.extend(y_items)
            source_status["youtube"] = y_status

        if "news" in platforms or "web" in platforms:
            _polite_sleep(args.delay)
            n_items, n_status = fetch_news_items(q, lang=args.lang, country=args.country or None, limit=args.limit)
            all_items.extend(n_items)
            source_status["web_news"] = n_status

        if "hn" in platforms or "hackernews" in platforms:
            _polite_sleep(args.delay)
            h_items, h_status = fetch_hn_items(q, limit=args.limit)
            all_items.extend(h_items)
            source_status["hackernews"] = h_status

        # Save incremental checkpoint after each query angle.
        _checkpoint()

    for idx, direct_url in enumerate(args.url, start=1):
        if idx > 1 or queries:
            _polite_sleep(args.delay)
        d_item, d_status = fetch_direct_url(direct_url, extract_tables=args.extract_tables)
        source_status[f"url_{idx}"] = d_status
        if d_item:
            all_items.append(d_item)
        _checkpoint()

    brief = _checkpoint()
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(render_research_markdown(brief), encoding="utf-8")

    print(
        f"Fetched {len(brief['items'])} kept item(s) (raw={len(all_items)}, filtered={brief['filter_stats']}) "
        f"-> {args.out_json} and {args.out_md} | status={source_status}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
