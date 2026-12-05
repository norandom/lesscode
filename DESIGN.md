# DESIGN.md: the lesscode site

## 1. Aesthetic Point of View
- **Archetype**: Instrument — Obsidian Hardware & DevTools (`instrument`)
- **Domain Fit**: Developer CLIs, observability, cloud infrastructure, audio/video creative tools
- **Reference World**: Anodized aluminum hardware console & calibrated phosphor display
- **Surface Polarity**: Architectural Obsidian Dark
- **Density**: High-Density Operational

## 2. Color Tokens (90% Neutral / 10% Accent)
- `--bg-canvas`: `#101012` — Primary page background
- `--bg-surface`: `#18181b` — Elevated panels and sheets
- `--bg-subtle`: `#222226` — Hover rows and recessed wells
- `--fg-primary`: `#f4f4f5` — Primary ink (>= 7:1 AAA contrast on canvas)
- `--fg-secondary`: `#b4b4bc` — Supporting prose (>= 4.5:1 AA contrast on canvas)
- `--fg-muted`: `#8e8e98` — Metadata and captions (>= 4.5:1 AA contrast on canvas)
- `--border-hairline`: `rgba(244, 244, 245, 0.11)` — 1px structural dividers
- `--accent`: `#f59e0b` — Single deliberate primary signal hue (<= 10% viewport)
- `--accent-fg`: `#101012` — Foreground ink on `--accent` (>= 4.5:1 AA contrast)

## 3. Typography & Optical Rules
- **Display Font**: `"Space Grotesk", system-ui, sans-serif` — `line-height: 1.04`, `letter-spacing: -0.03em`, `text-wrap: balance`
- **Body / UI Font**: `"Inter", system-ui, sans-serif` — `max-width: 64ch`, `line-height: 1.6`, `text-wrap: pretty`
- **Monospace Font**: `"JetBrains Mono", ui-monospace, monospace` — `tabular-nums` on all prices, metrics, timestamps, and tables

## 4. Spatial Grid & Geometry
- **Max Container**: `76rem` (`1216px`) with `clamp(1.25rem, 3.5vw, 3rem)` horizontal gutter
- **Primary Layout Motif**: Workspace-first split pane + monochrome telemetry bars and keyboard-shortcut affordances
- **Corner Radius Scale**: 4px controls, 6px panels

## 5. Motion & Affordances
- **Curve & Timing**: `cubic-bezier(0.22, 1, 0.36, 1)` — `150ms` micro-feedback, `220ms` panels
- **Interactive States**: Explicit property transitions only (never `transition-all`), `translateY(1px)` active press, `2px` offset `:focus-visible` ring, and `@media (prefers-reduced-motion: reduce)`

## 6. Anti-Patterns Specific to This Brand
- Never introduce indigo/purple/pink neon gradients, rainbow clipped headings, or floating `blur-3xl` orbs.
- Never scatter decorative 4-point AI sparkle SVGs, tinted icon-box badges, or candy-colored ring gauges.
- Never fabricate unverified social proof, ROI multipliers, or placeholder `Lorem ipsum` copy.
