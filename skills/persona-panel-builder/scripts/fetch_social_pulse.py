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
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

USER_AGENT = "persona-panel-builder/1.0 (read-only research helper)"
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
                if vid and title:
                    videos.append({
                        "platform": "youtube",
                        "video_id": vid,
                        "title": title,
                        "url": f"https://www.youtube.com/watch?v={vid}",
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
                "text": str(post_data.get("selftext", "")).strip()[:1200],
                "comments": parse_reddit_comments_json(raw, max_comments=8),
            }, "ok"
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError, IndexError):
            return None, "error"

    try:
        raw_html = fetch_url_text(url)
        title = extract_title_from_html(raw_html) or url
        body_text = strip_html_text(raw_html, max_chars=1500)
        tables = extract_tables_from_html(raw_html) if extract_tables else []
        if not body_text and not tables:
            return None, "empty"
        item: dict[str, Any] = {
            "platform": "web_page",
            "title": title,
            "url": url,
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


def render_research_markdown(brief: dict[str, Any]) -> str:
    """Render a human-readable research-result.md draft from evidence-brief data."""
    lines: list[str] = [
        f"# Research Result: {brief.get('query', '')}",
        "",
        f"- **Inferred Locale:** `{brief.get('locale', {}).get('lang', 'en')}` / `{brief.get('locale', {}).get('country', 'US')}`",
        f"- **Total Collected Items:** {len(brief.get('items', []))}",
        "",
        "## Platform Coverage Status",
        "",
        "| Platform | Status |",
        "| :--- | :--- |",
    ]
    for platform, status in brief.get("source_status", {}).items():
        lines.append(f"| {platform} | `{status}` |")

    lines.extend(["", "## Collected Public Discussions & Reviews", ""])
    items = brief.get("items", [])
    if not items:
        lines.append("_No public items were retrieved by the automated fetcher. Run web/browser fallback or trigger the No-Data Decision Gate._")
    else:
        for idx, item in enumerate(items, start=1):
            lines.append(f"### {idx}. [{item.get('title', 'Untitled')}]({item.get('url', '')}) ({item.get('platform', 'web')})")
            if item.get("text"):
                lines.append(f"- **Summary / Excerpt:** {item['text']}")
            for c_idx, comment in enumerate(item.get("comments", []), start=1):
                lines.append(f"  - Comment {c_idx}: {comment}")
            for tbl in item.get("tables", []):
                lines.append(f"  - Extracted Table #{tbl.get('table_index')} ({tbl.get('row_count', 0)} rows): headers={', '.join(tbl.get('headers', []))}")
            lines.append("")

    lines.extend([
        "## Recommended Follow-up Interview Questions",
        "",
        "1. What specific friction or hidden cost would make you stop using or switch away from this product/service?",
        "2. Which trade-off matters most to you in practice: lower price, higher reliability, or clearer transparency?",
        "3. How does your current workaround compare to the solution described in this survey?",
        "",
        "_Note: Review and refine this draft alongside any additional browser/search findings before generating personas._",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch public social & news discussions for survey grounding.")
    parser.add_argument("query", nargs="?", default="", help="Search query derived from the survey topic.")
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
    parser.add_argument("--out-json", type=Path, default=Path("evidence-brief.json"), help="Output JSON path.")
    parser.add_argument("--out-md", type=Path, default=Path("research-result.md"), help="Output Markdown path.")
    args = parser.parse_args()

    if not args.query and not args.url:
        parser.error("Provide a search query or at least one --url.")

    platforms = [p.strip().lower() for p in args.platforms.split(",") if p.strip()]
    all_items: list[dict[str, Any]] = []
    source_status: dict[str, str] = {}

    if args.query:
        if "reddit" in platforms:
            r_items, r_status = fetch_reddit_items(args.query, limit=args.limit)
            all_items.extend(r_items)
            source_status["reddit"] = r_status

        if "youtube" in platforms:
            y_items, y_status = fetch_youtube_items(args.query, limit=args.limit)
            all_items.extend(y_items)
            source_status["youtube"] = y_status

        if "news" in platforms or "web" in platforms:
            n_items, n_status = fetch_news_items(args.query, lang=args.lang, country=args.country or None, limit=args.limit)
            all_items.extend(n_items)
            source_status["web_news"] = n_status

        if "hn" in platforms or "hackernews" in platforms:
            h_items, h_status = fetch_hn_items(args.query, limit=args.limit)
            all_items.extend(h_items)
            source_status["hackernews"] = h_status

    for idx, direct_url in enumerate(args.url, start=1):
        d_item, d_status = fetch_direct_url(direct_url, extract_tables=args.extract_tables)
        source_status[f"url_{idx}"] = d_status
        if d_item:
            all_items.append(d_item)

    brief: dict[str, Any] = {
        "query": args.query or ", ".join(args.url),
        "locale": {
            "lang": args.lang.lower(),
            "country": (args.country or LOCALE_DEFAULTS.get(args.lang.lower(), ("en-US", "US"))[1]).upper(),
        },
        "source_status": source_status,
        "items": all_items,
        "sources": [
            {"title": item.get("title", ""), "platform": item.get("platform", ""), "url": item.get("url", "")}
            for item in all_items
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
