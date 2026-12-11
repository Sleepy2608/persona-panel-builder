[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

# persona-panel-builder

`persona-panel-builder` est une Agent Skill (`SKILL.md`) qui construit des personas de répondants à partir de discussions publiques réelles, génère des réponses d'enquête et exporte des fichiers CSV, JSON, Excel ou des fiches de personas. Sur demande, elle peut aussi remplir des Google Forms publics un persona à la fois dans un navigateur.

## Ce que fait l'outil

- Lit les Google Forms publics avec `parse_google_form.py`, en conservant toutes les sections et l'entry ID de chaque ligne des grilles, ou inspecte des formulaires web vers `survey-schema.json`.
- Collecte de vrais avis, critiques et tendances d'opinion sur Reddit, YouTube, les actualités, Hacker News et des pages web (`fetch_social_pulse.py`), puis étend la recherche aux plateformes régionales selon la langue et le pays de l'enquête. Produit `evidence-brief.json` et `research-result.md` avec des questions de suivi recommandées.
- Calcule des quotas entiers par tempérament et par segment (`plan_panel_quotas.py`), crée des personas dotés de `temperament`, `domain_context`, `behavioral_traits` et `answering_guidance`, et calibre les réponses avec des justifications qualitatives, une différenciation entre sections et la règle `X` contre `X-1`.
- Exporte `responses.csv`, `responses.json`, un classeur Excel multi-onglets `survey-output.xlsx`, des fiches de personas lisibles (`.md`, `.txt`, `.docx`, `.pdf`) et des rapports de comparaison A/B (`--compare`).
- Prend en charge le remplissage en direct via les outils navigateur connectés ou `fill_google_form.py` (Playwright en option). Le mode navigateur conserve un journal de confirmation durable, ignore les personas déjà confirmés lors d'une reprise et s'arrête en cas d'envoi incertain, de CAPTCHA ou de mur de connexion.

## Structure du dépôt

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

## Installation

### Via Skills CLI
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Installation manuelle
Copiez `skills/persona-panel-builder/` dans le dossier `.agents/skills/` de votre projet ou dans votre répertoire global de skills (compatible avec Antigravity, Cursor et Claude Code).

## Scripts utilitaires

```bash
# 1. Extraire les questions d'un Google Form public
python skills/persona-panel-builder/scripts/parse_google_form.py "<FORM_URL>" --output survey-schema.json

# 2. Récupérer des avis publics et actualités dans evidence-brief.json + research-result.md
python skills/persona-panel-builder/scripts/fetch_social_pulse.py "<TOPIC_QUERY>" --lang fr --country FR

#    Ou extraire des tableaux HTML structurés (ex. Wikipédia ou statistiques) depuis une URL publique
python skills/persona-panel-builder/scripts/fetch_social_pulse.py --url "<PUBLIC_STATS_URL>" --extract-tables

# 3. Valider la diversité du panel de personas et la variance des réponses
python skills/persona-panel-builder/scripts/validate_panel.py --panel persona-panel.json --expected-count 10

# 4. Exporter CSV, JSON et classeur Excel en option (openpyxl requis pour .xlsx)
python skills/persona-panel-builder/scripts/export_results.py \
  --schema survey-schema.json \
  --panel persona-panel.json \
  --responses responses.json \
  --evidence evidence-brief.json \
  --out-dir ./outputs \
  --xlsx
```

## Exécuter les tests

```bash
python -m unittest discover -s tests -v
```

Les tests de régression navigateur optionnels tournent sur un formulaire local de test et n'envoient jamais de données vers un vrai Google Form :

```bash
python -m pip install playwright
python -m playwright install chromium
# Définissez PERSONA_BROWSER_TESTS=1 et PERSONA_BROWSER_CHANNEL=chromium dans votre shell.
python -m unittest discover -s tests -p test_form_filling.py -v
```

Consultez la [référence CLI](../cli-reference/validation-and-export.md#3-fill_google_formpy) pour l'utilitaire Playwright et le [guide de récupération du navigateur](../../skills/persona-panel-builder/references/browser-form-filling.md) pour les erreurs de démarrage Windows, les libellés Unicode et les règles de reprise.

## Documentation

Les guides complets se trouvent dans [docs/README.md](../README.md) (installation, utilisation, architecture, options CLI et dépannage). Des exemples de sortie sont disponibles dans [examples/demo-run/README.md](../../examples/demo-run/README.md).

## Usage éthique et transparence

Cette skill génère des panels de répondants synthétiques fondés sur des discussions publiques du web. Utilisez-la pour pré-tester un questionnaire, prototyper l'UX ou valider un concept produit. Étiquetez toujours les fichiers exportés comme répondants synthétiques, ne contournez jamais les CAPTCHA ni les écrans de connexion et ne soumettez pas de données synthétiques comme des réponses humaines dans des études académiques, cliniques ou encadrées par un comité d'éthique.