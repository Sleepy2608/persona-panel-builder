[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` - это Agent Skill (`SKILL.md`), который формирует профили респондентов (персоны) на основе реальных публичных обсуждений, генерирует ответы на опросы и экспортирует файлы CSV, JSON, Excel или описания персон. По запросу пользователя он также может поочередно заполнять публичные формы Google Forms через браузер.

## Возможности

- Извлекает вопросы из публичных Google Forms с помощью `parse_google_form.py`, сохраняя все разделы и entry ID каждой строки табличных вопросов (grid), либо преобразует веб-формы в `survey-schema.json`.
- Собирает реальные отзывы, жалобы и тональность с Reddit, YouTube, новостных лент, Hacker News и веб-страниц (`fetch_social_pulse.py`), а затем расширяет поиск на региональные площадки с учетом языка и страны опроса. Создает `evidence-brief.json` и `research-result.md` со списком уточняющих вопросов для интервью.
- Рассчитывает целочисленные квоты по темпераменту и сегментам (`plan_panel_quotas.py`), формирует персоны с полями `temperament`, `domain_context`, `behavioral_traits` и `answering_guidance`, а также калибрует ответы с помощью качественного обоснования, различий между разделами и правила `X` против `X-1`.
- Экспортирует `responses.csv`, `responses.json`, многостраничную книгу Excel `survey-output.xlsx`, читаемые профили персон (`.md`, `.txt`, `.docx`, `.pdf`) и отчеты A/B-сравнения (`--compare`).
- Поддерживает заполнение форм через подключенные инструменты браузера или `fill_google_form.py` (опционально Playwright). Браузерный режим ведет надежный журнал подтверждений, пропускает уже подтвержденные персоны при возобновлении и останавливается при неопределенной отправке, CAPTCHA или требовании входа.

## Структура репозитория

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

## Установка

### Через Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Ручная установка
Скопируйте `skills/persona-panel-builder/` в папку `.agents/skills/` вашего проекта или в глобальный каталог навыков агента (работает с Antigravity, Cursor и Claude Code).

## Использование вспомогательных скриптов

```bash
# 1. Извлечь вопросы из публичной формы Google Form
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. Собрать публичные отзывы и новости в evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang en --country US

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

Полные руководства находятся в [docs/README.md](../README.md) (установка, использование, архитектура, флаги CLI и устранение неполадок). Примеры результатов можно посмотреть в [examples/demo-run/README.md](../../examples/demo-run/README.md).

## Этичное использование и раскрытие данных

Этот навык создает синтетические панели респондентов на основе публичных обсуждений в сети. Используйте его для предварительной проверки анкет, UX-прототипирования и ранней валидации продукта. Всегда маркируйте экспортированные файлы как синтетические данные, не обходите CAPTCHA или экраны входа и не выдавайте синтетические ответы за реальные данные людей в академических, клинических или регулируемых исследованиях.