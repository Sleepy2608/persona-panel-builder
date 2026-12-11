[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` é uma Agent Skill (`SKILL.md`) que cria personas de respondentes com base em discussões públicas reais, gera respostas de pesquisa e exporta arquivos CSV, JSON, Excel ou perfis de personas. Quando solicitado, também pode preencher formulários públicos do Google Forms uma persona por vez pelo navegador.

## O que faz

- Lê Google Forms públicos com `parse_google_form.py`, preservando todas as seções e o entry ID de cada linha de grade, ou inspeciona formulários web em `survey-schema.json`.
- Coleta avaliações, reclamações e sentimento reais no Reddit, YouTube, notícias, Hacker News e páginas web (`fetch_social_pulse.py`), expandindo para plataformas regionais conforme o idioma e o país da pesquisa. Gera `evidence-brief.json` e `research-result.md` com perguntas sugeridas para entrevistas de acompanhamento.
- Calcula cotas inteiras de temperamento e segmento (`plan_panel_quotas.py`), monta personas com `temperament`, `domain_context`, `behavioral_traits` e `answering_guidance`, e calibra respostas com justificativas qualitativas, variação entre seções e diferenciação `X` vs `X-1`.
- Exporta `responses.csv`, `responses.json`, planilhas Excel com múltiplas abas (`survey-output.xlsx`), perfis legíveis de personas (`.md`, `.txt`, `.docx`, `.pdf`) e relatórios de comparação A/B (`--compare`).
- Suporta preenchimento ao vivo via ferramentas de navegador conectadas ou `fill_google_form.py` (Playwright opcional). As execuções no navegador mantêm um log durável de confirmação, pulam personas já confirmadas ao retomar e param em envios incertos, CAPTCHA ou telas de login.

## Estrutura do repositório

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

## Instalação

### Via Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Instalação manual
Copie `skills/persona-panel-builder/` para a pasta `.agents/skills/` do seu projeto ou para o diretório global de skills do agente (compatível com Antigravity, Cursor e Claude Code).

## Scripts auxiliares

```bash
# 1. Extrair perguntas de um Google Form público
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. Coletar avaliações públicas e notícias em evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang pt --country BR

#    Ou extrair tabelas HTML estruturadas (ex.: Wikipedia/estatísticas) de uma URL pública
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. Validar a diversidade do painel de personas e a variação das respostas
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. Exportar CSV, JSON e planilha Excel opcional (requer openpyxl para .xlsx)
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## Executando os testes

```bash
python -m unittest discover -s tests -v
```

Os testes opcionais de regressão no navegador usam um formulário local de teste e nunca enviam dados para um Google Form real:

```bash
python -m pip install playwright
python -m playwright install chromium
# Defina PERSONA_BROWSER_TESTS=1 e PERSONA_BROWSER_CHANNEL=chromium no seu shell.
python -m unittest discover -s tests -p test_form_filling.py -v
```

Consulte a [referência CLI](../cli-reference/validation-and-export.md#3-fill_google_formpy) para o utilitário Playwright e o [guia de recuperação do navegador](../../skills/persona-panel-builder/references/browser-form-filling.md) para erros de inicialização no Windows, rótulos Unicode e regras de retomada.

## Documentação

Os guias completos estão em [docs/README.md](../README.md) (instalação, uso, arquitetura, flags CLI e solução de problemas). Exemplos de saída estão em [examples/demo-run/README.md](../../examples/demo-run/README.md).

## Uso ético e divulgação

Esta skill gera painéis sintéticos de respondentes baseados em discussões públicas na web. Utilize-a para pré-teste de questionários, prototipagem de UX e validação inicial de produtos. Identifique os arquivos exportados como respondentes sintéticos, nunca burle CAPTCHA ou telas de login e não envie dados sintéticos como respostas humanas em estudos acadêmicos, clínicos ou regulados por comitê de ética.