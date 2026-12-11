[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` یک Agent Skill (`SKILL.md`) است که بر اساس گفتگوهای عمومی و واقعی در وب، پرسوناهای پاسخ‌دهنده می‌سازد، پاسخ‌های پرسشنامه تولید می‌کند و خروجی‌های CSV، JSON، Excel یا فایل‌های پروفایل پرسونا صادر می‌کند. در صورت درخواست کاربر، می‌تواند فرم‌های عمومی Google Forms را نیز به‌صورت تک‌به‌تک از طریق مرورگر پر کند.

## قابلیت‌های اصلی

- فرم‌های عمومی Google Forms را با `parse_google_form.py` می‌خواند و تمام بخش‌ها و شناسه ورودی (`entry_id`) هر ردیف از سوالات جدولی (grid) را حفظ می‌کند، یا فرم‌های وب را به `survey-schema.json` تبدیل می‌کند.
- نظرات واقعی، شکایت‌ها و گرایش کاربران را از Reddit، YouTube، اخبار، Hacker News و صفحات وب (`fetch_social_pulse.py`) جمع‌آوری می‌کند و بر اساس زبان و کشور پرسشنامه به پلتفرم‌های منطقه‌ای گسترش می‌دهد. فایل‌های `evidence-brief.json` و `research-result.md` همراه با سوالات پیشنهادی مصاحبه پیگیری تولید می‌شود.
- سهمیه‌های دقیق عددی بر اساس تیپ شخصیتی و بخش‌بندی مخاطبان (`plan_panel_quotas.py`) محاسبه می‌کند، پرسوناها را با فیلدهای `temperament`، `domain_context`، `behavioral_traits` و `answering_guidance` می‌سازد و پاسخ‌ها را با استدلال کیفی، تنوع میان بخش‌ها و قاعده تفاوت بین پاسخ‌دهندگان مجاور `X` و `X-1` تنظیم می‌کند.
- فایل‌های `responses.csv`، `responses.json`، فایل اکسل چندبرگی `survey-output.xlsx`، پروفایل‌های خوانای پرسونا (`.md`، `.txt`، `.docx`، `.pdf`) و گزارش مقایسه A/B (`--compare`) صادر می‌کند.
- از پر کردن زنده فرم از طریق ابزارهای متصل مرورگر یا `fill_google_form.py` (با Playwright اختیاری) پشتیبانی می‌کند. در حالت مرورگر گزارش تایید ماندگار ذخیره می‌شود، هنگام ادامه کار پرسوناهای تاییدشده رد می‌شوند و در صورت وضعیت نامطمئن، CAPTCHA یا صفحه ورود متوقف می‌شود.

## ساختار مخزن

```text
persona-panel-builder/
├── .github/workflows/ci.yml
├── .gitignore
├── README.md
├── docs/
│   ├── README.md
│   ├── architecture-and-workflow/
│   ├── cli-reference/
│   ├── faq-and-ethics/
│   ├── how-to-install/
│   ├── i18n-readme/
│   └── user-guide/
├── examples/
│   └── demo-run/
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
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### نصب دستی
پوشه `skills/persona-panel-builder/` را در مسیر `.agents/skills/` پروژه خود یا پوشه سراسری مهارت‌های عامل هوش مصنوعی کپی کنید (سازگار با Antigravity، Cursor و Claude Code).

## استفاده از اسکریپت‌های کمکی

```bash
# 1. استخراج سوالات از یک Google Form عمومی
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. جمع‌آوری نظرات عمومی و اخبار در evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang en --country US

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

راهنماهای کامل در [docs/README.md](../README.md) (نصب، راهنمای کاربر، معماری، فلگ‌های CLI و عیب‌یابی) قرار دارند. نمونه خروجی‌ها در [examples/demo-run/README.md](../../examples/demo-run/README.md) قابل مشاهده است.

## استفاده اخلاقی و شفاف‌سازی

این مهارت پنل‌های پاسخ‌دهنده مصنوعی بر پایه گفتگوهای عمومی وب تولید می‌کند. از آن برای پیش‌آزمون پرسشنامه، نمونه‌سازی UX و اعتبارسنجی اولیه محصول استفاده کنید. همیشه فایل‌های خروجی را به‌عنوان پاسخ‌دهنده مصنوعی برچسب‌گذاری کنید، از دور زدن CAPTCHA یا صفحات ورود خودداری کنید و داده‌های مصنوعی را به‌جای پاسخ واقعی انسان در پژوهش‌های دانشگاهی، بالینی یا تحت نظارت کمیته اخلاق ارسال نکنید.