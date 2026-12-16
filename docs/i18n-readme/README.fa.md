<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

ساخت پرسوناهای پاسخ‌دهنده مبتنی بر گفتگوهای عمومی واقعی، تولید داده‌های پرسشنامه بدون تکرار، و خروجی CSV، JSON، Excel یا فایل‌های پروفایل پرسونا.

سازگار با Antigravity، Cursor و Claude Code (`SKILL.md`) با امکان پر کردن ترتیبی اختیاری Google Forms از طریق اتوماسیون مرورگر.

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[نصب](#نصب) • [پرامپت‌های سریع](#پرامپت‌های-سریع) • [منابع پشتیبانی‌شده](#منابع-پشتیبانی‌شده) • [مستندات](../README.md) • [نمونه خروجی‌ها](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## چه کاری انجام می‌دهد؟

- پیش از تولید هر پاسخی، تمام صفحات، بخش‌ها و ردیف‌های جدولی Google Form را اسکن می‌کند.
- نظرات، شکایت‌ها و دیدگاه‌های کاربران را از Reddit، YouTube، اخبار و پلتفرم‌های محلی به زبان مورد نظر همراه با لینک منبع جمع‌آوری می‌کند.
- پروفایل‌های متفاوتی با نگرش‌ها و عادت‌های گوناگون می‌سازد تا امتیازها تکراری نشوند.
- پاسخ‌ها و نتایج تحقیق را در قالب CSV، JSON، اکسل چندبرگی، فایل‌های خوانای پرسونا (`.md`، `.txt`، `.docx`، `.pdf`) و گزارش مقایسه A/B ذخیره می‌کند.
- در صورت درخواست، فرم‌های عمومی Google Forms را به‌صورت تک‌به‌تک در مرورگر پر و ارسال می‌کند، گزارش ادامه کار را نگه می‌دارد و در صورت برخورد با CAPTCHA یا صفحه ورود متوقف می‌شود.

## ساختار مخزن

```text
persona-panel-builder/
├── .github/workflows/ci.yml
├── .gitignore
├── README.md
├── assets/
├── docs/
│   ├── README.md
│   ├── architecture-and-workflow/
│   ├── cli-reference/
│   ├── faq-and-ethics/
│   ├── how-to-install/
│   ├── i18n-readme/
│   └── user-guide/
├── examples/
│   ├── demo-outputs/
│   └── demo-videos/
├── tests/
│   ├── test_skill_scripts.py
│   └── test_form_filling.py
└── skills/
    └── persona-panel-builder/
        ├── SKILL.md
        ├── scripts/
        │   ├── fetch_social_pulse.py
        │   ├── parse_google_form.py
        │   ├── plan_panel_quotas.py
        │   ├── fill_google_form.py
        │   ├── validate_panel.py
        │   └── export_results.py
        ├── references/
        │   ├── intake-interview.md
        │   ├── social-pulse-researcher.md
        │   ├── research-playbook.md
        │   ├── persona-schema.md
        │   ├── browser-form-filling.md
        │   └── ethics-and-limits.md
        └── templates/
            ├── survey-schema.template.json
            └── persona-panel.template.json
```

## نصب

### از طریق Skills CLI
نصب سراسری برای همه عامل‌های پشتیبانی‌شده (Antigravity، Cursor، Claude Code، Codex، Gemini CLI، GitHub Copilot، Windsurf):
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

برای نصب فقط در پروژه فعلی، `--global` را حذف کنید:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### نصب دستی
پوشه `skills/persona-panel-builder/` را در مسیر `.agents/skills/` پروژه خود یا پوشه سراسری مهارت‌های عامل کپی کنید (`~/.gemini/config/skills/persona-panel-builder/` برای Antigravity و `~/.claude/skills/persona-panel-builder/` برای Claude Code).

## پرامپت‌های سریع

پس از نصب مهارت، هر یک از دستورهای زیر را در Antigravity، Cursor یا Claude Code جای‌گذاری کنید:

تحقیق و خروجی Excel:
> از `persona-panel-builder` روی `<GOOGLE_FORM_URL>` استفاده کن. نظرات واقعی کاربران را بررسی کن، `20` پرسونای مستند بساز و `survey-output.xlsx` همراه با `personas-profile.md` خروجی بگیر.

پر کردن ترتیبی زنده فرم (Mode B):
> از `persona-panel-builder` روی `<GOOGLE_FORM_URL>` استفاده کن. ابتدا همه سوالات را اسکن کن، مخاطب هدف را با من تایید کن و سپس برای `10` پرسونا به‌صورت یک تب در هر نوبت فرم را پر و ارسال کن.

آزمون قیمت‌گذاری A/B:
> از `persona-panel-builder` روی این سوالات پرسشنامه استفاده کن تا اشتراک ماهانه $19 را با سالانه $12/ماه بین `15` پرسونای مستند مقایسه کند و `comparison-report.md` تولید کند.

## منابع پشتیبانی‌شده

| منبع / حالت | سطح | اطلاعات ارائه‌شده | پیش‌نیاز |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | رشته‌های عمومی جستجو و نظرات برتر | بدون پیش‌نیاز (Python stdlib) |
| **YouTube** | `default` | جستجوی ویدیوهای عمومی و متن زیرنویس‌ها | بدون پیش‌نیاز (Python stdlib) |
| **Google News RSS** | `default` | اخبار محلی‌شده با `--lang` و `--country` | بدون پیش‌نیاز (Python stdlib) |
| **Hacker News & Web URLs** | `default` | بحث‌های فنی، متن صفحات وب و جداول HTML (`--extract-tables`) | بدون پیش‌نیاز (Python stdlib) |
| **Facebook, Threads, Instagram, X** | `locale` | گرایش شبکه‌های اجتماعی از طریق `search_web` و مرورگر | ابزار وب/مرورگر میزبان |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | گفتگوهای فناوری، مصرف‌کنندگان و سفر ویتنام | ابزار وب/مرورگر میزبان |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | نقد محصولات، سبک زندگی و فناوری به زبان چینی | ابزار وب/مرورگر میزبان |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | امتیاز محصولات، پرسش‌وپاسخ و نقدهای ژاپنی | ابزار وب/مرورگر میزبان |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | انجمن‌های مصرف‌کنندگان و نقد خدمات در تایلند و اندونزی | ابزار وب/مرورگر میزبان |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | گفتگوهای فناوری و مصرف‌کنندگان روسی و فارسی | ابزار وب/مرورگر میزبان |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | نقد و شکایات مصرف‌کنندگان پرتغالی، اسپانیایی و فرانسوی | ابزار وب/مرورگر میزبان |
| **Google Forms (Mode B)** | `optional` | پر کردن ترتیبی تک‌به‌تک فرم با گزارش ادامه کار | مرورگر Antigravity یا Playwright |

> به‌طور پیش‌فرض، این مهارت به زبان پرسش شما پاسخ می‌دهد و تنها منابع `default` به‌علاوه ردیف `locale` منطبق را جستجو می‌کند. جستجوی گسترده در سایر برنامه‌های این جدول فقط زمانی اجرا می‌شود که صریحا درخواست جستجو در چند پلتفرم مختلف را بدهید.

## استفاده از اسکریپت‌های کمکی

```bash
# 1. استخراج سوالات از یک Google Form عمومی
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. جمع‌آوری نظرات عمومی و اخبار در evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang fa --country IR

#    یا استخراج جداول ساخت‌یافته HTML (مانند ویکی‌پدیا یا آمار) از یک لینک عمومی
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. اعتبارسنجی تنوع پنل پرسونا و پراکندگی پاسخ‌ها
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. خروجی CSV، JSON و فایل اکسل اختیاری (برای .xlsx نیاز به openpyxl است)
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## اجرای تست‌ها

```bash
python -m unittest discover -s tests -v
```

تست‌های اختیاری مرورگر روی یک فرم محلی آزمایشی اجرا می‌شوند و هیچ داده‌ای به Google Form واقعی ارسال نمی‌کنند:

```bash
python -m pip install playwright
python -m playwright install chromium
# متغیرهای PERSONA_BROWSER_TESTS=1 و PERSONA_BROWSER_CHANNEL=chromium را در شل تنظیم کنید.
python -m unittest discover -s tests -p test_form_filling.py -v
```

برای جزئیات اسکریپت Playwright به [مرجع CLI](../cli-reference/validation-and-export.md#3-fill_google_formpy) و برای رفع خطاهای راه‌اندازی ویندوز، برچسب‌های Unicode و قواعد ادامه کار به [راهنمای بازیابی مرورگر](../../skills/persona-panel-builder/references/browser-form-filling.md) مراجعه کنید.

## مستندات

راهنماهای کامل در [docs/README.md](../README.md) (نصب، راهنمای کاربر، معماری، فلگ‌های CLI و عیب‌یابی) قرار دارند. نمونه خروجی‌ها در [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md) قابل مشاهده است.

## ویدیوهای نمونه و مسیر ذخیره (`demo-videos-readme`)

نسخه انگلیسی این راهنما را در [examples/demo-videos/README.md](../../examples/demo-videos/README.md) ببینید.

### ویدیوی دمو

> [!TIP]
> یک ویدیوی کامل از نحوه عملکرد این مهارت در همین پوشه قرار دارد: [`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4).

### لینک آزمایش‌شده

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> از این فرم فقط برای نمایش ویدیویی استفاده کنید؛ داده‌های واقعی نظرسنجی ارسال نکنید.

### پرامپت نمونه

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> از دستور اسلش (`/`) استفاده کنید تا عامل (Agent) مستقیماً مهارت را پیدا کند و `{survey link}` را با نشانی فرم هدف خود (Google Forms، Typeform و غیره) جایگزین کنید.

### خروجی‌های ویدیو کجا ذخیره می‌شوند؟

#### 1. ویدیوهای ضبط‌شده توسط `persona-panel-builder` (`fill_google_form.py`)

فایل‌های ضبط‌شده در مسیری که دستور را اجرا می‌کنید ذخیره می‌شوند:

- هنگام باز بودن workspace: `<project-root>/outputs/videos/<run-name>/` (به همراه گزارش پاک‌سازی در `<project-root>/outputs/videos/README.md`)
- بدون باز بودن workspace (پوشه scratch در Antigravity):
  - Windows: `C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux: `~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

برای ذخیره در مسیر دیگر `--video-dir <path>` را ارسال کنید، یا برای ذخیره فقط تصویرهای PNG در `outputs/screenshots/<run-name>/` از `--record-video false` استفاده کنید.

#### 2. مسیرهای پیش‌فرض ضبط صفحه (سیستم‌عامل و ابزارهای رایج)

| ابزار | مسیر پیش‌فرض |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/` (یا `~/Movies/`) |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## استفاده اخلاقی و شفاف‌سازی

این مهارت پنل‌های پاسخ‌دهنده مصنوعی بر پایه گفتگوهای عمومی وب تولید می‌کند. از آن برای پیش‌آزمون پرسشنامه، نمونه‌سازی UX و اعتبارسنجی اولیه محصول استفاده کنید. همیشه فایل‌های خروجی را به‌عنوان پاسخ‌دهنده مصنوعی برچسب‌گذاری کنید، از دور زدن CAPTCHA یا صفحات ورود خودداری کنید و داده‌های مصنوعی را به‌جای پاسخ واقعی انسان در پژوهش‌های دانشگاهی، بالینی یا تحت نظارت کمیته اخلاق ارسال نکنید.

## مجوز

این پروژه تحت مجوز MIT منتشر شده است. برای جزئیات بیشتر فایل [LICENSE](../../LICENSE) را ببینید.