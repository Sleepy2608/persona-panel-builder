<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

Crie personas de respondentes baseadas em discussões públicas reais, gere dados de pesquisa sem repetição e exporte CSV, JSON, Excel ou perfis de personas.

Funciona com Antigravity, Cursor e Claude Code (`SKILL.md`), com preenchimento sequencial opcional do Google Forms via automação de navegador.

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[Instalação](#instalação) • [Prompts rápidos](#prompts-rápidos) • [Fontes suportadas](#fontes-suportadas) • [Documentação](../README.md) • [Exemplos de saída](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## O que ela faz?

- Lê todas as páginas, seções e linhas de grade de um Google Form antes de gerar qualquer resposta.
- Reúne avaliações, reclamações e opiniões reais do Reddit, YouTube, notícias e plataformas locais no idioma desejado, com links de origem anexados.
- Cria perfis distintos com atitudes e hábitos diferentes, evitando notas repetitivas.
- Salva respostas e fontes citadas em CSV, JSON, planilhas Excel com várias abas, perfis legíveis (`.md`, `.txt`, `.docx`, `.pdf`) e relatórios de comparação A/B.
- Preenche e envia Google Forms públicos uma persona por vez no navegador quando solicitado, mantendo registro de retomada e parando em CAPTCHAs ou telas de login.

## Estrutura do repositório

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

## Instalação

### Via Skills CLI
Instale globalmente para todos os agentes compatíveis (Antigravity, Cursor, Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf):
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

Omita `--global` para instalar apenas no projeto atual:
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Instalação manual
Copie `skills/persona-panel-builder/` para a pasta `.agents/skills/` do seu projeto ou para o diretório global de skills do agente (`~/.gemini/config/skills/persona-panel-builder/` para Antigravity, `~/.claude/skills/persona-panel-builder/` para Claude Code).

## Prompts rápidos

Cole qualquer um destes prompts no Antigravity, Cursor ou Claude Code após instalar a skill:

Pesquisa e exportação para Excel:
> Use `persona-panel-builder` em `<GOOGLE_FORM_URL>`. Pesquise avaliações reais de usuários, crie `20` personas fundamentadas e exporte `survey-output.xlsx` com `personas-profile.md`.

Preenchimento sequencial ao vivo (Mode B):
> Use `persona-panel-builder` em `<GOOGLE_FORM_URL>`. Leia todas as perguntas primeiro, confirme o perfil-alvo comigo e depois preencha e envie para `10` personas, uma aba de cada vez.

Teste A/B de preços:
> Use `persona-panel-builder` nestas perguntas de pesquisa para comparar Mensal $19 vs. Anual $12/mês em `15` personas fundamentadas e gere `comparison-report.md`.

## Fontes suportadas

| Fonte / Modo | Nível | O que oferece | Requisitos |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | Tópicos públicos de busca e principais comentários | Nenhum (Python stdlib) |
| **YouTube** | `default` | Busca pública de vídeos e transcrições de legendas | Nenhum (Python stdlib) |
| **Google News RSS** | `default` | Notícias localizadas via `--lang` e `--country` | Nenhum (Python stdlib) |
| **Hacker News & Web URLs** | `default` | Discussões de tecnologia, texto web e tabelas HTML (`--extract-tables`) | Nenhum (Python stdlib) |
| **Facebook, Threads, Instagram, X** | `locale` | Sentimento social via `search_web` e fallback de navegador | Ferramenta web/navegador do host |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | Discussões vietnamitas de tecnologia, consumo e viagens | Ferramenta web/navegador do host |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | Avaliações chinesas de estilo de vida, produtos e tecnologia | Ferramenta web/navegador do host |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | Avaliações de produtos, perguntas e resenhas japonesas | Ferramenta web/navegador do host |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | Fóruns de consumo e avaliações de alimentação da Tailândia e Indonésia | Ferramenta web/navegador do host |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | Discussões de tecnologia e consumo em russo e persa | Ferramenta web/navegador do host |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | Avaliações de consumidores em português, espanhol e francês | Ferramenta web/navegador do host |
| **Google Forms (Mode B)** | `optional` | Preenchimento sequencial 1 a 1 com log de retomada | Antigravity Browser ou Playwright |

> Por padrão, a skill responde no mesmo idioma da sua pergunta e pesquisa apenas nas fontes `default` mais a linha `locale` correspondente. Varreduras amplas em outros aplicativos desta tabela só rodam quando você solicitar explicitamente a busca em várias plataformas.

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

Os guias completos estão em [docs/README.md](../README.md) (instalação, uso, arquitetura, flags CLI e solução de problemas). Exemplos de saída estão em [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md).

## Vídeos de demonstração e caminhos de saída (`demo-videos-readme`)

Veja a versão original em inglês em [examples/demo-videos/README.md](../../examples/demo-videos/README.md).

### Vídeo de demonstração

> [!TIP]
> Um vídeo completo mostrando a skill em ação está disponível nesta pasta: [`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4).

### Link testado

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> Use este formulário apenas para demonstração em vídeo; não envie dados reais de pesquisa.

### Prompt de exemplo

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> Use um comando de barra (`/`) para que o agente encontre a skill diretamente e substitua `{survey link}` pela URL do formulário de destino (Google Forms, Typeform, etc.).

### Onde as saídas de vídeo são salvas?

#### 1. Vídeos gravados pelo `persona-panel-builder` (`fill_google_form.py`)

As gravações são salvas no diretório onde você executa o comando:

- Com um workspace aberto: `<project-root>/outputs/videos/<run-name>/` (com um registro de limpeza em `<project-root>/outputs/videos/README.md`)
- Sem workspace aberto (diretório scratch do Antigravity):
  - Windows: `C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux: `~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

Passe `--video-dir <path>` para salvar em outro local, ou `--record-video false` para salvar apenas capturas de tela PNG em `outputs/screenshots/<run-name>/`.

#### 2. Caminhos padrão de gravação de tela (sistema operacional e ferramentas comuns)

| Ferramenta | Caminho padrão |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/` (ou `~/Movies/`) |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## Uso ético e divulgação

Esta skill gera painéis sintéticos de respondentes baseados em discussões públicas na web. Utilize-a para pré-teste de questionários, prototipagem de UX e validação inicial de produtos. Identifique os arquivos exportados como respondentes sintéticos, nunca burle CAPTCHA ou telas de login e não envie dados sintéticos como respostas humanas em estudos acadêmicos, clínicos ou regulados por comitê de ética.

## Licença

Este projeto é distribuído sob a licença MIT. Consulte [LICENSE](../../LICENSE) para mais detalhes.