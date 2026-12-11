[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` เป็น Agent Skill (`SKILL.md`) สำหรับสร้างกลุ่มตัวแทนผู้ตอบแบบสอบถาม (Persona) จากบทสนทนาสาธารณะจริงบนอินเทอร์เน็ต สังเคราะห์คำตอบแบบสอบถาม และส่งออกไฟล์ CSV, JSON, Excel หรือเอกสารโปรไฟล์ Persona เมื่อผู้ใช้ร้องขอ ยังสามารถกรอกแบบฟอร์ม Google Forms สาธารณะทีละคนผ่านเบราว์เซอร์ได้ด้วย

## ความสามารถหลัก

- อ่านแบบฟอร์ม Google Forms สาธารณะด้วย `parse_google_form.py` โดยเก็บทุกส่วนและ entry ID ของทุกแถวในคำถามแบบตาราง (grid) หรือตรวจสอบเว็บฟอร์มเพื่อแปลงเป็น `survey-schema.json`
- รวบรวมรีวิว ข้อร้องเรียน และความรู้สึกของผู้ใช้จริงจาก Reddit, YouTube, ข่าว, Hacker News และหน้าเว็บ (`fetch_social_pulse.py`) จากนั้นขยายไปยังแพลตฟอร์มท้องถิ่นตามภาษาและประเทศของแบบสอบถาม พร้อมส่งออก `evidence-brief.json` และ `research-result.md` ที่มีคำถามสัมภาษณ์เพิ่มเติมแนะนำ
- คำนวณโควตาจำนวนเต็มตามบุคลิกและกลุ่มเป้าหมาย (`plan_panel_quotas.py`) สร้าง Persona ที่มี `temperament`, `domain_context`, `behavioral_traits` และ `answering_guidance` พร้อมปรับเทียบคำตอบด้วยเหตุผลเชิงคุณภาพ ความแตกต่างระหว่างส่วน และกฎไม่ให้ผู้ตอบติดกัน `X` กับ `X-1` ตอบซ้ำกัน
- ส่งออก `responses.csv`, `responses.json`, ไฟล์ Excel หลายชีต `survey-output.xlsx`, โปรไฟล์ Persona ที่อ่านง่าย (`.md`, `.txt`, `.docx`, `.pdf`) และรายงานเปรียบเทียบ A/B (`--compare`)
- รองรับการกรอกฟอร์มจริงผ่านเครื่องมือเบราว์เซอร์ที่เชื่อมต่อหรือ `fill_google_form.py` (Playwright เสริม) โดยเก็บบันทึกยืนยันการส่งแบบถาวร ข้าม Persona ที่ส่งสำเร็จแล้วเมื่อรันต่อ และหยุดทันทีเมื่อพบสถานะไม่แน่นอน CAPTCHA หรือหน้าล็อกอิน

## โครงสร้างรีโพซิทอรี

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

## การติดตั้ง

### ผ่าน Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### ติดตั้งด้วยตนเอง
คัดลอกโฟลเดอร์ `skills/persona-panel-builder/` ไปไว้ใน `.agents/skills/` ของโปรเจกต์ หรือโฟลเดอร์ skills ส่วนกลางของ AI Agent (รองรับ Antigravity, Cursor และ Claude Code)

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

คู่มือฉบับเต็มอยู่ที่ [docs/README.md](../README.md) (การติดตั้ง การใช้งาน สถาปัตยกรรม พารามิเตอร์ CLI และการแก้ปัญหา) และดูตัวอย่างไฟล์ผลลัพธ์ได้ที่ [examples/demo-run/README.md](../../examples/demo-run/README.md)

## จริยธรรมการใช้งานและการเปิดเผยข้อมูล

สกิลนี้สร้างกลุ่มผู้ตอบแบบสอบถามสังเคราะห์โดยอ้างอิงจากบทสนทนาสาธารณะบนเว็บ เหมาะสำหรับการทดสอบแบบสอบถามเบื้องต้น การทำต้นแบบ UX และการตรวจสอบแนวคิดผลิตภัณฑ์ระยะแรก ควรระบุในไฟล์ที่ส่งออกเสมอว่าเป็นข้อมูลผู้ตอบแบบสังเคราะห์ ห้ามหลีกเลี่ยง CAPTCHA หรือหน้าล็อกอิน และห้ามนำข้อมูลสังเคราะห์ไปใช้แทนคำตอบจากมนุษย์จริงในงานวิจัยวิชาการ การแพทย์ หรือโครงการที่อยู่ภายใต้คณะกรรมการจริยธรรม