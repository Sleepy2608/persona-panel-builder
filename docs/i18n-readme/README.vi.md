<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

Xây dựng hồ sơ người trả lời khảo sát dựa trên thảo luận công khai thực tế, tổng hợp dữ liệu khảo sát không lặp lại và xuất CSV, JSON, Excel hoặc hồ sơ persona.

Hoạt động với Antigravity, Cursor và Claude Code (`SKILL.md`), hỗ trợ tùy chọn tự động điền Google Form lần lượt qua trình duyệt.

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[Cài đặt](#cài-đặt) • [Prompt nhanh](#prompt-nhanh) • [Nguồn dữ liệu hỗ trợ](#nguồn-dữ-liệu-hỗ-trợ) • [Tài liệu](../README.md) • [Đầu ra mẫu](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## Skill này làm gì?

- Quét hết mọi trang, phần và câu hỏi dạng bảng của Google Form trước khi tạo câu trả lời.
- Thu thập đánh giá, phàn nàn và sắc thái người dùng từ Reddit, YouTube, tin tức và nền tảng bản địa theo đúng ngôn ngữ, kèm link nguồn đối chiếu.
- Xây dựng nhiều hồ sơ người trả lời với tính cách và thói quen khác nhau để tránh lặp lại cùng một mức điểm.
- Lưu câu trả lời và nguồn nghiên cứu ra CSV, JSON, Excel nhiều sheet, hồ sơ persona dễ đọc (`.md`, `.txt`, `.docx`, `.pdf`) và báo cáo so sánh A/B.
- Tự động điền và gửi Google Form công khai lần lượt từng người trên trình duyệt khi được yêu cầu, có log chạy tiếp và dừng khi gặp CAPTCHA hoặc màn hình đăng nhập.

## Cấu trúc thư mục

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

## Cài đặt

### Qua Skills CLI
Cài đặt toàn cục cho tất cả agent được hỗ trợ (Antigravity, Cursor, Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf):
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

Bỏ `--global` nếu chỉ muốn cài cho dự án hiện tại:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Cài đặt thủ công
Copy `skills/persona-panel-builder/` vào `.agents/skills/` trong dự án của bạn hoặc thư mục skill toàn cục của agent (`~/.gemini/config/skills/persona-panel-builder/` cho Antigravity, `~/.claude/skills/persona-panel-builder/` cho Claude Code).

## Prompt nhanh

Dán trực tiếp một trong các mẫu sau vào Antigravity, Cursor hoặc Claude Code sau khi cài skill:

Nghiên cứu và xuất Excel:
> Dùng `persona-panel-builder` cho `<GOOGLE_FORM_URL>`. Tìm đánh giá người dùng thật trên mạng, tạo `20` persona có dẫn chứng và xuất `survey-output.xlsx` kèm `personas-profile.md`.

Điền form trực tiếp từng người (Mode B):
> Dùng `persona-panel-builder` cho `<GOOGLE_FORM_URL>`. Quét toàn bộ câu hỏi trước, xác nhận chân dung đối tượng với tôi, rồi điền và gửi lần lượt từng tab cho `10` persona.

Thử nghiệm giá A/B:
> Dùng `persona-panel-builder` với bộ câu hỏi này để so sánh gói tháng $19 với gói năm $12/tháng trên `15` persona thực tế và xuất `comparison-report.md`.

## Nguồn dữ liệu hỗ trợ

| Nguồn / Chế độ | Nhóm | Nội dung thu thập | Yêu cầu |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | Bài thảo luận công khai và bình luận nổi bật | Không cần gì thêm (Python stdlib) |
| **YouTube** | `default` | Tìm kiếm video công khai và phụ đề (transcript) | Không cần gì thêm (Python stdlib) |
| **Google News RSS** | `default` | Tin tức theo khu vực qua `--lang` và `--country` | Không cần gì thêm (Python stdlib) |
| **Hacker News & Web URLs** | `default` | Thảo luận công nghệ, nội dung web và bảng HTML (`--extract-tables`) | Không cần gì thêm (Python stdlib) |
| **Facebook, Threads, Instagram, X** | `locale` | Sắc thái mạng xã hội qua `search_web` và trình duyệt | Công cụ web/trình duyệt của agent |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | Thảo luận công nghệ, tiêu dùng và du lịch tại Việt Nam | Công cụ web/trình duyệt của agent |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | Đánh giá sản phẩm, đời sống và công nghệ tiếng Trung | Công cụ web/trình duyệt của agent |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | Đánh giá sản phẩm, hỏi đáp và review tiếng Nhật | Công cụ web/trình duyệt của agent |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | Diễn đàn tiêu dùng và đánh giá F&B Thái Lan, Indonesia | Công cụ web/trình duyệt của agent |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | Thảo luận công nghệ và tiêu dùng tiếng Nga, Ba Tư | Công cụ web/trình duyệt của agent |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | Đánh giá người tiêu dùng tiếng Bồ Đào Nha, Tây Ban Nha, Pháp | Công cụ web/trình duyệt của agent |
| **Google Forms (Mode B)** | `optional` | Điền và gửi form trực tiếp lần lượt 1-1 có nhật ký chạy tiếp | Trình duyệt Antigravity hoặc Playwright |

> Mặc định, skill sẽ trả lời bằng đúng ngôn ngữ bạn đặt câu hỏi và chỉ tìm kiếm trên nhóm `default` cùng dòng `locale` tương ứng. Việc quét mở rộng sang nhiều nền tảng/ứng dụng khác trong bảng này chỉ chạy khi bạn yêu cầu rõ ràng.

## Sử dụng các script hỗ trợ

```bash
# 1. Trích xuất câu hỏi từ Google Form công khai
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. Thu thập đánh giá và tin tức công khai sang evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang vi --country VN

#    Hoặc trích xuất bảng HTML (ví dụ bảng Wikipedia/thống kê) từ URL công khai
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. Kiểm tra độ đa dạng persona và độ phân tán câu trả lời
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. Xuất CSV, JSON và file Excel tùy chọn (cần openpyxl cho .xlsx)
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## Chạy kiểm thử

```bash
python -m unittest discover -s tests -v
```

Bài test hồi quy trình duyệt tùy chọn chạy trên form giả lập cục bộ và không gửi dữ liệu lên Google Form thật:

```bash
python -m pip install playwright
python -m playwright install chromium
# Đặt PERSONA_BROWSER_TESTS=1 và PERSONA_BROWSER_CHANNEL=chromium trong shell.
python -m unittest discover -s tests -p test_form_filling.py -v
```

Xem [tài liệu CLI](../cli-reference/validation-and-export.md#3-fill_google_formpy) cho script Playwright và [hướng dẫn xử lý lỗi trình duyệt](../../skills/persona-panel-builder/references/browser-form-filling.md) cho lỗi khởi động Windows, nhãn Unicode và quy tắc chạy tiếp.

## Tài liệu chi tiết

Toàn bộ hướng dẫn nằm trong [docs/README.md](../README.md) (cài đặt, sử dụng, kiến trúc, tham số CLI và xử lý lỗi). Xem ví dụ đầu ra mẫu tại [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md).

## Video demo & đường dẫn lưu trữ (`demo-videos-readme`)

Xem bản gốc tiếng Anh tại [examples/demo-videos/README.md](../../examples/demo-videos/README.md).

### Video demo

> [!TIP]
> Đã có sẵn video hướng dẫn đầy đủ quy trình chạy skill trong thư mục này: [`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4).

### Liên kết đã kiểm thử

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> Chỉ sử dụng biểu mẫu này cho mục đích quay video minh họa; không gửi dữ liệu khảo sát thật.

### Prompt mẫu

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> Sử dụng slash command để agent tìm thấy skill trực tiếp, và thay `{survey link}` bằng URL biểu mẫu mục tiêu của bạn (Google Forms, Typeform, v.v.).

### Video đầu ra được lưu ở đâu?

#### 1. Video do `persona-panel-builder` quay (`fill_google_form.py`)

Các bản ghi được lưu trong thư mục nơi bạn chạy lệnh:

- Khi đang mở workspace: `<project-root>/outputs/videos/<run-name>/` (kèm nhật ký dọn dẹp tại `<project-root>/outputs/videos/README.md`)
- Khi không mở workspace (thư mục scratch của Antigravity):
  - Windows: `C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux: `~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

Truyền `--video-dir <path>` để lưu sang vị trí khác, hoặc `--record-video false` để chỉ lưu ảnh chụp màn hình PNG trong `outputs/screenshots/<run-name>/`.

#### 2. Đường dẫn quay màn hình mặc định (hệ điều hành và công cụ phổ biến)

| Công cụ | Đường dẫn mặc định |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/` (hoặc `~/Movies/`) |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## Đạo đức sử dụng và công bố dữ liệu

Skill này tạo ra tập người trả lời tổng hợp dựa trên thảo luận công khai trên mạng. Hãy dùng cho mục đích kiểm thử trước bộ câu hỏi, thử nghiệm UX và kiểm chứng ý tưởng sản phẩm ban đầu. Luôn ghi rõ file xuất ra là dữ liệu người trả lời tổng hợp, không vượt qua CAPTCHA hay màn hình đăng nhập, và không nộp dữ liệu tổng hợp làm dữ liệu người thật trong nghiên cứu học thuật, lâm sàng hoặc nghiên cứu chịu sự quản lý của hội đồng đạo đức.

## Giấy phép

Dự án này được phát hành theo giấy phép MIT. Xem chi tiết tại [LICENSE](../../LICENSE).