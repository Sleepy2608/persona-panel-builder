# Social Pulse Researcher Guide

This reference defines the read-only, multi-platform workflow for gathering authentic user reviews, discussions, complaints, and sentiment to ground survey personas.

## 1. Two-Layer Collection Architecture

1. **Layer 1 - Standalone Fetcher (`scripts/fetch_social_pulse.py`)**:
   - Works out-of-the-box on any machine with Python 3 stdlib (no extra CLI or API key required).
   - Queries Reddit public `.json` search (with optional `--pages`, `--time-filter`, `--comments-per-post`), YouTube public search + caption transcripts (`--yt-transcripts`), Hacker News (`--platforms reddit,youtube,news,hn`), localized Google News RSS (`--lang`, `--country`), and direct public URLs (`--url`, with `<article>`/`<main>` boilerplate stripping and `--extract-tables` for Wikipedia/census HTML tables).
   - Includes built-in resilience and precision controls: polite `--delay` pacing with automatic retry/backoff, incremental checkpoint saving per query, promotional/stub/stale filtering (`--min-text-len`, `--max-age-days`), negation-aware weighted sentiment, cross-source theme corroboration, and optional `--schema` survey section coverage checks.
2. **Layer 2 - Web & Browser Fallback**:
   - Use `search_web` (with `site:` filters) and the `browser` subagent for platforms that require JS rendering or are not covered by Layer 1 (`facebook`, `threads`, `instagram`, `twitter`/`X`, regional forums).

## 2. Core Principles

- **Read-only always**: Never post, comment, like, vote, send messages, or modify any account state.
- **Public-first**: Start with standard web search (`search_web` with `site:` filters) for broad statistics, articles, and public threads. Escalate to platform-specific CLI/browser readers only when full post bodies, comment threads, or video transcripts are missing.
- **No credential handling**: Never ask for passwords, cookies, or tokens, and never log in on the user's behalf.
- **Graceful partial delivery**: If one platform is rate-limited or requires login, keep all verified results from other sources and document the coverage gap in `research-result.md`.

---

## 3. Two-Tier Platform Routing

### Tier 1: Fixed Global Baseline (Always Query First)
Run these three sources first on every survey without waiting for language/country inference. They are publicly accessible, rarely require login, and cover both global and local discussions:

| Platform | Best Used For | Search Focus |
| :--- | :--- | :--- |
| **Google / Web** | News reports, review blogs, Trustpilot/forum pages, Wikipedia & official stats | Market reports, demographic benchmarks, review aggregators |
| **Reddit** | Unfiltered user complaints, comparisons, country & niche subreddits | Subreddit threads, comment consensus, recurring pain points |
| **YouTube** | Product/service reviews, vlogs, comment-section reactions | Video transcripts/summaries + viewer comments |

### Tier 2: Locale-Aware Social Expansion (Matched to User Prompt & Survey Context)
Always mirror the user's question language in your replies and ground findings in the platforms/sources used by that language's region:
1. **Infer active language & target locale** from:
   - **User's prompt language** (primary signal for response language and default regional source routing when no other country is specified).
   - **Survey language** (e.g., Vietnamese, Chinese, Japanese, Korean, Thai, Indonesian, Russian, Persian, Portuguese, Spanish, French, English).
   - **Currency, income brackets, place names, or local brands** in the questions or user prompt (if the survey explicitly targets another country, reply in the user's prompt language while grounding data in that target country's platforms).
2. **Query social & regional platforms** (`search_web` + `browser` fallback):
   - **Global Social & Review Hubs**: `facebook` (public groups/reviews), `threads`, `instagram`, `twitter`/`X`, `trustpilot`, `g2`, `news.ycombinator.com`.
   - **Vietnam (`vi/VN`)**: Facebook public groups, Threads, TikTok comments, VOZ, TinhTe, local review blogs/news.
   - **China (`zh/CN`)**: Xiaohongshu, Bilibili, Zhihu, V2EX, Douban.
   - **South Korea (`ko/KR`)**: Naver Cafe/Blog, Kakao communities, Clien, Ppomppu, Korean YouTube reviews.
   - **Japan (`ja/JP`)**: Kakaku.com, Yahoo! Japan Chiebukuro, X (Japanese), note.com, Tabelog.
   - **Thailand & Indonesia (`th/TH`, `id/ID`)**: Pantip, Wongnai, Kaskus, Female Daily, local Reddit communities.
   - **Russia & Iran (`ru/RU`, `fa/IR`)**: Habr, Pikabu, local Russian/Persian review forums and web articles.
   - **Brazil, LATAM & Europe (`pt-BR`, `es`, `fr`, `de`, `en`)**: Reclame AQUI, Forocoches, Trustpilot, local-language Reddit communities, Google Maps/App Store local reviews.

### Opt-In Broad Cross-Platform Sweep (Explicit User Request Only)
- **Default (`OFF`)**: Do **not** sweep all other platforms/apps in the list automatically. Under normal runs, stick to Tier 1 plus only the Tier 2 platforms that match the survey's inferred locale.
- **Trigger (`ONLY when the user explicitly asks`)**: Activate this sweep **if and only if** the user explicitly asks to search across many different websites, apps, or social networks (or explicitly names extra platforms from the supported list).
- **Execution**:
  1. Run `fetch_social_pulse.py` with `--platforms reddit,youtube,news,hn` (merging with `--merge` if combining multiple angles).
  2. Query the additional apps/platforms from the Tier 2 list above via `search_web` (`site:` filters) and read-only `browser` fallback where public pages are accessible.
  3. Record every consulted platform and source URL in `evidence-brief.json` and `research-result.md`, keep the capped post budget so SEO noise does not skew percentages, and obey all Section 4 hard stops immediately.

---

## 4. Error Handling & Hard Stops

| Condition | Action |
| :--- | :--- |
| **Login wall (`NEED_LOGIN`)** | Preserve already-collected public items; ask the user only if they want to sign in themselves, otherwise skip that channel. |
| **Anti-bot / CAPTCHA (`PLATFORM_BLOCKED`)** | Stop querying that platform immediately. Never attempt to bypass or solve verification gates. |
| **Rate limit (`RATE_LIMITED`)** | Pause requests to that platform; space searches at least 10 seconds apart and switch to another public source. |
| **Empty or thin results** | Broaden keywords, drop overly narrow brand terms, or pivot to adjacent category discussions. |

---

## 5. Required Output Artifacts

Every research run must produce:
1. `evidence-brief.json`: Machine-readable summary containing `segments` (with percentage weights), `sentiment_breakdown`, `key_themes`, and `sources` (`title`, `url`, `platform`, `snippet`).
2. `research-result.md`: Human-readable report containing:
   - **Executive Summary & Locale Context**
   - **Platform Coverage & Sentiment Breakdown**
   - **Key User Segments & Recurring Arguments (Pros vs. Objections)**
   - **Recommended Follow-up Interview Questions** (3-5 questions derived directly from skeptical/demanding user complaints)
   - **Cited Sources** (clickable URLs)
