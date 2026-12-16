<div align="center">

<img src="../../assets/icon.png" alt="Persona Panel Builder icon" width="96" height="96" />

# Persona Panel Builder

Créez des personas de répondants fondés sur de vraies discussions publiques, synthétisez des données d'enquête non répétitives et exportez en CSV, JSON, Excel ou fiches de personas.

Compatible avec Antigravity, Cursor et Claude Code (`SKILL.md`), avec remplissage séquentiel optionnel de Google Forms via automatisation navigateur.

[![Release](https://img.shields.io/github/v/tag/Sleepy2608/persona-panel-builder?label=release)](https://github.com/Sleepy2608/persona-panel-builder/tags) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-6f42c1)](../../skills/persona-panel-builder/SKILL.md) [![License: MIT](https://img.shields.io/github/license/Sleepy2608/persona-panel-builder)](../../LICENSE)

[Installation](#installation) • [Prompts rapides](#prompts-rapides) • [Sources prises en charge](#sources-prises-en-charge) • [Documentation](../README.md) • [Exemples de sortie](../../examples/demo-outputs/README.md)

[English](../../README.md) • [🇻🇳 Tiếng Việt](./README.vi.md) • [🇨🇳 中文](./README.zh-CN.md) • [🇧🇷 Português (Brasil)](./README.pt-BR.md) • [🇯🇵 日本語](./README.ja.md) • [🇷🇺 Русский](./README.ru.md) • [🇹🇭 ไทย](./README.th.md) • [🇮🇷 فارسی](./README.fa.md) • [🇮🇩 Indonesia](./README.id.md) • [🇪🇸 Español](./README.es.md) • [🇫🇷 Français](./README.fr.md)

</div>

## Que fait cette skill ?

- Parcourt toutes les pages, sections et lignes de grilles d'un Google Form avant de générer des réponses.
- Recueille des avis, critiques et tendances depuis Reddit, YouTube, l'actualité et les plateformes locales dans la langue visée, avec liens vers les sources.
- Crée des profils de répondants aux attitudes et habitudes distinctes pour éviter les notes répétitives.
- Enregistre réponses et sources en CSV, JSON, classeurs Excel multi-onglets, fiches lisibles (`.md`, `.txt`, `.docx`, `.pdf`) et rapports comparatifs A/B.
- Remplit et soumet des Google Forms publics un persona à la fois dans le navigateur sur demande, avec journal de reprise et arrêt automatique face aux CAPTCHAs ou écrans de connexion.

## Structure du dépôt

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

## Installation

### Via Skills CLI
Installez globalement pour tous les agents pris en charge (Antigravity, Cursor, Claude Code, Codex, Gemini CLI, GitHub Copilot, Windsurf) :
```bash
npx skills add Sleepy2608/persona-panel-builder --global --agent '*'
```

Omettez `--global` pour installer uniquement dans le projet courant :
```bash
npx skills add Sleepy2608/persona-panel-builder
```

### Installation manuelle
Copiez `skills/persona-panel-builder/` dans le dossier `.agents/skills/` de votre projet ou dans votre répertoire global de skills (`~/.gemini/config/skills/persona-panel-builder/` pour Antigravity, `~/.claude/skills/persona-panel-builder/` pour Claude Code).

## Prompts rapides

Collez l'un de ces exemples dans Antigravity, Cursor ou Claude Code après avoir installé la skill :

Recherche et export Excel :
> Utilise `persona-panel-builder` sur `<GOOGLE_FORM_URL>`. Recherche de vrais avis utilisateurs, crée `20` personas sourcés et exporte `survey-output.xlsx` avec `personas-profile.md`.

Remplissage séquentiel en direct (Mode B) :
> Utilise `persona-panel-builder` sur `<GOOGLE_FORM_URL>`. Analyse d'abord toutes les questions, confirme le profil cible avec moi, puis remplis et soumets pour `10` personas un onglet à la fois.

Test tarifaire A/B :
> Utilise `persona-panel-builder` sur ces questions d'enquête pour comparer Mensuel $19 contre Annuel $12/mois auprès de `15` personas sourcés et générer `comparison-report.md`.

## Sources prises en charge

| Source / Mode | Niveau | Ce qu'elle fournit | Prérequis |
| :--- | :--- | :--- | :--- |
| **Reddit** | `default` | Fils de discussion publics et meilleurs commentaires | Aucun (Python stdlib) |
| **YouTube** | `default` | Recherche publique de vidéos et transcriptions de sous-titres | Aucun (Python stdlib) |
| **Google News RSS** | `default` | Actualités localisées selon `--lang` et `--country` | Aucun (Python stdlib) |
| **Hacker News & Web URLs** | `default` | Discussions tech, texte de pages et tableaux HTML (`--extract-tables`) | Aucun (Python stdlib) |
| **Facebook, Threads, Instagram, X** | `locale` | Tendances sociales via `search_web` et secours navigateur | Outil web/navigateur hôte |
| **VOZ, TinhTe, Reddit (`vi/VN`)** | `locale` | Discussions vietnamiennes tech, consommation et voyages | Outil web/navigateur hôte |
| **Xiaohongshu, Bilibili, Zhihu (`zh/CN`)** | `locale` | Avis chinois sur le style de vie, les produits et la tech | Outil web/navigateur hôte |
| **Kakaku, Yahoo! Chiebukuro, note (`ja/JP`)** | `locale` | Notes produits, questions-réponses et avis japonais | Outil web/navigateur hôte |
| **Pantip, Wongnai, Kaskus (`th/TH`, `id/ID`)** | `locale` | Forums consommateurs et avis restauration Thaïlande/Indonésie | Outil web/navigateur hôte |
| **Habr, Pikabu, local web (`ru/RU`, `fa/IR`)** | `locale` | Discussions tech et consommation en russe et en persan | Outil web/navigateur hôte |
| **Reclame AQUI, Forocoches, Trustpilot (`pt-BR`, `es`, `fr`)** | `locale` | Avis consommateurs en portugais, espagnol et français | Outil web/navigateur hôte |
| **Google Forms (Mode B)** | `optional` | Remplissage séquentiel 1 par 1 avec journal de reprise | Antigravity Browser ou Playwright |

> Par défaut, la skill répond dans la langue de votre question et limite la recherche aux sources `default` ainsi qu'à la ligne `locale` correspondante. L'exploration étendue aux autres applications de ce tableau ne s'exécute que lorsque vous demandez explicitement une recherche multi-plateformes.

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

Les guides complets se trouvent dans [docs/README.md](../README.md) (installation, utilisation, architecture, options CLI et dépannage). Des exemples de sortie sont disponibles dans [examples/demo-outputs/README.md](../../examples/demo-outputs/README.md).

## Vidéos de démonstration et chemins de sortie (`demo-videos-readme`)

Consultez la version originale en anglais dans [examples/demo-videos/README.md](../../examples/demo-videos/README.md).

### Vidéo de démonstration

> [!TIP]
> Une vidéo complète présentant le fonctionnement de la skill est disponible dans ce même dossier : [`examples/demo-videos/skill_demo.mp4`](../../examples/demo-videos/skill_demo.mp4).

### Lien testé

```text
https://docs.google.com/forms/d/e/1FAIpQLSfxAlB0jLElECWVktdc6EEMx3WolrTxQtpy_ZUy3Zzyqpbzsw/viewform
```

> [!NOTE]
> Utilisez ce formulaire uniquement pour des démonstrations vidéo ; n'envoyez pas de données d'enquête réelles.

### Exemple de prompt

```text
Fill this survey {survey link} using [persona-panel-builder](slashCommand;persona-panel-builder)
```

> Utilisez une commande slash (`/`) afin que l'agent trouve directement la skill, et remplacez `{survey link}` par l'URL de votre formulaire cible (Google Forms, Typeform, etc.).

### Où les sorties vidéo sont-elles enregistrées ?

#### 1. Vidéos enregistrées par `persona-panel-builder` (`fill_google_form.py`)

Les enregistrements sont sauvegardés dans le répertoire depuis lequel vous exécutez la commande :

- Avec un workspace ouvert : `<project-root>/outputs/videos/<run-name>/` (avec un journal de nettoyage dans `<project-root>/outputs/videos/README.md`)
- Sans workspace ouvert (répertoire scratch d'Antigravity) :
  - Windows : `C:\Users\<Username>\.gemini\antigravity\scratch\<project-name>\outputs\videos\<run-name>\`
  - macOS / Linux : `~/.gemini/antigravity/scratch/<project-name>/outputs/videos/<run-name>/`

Passez `--video-dir <path>` pour enregistrer ailleurs, ou `--record-video false` pour enregistrer uniquement des captures d'écran PNG dans `outputs/screenshots/<run-name>/`.

#### 2. Chemins d'enregistrement d'écran par défaut (OS et outils courants)

| Outil | Chemin par défaut |
| :--- | :--- |
| Windows 11 Snipping Tool | `C:\Users\<Username>\Videos\Screen Recordings\` |
| Windows Xbox Game Bar (`Win + Alt + R`) | `C:\Users\<Username>\Videos\Captures\` |
| OBS Studio (Windows) | `C:\Users\<Username>\Videos\` |
| OBS Studio (macOS) | `~/Movies/` |
| macOS (`Cmd + Shift + 5` / QuickTime) | `~/Desktop/` (ou `~/Movies/`) |
| Bandicam | `C:\Users\<Username>\Documents\Bandicam\` |
| ShareX | `C:\Users\<Username>\Documents\ShareX\Screenshots\<YYYY-MM>\` |

## Usage éthique et transparence

Cette skill génère des panels de répondants synthétiques fondés sur des discussions publiques du web. Utilisez-la pour pré-tester un questionnaire, prototyper l'UX ou valider un concept produit. Étiquetez toujours les fichiers exportés comme répondants synthétiques, ne contournez jamais les CAPTCHA ni les écrans de connexion et ne soumettez pas de données synthétiques comme des réponses humaines dans des études académiques, cliniques ou encadrées par un comité d'éthique.

## Licence

Ce projet est distribué sous licence MIT. Consultez [LICENSE](../../LICENSE) pour plus de détails.