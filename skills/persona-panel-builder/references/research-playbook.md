# Research Playbook: Query Design & Evidence Synthesis

Use this playbook to turn a survey's questions into targeted real-world queries and structured segment weights.

## 1. Extracting Research Angles from the Survey

Before searching, scan `survey-schema.json` and group questions into 3 to 5 themes:
1. **Core Usage & Habits**: How often do real people use this category, and in what situations?
2. **Value & Pricing Sensitivity**: What price tiers trigger pushback or abandonment?
3. **Quality, Trust & Risk**: What defects, hidden fees, privacy concerns, or bad experiences do users complain about?
4. **Alternatives & Switching**: What competitors or workarounds do skeptics prefer?
5. **Demographic / Regional Nuance**: How do age groups, income tiers, or local regulations shape expectations?

## 2. Query Templates by Platform

Replace `{topic}`, `{brand}`, `{city_or_country}`, and `{pain_point}` with terms from the survey:

- **Reddit**: `site:reddit.com "{topic}" (review OR worth it OR regret OR hate)`
- **YouTube**: `"{topic}" review OR honest opinion` (check both transcript and top viewer comments)
- **X / Threads**: `"{topic}" (overpriced OR disappointed OR love OR switched to)`
- **Local Forums / Facebook**: `"{topic}" "{city_or_country}" (review OR kinh nghiem OR danh gia OR worth)` (adapt keywords to the inferred survey language)
- **Market & Demographic Stats**: `"{topic}" "{city_or_country}" survey statistics demographics 2024..2026`

### Native-Language Query Rule & Country Routing
Always mirror the user's question language in your replies and reports (`research-result.md`). When the user asks in a non-English language or the survey targets a specific country/market, **formulate the topic and review keywords in that native language** (e.g., `"đánh giá"`, `"レビュー 評判"`, `"후기"`, `"测评"`, `"avaliação"`, `"reseña"`, `"avis"`, `"отзыв"`) and prioritize the matching locale's platforms and `site:` filters via `search_web` plus `--lang` / `--country` in `fetch_social_pulse.py`:

| Locale (`lang/country`) | Priority Local Platforms (`site:` filters) | Best For |
| :--- | :--- | :--- |
| **Vietnam (`vi/VN`)** | `voz.vn`, `tinhte.vn`, `reddit.com` (`r/VietNam`, `r/vozforums`), `threads.net`, `facebook.com`, `vnexpress.net` | Tech, consumer brands, travel, Gen-Z sentiment |
| **Japan (`ja/JP`)** | `kakaku.com`, `chiebukuro.yahoo.co.jp`, `x.com`, `note.com`, `tabelog.com` | Electronics/auto reviews, Q&A, dining, daily life |
| **South Korea (`ko/KR`)** | `cafe.naver.com`, `blog.naver.com`, `clien.net`, `ppomppu.co.kr` | Shopping reviews, tech, consumer complaints |
| **China (`zh/CN`)** | `xiaohongshu.com`, `zhihu.com`, `bilibili.com`, `v2ex.com`, `douban.com` | Lifestyle, beauty, service reviews, tech |
| **Thailand (`th/TH`)** | `pantip.com`, `wongnai.com` | General consumer forums, F&B, local services |
| **Indonesia (`id/ID`)** | `kaskus.co.id`, `femaledaily.com`, `reddit.com` | Local community, beauty, consumer services |
| **Russia (`ru/RU`)** | `habr.com`, `pikabu.ru`, `reddit.com` | Tech, software, consumer experiences |
| **Iran (`fa/IR`)** | Local Persian review blogs, tech/consumer forums, web search | Regional products, digital services, local sentiment |
| **Brazil (`pt-BR`)** | `reclameaqui.com.br`, `reddit.com` (`r/brasil`), `trustpilot.com` | Consumer complaints, brand trust, local services |
| **Spain / LATAM (`es`)** | `forocoches.com`, `trustpilot.com`, local-language `reddit.com` | Consumer reviews, pricing pushback, everyday services |
| **US / Europe (`en/fr/de`)** | `reddit.com`, `trustpilot.com`, `g2.com`, `quora.com`, `news.ycombinator.com` | Product reviews, SaaS/B2B, broad public debate |

> **Opt-In Multi-Platform Rule**: By default, query only Tier 1 plus the single locale row matching the survey. Sweep additional apps/platforms across this table **if and only if** the user explicitly asks to search across multiple different platforms or social networks.

### Evidence Sizing & Balanced Multi-Angle Rule
Do **not** scale raw fetched posts linearly by `N * 5` or `N * 10` (for example, 500 posts for `N = 50`). Excess scraping triggers `429 rate_limited`/CAPTCHA blocks, pulls in low-relevance SEO noise that distorts ratios, and bloats context. Instead:
- **Capped Post Budget**: Aim for `target_posts = min(max(N * 2, 12), 40)` independent posts/articles. Because Reddit/YouTube threads include 3-8 nested comments each, 20-40 posts already provide **80-200+ real user opinions**.
- **Balanced Query Angles (`--extra-query` + `--merge`)**: Split collection across 3-4 balanced angles (general experience, complaints/friction, competitor switching, local habits) so sentiment percentages are not skewed by a single biased query.
- **Macro Demographic Anchors (`--url --extract-tables`)**: For age, region, or income percentages, fetch 1-2 authoritative statistical or Wikipedia tables instead of guessing demographics from social threads alone.
- **Deterministic Quotas**: Run `python scripts/plan_panel_quotas.py --evidence evidence-brief.json --count N --output panel-quotas.json` before Phase 3 to lock exact integer counts per temperament and segment.

## 3. Distilling Findings into `evidence-brief.json`

Translate raw posts into quantified panel assumptions:
- **Segments (`3-5` distinct groups)**: Give each segment a `label`, `share_pct` (must sum to `100`), `typical_temperament` (`agreeable`, `neutral_pragmatic`, `demanding`), and `core_stance`.
- **Demographics**: Estimate realistic `age_band` and `income_bracket` ranges from the researched audience (avoid forcing equal 20/20/20/20 splits unless supported by data).
- **Verbatim Phrasing Bank**: Save 5-10 short authentic phrases or complaints (translated/adapted to the survey language) so open-text answers sound like real respondents rather than generic AI prose.

## 4. Writing `research-result.md`

Keep `research-result.md` scannable for the user:
1. **Research Scope**: Topic, inferred country/language, platforms checked, and date.
2. **Observed Sentiment Ratio**: Approximate positive / mixed / critical split across collected discussions.
3. **Segment Breakdown**: Table of discovered user segments, their share, and key motivations/objections.
4. **Recommended Follow-up Interview Questions**: Concrete questions the researcher should ask real customers to probe the top complaints uncovered online.
5. **Source Log**: Numbered list of platforms, titles, and URLs.
