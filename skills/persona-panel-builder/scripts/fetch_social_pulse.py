#!/usr/bin/env python3
"""Standalone public social & web review fetcher for persona-panel-builder."""

from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

USER_AGENT = "persona-panel-builder/1.1.0 (read-only research helper)"
TAG_RE = re.compile(r"<[^>]+>")
SCRIPT_STYLE_RE = re.compile(r"<(script|style|noscript)[^>]*>.*?</\1>", re.DOTALL | re.IGNORECASE)
YT_INITIAL_DATA_RE = re.compile(r"var\s+ytInitialData\s*=\s*(\{.*?\})\s*;\s*</script>", re.DOTALL)
YT_CAPTION_TRACKS_RE = re.compile(r'"captionTracks"\s*:\s*(\[.*?\])', re.DOTALL)

LOCALE_DEFAULTS: dict[str, tuple[str, str]] = {
    "vi": ("vi", "VN"),
    "en": ("en-US", "US"),
    "ja": ("ja", "JP"),
    "ko": ("ko", "KR"),
    "zh": ("zh-CN", "CN"),
    "th": ("th", "TH"),
    "id": ("id", "ID"),
}


def fetch_url_text(url: str, timeout: int = 12, accept: str = "text/html,application/json") -> str:
    """Fetch UTF-8 text from a public URL using stdlib urllib."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": accept,
            "Accept-Language": "en-US,en;q=0.9,vi;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def strip_html_text(raw_html: str, max_chars: int = 1200) -> str:
    """Remove scripts/styles/tags and normalize whitespace from HTML."""
    cleaned = SCRIPT_STYLE_RE.sub(" ", raw_html)
    cleaned = TAG_RE.sub(" ", cleaned)
    cleaned = html_lib.unescape(cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_chars]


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


def fetch_reddit_items(query: str, limit: int = 5, comments_per_post: int = 3) -> tuple[list[dict[str, Any]], str]:
    """Query Reddit public search JSON and fetch top comments for top threads."""
    url = f"https://www.reddit.com/search.json?q={urllib.parse.quote(query)}&sort=relevance&limit={limit}"
    try:
        raw = fetch_url_text(url, accept="application/json")
        posts = parse_reddit_search_json(raw, limit=limit)
    except urllib.error.HTTPError as exc:
        status = "rate_limited" if exc.code == 429 else "blocked" if exc.code in {401, 403} else f"http_{exc.code}"
        return [], status
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return [], "error"

    for post in posts[:comments_per_post]:
        permalink = post.get("permalink", "")
        if not permalink:
            continue
        try:
            c_raw = fetch_url_text(f"https://www.reddit.com{permalink}.json?limit=15&sort=top", accept="application/json")
            post["comments"] = parse_reddit_comments_json(c_raw, max_comments=5)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            continue

    return posts, "ok" if posts else "empty"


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


def fetch_youtube_items(query: str, limit: int = 4) -> tuple[list[dict[str, Any]], str]:
    """Search YouTube public results and extract available caption snippets."""
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
    try:
        raw = fetch_url_text(url)
        videos = parse_youtube_search_html(raw, limit=limit)
    except urllib.error.HTTPError as exc:
        return [], "rate_limited" if exc.code == 429 else f"http_{exc.code}"
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return [], "error"

    for video in videos[:2]:
        try:
            watch_html = fetch_url_text(video["url"])
            cap_match = YT_CAPTION_TRACKS_RE.search(watch_html)
            if not cap_match:
                continue
            tracks = json.loads(cap_match.group(1))
            if tracks and isinstance(tracks[0], dict) and tracks[0].get("baseUrl"):
                cap_xml = fetch_url_text(tracks[0]["baseUrl"], accept="application/xml,text/xml")
                transcript = parse_youtube_transcript_xml(cap_xml, max_chars=800)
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
        body_text = strip_html_text(raw_html, max_chars=1500)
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
    "amazing", "satisfied", "smooth", "fair", "tuyệt", "thích", "ổn", "tốt",
    "hài lòng", "đáng tiền", "nhanh", "tiện", "chất lượng",
}
NEGATIVE_HINTS = {
    "hate", "overpriced", "scam", "slow", "bug", "broken", "regret", "disappointed",
    "terrible", "worst", "avoid", "spam", "frustrated", "tệ", "đắt", "lỗi",
    "chậm", "thất vọng", "phí tiền", "rác", "khó chịu", "bực", "không đáng",
}


def classify_item_sentiment(item: dict[str, Any]) -> str:
    """Classify an item as positive, negative, or neutral_mixed via EN/VI keyword hints."""
    blob = " ".join([
        str(item.get("title", "")),
        str(item.get("text", "")),
        " ".join(str(c) for c in item.get("comments", [])),
    ]).lower()
    tokens = set(re.findall(r"[a-zA-ZÀ-ỹ0-9_]+", blob))
    pos_hits = sum(1 for hint in POSITIVE_HINTS if (" " in hint and hint in blob) or hint in tokens)
    neg_hits = sum(1 for hint in NEGATIVE_HINTS if (" " in hint and hint in blob) or hint in tokens)
    if pos_hits > neg_hits and pos_hits > 0:
        return "positive"
    if neg_hits > pos_hits and neg_hits > 0:
        return "negative"
    return "neutral_mixed"


def compute_sentiment_breakdown(items: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute counts and percentage breakdown across collected items."""
    counts = {"positive": 0, "negative": 0, "neutral_mixed": 0}
    for item in items:
        label = item.get("sentiment") or classify_item_sentiment(item)
        item["sentiment"] = label
        counts[label] = counts.get(label, 0) + 1
    total = len(items) or 1
    percentages = {k: round((v / total) * 100, 1) for k, v in counts.items()} if items else {k: 0.0 for k in counts}
    return {"counts": counts, "percentages": percentages}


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
        lines.extend([
            "",
            "## Sentiment Breakdown",
            "",
            "| Sentiment | Count | Share |",
            "| :--- | :--- | :--- |",
            f"| Positive | {counts.get('positive', 0)} | {pcts.get('positive', 0.0)}% |",
            f"| Negative | {counts.get('negative', 0)} | {pcts.get('negative', 0.0)}% |",
            f"| Neutral / Mixed | {counts.get('neutral_mixed', 0)} | {pcts.get('neutral_mixed', 0.0)}% |",
        ])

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
    parser.add_argument("--limit", type=int, default=4, help="Max items per platform.")
    parser.add_argument("--extract-tables", action="store_true", help="Extract structured HTML tables from --url pages.")
    parser.add_argument("--merge", action="store_true", help="Merge with existing --out-json items and deduplicate by URL.")
    parser.add_argument("--out-json", type=Path, default=Path("evidence-brief.json"), help="Output JSON path.")
    parser.add_argument("--out-md", type=Path, default=Path("research-result.md"), help="Output Markdown path.")
    args = parser.parse_args()

    queries = [q.strip() for q in [args.query, *args.extra_query] if q and q.strip()]
    if not queries and not args.url:
        parser.error("Provide a search query, --extra-query, or at least one --url.")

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

    for q in queries:
        if "reddit" in platforms:
            r_items, r_status = fetch_reddit_items(q, limit=args.limit)
            all_items.extend(r_items)
            source_status["reddit"] = r_status

        if "youtube" in platforms:
            y_items, y_status = fetch_youtube_items(q, limit=args.limit)
            all_items.extend(y_items)
            source_status["youtube"] = y_status

        if "news" in platforms or "web" in platforms:
            n_items, n_status = fetch_news_items(q, lang=args.lang, country=args.country or None, limit=args.limit)
            all_items.extend(n_items)
            source_status["web_news"] = n_status

        if "hn" in platforms or "hackernews" in platforms:
            h_items, h_status = fetch_hn_items(q, limit=args.limit)
            all_items.extend(h_items)
            source_status["hackernews"] = h_status

    for idx, direct_url in enumerate(args.url, start=1):
        d_item, d_status = fetch_direct_url(direct_url, extract_tables=args.extract_tables)
        source_status[f"url_{idx}"] = d_status
        if d_item:
            all_items.append(d_item)

    deduped_items = sanitize_items(deduplicate_items(all_items))
    sentiment_breakdown = compute_sentiment_breakdown(deduped_items)

    brief: dict[str, Any] = {
        "fetched_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "query": " | ".join(queries) if queries else ", ".join(args.url),
        "queries": queries,
        "locale": {
            "lang": args.lang.lower(),
            "country": (args.country or LOCALE_DEFAULTS.get(args.lang.lower(), ("en-US", "US"))[1]).upper(),
        },
        "source_status": source_status,
        "sentiment_breakdown": sentiment_breakdown,
        "items": deduped_items,
        "sources": [
            {
                "title": item.get("title", ""),
                "platform": item.get("platform", ""),
                "url": item.get("url", ""),
                "published_at": item.get("published_at", ""),
                "sentiment": item.get("sentiment", ""),
            }
            for item in deduped_items
            if item.get("url")
        ],
        "segments": [],
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(brief, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(render_research_markdown(brief), encoding="utf-8")

    print(f"Fetched {len(all_items)} item(s) -> {args.out_json} and {args.out_md} | status={source_status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
