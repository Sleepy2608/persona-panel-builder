# Social Pulse Researcher Guide

This reference defines the read-only, multi-platform workflow for gathering authentic user reviews, discussions, complaints, and sentiment to ground survey personas.

## 1. Two-Layer Collection Architecture

1. **Layer 1 - Standalone Fetcher (`scripts/fetch_social_pulse.py`)**:
   - Works out-of-the-box on any machine with Python 3 stdlib (no extra CLI or API key required).
   - Queries Reddit public `.json` search + thread comments, YouTube public search + caption transcripts, Hacker News (`--platforms reddit,youtube,news,hn`), localized Google News RSS (`--lang`, `--country`), and direct public URLs (`--url`) for blogs/forums, writing draft `evidence-brief.json` and `research-result.md`.
2. **Layer 2 - Web & Browser Fallback**:
   - Use `search_web` (with `site:` filters) and the `browser` subagent for platforms that require JS rendering or are not covered by Layer 1 (`facebook`, `threads`, `instagram`, `twitter`/`X`, regional forums).
   - If the host environment happens to have a pre-installed external social-reading CLI on PATH, it may be used as an optional accelerator, but never assume it is present.

## 2. Core Principles

- **Read-only always**: Never post, comment, like, vote, send messages, or modify any account state.
- **Public-first**: Start with standard web search (`search_web` with `site:` filters) for broad statistics, articles, and public threads. Escalate to platform-specific CLI/browser readers only when full post bodies, comment threads, or video transcripts are missing.
- **No credential handling**: Never ask for passwords, cookies, or tokens, and never log in on the user's behalf.
- **Graceful partial delivery**: If one platform is rate-limited or requires login, keep all verified results from other sources and document the coverage gap in `research-result.md`.

---

## 2. Target Platforms & Channel Routing

### Primary Global Platforms
Query these platforms first for product reviews, consumer sentiment, and real-world objections:

| Platform | Best Used For | Search Focus |
| :--- | :--- | :--- |
| **Reddit** | Unfiltered user complaints, comparisons, niche communities | Subreddit threads, comment consensus, recurring pain points |
| **YouTube** | Product/service reviews, vlogs, comment-section reactions | Video transcripts/summaries + viewer comments |
| **X (Twitter)** | Real-time reactions, price/policy backlash, viral threads | Public threads, reply sentiment, feature complaints |
| **Facebook** | Community groups, local service reviews, family/consumer feedback | Public group discussions and review posts |
| **Google / Web** | News reports, review blogs, Trustpilot/forum pages, official stats | Market reports, demographic benchmarks, review aggregators |
| **Instagram / Threads** | Lifestyle sentiment, Gen-Z/young-adult reactions, short-form opinions | Public captions, comment themes, brand perception |

### Country & Language Inference Fallback
When global English sources lack local context or the survey targets a specific country/region:
1. **Infer target locale** from:
   - Survey language (e.g., Vietnamese, Japanese, Korean, Mandarin, Thai, Indonesian).
   - Currency or income brackets (e.g., `VND`, `JPY`, `KRW`, `RMB`).
   - Place names, local brands, or cultural references in the questions or user prompt.
2. **Expand to regional platforms**:
   - **Vietnam**: Facebook public groups, Threads, TikTok comments, VOZ, TinhTe, local review blogs/news.
   - **China**: Xiaohongshu, Bilibili, Zhihu, V2EX.
   - **South Korea**: Naver Cafe/Blog, Kakao communities, Korean YouTube reviews.
   - **Japan**: Yahoo! Japan Chiebukuro, X (Japanese), local review blogs.
   - **Europe / LATAM / SEA**: Local-language Reddit communities, regional forums, Google Maps/App Store local reviews.

---

## 3. Error Handling & Hard Stops

| Condition | Action |
| :--- | :--- |
| **Login wall (`NEED_LOGIN`)** | Preserve already-collected public items; ask the user only if they want to sign in themselves, otherwise skip that channel. |
| **Anti-bot / CAPTCHA (`PLATFORM_BLOCKED`)** | Stop querying that platform immediately. Never attempt to bypass or solve verification gates. |
| **Rate limit (`RATE_LIMITED`)** | Pause requests to that platform; space searches at least 10 seconds apart and switch to another public source. |
| **Empty or thin results** | Broaden keywords, drop overly narrow brand terms, or pivot to adjacent category discussions. |

---

## 4. Required Output Artifacts

Every research run must produce:
1. `evidence-brief.json`: Machine-readable summary containing `segments` (with percentage weights), `sentiment_breakdown`, `key_themes`, and `sources` (`title`, `url`, `platform`, `snippet`).
2. `research-result.md`: Human-readable report containing:
   - **Executive Summary & Locale Context**
   - **Platform Coverage & Sentiment Breakdown**
   - **Key User Segments & Recurring Arguments (Pros vs. Objections)**
   - **Recommended Follow-up Interview Questions** (3-5 questions derived directly from skeptical/demanding user complaints)
   - **Cited Sources** (clickable URLs)
