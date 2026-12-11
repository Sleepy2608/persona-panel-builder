[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` 是一个 Agent Skill（`SKILL.md`），用于基于真实公开讨论构建受访者画像（Persona）、生成问卷回答，并导出 CSV、JSON、Excel 或画像文档。在用户要求时，也可以通过浏览器逐一自动填写公开的 Google Forms。

## 主要功能

- 使用 `parse_google_form.py` 解析公开的 Google Forms，保留所有分页以及网格题每一行的 entry ID，或将网页表单整理为 `survey-schema.json`。
- 通过 `fetch_social_pulse.py` 从 Reddit、YouTube、新闻、Hacker News 和网页收集真实评价、吐槽与情感倾向，并按问卷语言和地区扩展至本地社区平台，输出 `evidence-brief.json` 和包含追问建议的 `research-result.md`。
- 使用 `plan_panel_quotas.py` 计算精确的性格与细分人群整数配额，生成包含 `temperament`、`domain_context`、`behavioral_traits` 和 `answering_guidance` 的画像，并通过定性理由校准、跨章节区分以及相邻受访者 `X` 与 `X-1` 差异化规则避免回答雷同。
- 导出 `responses.csv`、`responses.json`、多工作表 `survey-output.xlsx`、可读画像文档（`.md`、`.txt`、`.docx`、`.pdf`）以及 A/B 对比报告（`--compare`）。
- 支持通过已连接的浏览器工具或 `fill_google_form.py`（可选 Playwright）进行在线填表。浏览器模式会持久化保存提交确认日志，断点续跑时自动跳过已确认画像，并在提交状态不明确、出现 CAPTCHA 或登录墙时立即停止。

## 仓库结构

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

## 安装方式

### 使用 Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### 手动安装
将 `skills/persona-panel-builder/` 复制到项目的 `.agents/skills/` 目录或全局 Agent Skills 目录（兼容 Antigravity、Cursor 和 Claude Code）。

## 辅助脚本用法

```bash
# 1. 从公开的 Google Form 提取题目
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. 抓取公开社交评论与新闻到 evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang zh --country CN

#    或从公开网页提取结构化 HTML 表格（如维基百科/统计数据）
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. 校验生成的画像多样性与回答差异度
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. 导出 CSV、JSON 以及可选的 Excel 工作簿（.xlsx 需安装 openpyxl）
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## 运行测试

```bash
python -m unittest discover -s tests -v
```

可选的浏览器回归测试仅针对本地模拟表单运行，不会向真实的 Google Form 发送任何提交：

```bash
python -m pip install playwright
python -m playwright install chromium
# 在终端中设置 PERSONA_BROWSER_TESTS=1 和 PERSONA_BROWSER_CHANNEL=chromium。
python -m unittest discover -s tests -p test_form_filling.py -v
```

查看 [CLI 参考文档](../cli-reference/validation-and-export.md#3-fill_google_formpy) 了解 Playwright 填表脚本，查看 [浏览器恢复指南](../../skills/persona-panel-builder/references/browser-form-filling.md) 了解 Windows 启动故障、Unicode 按钮标签及断点续跑规则。

## 文档索引

完整文档位于 [docs/README.md](../README.md)（安装、使用、架构、CLI 参数与故障排查）。示例输出可查看 [examples/demo-run/README.md](../../examples/demo-run/README.md)。

## 伦理规范与披露说明

本技能基于公开网络讨论生成合成受访者样本，适用于问卷预测试、UX 原型验证和早期产品概念调研。请始终将导出文件标注为合成受访者数据，不得绕过 CAPTCHA 或登录限制，也不得将合成数据冒充真实人工受访数据用于学术论文、临床研究或受伦理委员会监管的正式提交。