"""Regression tests for the design-system project integration."""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = SKILL_ROOT / "scripts"
GENERATOR = SCRIPTS_DIR / "generate-slide.py"
VALIDATOR = SCRIPTS_DIR / "html-token-validator.py"
INIT_PROJECT = SCRIPTS_DIR / "init-project.py"
EMBED_TOKENS = SCRIPTS_DIR / "embed-tokens.cjs"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_project_tokens(project_root: Path, existing: bool = False) -> None:
    assets = project_root / "assets"
    assets.mkdir(parents=True)
    tokens_json = assets / "design-tokens.json"
    if existing:
        tokens_json.write_text('{"primitive":{"keep":"existing"}}', encoding="utf-8")
    else:
        tokens_json.write_text(
            (SKILL_ROOT / "templates" / "design-tokens-starter.json").read_text(
                encoding="utf-8"
            ),
            encoding="utf-8",
        )
    (assets / "design-tokens.css").write_text(
        ":root { --color-primary: #2563EB; --color-background: #FFFFFF; }\n",
        encoding="utf-8",
    )


def _run_script(script: Path, *args: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def test_demo_honors_project_root_and_output(tmp_path, monkeypatch):
    generator = _load_module("generate_slide_output", GENERATOR)
    project_root = tmp_path / "project"
    output_path = tmp_path / "custom" / "demo.html"
    _write_project_tokens(project_root)

    monkeypatch.setenv("DESIGN_SYSTEM_PROJECT_ROOT", str(project_root))
    monkeypatch.setattr(
        sys,
        "argv",
        [
            str(GENERATOR),
            "--demo",
            "--project-root",
            str(project_root),
            "--output",
            str(output_path),
        ],
    )

    generator.main()

    assert output_path.exists()
    assert "design-tokens.css" in output_path.read_text(encoding="utf-8")


def test_generated_deck_contains_navigation_and_chartjs():
    generator = _load_module("generate_slide_features", GENERATOR)
    html = generator.generate_deck(
        [
            {"type": "title", "title": "Test"},
            {
                "type": "chart",
                "chart_title": "Revenue",
                "bars": [
                    {"label": "Q1", "value": 10},
                    {"label": "Q2", "value": 20},
                ],
            },
        ],
        "Test Deck",
    )

    assert '<div class="progress-bar"' in html
    assert 'class="nav-controls"' in html
    assert "ArrowRight" in html
    assert "chart.umd.min.js" in html
    assert "<canvas" in html
    assert "new Chart" in html


def test_html_validator_ignores_numeric_character_entities():
    validator = _load_module("html_token_validator_entity", VALIDATOR)
    content = """
    <html><head><link rel="stylesheet" href="assets/design-tokens.css"></head>
    <body>
      <div class="text-accent" style="font-size: var(--primitive-fontSize-6xl);">&#9670;</div>
      <style>
        body { color: var(--color-primary); background: var(--color-background); }
        .card { border-color: var(--color-border); }
        .muted { color: var(--color-foreground-muted); }
        .accent { color: var(--color-accent); }
      </style>
    </body></html>
    """

    result = validator.validate_html(content, Path("entity.html"))

    assert result.passed
    assert not any("#9670" in error for error in result.errors)


def test_embed_tokens_help_succeeds_outside_a_project(tmp_path):
    result = subprocess.run(
        ["node", str(EMBED_TOKENS), "--help"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr
    assert "--project-root" in result.stdout


def test_init_project_scaffolds_complete_project(tmp_path):
    project_root = tmp_path / "new-project"
    project_root.mkdir()

    assert INIT_PROJECT.exists(), "init-project.py is missing"
    result = _run_script(
        INIT_PROJECT, "--project-root", str(project_root), cwd=tmp_path
    )

    assert result.returncode == 0, result.stderr
    assert (project_root / "assets" / "design-tokens.json").exists()
    assert (project_root / "assets" / "design-tokens.css").exists()
    assert (project_root / "assets" / "css" / "slide-animations.css").exists()
    assert (project_root / "docs" / "brand-guidelines.md").exists()
    assert (project_root / "assets" / "designs" / "slides").is_dir()


def test_init_project_preserves_existing_tokens(tmp_path):
    project_root = tmp_path / "existing-project"
    _write_project_tokens(project_root, existing=True)
    original = (project_root / "assets" / "design-tokens.json").read_text(
        encoding="utf-8"
    )

    assert INIT_PROJECT.exists(), "init-project.py is missing"
    result = _run_script(
        INIT_PROJECT, "--project-root", str(project_root), cwd=tmp_path
    )

    assert result.returncode == 0, result.stderr
    assert json.loads(
        (project_root / "assets" / "design-tokens.json").read_text(encoding="utf-8")
    ) == json.loads(original)


def test_initialized_project_generates_and_validates_demo(tmp_path):
    project_root = tmp_path / "workflow-project"
    project_root.mkdir()
    output_path = project_root / "assets" / "designs" / "slides" / "demo.html"

    init_result = _run_script(
        INIT_PROJECT, "--project-root", str(project_root), cwd=tmp_path
    )
    generate_result = _run_script(
        GENERATOR,
        "--project-root",
        str(project_root),
        "--demo",
        "--output",
        str(output_path),
        cwd=project_root,
    )
    validate_result = _run_script(
        VALIDATOR, str(output_path), cwd=project_root
    )

    assert init_result.returncode == 0, init_result.stderr
    assert generate_result.returncode == 0, generate_result.stderr
    assert output_path.exists()
    assert validate_result.returncode == 0, validate_result.stdout + validate_result.stderr


def test_generated_demo_references_only_defined_css_variables(tmp_path):
    project_root = tmp_path / "token-contract-project"
    project_root.mkdir()
    output_path = project_root / "assets" / "designs" / "slides" / "demo.html"

    init_result = _run_script(
        INIT_PROJECT, "--project-root", str(project_root), cwd=tmp_path
    )
    generate_result = _run_script(
        GENERATOR,
        "--project-root",
        str(project_root),
        "--demo",
        "--output",
        str(output_path),
        cwd=project_root,
    )

    assert init_result.returncode == 0, init_result.stderr
    assert generate_result.returncode == 0, generate_result.stderr
    html = re.sub(
        r"/\*.*?\*/",
        "",
        output_path.read_text(encoding="utf-8"),
        flags=re.DOTALL,
    )
    css = (project_root / "assets" / "design-tokens.css").read_text(encoding="utf-8")
    used = set(re.findall(r"var\((--[\w-]+)", html))
    defined = set(re.findall(r"(--[\w-]+)\s*:", css))

    assert sorted(used - defined) == []


def test_generated_css_supports_data_theme_attribute(tmp_path):
    project_root = tmp_path / "theme-project"
    project_root.mkdir()

    result = _run_script(
        INIT_PROJECT, "--project-root", str(project_root), cwd=tmp_path
    )

    assert result.returncode == 0, result.stderr
    css = (project_root / "assets" / "design-tokens.css").read_text(encoding="utf-8")
    assert '[data-theme="dark"]' in css


def test_token_css_preserves_semantic_aliases_for_theme_switching(tmp_path):
    project_root = tmp_path / "alias-project"
    project_root.mkdir()

    result = _run_script(
        INIT_PROJECT, "--project-root", str(project_root), cwd=tmp_path
    )

    assert result.returncode == 0, result.stderr
    css = re.sub(
        r"\s+",
        " ",
        (project_root / "assets" / "design-tokens.css").read_text(encoding="utf-8"),
    )
    assert "--color-background: var(--primitive-color-gray-50);" in css
    assert "--slide-bg: var(--color-background);" in css
    assert "--slide-bg-surface: var(--color-surface);" in css
    assert "--card-bg: var(--color-surface);" in css
