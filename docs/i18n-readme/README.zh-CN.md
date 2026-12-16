<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

基于真实公开讨论构建受访者画像，生成不雷同的问卷数据，并导出 CSV、JSON、Excel 或画像文档。

兼容 Antigravity、Cursor 与 Claude Code（`SKILL.md`），并支持可选的浏览器逐一自动填写 Google Forms。

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[安装方式](#安装方式) • [快捷提示词](#快捷提示词) • [支持的数据源](#支持的数据源) • [文档索引](../README.md) • [示例输出](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## 它能做什么？

- 在生成任何回答前，先扫描 Google Form 的所有分页、章节与网格题每一行。
- 从 Reddit、YouTube、新闻以及目标语言的本地社区收集真实评价、吐槽与态度倾向，并附带来源链接。
- 构建性格与使用习惯各异的受访者画像，避免评分千篇一律。
- 将回答与调研依据保存为 CSV、JSON、多工作表 Excel 工作簿、可读画像文档（`.md`、`.txt`、`.docx`、`.pdf`）及 A/B 对比报告。
- 按需通过浏览器逐一自动填写并提交公开 Google Form，记录断点日志并在遇到 CAPTCHA 或登录页面时自动停止。

## 仓库结构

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

## 安装方式

### 使用 Skills CLI
为所有受支持的 Agent（Antigravity、Cursor、Claude Code、Codex、Gemini CLI、GitHub Copilot、Windsurf）进行全局安装：
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

若仅安装在当前项目中，可省略 `--global`：
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### 手动安装
将 `skills/persona-panel-builder/` 复制到项目的 `.agents/skills/` 目录或全局 Agent Skills 目录（Antigravity 为 `~/.gemini/config/skills/persona-panel-builder/`，Claude Code 为 `~/.claude/skills/persona-panel-builder/`）。

## 快捷提示词

安装完成后，可直接粘贴以下任意示例到 Antigravity、Cursor 或 Claude Code 中运行：

调研与导出 Excel：
> 对 `<GOOGLE_FORM_URL>` 使用 `persona-panel-builder`。检索真实用户评价，构建 `20` 个有据可查的受访者画像，并导出 `survey-output.xlsx` 和 `personas-profile.md`。

逐一在线填表（Mode B）：
> 对 `<GOOGLE_FORM_URL>` 使用 `persona-panel-builder`。先扫描全部题目并与我确认目标画像，然后逐个标签页为 `10` 个画像自动填写并提交。

A/B 定价测试：
> 使用 `persona-panel-builder` 基于这份问卷，在 `15` 个真实依据画像中对比月付 $19 与年付 $12/月，并生成 `comparison-report.md`。

## 支持的数据源

| 数据源 / 模式 | 层级 | 提供内容 | 依赖要求 |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | 公开搜索帖子与热门评论 | 无额外依赖（Python 标准库） |
| **YouTube** | `default` | 公开视频搜索与字幕文本 | 无额外依赖（Python 标准库） |
| **Google News RSS** | `default` | 按 `--lang` 与 `--country` 获取本地新闻 | 无额外依赖（Python 标准库） |
| **Hacker News & Web URLs** | `default` | 科技讨论、网页正文与 HTML 表格提取（`--extract-tables`） | 无额外依赖（Python 标准库） |
| **Facebook, Threads, Instagram, X** | `locale` | 通过 `search_web` 与浏览器回退获取社交舆情 | 宿主网页/浏览器工具 |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | 越南科技、消费品与旅行讨论 | 宿主网页/浏览器工具 |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | 中文生活方式、产品测评与技术讨论 | 宿主网页/浏览器工具 |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | 日本产品评分、问答与真实体验评价 | 宿主网页/浏览器工具 |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | 泰国与印尼消费论坛及餐饮服务评价 | 宿主网页/浏览器工具 |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | 俄语与波斯语科技及消费体验讨论 | 宿主网页/浏览器工具 |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | 葡语、西语与法语消费者评价与投诉 | 宿主网页/浏览器工具 |
| **Google Forms (Mode B)** | `optional` | 逐个标签页自动填表并持久化提交日志 | Antigravity 浏览器或 Playwright |

> 默认情况下，技能会使用你的提问语言回复，并且仅检索 `default` 数据源加上对应语言的 `locale` 行。只有在你明确要求搜索多个不同平台时，才会扩展扫描列表中的其他应用。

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

完整文档位于 [docs/README.md](../README.md)（安装、使用、架构、CLI 参数与故障排查）。示例输出可查看 [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md)。

## 演示视频与保存路径（`demo-videos-readme`）

查看英文原版：[examples/demo-videos/README.md](../../examples/demo-videos/README.md)。

### 演示视频

> [!TIP]
> 该目录中已提供完整展示本技能运行过程的演示视频：[`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4)。

### 已测试链接

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> 此表单仅用于视频演示；请勿提交真实调研数据。

### 示例提示词

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> 使用斜杠命令让 Agent 直接定位该技能，并将 `{survey link}` 替换为你的目标表单 URL（Google Forms、Typeform 等）。

### 视频输出保存在哪里？

#### 1. 由 `persona-panel-builder` 录制的视频（`fill_google_form.py`）

录制文件保存在你运行命令的目录下：

- 已打开工作区时：`<project-root>/outputs/videos/<run-name>/`（附带清理日志 `<project-root>/outputs/videos/README.md`）
- 未打开工作区时（Antigravity scratch 目录）：
  - Windows：`C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux：`~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

传入 `--video-dir <path>` 可保存到其他位置，或传入 `--record-video false` 仅在 `outputs/screenshots/<run-name>/` 下保存 PNG 截图。

#### 2. 默认录屏路径（操作系统与常用工具）

| 工具 | 默认路径 |
| :--- | :--- |
| Windows 11 截图工具 (Snipping Tool) | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/`（或 `~/Movies/`） |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## 伦理规范与披露说明

本技能基于公开网络讨论生成合成受访者样本，适用于问卷预测试、UX 原型验证和早期产品概念调研。请始终将导出文件标注为合成受访者数据，不得绕过 CAPTCHA 或登录限制，也不得将合成数据冒充真实人工受访数据用于学术论文、临床研究或受伦理委员会监管的正式提交。

## 许可证

本项目基于 MIT 许可证发布，详情请参阅 [LICENSE](../../LICENSE)。