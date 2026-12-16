<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

実際の公開ディスカッションに基づいた回答者ペルソナを作成し、重複しないアンケートデータを生成して CSV、JSON、Excel、またはペルソナ資料として出力します。

Antigravity、Cursor、Claude Code（`SKILL.md`）に対応し、オプションでブラウザ自動化による Google フォームの順次自動入力も行えます。

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[インストール](#インストール) • [クイックプロンプト](#クイックプロンプト) • [対応ソース](#対応ソース) • [ドキュメント](../README.md) • [サンプル出力](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## 何ができますか？

- 回答を生成する前に、Google フォームの全ページ・セクション・グリッド設問の行をすべて確認します。
- Reddit、YouTube、ニュース、対象言語のローカルコミュニティから実際のレビューや不満、意見を収集し、出典 URL を添えて整理します。
- 異なる態度や利用習慣を持つ回答者プロフィールを作成し、評価の偏りや重複を防ぎます。
- 回答データと調査結果を CSV、JSON、複数シートの Excel、読みやすいペルソナ資料（`.md`、`.txt`、`.docx`、`.pdf`）、A/B 比較レポートとして保存します。
- 依頼された場合、公開 Google フォームを 1 ペルソナずつブラウザで入力・送信し、再開ログを保持しながら CAPTCHA やログイン画面で自動停止します。

## リポジトリ構成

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

## インストール

### Skills CLI を使用
対応するすべてのエージェント（Antigravity、Cursor、Claude Code、Codex、Gemini CLI、GitHub Copilot、Windsurf）にグローバルインストールする場合:
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

現在のプロジェクトのみにインストールする場合は `--global` を省略します:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### 手動セットアップ
`skills/persona-panel-builder/` をプロジェクトの `.agents/skills/` フォルダ、またはグローバルなスキルディレクトリ（Antigravity は `~/.gemini/config/skills/persona-panel-builder/`、Claude Code は `~/.claude/skills/persona-panel-builder/`）にコピーしてください。

## クイックプロンプト

インストール後、以下のプロンプトをそのまま Antigravity、Cursor、Claude Code に貼り付けて実行できます:

リサーチと Excel 出力:
> `<GOOGLE_FORM_URL>` に対して `persona-panel-builder` を使用してください。実際のユーザーレビューを調査し、根拠のある `20` 人のペルソナを作成して `survey-output.xlsx` と `personas-profile.md` を出力してください。

順次ライブ入力（Mode B）:
> `<GOOGLE_FORM_URL>` に対して `persona-panel-builder` を使用してください。まず全設問を読み取り、対象プロファイルを私に確認してから、`10` 人のペルソナ分を 1 タブずつ入力・送信してください。

A/B 価格テスト:
> これらのアンケート設問で `persona-panel-builder` を使い、根拠のある `15` 人のペルソナで月額 $19 と年額 $12/月を比較して `comparison-report.md` を出力してください。

## 対応ソース

| ソース / モード | 階層 | 取得できる情報 | 要件 |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | 公開スレッド検索と上位コメント | 不要（Python 標準ライブラリ） |
| **YouTube** | `default` | 公開動画検索と字幕トランスクリプト | 不要（Python 標準ライブラリ） |
| **Google News RSS** | `default` | `--lang` と `--country` に応じた地域ニュース | 不要（Python 標準ライブラリ） |
| **Hacker News & Web URLs** | `default` | テック議論、Web 本文、HTML テーブル抽出（`--extract-tables`） | 不要（Python 標準ライブラリ） |
| **Facebook, Threads, Instagram, X** | `locale` | `search_web` とブラウザ補完による SNS 感情収集 | ホストの Web/ブラウザツール |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | ベトナムのテック・消費財・旅行ディスカッション | ホストの Web/ブラウザツール |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | 中国のライフスタイル・製品レビュー・技術スレッド | ホストの Web/ブラウザツール |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | 日本の製品評価・Q&A・実体験レビュー | ホストの Web/ブラウザツール |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | タイ・インドネシアの消費者フォーラムと飲食レビュー | ホストの Web/ブラウザツール |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | ロシア語・ペルシャ語のテックおよび消費者議論 | ホストの Web/ブラウザツール |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | ポルトガル語・スペイン語・フランス語の消費者レビュー | ホストの Web/ブラウザツール |
| **Google Forms (Mode B)** | `optional` | 再開ログ付きの 1 件ずつ順次フォーム入力 | Antigravity ブラウザまたは Playwright |

> デフォルトでは、質問された言語で回答し、`default` ソースと該当する `locale` 行のみを調査します。表内の他プラットフォームへの横断調査は、複数プラットフォームの検索を明示的に依頼された場合のみ実行されます。

## ヘルパースクリプトの使い方

```bash
# 1. 公開 Google フォームから設問を抽出
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. 公開レビューやニュースを取得し evidence-brief.json と research-result.md を作成
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang ja --country JP

#    公開 URL から構造化された HTML テーブル（Wikipedia や統計表など）を抽出
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. 生成されたペルソナの多様性と回答のばらつきを検証
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. CSV、JSON、および任意の Excel ワークブックを出力（.xlsx には openpyxl が必要）
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## テストの実行

```bash
python -m unittest discover -s tests -v
```

オプトインのブラウザ回帰テストはローカルのテスト用フォームに対してのみ実行され、実際の Google フォームには一切送信しません:

```bash
python -m pip install playwright
python -m playwright install chromium
# シェルで PERSONA_BROWSER_TESTS=1 と PERSONA_BROWSER_CHANNEL=chromium を設定してください。
python -m unittest discover -s tests -p test_form_filling.py -v
```

Playwright ヘルパーの詳細は [CLI リファレンス](../cli-reference/validation-and-export.md#3-fill_google_formpy)、Windows 起動エラーや Unicode ラベル、再開ルールについては [ブラウザリカバリガイド](../../skills/persona-panel-builder/references/browser-form-filling.md) を参照してください。

## ドキュメント

完全なガイドは [docs/README.md](../README.md)（インストール、利用方法、アーキテクチャ、CLI フラグ、トラブルシューティング）にあります。サンプル出力は [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md) で確認できます。

## デモ動画と出力保存先（`demo-videos-readme`）

英語版ドキュメントは [examples/demo-videos/README.md](../../examples/demo-videos/README.md) を参照してください。

### デモ動画

> [!TIP]
> このスキルの実際の動作をまとめたウォークスルー動画が同フォルダに用意されています：[`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4)。

### テスト済みリンク

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> このフォームは動画デモ専用です。実際の調査データは送信しないでください。

### プロンプト例

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> エージェントがスキルを直接見つけられるようスラッシュコマンドを使用し、`{survey link}` を対象のフォーム URL（Google Forms、Typeform など）に置き換えてください。

### 動画の出力先はどこですか？

#### 1. `persona-panel-builder`（`fill_google_form.py`）で録画された動画

録画はコマンドを実行したディレクトリ配下に保存されます：

- ワークスペースを開いている場合：`<project-root>/outputs/videos/<run-name>/`（`<project-root>/outputs/videos/README.md` にクリーンアップログあり）
- ワークスペースを開いていない場合（Antigravity scratch ディレクトリ）：
  - Windows：`C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux：`~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

別の場所に保存するには `--video-dir <path>` を指定し、`outputs/screenshots/<run-name>/` に PNG スクリーンショットのみを保存するには `--record-video false` を指定してください。

#### 2. デフォルトの画面録画保存先（OS および主なツール）

| ツール | デフォルトの保存先 |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/`（または `~/Movies/`） |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## 倫理的利用と開示

このスキルは公開 Web の議論に基づいた合成回答者パネルを生成します。設問の事前テスト、UX プロトタイピング、初期プロダクト検証に使用してください。出力ファイルには必ず合成回答者であることを明記し、CAPTCHA やログイン制限を回避せず、学術研究・臨床試験・倫理審査対象の研究に人間の回答データとして提出しないでください。

## ライセンス

このプロジェクトは MIT ライセンスのもとで公開されています。詳細は [LICENSE](../../LICENSE) を参照してください。