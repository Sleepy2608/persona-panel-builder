[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` là một Agent Skill (`SKILL.md`) giúp xây dựng hồ sơ người trả lời khảo sát (persona) dựa trên thảo luận công khai thực tế trên mạng, tổng hợp câu trả lời và xuất file CSV, JSON, Excel hoặc hồ sơ persona. Khi được yêu cầu, skill cũng có thể tự động điền Google Form công khai lần lượt từng persona qua trình duyệt.

## Tính năng chính

- Đọc Google Form công khai bằng `parse_google_form.py`, giữ đầy đủ mọi phần và `entry_id` của từng hàng trong câu hỏi dạng lưới (grid), hoặc đọc trực tiếp web form sang `survey-schema.json`.
- Thu thập đánh giá, phàn nàn và sắc thái người dùng thật từ Reddit, YouTube, tin tức, Hacker News và trang web (`fetch_social_pulse.py`), sau đó mở rộng sang nền tảng địa phương theo ngôn ngữ và quốc gia của khảo sát. Xuất `evidence-brief.json` và `research-result.md` kèm câu hỏi phỏng vấn gợi ý.
- Tính toán quota nguyên theo tính cách và phân khúc (`plan_panel_quotas.py`), xây dựng persona gồm `temperament`, `domain_context`, `behavioral_traits`, `answering_guidance`, đồng thời hiệu chuẩn câu trả lời bằng lý do định tính, phân hóa giữa các phần và quy tắc khác biệt liền kề `X` vs `X-1`.
- Xuất `responses.csv`, `responses.json`, file Excel nhiều sheet `survey-output.xlsx`, hồ sơ persona dễ đọc (`.md`, `.txt`, `.docx`, `.pdf`) và báo cáo so sánh A/B (`--compare`).
- Hỗ trợ điền form trực tiếp qua công cụ trình duyệt tích hợp hoặc `fill_google_form.py` (Playwright tùy chọn). Chế độ trình duyệt lưu sổ nhật ký xác nhận bền vững, bỏ qua các persona đã gửi thành công khi chạy tiếp, và dừng ngay khi gặp trạng thái chưa chắc chắn, CAPTCHA hoặc tường đăng nhập.

## Cấu trúc thư mục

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

## Cài đặt

### Qua Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Cài đặt thủ công
Copy thư mục `skills/persona-panel-builder/` vào `.agents/skills/` trong dự án của bạn hoặc thư mục skill toàn cục của AI Agent (hỗ trợ Antigravity, Cursor và Claude Code).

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

Toàn bộ hướng dẫn nằm trong [docs/README.md](../README.md) (cài đặt, sử dụng, kiến trúc, tham số CLI và xử lý lỗi). Xem ví dụ đầu ra mẫu tại [examples/demo-run/README.md](../../examples/demo-run/README.md).

## Đạo đức sử dụng và công bố dữ liệu

Skill này tạo ra tập người trả lời tổng hợp dựa trên thảo luận công khai trên mạng. Hãy dùng cho mục đích kiểm thử trước bộ câu hỏi, thử nghiệm UX và kiểm chứng ý tưởng sản phẩm ban đầu. Luôn ghi rõ file xuất ra là dữ liệu người trả lời tổng hợp, không vượt qua CAPTCHA hay màn hình đăng nhập, và không nộp dữ liệu tổng hợp làm dữ liệu người thật trong nghiên cứu học thuật, lâm sàng hoặc nghiên cứu chịu sự quản lý của hội đồng đạo đức.