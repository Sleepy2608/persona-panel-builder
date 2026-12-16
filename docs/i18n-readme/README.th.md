<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

สร้างกลุ่มตัวแทนผู้ตอบแบบสอบถามจากบทสนทนาสาธารณะจริง สังเคราะห์ข้อมูลแบบสอบถามที่ไม่ซ้ำซาก และส่งออก CSV, JSON, Excel หรือโปรไฟล์ Persona

ใช้งานได้กับ Antigravity, Cursor และ Claude Code (`SKILL.md`) พร้อมตัวเลือกกรอก Google Forms ทีละคนผ่านระบบอัตโนมัติของเบราว์เซอร์

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[การติดตั้ง](#การติดตั้ง) • [พรอมต์ด่วน](#พรอมต์ด่วน) • [แหล่งข้อมูลที่รองรับ](#แหล่งข้อมูลที่รองรับ) • [เอกสารประกอบ](../README.md) • [ตัวอย่างผลลัพธ์](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## สกิลนี้ทำอะไรได้บ้าง?

- สแกนทุกหน้า ทุกส่วน และทุกแถวของคำถามแบบตารางใน Google Form ก่อนเริ่มสร้างคำตอบ
- รวบรวมรีวิว ข้อร้องเรียน และความคิดเห็นจาก Reddit, YouTube, ข่าว และแพลตฟอร์มท้องถิ่นตามภาษาที่ต้องการ พร้อมแนบลิงก์อ้างอิง
- สร้างโปรไฟล์ผู้ตอบที่มีมุมมองและพฤติกรรมต่างกัน เพื่อไม่ให้คะแนนซ้ำหรือกระจุกตัว
- บันทึกคำตอบและผลวิจัยเป็น CSV, JSON, Excel หลายชีต, เอกสารโปรไฟล์ Persona (`.md`, `.txt`, `.docx`, `.pdf`) และรายงานเปรียบเทียบ A/B
- กรอกและส่ง Google Form สาธารณะทีละคนผ่านเบราว์เซอร์เมื่อมีการร้องขอ พร้อมบันทึกสำหรับรันต่อและหยุดทันทีเมื่อพบ CAPTCHA หรือหน้าล็อกอิน

## โครงสร้างรีโพซิทอรี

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

## การติดตั้ง

### ผ่าน Skills CLI
ติดตั้งแบบ global สำหรับทุกเอเจนต์ที่รองรับ (Antigravity, Cursor, Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf):
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

หากต้องการติดตั้งเฉพาะในโปรเจกต์ปัจจุบัน ให้ตัด `--global` ออก:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### ติดตั้งด้วยตนเอง
คัดลอกโฟลเดอร์ `skills/persona-panel-builder/` ไปไว้ใน `.agents/skills/` ของโปรเจกต์ หรือโฟลเดอร์ skills ส่วนกลางของเอเจนต์ (`~/.gemini/config/skills/persona-panel-builder/` สำหรับ Antigravity, `~/.claude/skills/persona-panel-builder/` สำหรับ Claude Code)

## พรอมต์ด่วน

วางคำสั่งใดคำสั่งหนึ่งด้านล่างลงใน Antigravity, Cursor หรือ Claude Code หลังติดตั้งสกิลแล้ว:

ค้นคว้าข้อมูลและส่งออก Excel:
> ใช้ `persona-panel-builder` กับ `<GOOGLE_FORM_URL>` ค้นหารีวิวจากผู้ใช้จริง สร้าง `20` Persona ที่มีแหล่งอ้างอิง และส่งออก `survey-output.xlsx` พร้อม `personas-profile.md`

กรอกฟอร์มจริงทีละคน (Mode B):
> ใช้ `persona-panel-builder` กับ `<GOOGLE_FORM_URL>` สแกนคำถามทั้งหมดก่อน ยืนยันกลุ่มเป้าหมายกับฉัน แล้วค่อยกรอกและส่งให้ครบ `10` Persona ทีละแท็บ

ทดสอบราคาแบบ A/B:
> ใช้ `persona-panel-builder` กับชุดคำถามนี้เพื่อเปรียบเทียบแพ็กเกจรายเดือน $19 กับรายปี $12/เดือน บน `15` Persona ที่มีข้อมูลจริงรองรับ และสร้าง `comparison-report.md`

## แหล่งข้อมูลที่รองรับ

| แหล่งข้อมูล / โหมด | ระดับ | ข้อมูลที่ได้ | ข้อกำหนด |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | กระทู้สาธารณะและความคิดเห็นยอดนิยม | ไม่ต้องติดตั้งเพิ่ม (Python stdlib) |
| **YouTube** | `default` | การค้นหาวิดีโอสาธารณะและคำบรรยาย (transcript) | ไม่ต้องติดตั้งเพิ่ม (Python stdlib) |
| **Google News RSS** | `default` | ข่าวตามภาษาและประเทศผ่าน `--lang` และ `--country` | ไม่ต้องติดตั้งเพิ่ม (Python stdlib) |
| **Hacker News & Web URLs** | `default` | บทสนทนาเทคโนโลยี ข้อความหน้าเว็บ และตาราง HTML (`--extract-tables`) | ไม่ต้องติดตั้งเพิ่ม (Python stdlib) |
| **Facebook, Threads, Instagram, X** | `locale` | ความเห็นโซเชียลผ่าน `search_web` และเบราว์เซอร์สำรอง | เครื่องมือเว็บ/เบราว์เซอร์ของโฮสต์ |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | บทสนทนาเทคโนโลยี สินค้า และการท่องเที่ยวของเวียดนาม | เครื่องมือเว็บ/เบราว์เซอร์ของโฮสต์ |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | รีวิวสินค้า ไลฟ์สไตล์ และเทคโนโลยีภาษาจีน | เครื่องมือเว็บ/เบราว์เซอร์ของโฮสต์ |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | คะแนนสินค้า ถามตอบ และรีวิวภาษาญี่ปุ่น | เครื่องมือเว็บ/เบราว์เซอร์ของโฮสต์ |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | ฟอรัมผู้บริโภคและรีวิวร้านอาหารในไทยและอินโดนีเซีย | เครื่องมือเว็บ/เบราว์เซอร์ของโฮสต์ |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | บทสนทนาเทคโนโลยีและผู้บริโภคภาษารัสเซียและเปอร์เซีย | เครื่องมือเว็บ/เบราว์เซอร์ของโฮสต์ |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | รีวิวผู้บริโภคภาษาโปรตุเกส สเปน และฝรั่งเศส | เครื่องมือเว็บ/เบราว์เซอร์ของโฮสต์ |
| **Google Forms (Mode B)** | `optional` | กรอกฟอร์มทีละคนแบบต่อเนื่องพร้อมบันทึกสำหรับรันต่อ | Antigravity Browser หรือ Playwright |

> โดยค่าเริ่มต้น สกิลจะตอบกลับด้วยภาษาเดียวกับคำถามของคุณ และค้นหาเฉพาะแหล่ง `default` รวมกับแถว `locale` ที่ตรงกันเท่านั้น การกวาดค้นข้ามแพลตฟอร์มอื่นเพิ่มเติมในตารางนี้จะทำงานเฉพาะเมื่อคุณระบุร้องขอโดยตรง

## การใช้งานสคริปต์ช่วยเหลือ

```bash
# 1. ดึงคำถามจาก Google Form สาธารณะ
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. ดึงรีวิวสาธารณะและข่าวลงใน evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang th --country TH

#    หรือดึงตาราง HTML (เช่น Wikipedia หรือสถิติ) จาก URL สาธารณะ
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. ตรวจสอบความหลากหลายของ Persona และการกระจายของคำตอบ
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. ส่งออก CSV, JSON และไฟล์ Excel เสริม (ต้องติดตั้ง openpyxl สำหรับ .xlsx)
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## การรันชุดทดสอบ

```bash
python -m unittest discover -s tests -v
```

ชุดทดสอบเบราว์เซอร์แบบเลือกเปิดจะรันกับฟอร์มจำลองในเครื่องเท่านั้น และไม่ส่งข้อมูลไปยัง Google Form จริง:

```bash
python -m pip install playwright
python -m playwright install chromium
# ตั้งค่า PERSONA_BROWSER_TESTS=1 และ PERSONA_BROWSER_CHANNEL=chromium ใน shell ของคุณ
python -m unittest discover -s tests -p test_form_filling.py -v
```

ดูรายละเอียดตัวช่วย Playwright ที่ [คู่มือ CLI](../cli-reference/validation-and-export.md#3-fill_google_formpy) และดูวิธีแก้ปัญหาการเปิดเบราว์เซอร์บน Windows ป้าย Unicode และกฎการรันต่อที่ [คู่มือกู้คืนเบราว์เซอร์](../../skills/persona-panel-builder/references/browser-form-filling.md)

## เอกสารประกอบ

คู่มือฉบับเต็มอยู่ที่ [docs/README.md](../README.md) (การติดตั้ง การใช้งาน สถาปัตยกรรม พารามิเตอร์ CLI และการแก้ปัญหา) และดูตัวอย่างไฟล์ผลลัพธ์ได้ที่ [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md)

## วิดีโอตัวอย่างและตำแหน่งจัดเก็บ (`demo-videos-readme`)

ดูเอกสารต้นฉบับภาษาอังกฤษได้ที่ [examples/demo-videos/README.md](../../examples/demo-videos/README.md)

### วิดีโอสาธิต

> [!TIP]
> มีวิดีโอสาธิตการทำงานของ skill แบบเต็มรูปแบบอยู่ในโฟลเดอร์เดียวกัน: [`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4)

### ลิงก์ที่ทดสอบแล้ว

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> ใช้แบบฟอร์มนี้สำหรับการสาธิตผ่านวิดีโอเท่านั้น ห้ามส่งข้อมูลแบบสำรวจจริง

### ตัวอย่างพรอมต์

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> ใช้ slash command เพื่อให้เอเจนต์ค้นหา skill ได้โดยตรง และแทนที่ `{survey link}` ด้วย URL แบบฟอร์มเป้าหมายของคุณ (Google Forms, Typeform ฯลฯ)

### วิดีโอเอาต์พุตถูกบันทึกไว้ที่ไหน?

#### 1. วิดีโอที่บันทึกโดย `persona-panel-builder` (`fill_google_form.py`)

ไฟล์บันทึกจะถูกเก็บไว้ภายใต้ไดเรกทอรีที่คุณรันคำสั่ง:

- เมื่อเปิด workspace อยู่: `<project-root>/outputs/videos/<run-name>/` (พร้อมบันทึกการล้างไฟล์ที่ `<project-root>/outputs/videos/README.md`)
- เมื่อไม่ได้เปิด workspace (ไดเรกทอรี scratch ของ Antigravity):
  - Windows: `C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux: `~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

ระบุ `--video-dir <path>` เพื่อบันทึกไปยังตำแหน่งอื่น หรือ `--record-video false` เพื่อบันทึกเฉพาะภาพหน้าจอ PNG ไว้ที่ `outputs/screenshots/<run-name>/`

#### 2. เส้นทางบันทึกหน้าจอเริ่มต้น (ระบบปฏิบัติการและเครื่องมือทั่วไป)

| เครื่องมือ | เส้นทางเริ่มต้น |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/` (หรือ `~/Movies/`) |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## จริยธรรมการใช้งานและการเปิดเผยข้อมูล

สกิลนี้สร้างกลุ่มผู้ตอบแบบสอบถามสังเคราะห์โดยอ้างอิงจากบทสนทนาสาธารณะบนเว็บ เหมาะสำหรับการทดสอบแบบสอบถามเบื้องต้น การทำต้นแบบ UX และการตรวจสอบแนวคิดผลิตภัณฑ์ระยะแรก ควรระบุในไฟล์ที่ส่งออกเสมอว่าเป็นข้อมูลผู้ตอบแบบสังเคราะห์ ห้ามหลีกเลี่ยง CAPTCHA หรือหน้าล็อกอิน และห้ามนำข้อมูลสังเคราะห์ไปใช้แทนคำตอบจากมนุษย์จริงในงานวิจัยวิชาการ การแพทย์ หรือโครงการที่อยู่ภายใต้คณะกรรมการจริยธรรม

## สัญญาอนุญาต

โปรเจกต์นี้เผยแพร่ภายใต้สัญญาอนุญาต MIT ดูรายละเอียดเพิ่มเติมได้ที่ [LICENSE](../../LICENSE)