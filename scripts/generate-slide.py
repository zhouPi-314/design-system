#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Slide Generator - Generates HTML slides using design tokens
ALL styles MUST use CSS variables from design-tokens.css
NO hardcoded colors, fonts, or spacing allowed
"""

import argparse
import json
import os
from html import escape
from pathlib import Path
from datetime import datetime


def _e(value, default=''):
    """HTML-escape a user-supplied value for safe embedding in HTML content."""
    return escape(str(value if value is not None else default))


def _safe_url(url, default='#'):
    """Validate and escape a URL for use in href attributes.

    Only allows http://, https://, #, and / schemes to prevent
    javascript: URI injection (CWE-79).
    """
    if url and str(url).strip().lower().startswith(('http://', 'https://', '#', '/')):
        return escape(str(url), quote=True)
    return default

SCRIPT_DIR = Path(__file__).parent
DATA_DIR = SCRIPT_DIR.parent / "data"


def find_project_root(start_dir=None):
    """Resolve the project root without assuming where this skill is installed."""
    override = os.environ.get('DESIGN_SYSTEM_PROJECT_ROOT')
    if override:
        return Path(override).expanduser().resolve()

    start = Path(start_dir or Path.cwd()).resolve()
    markers = (
        Path('assets') / 'design-tokens.json',
        Path('assets') / 'design-tokens.css',
        Path('package.json'),
        Path('.git'),
    )
    for candidate in (start, *start.parents):
        if any((candidate / marker).exists() for marker in markers):
            return candidate
    return start


def resolve_output_path(project_root, requested_output, demo=False):
    """Resolve an explicit output first, otherwise use the project slide folder."""
    if requested_output:
        output_path = Path(requested_output).expanduser()
        if not output_path.is_absolute():
            output_path = Path.cwd() / output_path
        return output_path.resolve()

    filename = (
        f"demo-pitch-{datetime.now().strftime('%y%m%d')}.html"
        if demo
        else f"deck-{datetime.now().strftime('%y%m%d-%H%M')}.html"
    )
    return (project_root / 'assets' / 'designs' / 'slides' / filename).resolve()


def relative_url(target, start_dir):
    """Return a browser-safe relative URL from start_dir to target."""
    return Path(os.path.relpath(target, start_dir)).as_posix()

# ============ BRAND-COMPLIANT SLIDE TEMPLATE ============
# ALL values reference CSS variables from design-tokens.css

SLIDE_TEMPLATE = '''<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <link rel="icon" href="data:,">

    <!-- Brand Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>

    <!-- Design Tokens - SINGLE SOURCE OF TRUTH -->
    <link rel="stylesheet" href="{tokens_css_path}">
    <link rel="stylesheet" href="{animations_css_path}">

    <style>
        /* ============================================
           STRICT TOKEN USAGE - NO HARDCODED VALUES
           All styles MUST use var(--token-name)
           ============================================ */

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        html, body {{
            width: 100%;
            height: 100%;
        }}

        body {{
            font-family: var(--typography-font-body);
            background: var(--color-background);
            color: var(--color-foreground);
            line-height: var(--primitive-lineHeight-relaxed);
            overflow: hidden;
        }}

        /* Slide Container - 16:9 aspect ratio */
        .slide-deck {{
            position: absolute;
            inset: 0;
            width: min(100vw, calc(100vh * 16 / 9));
            height: min(100vh, calc(100vw * 9 / 16));
            margin: auto;
            overflow: hidden;
        }}

        .slide {{
            position: absolute;
            inset: 0;
            width: 100%;
            height: 100%;
            padding: var(--slide-padding);
            background: var(--slide-bg);
            display: flex;
            flex-direction: column;
            overflow: hidden;
            opacity: 0;
            visibility: hidden;
            transition:
                opacity var(--primitive-duration-base) var(--primitive-easing-out),
                visibility var(--primitive-duration-base) var(--primitive-easing-out);
        }}

        .slide.active {{
            opacity: 1;
            visibility: visible;
            animation: deck-fade-in var(--primitive-duration-slow) var(--primitive-easing-out);
        }}

        @keyframes deck-fade-in {{
            from {{ opacity: 0; transform: translateY(var(--primitive-spacing-4)); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        @media (prefers-reduced-motion: reduce) {{
            .slide,
            .slide.active {{
                animation: none;
                transition: none;
            }}
        }}

        /* Background Variants */
        .slide--surface {{
            background: var(--slide-bg-surface);
        }}

        .slide--gradient {{
            background: var(--slide-bg-gradient);
        }}

        .slide--glow::before {{
            content: '';
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            width: 150%;
            height: 150%;
            background: var(--primitive-gradient-glow);
            pointer-events: none;
        }}

        /* Typography - MUST use token fonts and sizes */
        h1, h2, h3, h4, h5, h6 {{
            font-family: var(--typography-font-heading);
            font-weight: var(--primitive-fontWeight-bold);
            line-height: var(--primitive-lineHeight-tight);
        }}

        .slide-title {{
            font-size: var(--slide-title-size);
            background: var(--primitive-gradient-primary);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        .slide-heading {{
            font-size: var(--slide-heading-size);
            color: var(--color-foreground);
        }}

        .slide-subheading {{
            font-size: var(--primitive-fontSize-3xl);
            color: var(--color-foreground-secondary);
            font-weight: var(--primitive-fontWeight-medium);
        }}

        .slide-body {{
            font-size: var(--slide-body-size);
            color: var(--color-foreground-secondary);
            max-width: 80ch;
        }}

        /* Brand Colors - Primary/Secondary/Accent */
        .text-primary {{ color: var(--color-primary); }}
        .text-secondary {{ color: var(--color-highlight); }}
        .text-accent {{ color: var(--color-accent); }}
        .text-muted {{ color: var(--color-muted-foreground); }}

        .bg-primary {{ background: var(--color-primary); }}
        .bg-secondary {{ background: var(--color-secondary); }}
        .bg-accent {{ background: var(--color-accent); }}
        .bg-surface {{ background: var(--color-surface); }}

        /* Cards - Using component tokens */
        .card {{
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: var(--card-radius);
            padding: var(--card-padding);
            box-shadow: var(--card-shadow);
            transition: border-color var(--primitive-duration-base) var(--primitive-easing-out);
        }}

        .card:hover {{
            border-color: var(--card-border-hover);
        }}

        /* Buttons - Using component tokens */
        .btn {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: var(--button-padding-y) var(--button-padding-x);
            border-radius: var(--button-radius);
            font-size: var(--button-font-size);
            font-weight: var(--button-font-weight);
            font-family: var(--typography-font-body);
            text-decoration: none;
            cursor: pointer;
            border: none;
            transition: all var(--primitive-duration-base) var(--primitive-easing-out);
        }}

        .btn-primary {{
            background: var(--button-bg);
            color: var(--button-fg);
            box-shadow: var(--button-shadow);
        }}

        .btn-primary:hover {{
            background: var(--button-hover-bg);
        }}

        .btn-secondary {{
            background: transparent;
            color: var(--color-primary);
            border: 2px solid var(--color-primary);
        }}

        /* Layout Utilities */
        .flex {{ display: flex; }}
        .flex-col {{ flex-direction: column; }}
        .items-center {{ align-items: center; }}
        .justify-center {{ justify-content: center; }}
        .justify-between {{ justify-content: space-between; }}
        .gap-4 {{ gap: var(--primitive-spacing-4); }}
        .gap-6 {{ gap: var(--primitive-spacing-6); }}
        .gap-8 {{ gap: var(--primitive-spacing-8); }}

        .grid {{ display: grid; }}
        .grid-2 {{ grid-template-columns: repeat(2, 1fr); }}
        .grid-3 {{ grid-template-columns: repeat(3, 1fr); }}
        .grid-4 {{ grid-template-columns: repeat(4, 1fr); }}

        .text-center {{ text-align: center; }}
        .mt-auto {{ margin-top: auto; }}
        .mb-4 {{ margin-bottom: var(--primitive-spacing-4); }}
        .mb-6 {{ margin-bottom: var(--primitive-spacing-6); }}
        .mb-8 {{ margin-bottom: var(--primitive-spacing-8); }}

        /* Metric Cards */
        .metric {{
            text-align: center;
            padding: var(--primitive-spacing-6);
        }}

        .metric-value {{
            font-family: var(--typography-font-heading);
            font-size: var(--primitive-fontSize-6xl);
            font-weight: var(--primitive-fontWeight-bold);
            background: var(--primitive-gradient-primary);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        .metric-label {{
            font-size: var(--primitive-fontSize-lg);
            color: var(--color-foreground-secondary);
            margin-top: var(--primitive-spacing-2);
        }}

        /* Feature List */
        .feature-item {{
            display: flex;
            align-items: flex-start;
            gap: var(--primitive-spacing-4);
            padding: var(--primitive-spacing-4) 0;
        }}

        .feature-icon {{
            width: 48px;
            height: 48px;
            border-radius: var(--primitive-radius-lg);
            background: var(--color-surface-elevated);
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--color-primary);
            font-size: var(--primitive-fontSize-xl);
            flex-shrink: 0;
        }}

        .feature-content h4 {{
            font-size: var(--primitive-fontSize-xl);
            color: var(--color-foreground);
            margin-bottom: var(--primitive-spacing-2);
        }}

        .feature-content p {{
            color: var(--color-foreground-secondary);
            font-size: var(--primitive-fontSize-base);
        }}

        /* Testimonial */
        .testimonial {{
            background: var(--color-surface);
            border-radius: var(--primitive-radius-xl);
            padding: var(--primitive-spacing-8);
            border-left: 4px solid var(--color-primary);
        }}

        .testimonial-quote {{
            font-size: var(--primitive-fontSize-2xl);
            color: var(--color-foreground);
            font-style: italic;
            margin-bottom: var(--primitive-spacing-6);
        }}

        .testimonial-author {{
            font-size: var(--primitive-fontSize-lg);
            color: var(--color-primary);
            font-weight: var(--primitive-fontWeight-semibold);
        }}

        .testimonial-role {{
            font-size: var(--primitive-fontSize-base);
            color: var(--color-muted-foreground);
        }}

        /* Badge/Tag */
        .badge {{
            display: inline-block;
            padding: var(--primitive-spacing-2) var(--primitive-spacing-4);
            background: var(--color-surface-elevated);
            border-radius: var(--primitive-radius-full);
            font-size: var(--primitive-fontSize-sm);
            color: var(--color-accent);
            font-weight: var(--primitive-fontWeight-medium);
        }}

        /* Chart Container */
        .chart-container {{
            background: var(--color-surface);
            border-radius: var(--primitive-radius-xl);
            padding: var(--primitive-spacing-6);
            height: 100%;
            display: flex;
            flex-direction: column;
            min-height: 0;
        }}

        .chart-canvas {{
            position: relative;
            flex: 1;
            min-height: 0;
        }}

        .chart-title {{
            font-family: var(--typography-font-heading);
            font-size: var(--primitive-fontSize-xl);
            color: var(--color-foreground);
            margin-bottom: var(--primitive-spacing-4);
        }}

        /* Progress Bar */
        .progress-bar {{
            position: fixed;
            top: 0;
            left: 0;
            width: 0;
            height: 3px;
            background: var(--color-primary);
            transition: width var(--primitive-duration-base) var(--primitive-easing-out);
            z-index: 1000;
        }}

        .nav-controls {{
            position: fixed;
            left: 50%;
            bottom: var(--primitive-spacing-4);
            transform: translateX(-50%);
            display: flex;
            align-items: center;
            gap: var(--primitive-spacing-4);
            padding: var(--primitive-spacing-2);
            border-radius: var(--primitive-radius-full);
            background: var(--color-surface);
            color: var(--color-foreground);
            z-index: 1000;
        }}

        .nav-btn {{
            width: 40px;
            height: 40px;
            border: 0;
            border-radius: var(--primitive-radius-full);
            background: var(--color-surface-elevated);
            color: var(--color-foreground);
            cursor: pointer;
            font-size: var(--primitive-fontSize-xl);
        }}

        .nav-btn:focus-visible {{
            outline: 2px solid var(--color-primary);
            outline-offset: 2px;
        }}

        .slide-counter {{
            color: var(--color-muted-foreground);
            font-size: var(--primitive-fontSize-sm);
            min-width: 56px;
            text-align: center;
        }}

        /* Footer */
        .slide-footer {{
            width: 100%;
            margin-top: auto;
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: var(--primitive-spacing-6) 0 var(--primitive-spacing-12);
            border-top: 1px solid var(--color-border);
            color: var(--color-muted-foreground);
            font-size: var(--primitive-fontSize-sm);
        }}

        /* Glow Effects */
        .glow-coral {{
            box-shadow: var(--primitive-shadow-glow-coral);
        }}

        .glow-purple {{
            box-shadow: var(--primitive-shadow-glow-purple);
        }}

        .glow-mint {{
            box-shadow: var(--primitive-shadow-glow-mint);
        }}
    </style>
</head>
<body>
    <div class="progress-bar" id="progressBar"></div>
    <div class="slide-deck">
        {slides_content}
    </div>
    <nav class="nav-controls" aria-label="Slide navigation">
        <button class="nav-btn" type="button" id="prevSlide" aria-label="Previous slide">←</button>
        <span class="slide-counter" aria-live="polite">
            <span id="currentSlide">1</span> / <span id="totalSlides">1</span>
        </span>
        <button class="nav-btn" type="button" id="nextSlide" aria-label="Next slide">→</button>
    </nav>
    <script>
        const slides = Array.from(document.querySelectorAll('.slide'));
        const progressBar = document.getElementById('progressBar');
        const currentSlide = document.getElementById('currentSlide');
        const totalSlides = document.getElementById('totalSlides');
        let slideIndex = 0;

        function showSlide(index) {{
            if (!slides.length) return;
            slideIndex = Math.max(0, Math.min(index, slides.length - 1));
            slides.forEach((slide, i) => {{
                const active = i === slideIndex;
                slide.classList.toggle('active', active);
                slide.setAttribute('aria-hidden', active ? 'false' : 'true');
            }});
            currentSlide.textContent = slideIndex + 1;
            totalSlides.textContent = slides.length;
            progressBar.style.width = ((slideIndex + 1) / slides.length * 100) + '%';
        }}

        function nextSlide() {{ showSlide(slideIndex + 1); }}
        function prevSlide() {{ showSlide(slideIndex - 1); }}

        document.getElementById('nextSlide').addEventListener('click', nextSlide);
        document.getElementById('prevSlide').addEventListener('click', prevSlide);
        document.addEventListener('keydown', (event) => {{
            if (event.key === 'ArrowRight' || event.key === ' ' || event.key === 'PageDown') {{
                event.preventDefault();
                nextSlide();
            }}
            if (event.key === 'ArrowLeft' || event.key === 'PageUp') {{
                event.preventDefault();
                prevSlide();
            }}
            if (event.key === 'Home') {{
                event.preventDefault();
                showSlide(0);
            }}
            if (event.key === 'End') {{
                event.preventDefault();
                showSlide(slides.length - 1);
            }}
        }});
        document.addEventListener('click', (event) => {{
            if (!event.target.closest('a, button, .nav-controls')) nextSlide();
        }});

        showSlide(0);

        window.addEventListener('load', () => {{
            if (typeof Chart === 'undefined') return;
            const styles = getComputedStyle(document.documentElement);
            const primary = styles.getPropertyValue('--color-primary').trim();
            const border = styles.getPropertyValue('--color-border').trim();
            const foreground = styles.getPropertyValue('--color-foreground').trim();
            const foregroundMuted = styles.getPropertyValue('--color-muted-foreground').trim();

            document.querySelectorAll('.deck-chart').forEach((canvas) => {{
                const labels = JSON.parse(canvas.dataset.labels || '[]');
                const values = JSON.parse(canvas.dataset.values || '[]');
                new Chart(canvas, {{
                    type: canvas.dataset.chartType || 'bar',
                    data: {{
                        labels,
                        datasets: [{{
                            label: canvas.dataset.label || '',
                            data: values,
                            borderColor: primary,
                            backgroundColor: primary,
                            borderWidth: 3,
                            fill: false,
                            tension: 0.35
                        }}]
                    }},
                    options: {{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {{ legend: {{ display: false }} }},
                        scales: {{
                            x: {{
                                grid: {{ color: border }},
                                ticks: {{ color: foregroundMuted }}
                            }},
                            y: {{
                                beginAtZero: true,
                                grid: {{ color: border }},
                                ticks: {{ color: foreground }}
                            }}
                        }}
                    }}
                }});
            }});
        }});
    </script>
</body>
</html>
'''


# ============ SLIDE GENERATORS ============

def generate_title_slide(data):
    """Title slide with gradient headline"""
    return f'''
    <section class="slide slide--glow flex flex-col items-center justify-center text-center">
        <div class="badge mb-6">{_e(data.get('badge', 'Pitch Deck'))}</div>
        <h1 class="slide-title mb-6">{_e(data.get('title', 'Your Title Here'))}</h1>
        <p class="slide-subheading mb-8">{_e(data.get('subtitle', 'Your compelling subtitle'))}</p>
        <div class="flex gap-4">
            <a href="#" class="btn btn-primary">{_e(data.get('cta', 'Get Started'))}</a>
            <a href="#" class="btn btn-secondary">{_e(data.get('secondary_cta', 'Learn More'))}</a>
        </div>
        <div class="slide-footer">
            <span>{_e(data.get('company', 'Company Name'))}</span>
            <span>{_e(data.get('date', datetime.now().strftime('%B %Y')))}</span>
        </div>
    </section>
    '''


def generate_problem_slide(data):
    """Problem statement slide using PAS formula"""
    return f'''
    <section class="slide slide--surface">
        <div class="badge mb-6">The Problem</div>
        <h2 class="slide-heading mb-8">{_e(data.get('headline', 'The problem your audience faces'))}</h2>
        <div class="grid grid-3 gap-8">
            <div class="card">
                <div class="text-primary" style="font-size: var(--primitive-fontSize-4xl); margin-bottom: var(--primitive-spacing-4);">01</div>
                <h4 style="margin-bottom: var(--primitive-spacing-2); font-size: var(--primitive-fontSize-xl);">{_e(data.get('pain_1_title', 'Pain Point 1'))}</h4>
                <p class="text-muted">{_e(data.get('pain_1_desc', 'Description of the first pain point'))}</p>
            </div>
            <div class="card">
                <div class="text-secondary" style="font-size: var(--primitive-fontSize-4xl); margin-bottom: var(--primitive-spacing-4);">02</div>
                <h4 style="margin-bottom: var(--primitive-spacing-2); font-size: var(--primitive-fontSize-xl);">{_e(data.get('pain_2_title', 'Pain Point 2'))}</h4>
                <p class="text-muted">{_e(data.get('pain_2_desc', 'Description of the second pain point'))}</p>
            </div>
            <div class="card">
                <div class="text-accent" style="font-size: var(--primitive-fontSize-4xl); margin-bottom: var(--primitive-spacing-4);">03</div>
                <h4 style="margin-bottom: var(--primitive-spacing-2); font-size: var(--primitive-fontSize-xl);">{_e(data.get('pain_3_title', 'Pain Point 3'))}</h4>
                <p class="text-muted">{_e(data.get('pain_3_desc', 'Description of the third pain point'))}</p>
            </div>
        </div>
        <div class="slide-footer">
            <span>{_e(data.get('company', 'Company Name'))}</span>
            <span>{_e(data.get('page', '2'))}</span>
        </div>
    </section>
    '''


def generate_solution_slide(data):
    """Solution slide with feature highlights"""
    return f'''
    <section class="slide">
        <div class="badge mb-6">The Solution</div>
        <h2 class="slide-heading mb-8">{_e(data.get('headline', 'How we solve this'))}</h2>
        <div class="flex gap-8" style="flex: 1;">
            <div style="flex: 1;">
                <div class="feature-item">
                    <div class="feature-icon">&#10003;</div>
                    <div class="feature-content">
                        <h4>{_e(data.get('feature_1_title', 'Feature 1'))}</h4>
                        <p>{_e(data.get('feature_1_desc', 'Description of feature 1'))}</p>
                    </div>
                </div>
                <div class="feature-item">
                    <div class="feature-icon">&#10003;</div>
                    <div class="feature-content">
                        <h4>{_e(data.get('feature_2_title', 'Feature 2'))}</h4>
                        <p>{_e(data.get('feature_2_desc', 'Description of feature 2'))}</p>
                    </div>
                </div>
                <div class="feature-item">
                    <div class="feature-icon">&#10003;</div>
                    <div class="feature-content">
                        <h4>{_e(data.get('feature_3_title', 'Feature 3'))}</h4>
                        <p>{_e(data.get('feature_3_desc', 'Description of feature 3'))}</p>
                    </div>
                </div>
            </div>
            <div style="flex: 1;" class="card flex items-center justify-center">
                <div class="text-center">
                    <div class="text-accent" style="font-size: 80px; margin-bottom: var(--primitive-spacing-4);">&#9670;</div>
                    <p class="text-muted">Product screenshot or demo</p>
                </div>
            </div>
        </div>
        <div class="slide-footer">
            <span>{_e(data.get('company', 'Company Name'))}</span>
            <span>{_e(data.get('page', '3'))}</span>
        </div>
    </section>
    '''


def generate_metrics_slide(data):
    """Traction/metrics slide with large numbers"""
    metrics = data.get('metrics', [
        {'value': '10K+', 'label': 'Active Users'},
        {'value': '95%', 'label': 'Retention Rate'},
        {'value': '3x', 'label': 'Revenue Growth'},
        {'value': '$2M', 'label': 'ARR'}
    ])

    metrics_html = ''.join([f'''
        <div class="card metric">
            <div class="metric-value">{_e(m.get('value', ''))}</div>
            <div class="metric-label">{_e(m.get('label', ''))}</div>
        </div>
    ''' for m in metrics[:4]])

    return f'''
    <section class="slide slide--surface slide--glow">
        <div class="badge mb-6">Traction</div>
        <h2 class="slide-heading mb-8 text-center">{_e(data.get('headline', 'Our Growth'))}</h2>
        <div class="grid grid-4 gap-6" style="flex: 1; align-items: center;">
            {metrics_html}
        </div>
        <div class="slide-footer">
            <span>{_e(data.get('company', 'Company Name'))}</span>
            <span>{_e(data.get('page', '4'))}</span>
        </div>
    </section>
    '''


def generate_chart_slide(data):
    """Chart slide rendered with Chart.js."""
    bars = data.get('bars', [
        {'label': 'Q1', 'value': 40},
        {'label': 'Q2', 'value': 60},
        {'label': 'Q3', 'value': 80},
        {'label': 'Q4', 'value': 100}
    ])
    labels = [b.get('label', '') for b in bars]
    values = [b.get('value', 0) for b in bars]
    chart_id = data.get('_chart_id', 'deck-chart')
    labels_attr = escape(json.dumps(labels), quote=True)
    values_attr = escape(json.dumps(values), quote=True)

    return f'''
    <section class="slide">
        <div class="badge mb-6">{_e(data.get('badge', 'Growth'))}</div>
        <h2 class="slide-heading mb-8">{_e(data.get('headline', 'Revenue Growth'))}</h2>
        <div class="chart-container" style="flex: 1;">
            <div class="chart-title">{_e(data.get('chart_title', 'Quarterly Revenue'))}</div>
            <div class="chart-canvas">
                <canvas
                    id="{_e(chart_id)}"
                    class="deck-chart"
                    data-chart-type="{_e(data.get('chart_type', 'bar'))}"
                    data-label="{_e(data.get('chart_title', 'Quarterly Revenue'))}"
                    data-labels="{labels_attr}"
                    data-values="{values_attr}"
                ></canvas>
            </div>
        </div>
        <div class="slide-footer">
            <span>{_e(data.get('company', 'Company Name'))}</span>
            <span>{_e(data.get('page', '5'))}</span>
        </div>
    </section>
    '''


def generate_testimonial_slide(data):
    """Social proof slide"""
    return f'''
    <section class="slide slide--surface flex flex-col justify-center">
        <div class="badge mb-6">What They Say</div>
        <div class="testimonial" style="max-width: 900px;">
            <p class="testimonial-quote">"{_e(data.get('quote', 'This product changed how we work. Incredible results.'))}"</p>
            <p class="testimonial-author">{_e(data.get('author', 'Jane Doe'))}</p>
            <p class="testimonial-role">{_e(data.get('role', 'CEO, Example Company'))}</p>
        </div>
        <div class="slide-footer">
            <span>{_e(data.get('company', 'Company Name'))}</span>
            <span>{_e(data.get('page', '6'))}</span>
        </div>
    </section>
    '''


def generate_cta_slide(data):
    """Closing CTA slide"""
    return f'''
    <section class="slide slide--gradient flex flex-col items-center justify-center text-center">
        <h2 class="slide-heading mb-6" style="color: var(--color-foreground);">{_e(data.get('headline', 'Ready to get started?'))}</h2>
        <p class="slide-body mb-8" style="color: rgba(255,255,255,0.8);">{_e(data.get('subheadline', 'Join thousands of teams already using our solution.'))}</p>
        <div class="flex gap-4">
            <a href="{_safe_url(data.get('cta_url', '#'))}" class="btn" style="background: var(--color-foreground); color: var(--color-primary);">{_e(data.get('cta', 'Start Free Trial'))}</a>
        </div>
        <div class="slide-footer" style="border-color: rgba(255,255,255,0.2); color: rgba(255,255,255,0.6);">
            <span>{_e(data.get('contact', 'contact@example.com'))}</span>
            <span>{_e(data.get('website', 'www.example.com'))}</span>
        </div>
    </section>
    '''


# Slide type mapping
SLIDE_GENERATORS = {
    'title': generate_title_slide,
    'problem': generate_problem_slide,
    'solution': generate_solution_slide,
    'metrics': generate_metrics_slide,
    'traction': generate_metrics_slide,
    'chart': generate_chart_slide,
    'testimonial': generate_testimonial_slide,
    'cta': generate_cta_slide,
    'closing': generate_cta_slide
}


def generate_deck(
    slides_data,
    title="Pitch Deck",
    tokens_css_path="../../design-tokens.css",
    animations_css_path="../../css/slide-animations.css",
):
    """Generate complete deck from slide data list"""
    slides_html = ""
    for index, slide in enumerate(slides_data, start=1):
        slide_type = slide.get('type', 'title')
        generator = SLIDE_GENERATORS.get(slide_type)
        if generator:
            slide_data = slide
            if slide_type == 'chart' and '_chart_id' not in slide:
                slide_data = {**slide, '_chart_id': f'chart-{index}'}
            slides_html += generator(slide_data)
        else:
            print(f"Warning: Unknown slide type '{slide_type}'")

    return SLIDE_TEMPLATE.format(
        title=escape(str(title)),
        tokens_css_path=escape(str(tokens_css_path), quote=True),
        animations_css_path=escape(str(animations_css_path), quote=True),
        slides_content=slides_html
    )


def main():
    parser = argparse.ArgumentParser(description="Generate brand-compliant slides")
    parser.add_argument("--json", "-j", help="JSON file with slide data")
    parser.add_argument("--output", "-o", help="Output HTML file path")
    parser.add_argument("--demo", action="store_true", help="Generate demo deck")
    parser.add_argument(
        "--project-root",
        help="Project root containing assets/design-tokens.json and design-tokens.css",
    )

    args = parser.parse_args()

    if args.demo:
        # Demo deck showcasing all slide types
        demo_slides = [
            {
                'type': 'title',
                'badge': 'Investor Deck 2024',
                'title': 'ClaudeKit Marketing',
                'subtitle': 'Your AI marketing team. Always on.',
                'cta': 'Join Waitlist',
                'secondary_cta': 'See Demo',
                'company': 'ClaudeKit',
                'date': 'December 2024'
            },
            {
                'type': 'problem',
                'headline': 'Marketing teams are drowning',
                'pain_1_title': 'Content Overload',
                'pain_1_desc': 'Need to produce 10x content with same headcount',
                'pain_2_title': 'Tool Fatigue',
                'pain_2_desc': '15+ tools that don\'t talk to each other',
                'pain_3_title': 'No Time to Think',
                'pain_3_desc': 'Strategy suffers when execution consumes all hours',
                'company': 'ClaudeKit',
                'page': '2'
            },
            {
                'type': 'solution',
                'headline': 'AI agents that actually get marketing',
                'feature_1_title': 'Content Creation',
                'feature_1_desc': 'Blog posts, social, email - all on brand, all on time',
                'feature_2_title': 'Campaign Management',
                'feature_2_desc': 'Multi-channel orchestration with one command',
                'feature_3_title': 'Analytics & Insights',
                'feature_3_desc': 'Real-time optimization without the spreadsheets',
                'company': 'ClaudeKit',
                'page': '3'
            },
            {
                'type': 'metrics',
                'headline': 'Early traction speaks volumes',
                'metrics': [
                    {'value': '500+', 'label': 'Beta Users'},
                    {'value': '85%', 'label': 'Weekly Active'},
                    {'value': '4.9', 'label': 'NPS Score'},
                    {'value': '50hrs', 'label': 'Saved/Week'}
                ],
                'company': 'ClaudeKit',
                'page': '4'
            },
            {
                'type': 'chart',
                'badge': 'Revenue',
                'headline': 'Growing month over month',
                'chart_title': 'MRR Growth ($K)',
                'bars': [
                    {'label': 'Sep', 'value': 20, 'display': '$5K'},
                    {'label': 'Oct', 'value': 40, 'display': '$12K'},
                    {'label': 'Nov', 'value': 70, 'display': '$28K'},
                    {'label': 'Dec', 'value': 100, 'display': '$45K'}
                ],
                'company': 'ClaudeKit',
                'page': '5'
            },
            {
                'type': 'testimonial',
                'quote': 'ClaudeKit replaced 3 tools and 2 contractors. Our content output tripled while costs dropped 60%.',
                'author': 'Sarah Chen',
                'role': 'Head of Marketing, TechStartup',
                'company': 'ClaudeKit',
                'page': '6'
            },
            {
                'type': 'cta',
                'headline': 'Ship campaigns while you sleep',
                'subheadline': 'Early access available. Limited spots.',
                'cta': 'Join the Waitlist',
                'contact': 'hello@claudekit.ai',
                'website': 'claudekit.ai'
            }
        ]

        slides_data = demo_slides
        deck_title = "ClaudeKit Marketing - Pitch Deck"

    elif args.json:
        with open(args.json, 'r', encoding='utf-8') as f:
            data = json.load(f)
        slides_data = data.get('slides', [])
        deck_title = data.get('title', 'Presentation')
    else:
        parser.print_help()
        return

    project_root = find_project_root(args.project_root)
    tokens_css = project_root / 'assets' / 'design-tokens.css'
    tokens_json = project_root / 'assets' / 'design-tokens.json'
    animations_css = project_root / 'assets' / 'css' / 'slide-animations.css'
    missing = [path for path in (tokens_css, tokens_json) if not path.exists()]
    if missing:
        missing_list = '\n'.join(f"  - {path}" for path in missing)
        parser.error(
            "Project assets are incomplete. Run init-project.py first.\n"
            f"Missing:\n{missing_list}"
        )

    output_path = resolve_output_path(project_root, args.output, demo=args.demo)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    html = generate_deck(
        slides_data,
        deck_title,
        tokens_css_path=relative_url(tokens_css, output_path.parent),
        animations_css_path=relative_url(animations_css, output_path.parent),
    )
    output_path.write_text(html, encoding='utf-8')
    print(f"Deck generated: {output_path}")


if __name__ == "__main__":
    main()
