<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

Bangun persona responden berdasarkan diskusi publik nyata, sintesis data survei tanpa pengulangan, dan ekspor CSV, JSON, Excel, atau profil persona.

Berjalan di Antigravity, Cursor, dan Claude Code (`SKILL.md`), dengan opsi pengisian Google Forms berurutan melalui otomatisasi browser.

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[Instalasi](#instalasi) • [Prompt Cepat](#prompt-cepat) • [Sumber yang Didukung](#sumber-yang-didukung) • [Dokumentasi](../README.md) • [Contoh Keluaran](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## Apa yang dilakukan skill ini?

- Memindai setiap halaman, bagian, dan baris grid pada Google Form sebelum membuat jawaban apa pun.
- Mengumpulkan ulasan, keluhan, dan opini pengguna dari Reddit, YouTube, berita, serta platform lokal sesuai bahasa target, lengkap dengan tautan sumber.
- Membangun profil responden dengan sikap dan kebiasaan yang berbeda agar penilaian tidak seragam.
- Menyimpan jawaban dan hasil riset ke CSV, JSON, Excel multi-sheet, profil persona yang mudah dibaca (`.md`, `.txt`, `.docx`, `.pdf`), dan laporan perbandingan A/B.
- Mengisi dan mengirim Google Forms publik satu persona per tab di browser jika diminta, menyimpan log lanjut, serta berhenti saat muncul CAPTCHA atau halaman login.

## Struktur repositori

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

## Instalasi

### Melalui Skills CLI
Pasang secara global untuk semua agen yang didukung (Antigravity, Cursor, Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf):
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

Hapus `--global` jika hanya ingin memasang di proyek saat ini:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Pengaturan manual
Salin folder `skills/persona-panel-builder/` ke folder `.agents/skills/` proyek Anda atau direktori skill global agen (`~/.gemini/config/skills/persona-panel-builder/` untuk Antigravity, `~/.claude/skills/persona-panel-builder/` untuk Claude Code).

## Prompt cepat

Tempel salah satu contoh berikut ke Antigravity, Cursor, atau Claude Code setelah memasang skill:

Riset dan ekspor Excel:
> Gunakan `persona-panel-builder` pada `<GOOGLE_FORM_URL>`. Riset ulasan pengguna asli, bangun `20` persona berbasis bukti, dan ekspor `survey-output.xlsx` beserta `personas-profile.md`.

Pengisian formulir langsung berurutan (Mode B):
> Gunakan `persona-panel-builder` pada `<GOOGLE_FORM_URL>`. Pindai semua pertanyaan terlebih dahulu, konfirmasi profil target dengan saya, lalu isi dan kirim untuk `10` persona satu tab demi satu tab.

Uji harga A/B:
> Gunakan `persona-panel-builder` pada daftar pertanyaan survei ini untuk membandingkan Bulanan $19 vs. Tahunan $12/bln pada `15` persona berbasis riset dan buat `comparison-report.md`.

## Sumber yang didukung

| Sumber / Mode | Tingkat | Apa yang disediakan | Persyaratan |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | Utas pencarian publik dan komentar teratas | Tidak ada (Python stdlib) |
| **YouTube** | `default` | Pencarian video publik dan transkrip teks | Tidak ada (Python stdlib) |
| **Google News RSS** | `default` | Berita terlokalisasi berdasarkan `--lang` dan `--country` | Tidak ada (Python stdlib) |
| **Hacker News & Web URLs** | `default` | Diskusi teknologi, teks halaman, dan tabel HTML (`--extract-tables`) | Tidak ada (Python stdlib) |
| **Facebook, Threads, Instagram, X** | `locale` | Sentimen media sosial via `search_web` dan fallback browser | Alat web/browser host |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | Diskusi teknologi, konsumen, dan wisata Vietnam | Alat web/browser host |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | Ulasan gaya hidup, produk, dan teknologi berbahasa Mandarin | Alat web/browser host |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | Peringkat produk, tanya jawab, dan ulasan Jepang | Alat web/browser host |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | Forum konsumen dan ulasan F&B Thailand serta Indonesia | Alat web/browser host |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | Diskusi teknologi dan konsumen Rusia serta Persia | Alat web/browser host |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | Ulasan konsumen Portugis, Spanyol, dan Prancis | Alat web/browser host |
| **Google Forms (Mode B)** | `optional` | Pengisian formulir langsung 1-per-1 dengan log lanjut | Antigravity Browser atau Playwright |

> Secara default, skill ini menjawab dalam bahasa pertanyaan Anda dan hanya mencari pada sumber `default` ditambah baris `locale` yang sesuai. Pencarian luas lintas aplikasi lain di tabel ini berjalan hanya ketika Anda secara eksplisit meminta pencarian di banyak platform.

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

Panduan lengkap tersedia di [docs/README.md](../README.md) (instalasi, penggunaan, arsitektur, flag CLI, dan pemecahan masalah). Contoh hasil keluaran tersedia di [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md).

## Video demo & lokasi penyimpanan (`demo-videos-readme`)

Lihat versi asli bahasa Inggris di [examples/demo-videos/README.md](../../examples/demo-videos/README.md).

### Video demo

> [!TIP]
> Video panduan lengkap cara kerja skill ini tersedia di folder yang sama: [`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4).

### Tautan yang diuji

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> Gunakan formulir ini hanya untuk demonstrasi video; jangan kirimkan data survei nyata.

### Contoh prompt

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> Gunakan perintah garis miring (`/`) agar agen menemukan skill secara langsung, dan ganti `{survey link}` dengan URL formulir target Anda (Google Forms, Typeform, dll.).

### Di mana output video disimpan?

#### 1. Video yang direkam oleh `persona-panel-builder` (`fill_google_form.py`)

Rekaman disimpan di bawah direktori tempat Anda menjalankan perintah:

- Saat workspace terbuka: `<project-root>/outputs/videos/<run-name>/` (dengan log pembersihan di `<project-root>/outputs/videos/README.md`)
- Tanpa workspace terbuka (direktori scratch Antigravity):
  - Windows: `C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux: `~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

Berikan `--video-dir <path>` untuk menyimpan di tempat lain, atau `--record-video false` untuk hanya menyimpan tangkapan layar PNG di bawah `outputs/screenshots/<run-name>/`.

#### 2. Lokasi perekaman layar bawaan (OS dan alat umum)

| Alat | Lokasi bawaan |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/` (atau `~/Movies/`) |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## Penggunaan etis dan pengungkapan

Skill ini menghasilkan panel responden sintetis yang berakar pada diskusi web publik. Gunakan untuk pra-pengujian kuesioner, pembuatan prototipe UX, dan validasi produk awal. Selalu beri label pada file ekspor sebagai responden sintetis, jangan melewati CAPTCHA atau dinding login, dan jangan menyerahkan data sintetis sebagai jawaban manusia dalam studi akademis, klinis, atau yang diatur komite etik.

## Lisensi

Proyek ini dirilis di bawah lisensi MIT. Lihat [LICENSE](../../LICENSE) untuk detailnya.