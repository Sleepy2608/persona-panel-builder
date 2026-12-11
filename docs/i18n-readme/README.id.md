[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` adalah sebuah Agent Skill (`SKILL.md`) untuk membangun persona responden berdasarkan diskusi publik nyata, menghasilkan jawaban survei, dan mengekspor file CSV, JSON, Excel, atau dokumen profil persona. Jika diminta, skill ini juga dapat mengisi Google Forms publik satu persona demi satu persona melalui browser.

## Apa yang dilakukan

- Membaca Google Forms publik dengan `parse_google_form.py`, mempertahankan semua bagian dan entry ID setiap baris pertanyaan grid, atau memeriksa web form menjadi `survey-schema.json`.
- Mengumpulkan ulasan nyata, keluhan, dan sentimen dari Reddit, YouTube, berita, Hacker News, dan halaman web (`fetch_social_pulse.py`), lalu memperluas ke platform regional sesuai bahasa dan negara survei. Menghasilkan `evidence-brief.json` dan `research-result.md` beserta rekomendasi pertanyaan wawancara lanjutan.
- Menghitung kuota bilangan bulat untuk temperamen dan segmen (`plan_panel_quotas.py`), membangun persona dengan `temperament`, `domain_context`, `behavioral_traits`, dan `answering_guidance`, serta mengkalibrasi jawaban dengan alasan kualitatif, variasi antarbagian, dan diferensiasi `X` vs `X-1`.
- Mengekspor `responses.csv`, `responses.json`, buku kerja Excel multi-sheet `survey-output.xlsx`, profil persona yang mudah dibaca (`.md`, `.txt`, `.docx`, `.pdf`), dan laporan perbandingan A/B (`--compare`).
- Mendukung pengisian formulir langsung melalui alat browser terhubung atau `fill_google_form.py` (Playwright opsional). Mode browser menyimpan log konfirmasi yang tahan lama, melewati persona yang sudah terkonfirmasi saat dilanjutkan, dan berhenti jika terjadi pengiriman yang tidak pasti, CAPTCHA, atau dinding login.

## Struktur repositori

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

## Instalasi

### Melalui Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Pengaturan manual
Salin folder `skills/persona-panel-builder/` ke folder `.agents/skills/` proyek Anda atau direktori skill global agen (berjalan di Antigravity, Cursor, dan Claude Code).

## Skrip pembantu

```bash
# 1. Ekstrak pertanyaan dari Google Form publik
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. Ambil ulasan sosial publik dan berita ke evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang id --country ID

#    Atau ekstrak tabel HTML terstruktur (mis. Wikipedia/statistik) dari URL publik
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. Validasi keragaman panel persona dan variasi jawaban
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. Ekspor CSV, JSON, dan buku kerja Excel opsional (memerlukan openpyxl untuk .xlsx)
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## Menjalankan pengujian

```bash
python -m unittest discover -s tests -v
```

Pengujian regresi browser opsional berjalan pada formulir lokal dan tidak pernah mengirim ke Google Form sungguhan:

```bash
python -m pip install playwright
python -m playwright install chromium
# Atur PERSONA_BROWSER_TESTS=1 dan PERSONA_BROWSER_CHANNEL=chromium di shell Anda.
python -m unittest discover -s tests -p test_form_filling.py -v
```

Baca [referensi CLI](../cli-reference/validation-and-export.md#3-fill_google_formpy) untuk skrip Playwright dan [panduan pemulihan browser](../../skills/persona-panel-builder/references/browser-form-filling.md) untuk error startup Windows, label Unicode, serta aturan resume.

## Dokumentasi

Panduan lengkap tersedia di [docs/README.md](../README.md) (instalasi, penggunaan, arsitektur, flag CLI, dan pemecahan masalah). Contoh hasil keluaran tersedia di [examples/demo-run/README.md](../../examples/demo-run/README.md).

## Penggunaan etis dan pengungkapan

Skill ini menghasilkan panel responden sintetis yang berakar pada diskusi web publik. Gunakan untuk pra-pengujian kuesioner, pembuatan prototipe UX, dan validasi produk awal. Selalu beri label pada file ekspor sebagai responden sintetis, jangan melewati CAPTCHA atau dinding login, dan jangan menyerahkan data sintetis sebagai jawaban manusia dalam studi akademis, klinis, atau yang diatur komite etik.