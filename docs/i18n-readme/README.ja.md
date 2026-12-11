[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` は、実際の公開ディスカッションをもとに回答者ペルソナを作成し、アンケート回答を生成して CSV、JSON、Excel、またはペルソナプロフィールとして出力する Agent Skill（`SKILL.md`）です。要望に応じて、公開 Google フォームをブラウザ経由で 1 ペルソナずつ自動入力することもできます。

## 主な機能

- `parse_google_form.py` で公開 Google フォームを読み込み、すべてのセクションとグリッド設問の各行の entry ID を保持したまま `survey-schema.json` を生成します。
- `fetch_social_pulse.py` により Reddit、YouTube、ニュース、Hacker News、Web ページから実際のレビュー、不満、感情傾向を収集し、アンケートの言語や地域に応じてローカルプラットフォームへ拡張します。フォローアップ質問付きの `evidence-brief.json` と `research-result.md` を出力します。
- `plan_panel_quotas.py` で性格・セグメントごとの正確な整数割当を計算し、`temperament`、`domain_context`、`behavioral_traits`、`answering_guidance` を備えたペルソナを作成します。定性的な理由付け、セクション間の差異化、隣接回答者 `X` と `X-1` の重複防止ルールにより回答を調整します。
- `responses.csv`、`responses.json`、複数シート構成の `survey-output.xlsx`、読みやすいペルソナ資料（`.md`、`.txt`、`.docx`、`.pdf`）、および A/B 比較レポート（`--compare`）を出力します。
- 接続済みブラウザツールまたは `fill_google_form.py`（任意の Playwright）によるフォーム入力に対応します。送信確認ログを永続化し、再開時は確認済みペルソナをスキップし、不確実な送信結果・CAPTCHA・ログイン壁を検出した場合は直ちに停止します。

## リポジトリ構成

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

## インストール

### Skills CLI を使用
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### 手動セットアップ
`skills/persona-panel-builder/` をプロジェクトの `.agents/skills/` フォルダ、またはグローバルな Agent Skills ディレクトリにコピーしてください（Antigravity、Cursor、Claude Code で動作します）。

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

完全なガイドは [docs/README.md](../README.md)（インストール、利用方法、アーキテクチャ、CLI フラグ、トラブルシューティング）にあります。サンプル出力は [examples/demo-run/README.md](../../examples/demo-run/README.md) で確認できます。

## 倫理的利用と開示

このスキルは公開 Web の議論に基づいた合成回答者パネルを生成します。設問の事前テスト、UX プロトタイピング、初期プロダクト検証に使用してください。出力ファイルには必ず合成回答者であることを明記し、CAPTCHA やログイン制限を回避せず、学術研究・臨床試験・倫理審査対象の研究に人間の回答データとして提出しないでください。