# Configuration

## Project root resolution

Scripts resolve project files from `--project-root` or
`DESIGN_SYSTEM_PROJECT_ROOT`. Without either value, the current working
directory is used. Keep the working directory at the target project root when
running scripts.

PowerShell example:

```powershell
$env:DESIGN_SYSTEM_PROJECT_ROOT = "D:\work\my-product"
python scripts/generate-slide.py --demo
```

## Token files

| File | Purpose |
| --- | --- |
| `assets/design-tokens.json` | Source definitions for primitive, semantic, and component tokens |
| `assets/design-tokens.css` | Generated CSS custom properties |
| `docs/brand-guidelines.md` | Brand voice, palette, typography, and usage rules |

The recommended dependency direction is:

```text
primitive value → semantic purpose → component usage
```

Theme switching belongs at the semantic layer. Component tokens should not
duplicate raw hex values.

## Tailwind integration

The reference guide is
[`references/tailwind-integration.md`](../references/tailwind-integration.md).
Expose semantic tokens through the Tailwind theme so utilities and custom
components reference the same source of truth.

## Slide output

Generated decks live under `assets/designs/slides/`. Decks import
`assets/design-tokens.css` and the animation stylesheet from
`assets/css/slide-animations.css`.

The generated HTML may use:

- Chart.js from jsDelivr
- Google Fonts
- Optional externally hosted background photography

These are runtime dependencies, not bundled assets. Availability, privacy, and
licensing depend on the selected provider.

## Background fetching

`fetch-background.py` can resolve local or remote background resources. Use
your own provider credentials when a service requires them. Never commit API
keys, cookies, downloaded licensed imagery, or customer brand assets unless
you have explicit redistribution rights.
