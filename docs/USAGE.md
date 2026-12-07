# Usage

## 1. Initialize a project

Run the scaffolder from this repository while targeting the project you want
to edit:

```bash
python scripts/init-project.py --project-root /path/to/project
```

Existing token files are preserved.

## 2. Generate and validate tokens

```bash
node scripts/generate-tokens.cjs --config assets/design-tokens.json -o assets/design-tokens.css
node scripts/validate-tokens.cjs --dir src/
```

Components should use semantic or component tokens rather than raw colors,
font names, or arbitrary spacing values.

## 3. Generate a presentation

Generate the built-in demo:

```bash
python scripts/generate-slide.py --demo --project-root .
```

Generate from a JSON specification:

```bash
python scripts/generate-slide.py \
  --json deck.json \
  --project-root . \
  --output assets/designs/slides/investor-pitch.html
```

Minimal deck shape:

```json
{
  "title": "Investor Pitch",
  "slides": [
    {"type": "title", "title": "Product Name", "subtitle": "One-line promise"},
    {"type": "problem", "headline": "The problem"},
    {"type": "chart", "chart_title": "Revenue", "bars": [
      {"label": "Q1", "value": 20},
      {"label": "Q2", "value": 45}
    ]},
    {"type": "cta", "headline": "Join us"}
  ]
}
```

Validate the generated file:

```bash
python scripts/slide-token-validator.py assets/designs/slides/investor-pitch.html
```

## 4. Search slide patterns

```bash
python scripts/search-slides.py "investor pitch"
python scripts/search-slides.py "problem agitation" -d copy
python scripts/search-slides.py "problem slide" --context --position 2 --total 9
```

## 5. Install as a skill

Copy the complete repository or its skill folder into your agent's skill
directory. Keep the folder layout intact:

```text
SKILL.md
references/
scripts/
data/
templates/
```

Do not copy only `SKILL.md`; links inside it resolve relative to the skill
directory.

## 6. Run tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q scripts/tests
```
