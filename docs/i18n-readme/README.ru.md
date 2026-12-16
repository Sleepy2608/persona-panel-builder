<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

Создавайте профили респондентов на основе реальных публичных обсуждений, синтезируйте неповторяющиеся данные опросов и экспортируйте CSV, JSON, Excel или описания персон.

Работает с Antigravity, Cursor и Claude Code (`SKILL.md`), с опциональным последовательным заполнением Google Forms через автоматизацию браузера.

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[Установка](#установка) • [Быстрые промпты](#быстрые-промпты) • [Поддерживаемые источники](#поддерживаемые-источники) • [Документация](../README.md) • [Примеры вывода](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## Что умеет навык?

- Сканирует все страницы, разделы и строки табличных вопросов Google Form до начала генерации ответов.
- Собирает отзывы, жалобы и мнения пользователей из Reddit, YouTube, новостей и локальных площадок на нужном языке со ссылками на источники.
- Формирует профили респондентов с разным настроем и привычками, чтобы оценки не повторялись.
- Сохраняет ответы и материалы исследования в CSV, JSON, многостраничный Excel, читаемые профили (`.md`, `.txt`, `.docx`, `.pdf`) и отчеты A/B-сравнения.
- По запросу по очереди заполняет и отправляет публичные Google Forms в браузере, ведет журнал продолжения и останавливается при CAPTCHA или окне входа.

## Структура репозитория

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

## Установка

### Через Skills CLI
Установите глобально для всех поддерживаемых агентов (Antigravity, Cursor, Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf):
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

Уберите `--global`, чтобы установить только в текущий проект:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Ручная установка
Скопируйте `skills/persona-panel-builder/` в папку `.agents/skills/` вашего проекта или в глобальный каталог навыков агента (`~/.gemini/config/skills/persona-panel-builder/` для Antigravity, `~/.claude/skills/persona-panel-builder/` для Claude Code).

## Быстрые промпты

Вставьте любой из этих запросов в Antigravity, Cursor или Claude Code после установки навыка:

Исследование и экспорт в Excel:
> Используй `persona-panel-builder` для `<GOOGLE_FORM_URL>`. Собери реальные отзывы пользователей, создай `20` обоснованных персон и экспортируй `survey-output.xlsx` вместе с `personas-profile.md`.

Последовательное заполнение формы (Mode B):
> Используй `persona-panel-builder` для `<GOOGLE_FORM_URL>`. Сначала просканируй все вопросы, согласуй со мной целевую аудиторию, а затем заполни и отправь форму для `10` персон по одной вкладке за раз.

A/B-тест цены:
> Используй `persona-panel-builder` для этих вопросов опроса, чтобы сравнить тариф $19/мес против $12/мес при годовой оплате на `15` обоснованных персонах и создать `comparison-report.md`.

## Поддерживаемые источники

| Источник / Режим | Уровень | Что предоставляет | Требования |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | Публичный поиск тем и топовые комментарии | Ничего (Python stdlib) |
| **YouTube** | `default` | Публичный поиск видео и субтитры | Ничего (Python stdlib) |
| **Google News RSS** | `default` | Локализованные новости по `--lang` и `--country` | Ничего (Python stdlib) |
| **Hacker News & Web URLs** | `default` | Технические обсуждения, текст страниц и HTML-таблицы (`--extract-tables`) | Ничего (Python stdlib) |
| **Facebook, Threads, Instagram, X** | `locale` | Социальные мнения через `search_web` и браузер | Веб/браузерный инструмент агента |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | Вьетнамские обсуждения технологий, товаров и поездок | Веб/браузерный инструмент агента |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | Китайские обзоры товаров, образа жизни и технологий | Веб/браузерный инструмент агента |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | Японские рейтинги товаров, вопросы-ответы и отзывы | Веб/браузерный инструмент агента |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | Потребительские форумы и отзывы Таиланда и Индонезии | Веб/браузерный инструмент агента |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | Русскоязычные и персидские обсуждения технологий и сервисов | Веб/браузерный инструмент агента |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | Отзывы потребителей на португальском, испанском и французском | Веб/браузерный инструмент агента |
| **Google Forms (Mode B)** | `optional` | Последовательное заполнение форм 1-за-1 с журналом возобновления | Antigravity Browser или Playwright |

> По умолчанию навык отвечает на языке вашего запроса и ищет только в источниках `default` плюс соответствующей строке `locale`. Широкий поиск по остальным приложениям из таблицы запускается только по вашему явному запросу.

## Использование вспомогательных скриптов

```bash
# 1. Извлечь вопросы из публичной формы Google Form
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. Собрать публичные отзывы и новости в evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang ru --country RU

#    Или извлечь структурированные HTML-таблицы (например, из Wikipedia) по публичной ссылке
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. Проверить разнообразие панели персон и разброс ответов
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. Экспортировать CSV, JSON и опциональный файл Excel (для .xlsx требуется openpyxl)
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## Запуск тестов

```bash
python -m unittest discover -s tests -v
```

Опциональные регрессионные тесты браузера запускаются на локальном макете формы и никогда не отправляют данные в реальные Google Forms:

```bash
python -m pip install playwright
python -m playwright install chromium
# Установите PERSONA_BROWSER_TESTS=1 и PERSONA_BROWSER_CHANNEL=chromium в терминале.
python -m unittest discover -s tests -p test_form_filling.py -v
```

Подробности о помощнике Playwright см. в [справочнике CLI](../cli-reference/validation-and-export.md#3-fill_google_formpy), а решения проблем запуска в Windows, работы с Unicode и возобновления - в [руководстве по браузеру](../../skills/persona-panel-builder/references/browser-form-filling.md).

## Документация

Полные руководства находятся в [docs/README.md](../README.md) (установка, использование, архитектура, флаги CLI и устранение неполадок). Примеры результатов можно посмотреть в [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md).

## Демо-видео и пути сохранения (`demo-videos-readme`)

Английский оригинал см. в [examples/demo-videos/README.md](../../examples/demo-videos/README.md).

### Демо-видео

> [!TIP]
> Полное видео с демонстрацией работы этого навыка доступно в той же папке: [`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4).

### Проверенная ссылка

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> Используйте эту форму только для видеодемонстрации; не отправляйте реальные данные опросов.

### Пример промпта

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> Используйте slash-команду, чтобы агент сразу нашёл нужный skill, и замените `{survey link}` на URL вашей целевой формы (Google Forms, Typeform и т. д.).

### Куда сохраняются видеозаписи?

#### 1. Видео, записанные через `persona-panel-builder` (`fill_google_form.py`)

Записи сохраняются в каталоге, из которого вы запускаете команду:

- При открытом workspace: `<project-root>/outputs/videos/<run-name>/` (с журналом очистки в `<project-root>/outputs/videos/README.md`)
- Без открытого workspace (каталог scratch в Antigravity):
  - Windows: `C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux: `~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

Передайте `--video-dir <path>` для сохранения в другое место или `--record-video false`, чтобы сохранять только PNG-скриншоты в `outputs/screenshots/<run-name>/`.

#### 2. Пути записи экрана по умолчанию (ОС и популярные программы)

| Инструмент | Путь по умолчанию |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/` (или `~/Movies/`) |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## Этичное использование и раскрытие данных

Этот навык создает синтетические панели респондентов на основе публичных обсуждений в сети. Используйте его для предварительной проверки анкет, UX-прототипирования и ранней валидации продукта. Всегда маркируйте экспортированные файлы как синтетические данные, не обходите CAPTCHA или экраны входа и не выдавайте синтетические ответы за реальные данные людей в академических, клинических или регулируемых исследованиях.

## Лицензия

Проект распространяется по лицензии MIT. Подробности см. в файле [LICENSE](../../LICENSE).