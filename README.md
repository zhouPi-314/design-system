# Design System

[English](README.md) | [简体中文](README.zh-CN.md)

[![CI](https://github.com/zhouPi-314/design-system/actions/workflows/ci.yml/badge.svg)](https://github.com/zhouPi-314/design-system/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/github/license/zhouPi-314/design-system)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.1.0-blue)](https://github.com/zhouPi-314/design-system/releases)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-18%2B-339933?logo=node.js&logoColor=white)](https://nodejs.org/)

A portable design-system toolkit for token architecture, component specifications, and token-driven HTML presentations.

## Features

- Three-layer token model: primitive → semantic → component
- CSS variable generation and token-usage validation
- Project scaffolding for brand guidelines, tokens, and slide output
- BM25-based slide pattern search and context-aware recommendations
- Token-driven HTML slide generation with Chart.js, keyboard navigation, and reduced-motion support
- Dependency-free Python and Node.js scripts for most workflows

## Quick start

Requirements: Python 3.10+ and Node.js 18+.

```bash
python scripts/init-project.py --project-root .
node scripts/generate-tokens.cjs --config assets/design-tokens.json -o assets/design-tokens.css
node scripts/validate-tokens.cjs --dir src/
python scripts/generate-slide.py --demo --project-root .
```

Generated project assets:

```text
docs/brand-guidelines.md
assets/design-tokens.json
assets/design-tokens.css
assets/css/slide-animations.css
assets/designs/slides/
```

## Main scripts

| Script | Purpose |
| --- | --- |
| `init-project.py` | Scaffold a complete token and slide project |
| `generate-tokens.cjs` | Generate CSS variables from token JSON |
| `validate-tokens.cjs` | Detect hard-coded visual values |
| `search-slides.py` | Search slide strategies and layouts |
| `generate-slide.py` | Generate a demo or JSON-driven HTML deck |
| `slide-token-validator.py` | Validate slide token compliance |
| `fetch-background.py` | Resolve or download optional background imagery |
| `embed-tokens.cjs` | Embed tokens into standalone HTML |

See [Usage](docs/USAGE.md) and [Configuration](docs/CONFIGURATION.md) for command details.

## Project integration

The scripts resolve project files from the current project root. Use `--project-root` or set `DESIGN_SYSTEM_PROJECT_ROOT` when invoking a script from another directory.

```bash
$env:DESIGN_SYSTEM_PROJECT_ROOT = "D:\work\my-site"
python scripts/generate-slide.py --json deck.json --project-root $env:DESIGN_SYSTEM_PROJECT_ROOT
```

The skill is also usable as a Codex/Claude-style skill. Keep `SKILL.md`, `references/`, `scripts/`, `data/`, and `templates/` together when installing it.

## Tests

```bash
python -m pip install pytest
python -m pytest -q scripts/tests
```

The CI workflow checks Python and Node.js availability and runs the Python regression suite.

## Important notice

Use of this repository is subject to the [Important Notice](docs/IMPORTANT-NOTICE.md). Generated decks may load Chart.js and Google Fonts from CDNs, and optional background fetching may contact third-party services. Review third-party licenses, service terms, brand rights, and factual claims before publishing any design or presentation.

## License

Released under the [MIT License](LICENSE). Copyright © 2026 zhouPi-314 and contributors. The original skill metadata identifies `claudekit` as its author; that attribution is retained in [NOTICE.md](NOTICE.md).
