#!/usr/bin/env python3
"""Build final NeuroQuest 2026 PDFs (strictly 2016–2025 checksummed SUS data):
- parkinsons-nma-sus-paper-v31.pdf (white academic Arial 12pt manuscript, Vancouver [1]-[14])
- devpost-summary-1page-v6.pdf (strictly 1 page, white academic Arial summary, Vancouver [1]-[14])
"""
import base64
import pathlib
import subprocess

DOCS_DIR = pathlib.Path("/home/antigravity/neuroquest-parkinsons/docs")
DOCS_DIR.mkdir(parents=True, exist_ok=True)

LOGO_PATH = pathlib.Path(
    "/home/antigravity/upload/fad9ad6a-b3cf-4f16-81b8-549805965423/IMG-20261225-WA0031(1).jpg"
)
LOGO_B64 = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
LOGO_DATA_URI = f"data:image/jpeg;base64,{LOGO_B64}"


def svg_forest_plot(width=520, height=205, compact=False, theme="light", show_title=False):
    """Inline SVG forest plot for NMA effects vs. Placebo (parkinsons_dopamine_list)."""
    light = theme == "light"
    if light:
        font = "Arial,Helvetica,sans-serif"
        bg_fill, bg_stroke, rx = "#ffffff", "#d1d5db", "4"
        title_col, tick_col, label_col = "#111111", "#374151", "#111111"
        sub_col, grid_col, zero_col = "#4b5563", "#e5e7eb", "#4b5563"
        val_col, dot_stroke = "#111111", "#ffffff"
        rows = [
            ("Pramipexole", "P-score 98.7%", -1.81, -2.46, -1.16, "#1e3a8a"),
            ("Cabergoline*", "P-score 68.1%", -0.82, -1.85, 0.20, "#4b5563"),
            ("Bromocriptine", "P-score 37.5%", -0.52, -1.46, 0.41, "#6b7280"),
            ("Ropinirole", "P-score 36.8%", -0.48, -1.43, 0.48, "#2563eb"),
        ]
    else:
        font = "Inter,Segoe UI,Arial,sans-serif"
        bg_fill, bg_stroke, rx = "#130b20", "#3b2063", "8"
        title_col, tick_col, label_col = "#e9d5ff", "#a78bfa", "#f3f4f6"
        sub_col, grid_col, zero_col = "#a78bfa", "#2e1a4a", "#d8b4fe"
        val_col, dot_stroke = "#e5e7eb", "#0d0815"
        rows = [
            ("Pramipexole", "P-score 98.7%", -1.81, -2.46, -1.16, "#c084fc"),
            ("Cabergoline*", "P-score 68.1%", -0.82, -1.85, 0.20, "#a78bfa"),
            ("Bromocriptine", "P-score 37.5%", -0.52, -1.46, 0.41, "#818cf8"),
            ("Ropinirole", "P-score 36.8%", -0.48, -1.43, 0.48, "#60a5fa"),
        ]

    pad_l = 128 if not compact else 104
    pad_r = 22
    pad_t = (30 if not compact else 28) if show_title else 14
    pad_b = 34 if not compact else 30
    x_min, x_max = -2.65, 0.70

    def sx(v):
        return pad_l + (v - x_min) / (x_max - x_min) * (width - pad_l - pad_r)

    row_step = (height - pad_t - pad_b) / len(rows)
    ticks = [-2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5]

    parts = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'style="display:block;font-family:{font};">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="{rx}" fill="{bg_fill}" stroke="{bg_stroke}" stroke-width="1"/>',
    ]

    if show_title:
        parts.append(
            f'<text x="{width/2}" y="17" text-anchor="middle" fill="{title_col}" '
            f'font-size="{11.5 if not compact else 10.2}" font-weight="700">'
            'Dopamine Agonist Efficacy vs. Placebo (NMA)</text>'
        )

    for t in ticks:
        tx = sx(t)
        is_zero = abs(t) < 1e-9
        stroke = zero_col if is_zero else grid_col
        dash = 'stroke-dasharray="4,3"' if is_zero else ""
        sw = "1.2" if is_zero else "0.8"
        parts.append(
            f'<line x1="{tx:.1f}" y1="{pad_t}" x2="{tx:.1f}" y2="{height - pad_b}" '
            f'stroke="{stroke}" stroke-width="{sw}" {dash}/>'
        )
        parts.append(
            f'<text x="{tx:.1f}" y="{height - pad_b + 13}" text-anchor="middle" '
            f'fill="{tick_col}" font-size="{9.4 if not compact else 8.4}">{t:.1f}</text>'
        )

    parts.append(
        f'<text x="{(pad_l + width - pad_r)/2}" y="{height - 6}" text-anchor="middle" '
        f'fill="{sub_col}" font-size="{9.3 if not compact else 8.2}">'
        'Mean Off-Time Difference vs. Placebo (More Negative = Greater Reduction)</text>'
    )

    for i, (name, sub, est, lo, hi, col) in enumerate(rows):
        cy = pad_t + row_step * (i + 0.5)
        x_lo, x_hi, x_est = sx(lo), sx(hi), sx(est)
        parts.append(
            f'<text x="{pad_l - 8}" y="{cy - 2}" text-anchor="end" fill="{label_col}" '
            f'font-size="{10.4 if not compact else 9.2}" font-weight="700">{name}</text>'
        )
        parts.append(
            f'<text x="{pad_l - 8}" y="{cy + 10}" text-anchor="end" fill="{sub_col}" '
            f'font-size="{8.6 if not compact else 7.8}">({sub})</text>'
        )
        parts.append(
            f'<line x1="{x_lo:.1f}" y1="{cy:.1f}" x2="{x_hi:.1f}" y2="{cy:.1f}" '
            f'stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{x_lo:.1f}" y1="{cy-4:.1f}" x2="{x_lo:.1f}" y2="{cy+4:.1f}" '
            f'stroke="{col}" stroke-width="1.8"/>'
        )
        parts.append(
            f'<line x1="{x_hi:.1f}" y1="{cy-4:.1f}" x2="{x_hi:.1f}" y2="{cy+4:.1f}" '
            f'stroke="{col}" stroke-width="1.8"/>'
        )
        parts.append(
            f'<circle cx="{x_est:.1f}" cy="{cy:.1f}" r="4.3" fill="{col}" '
            f'stroke="{dot_stroke}" stroke-width="1.2"/>'
        )
        val_txt = f"{est:.2f} [{lo:.2f}, {hi:.2f}]"
        parts.append(
            f'<text x="{x_est:.1f}" y="{cy - 8:.1f}" text-anchor="middle" '
            f'fill="{val_col}" font-size="{8.6 if not compact else 7.8}">{val_txt}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts)


def svg_regional_chart(width=520, height=215, compact=False, theme="light", show_title=False):
    """Inline SVG combo chart: Active Pramipexole mg/hosp (bars) vs. In-Hospital CFR % (line), strictly 2016–2025."""
    light = theme == "light"
    if light:
        font = "Arial,Helvetica,sans-serif"
        bg_fill, bg_stroke, rx = "#ffffff", "#d1d5db", "4"
        title_col, legend_col = "#111111", "#1f2937"
        grid_col, axis_l_col, axis_r_col = "#e5e7eb", "#374151", "#991b1b"
        bar_hi, bar_lo = "#1e3a8a", "#94a3b8"
        bar_txt_hi, bar_txt_lo = "#ffffff", "#111111"
        region_col = "#111111"
        line_col, dot_fill = "#b91c1c", "#ffffff"
        lbl_bg, lbl_border, lbl_txt = "#ffffff", "#b91c1c", "#991b1b"
    else:
        font = "Inter,Segoe UI,Arial,sans-serif"
        bg_fill, bg_stroke, rx = "#130b20", "#3b2063", "8"
        title_col, legend_col = "#e9d5ff", "#cbd5e1"
        grid_col, axis_l_col, axis_r_col = "#2e1a4a", "#a78bfa", "#f0abfc"
        bar_hi, bar_lo = "#c084fc", "#6d28d9"
        bar_txt_hi, bar_txt_lo = "#140921", "#f3e8ff"
        region_col = "#e5e7eb"
        line_col, dot_fill = "#f5d0fe", "#0d0815"
        lbl_bg, lbl_border, lbl_txt = "#23123d", "#a855f7", "#fdf4ff"

    # Strictly 2016–2025 values from scripts/03_siasus_dispensing_cost.R
    regions = [
        ("North", 12404, 8.66, True),
        ("Northeast", 16301, 7.11, False),
        ("Southeast", 15345, 5.57, False),
        ("South", 17256, 5.57, False),
        ("Central-West", 21075, 6.52, False),
    ]

    pad_l = 48 if not compact else 42
    pad_r = 40 if not compact else 36
    pad_t = (34 if not compact else 30) if show_title else (24 if not compact else 22)
    pad_b = 30 if not compact else 26
    legend_y = 22 if show_title else 9
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b
    mg_max = 25000.0
    cfr_max = 11.0

    def sy_mg(v):
        return pad_t + plot_h * (1.0 - v / mg_max)

    def sy_cfr(v):
        return pad_t + plot_h * (1.0 - v / cfr_max)

    slot = plot_w / len(regions)
    bar_w = slot * 0.56

    parts = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'style="display:block;font-family:{font};">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="{rx}" fill="{bg_fill}" stroke="{bg_stroke}" stroke-width="1"/>',
    ]

    if show_title:
        parts.append(
            f'<text x="{width/2}" y="16" text-anchor="middle" fill="{title_col}" '
            f'font-size="{11.2 if not compact else 10.0}" font-weight="700">'
            'Active Pramipexole (mg/Hosp.) vs. In-Hospital CFR (%) (2016–2025)</text>'
        )

    parts.extend([
        f'<rect x="{width/2 - 145}" y="{legend_y}" width="8" height="7" rx="1" fill="{bar_hi}"/>',
        f'<text x="{width/2 - 133}" y="{legend_y + 6.5}" fill="{legend_col}" font-size="8">North (lowest mg)</text>',
        f'<rect x="{width/2 - 48}" y="{legend_y}" width="8" height="7" rx="1" fill="{bar_lo}"/>',
        f'<text x="{width/2 - 36}" y="{legend_y + 6.5}" fill="{legend_col}" font-size="8">Other regions</text>',
        f'<line x1="{width/2 + 34}" y1="{legend_y + 3.5}" x2="{width/2 + 48}" y2="{legend_y + 3.5}" stroke="{line_col}" stroke-width="2"/>',
        f'<circle cx="{width/2 + 41}" cy="{legend_y + 3.5}" r="2.5" fill="{line_col}"/>',
        f'<text x="{width/2 + 52}" y="{legend_y + 6.5}" fill="{legend_col}" font-size="8">CFR (%)</text>',
    ])

    for t in [0, 5000, 10000, 15000, 20000, 25000]:
        gy = sy_mg(t)
        parts.append(f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{width - pad_r}" y2="{gy:.1f}" stroke="{grid_col}" stroke-width="0.8"/>')
        lbl = f"{int(t/1000)}k" if t > 0 else "0"
        parts.append(f'<text x="{pad_l - 6}" y="{gy + 3:.1f}" text-anchor="end" fill="{axis_l_col}" font-size="8.5">{lbl}</text>')

    for t in [0, 2, 4, 6, 8, 10]:
        gy = sy_cfr(t)
        parts.append(f'<text x="{width - pad_r + 6}" y="{gy + 3:.1f}" text-anchor="start" fill="{axis_r_col}" font-size="8.5">{t}%</text>')

    parts.append(
        f'<text x="12" y="{pad_t + plot_h/2}" text-anchor="middle" fill="{axis_l_col}" font-size="8.4" '
        f'transform="rotate(-90 12 {pad_t + plot_h/2})">Active Pramipexole (mg/hosp.)</text>'
    )
    parts.append(
        f'<text x="{width - 9}" y="{pad_t + plot_h/2}" text-anchor="middle" fill="{axis_r_col}" font-size="8.4" '
        f'transform="rotate(90 {width - 9} {pad_t + plot_h/2})">In-Hospital CFR (%)</text>'
    )

    line_pts = []
    for i, (name, mg, cfr, highlight) in enumerate(regions):
        cx = pad_l + slot * (i + 0.5)
        bx = cx - bar_w / 2
        by = sy_mg(mg)
        bh = pad_t + plot_h - by
        fill = bar_hi if highlight else bar_lo
        txt_col = bar_txt_hi if highlight else bar_txt_lo
        parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" fill="{fill}"/>')
        parts.append(
            f'<text x="{cx:.1f}" y="{by + bh/2 + 2:.1f}" text-anchor="middle" '
            f'fill="{txt_col}" font-size="{8.5 if not compact else 7.8}" font-weight="700">{mg:,} mg</text>'
        )
        parts.append(
            f'<text x="{cx:.1f}" y="{height - pad_b + 14:.1f}" text-anchor="middle" '
            f'fill="{region_col}" font-size="{9.2 if not compact else 8.2}" font-weight="600">{name}</text>'
        )
        line_pts.append((cx, sy_cfr(cfr), cfr))

    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in line_pts)
    parts.append(f'<polyline points="{poly}" fill="none" stroke="{line_col}" stroke-width="2.2" stroke-linejoin="round"/>')
    for x, y, cfr in line_pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.9" fill="{dot_fill}" stroke="{line_col}" stroke-width="2"/>')
        parts.append(f'<rect x="{x - 19:.1f}" y="{y - 20:.1f}" width="38" height="14" rx="3" fill="{lbl_bg}" stroke="{lbl_border}" stroke-width="0.8"/>')
        parts.append(f'<text x="{x:.1f}" y="{y - 10:.1f}" text-anchor="middle" fill="{lbl_txt}" font-size="8.3" font-weight="700">{cfr:.2f}%</text>')

    parts.append("</svg>")
    return "\n".join(parts)


PAPER_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Regional dopamine agonist dispensing and Parkinson's disease in-hospital case fatality in Brazil's Unified Health System (SUS), 2016–2025: a network meta-analysis benchmark</title>
<style>
  @page {{
    size: Letter;
    margin: 0.8in 0.8in 0.8in 0.8in;
    background: #ffffff;
    @top-right {{
      content: "Dopamine Agonist Dispensing & PD Case Fatality in Brazil's SUS (2016–2025)";
      color: #4b5563;
      font-family: Arial, Helvetica, sans-serif;
      font-size: 8pt;
    }}
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      color: #4b5563;
      font-family: Arial, Helvetica, sans-serif;
      font-size: 9pt;
    }}
  }}
  @page :first {{
    @top-right {{ content: none; }}
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #111111;
    font-family: Arial, Helvetica, sans-serif;
    font-size: 12pt;
    line-height: 1.44;
    text-align: left;
  }}
  a {{
    color: #1d4ed8;
    text-decoration: none;
  }}
  code {{
    font-family: "Courier New", Courier, monospace;
    font-size: 9.8pt;
    background: #f3f4f6;
    color: #111827;
    padding: 0.5pt 2pt;
    border-radius: 2px;
  }}
  strong {{ color: #111111; }}

  .header-block {{
    display: flex;
    align-items: flex-start;
    gap: 14px;
    border-bottom: 1.5px solid #111111;
    padding: 0 0 10pt 0;
    margin-bottom: 12pt;
  }}
  .logo-box {{
    width: 50px;
    height: 50px;
    flex: 0 0 50px;
    border-radius: 6px;
    border: 1px solid #d1d5db;
    background: #ffffff;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 2pt;
  }}
  .logo-box img {{
    width: 100%;
    height: 100%;
    aspect-ratio: 1 / 1;
    object-fit: contain;
    display: block;
  }}
  .header-text h1 {{
    margin: 0 0 5pt 0;
    font-size: 15pt;
    line-height: 1.24;
    color: #111111;
    font-weight: 700;
    text-align: left;
  }}
  .header-text .meta {{
    font-size: 10pt;
    color: #374151;
    margin: 0;
    text-align: left;
    line-height: 1.38;
  }}

  .abstract-box {{
    border-bottom: 1px solid #d1d5db;
    padding: 0 0 10pt 0;
    margin-bottom: 13pt;
    break-inside: avoid;
  }}
  .abstract-box h2 {{
    margin: 0 0 6pt 0;
    border: none;
    padding: 0;
    color: #111111;
    font-size: 12.5pt;
    font-weight: 700;
  }}
  .abstract-box p {{
    font-size: 10.6pt;
    line-height: 1.40;
    margin: 0 0 5pt 0;
    text-align: justify;
    hyphens: auto;
    color: #111111;
  }}
  .keywords {{
    font-size: 9.8pt;
    color: #374151;
    margin-top: 6pt;
    text-align: left;
    line-height: 1.36;
  }}

  h2 {{
    font-size: 13pt;
    font-weight: 700;
    color: #111111;
    border-bottom: 1px solid #d1d5db;
    padding: 0 0 2.5pt 0;
    margin: 14pt 0 7pt 0;
    break-after: avoid;
    page-break-after: avoid;
    text-align: left;
  }}
  h3 {{
    font-size: 12pt;
    font-weight: 700;
    color: #1f2937;
    margin: 11pt 0 4pt 0;
    break-after: avoid;
    page-break-after: avoid;
    text-align: left;
  }}
  p {{
    margin: 0 0 8pt 0;
    color: #111111;
    text-align: justify;
    hyphens: auto;
  }}
  ul, ol {{
    margin: 2pt 0 8pt 0;
    padding-left: 18pt;
  }}
  li {{
    margin-bottom: 4pt;
    color: #111111;
  }}
  ul li {{
    text-align: justify;
    hyphens: auto;
  }}

  .table-wrap {{
    margin: 10pt 0 12pt 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .table-caption {{
    font-size: 10pt;
    font-weight: 700;
    color: #111111;
    margin-bottom: 4pt;
    break-after: avoid;
    text-align: left;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 9pt;
    background: #ffffff;
    border-top: 1.5px solid #111111;
    border-bottom: 1.5px solid #111111;
  }}
  table.compact-table {{
    font-size: 8.2pt;
  }}
  th {{
    background: #f3f4f6;
    color: #111111;
    font-weight: 700;
    text-align: left;
    padding: 4.5pt 4pt;
    border-bottom: 1px solid #374151;
    vertical-align: bottom;
  }}
  table.compact-table th,
  table.compact-table td {{
    padding: 4.2pt 3.5pt;
  }}
  td {{
    padding: 4pt 4pt;
    border-bottom: 0.5px solid #e5e7eb;
    color: #111111;
    vertical-align: top;
  }}
  tr.subtotal td {{
    background: #f9fafb;
    font-weight: 700;
    border-top: 0.8px solid #9ca3af;
    border-bottom: 0.8px solid #9ca3af;
  }}
  tr.total td {{
    background: #f3f4f6;
    font-weight: 700;
    border-top: 1px solid #111111;
    border-bottom: none;
  }}
  .nowrap {{ white-space: nowrap; }}
  .num {{ text-align: right; white-space: nowrap; }}
  .table-note {{
    font-size: 8.7pt;
    color: #4b5563;
    font-style: italic;
    margin-top: 4pt;
    line-height: 1.34;
    text-align: left;
  }}

  .fig-wrap {{
    margin: 10pt 0 12pt 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .fig-caption {{
    font-size: 9.4pt;
    color: #374151;
    margin-top: 4pt;
    line-height: 1.36;
    text-align: left;
  }}

  .refs-vancouver {{
    margin: 6pt 0 0 0;
    padding-left: 22pt;
    font-size: 9.8pt;
    line-height: 1.38;
  }}
  .refs-vancouver li {{
    margin-bottom: 4.5pt;
    color: #111111;
    text-align: left;
    overflow-wrap: anywhere;
  }}
  .refs-vancouver li::marker {{
    color: #111111;
    font-weight: 700;
  }}
  .formula {{
    font-family: Arial, Helvetica, sans-serif;
    font-size: 11pt;
    background: #f9fafb;
    border-left: 2px solid #9ca3af;
    padding: 5pt 10pt;
    margin: 6pt 0 8pt 0;
    text-align: left;
    color: #111111;
  }}
</style>
</head>
<body>

<!-- ==================== TITLE & HEADER ==================== -->
<div class="header-block">
  <div class="logo-box">
    <img src="{LOGO_DATA_URI}" alt="Project Logo" />
  </div>
  <div class="header-text">
    <h1>Regional dopamine agonist dispensing and Parkinson's disease in-hospital case fatality in Brazil's Unified Health System (SUS), 2016–2025: a network meta-analysis benchmark</h1>
    <p class="meta"><strong>Author:</strong> Letícia Emanuelle Rabelo Cruz (Universidade Tiradentes) &nbsp;|&nbsp; <strong>Code &amp; Data:</strong> <a href="https://github.com/leticiarabeloc/neuroquest-parkinsons">github.com/leticiarabeloc/neuroquest-parkinsons</a></p>
  </div>
</div>

<!-- ==================== STRUCTURED ABSTRACT ==================== -->
<div class="abstract-box">
  <h2>Abstract</h2>
  <p><strong>Background:</strong> Parkinson's disease (PD) imposes a growing clinical and hospital burden in Brazil, yet public surveillance data rarely link national outpatient dopamine agonist dispensing to regional inpatient outcomes or external randomized controlled trial (RCT) efficacy benchmarks.</p>
  <p><strong>Methods:</strong> A contrast-based network meta-analysis (NMA) of 7 RCTs (5 treatments, 15 arms, 8 contrasts) established an external daily off-time efficacy hierarchy for adjunct dopamine agonists. This benchmark was compared against 10 years of Brazilian Unified Health System (SUS) records (2016–2025, matched by year of attendance/admission) combining outpatient dispensing from SIA/SUS Subgroup 0604 (pramipexole 0.125, 0.25, and 1 mg; bromocriptine 2.5 mg) with PD hospitalizations and in-hospital deaths from SIH/SUS (ICD-10 G20) across Brazil's five macro-regions. Tablet counts were standardized into active pramipexole milligrams per hospitalization as an ecological dispensing-intensity proxy.</p>
  <p><strong>Results:</strong> In the NMA, pramipexole ranked first (mean difference vs. placebo &minus;1.81 [&minus;2.46, &minus;1.16]; P-score 98.7%; 95.9% Rank 1 probability; I&sup2; = 0.0%). Nationally, across 329,901,614 approved tablets (2016–2025), pramipexole represented 99.83% (329,352,318 tablets; +16.41%), whereas ergot bromocriptine accounted for 0.17% (549,296 tablets) and declined to zero in 2023–2025. Across 11,641 PD hospitalizations and 692 in-hospital deaths (national case fatality rate [CFR] 5.94%, 95% CI 5.52%–6.39%), lethality differed significantly across the five macro-regions (X&sup2; = 11.53, df = 4, p = 0.0212). The North recorded the highest CFR (8.66% vs. 5.57% pooled Southeast/South) alongside 28.4% fewer tablets per hospitalization (20,374 vs. 28,460) and 22.2% less active pramipexole mass per hospitalization (12,404 vs. 15,950 mg).</p>
  <p><strong>Conclusions:</strong> Outpatient dopamine agonist dispensing in Brazil's SUS from 2016 to 2025 aligns nationally with the off-time efficacy hierarchy favoring pramipexole over bromocriptine and ropinirole, while pronounced macro-regional disparities persist in both active-dose dispensing intensity and in-hospital PD case fatality. Patient-level linkage is required to evaluate individual clinical pathways and outcomes.</p>
  <div class="keywords"><strong>Keywords:</strong> Dopamine Agonists; Network Meta-Analysis; Parkinson Disease; and Public Health Systems Research</div>
</div>

<!-- ==================== 1. INTRODUCTION ==================== -->
<h2>1. Introduction</h2>
<p>Parkinson's disease (PD) is a progressive neurodegenerative disorder characterized by bradykinesia, rigidity, resting tremor, and substantial non-motor disability. In Brazil, notification is not mandatory, and national estimates suggest approximately 220,000 individuals live with PD amid rapid population aging [1]. Between 2008 and 2020, Brazil's Unified Health System (SUS) recorded a mean of 875 &plusmn; 166 PD-coded hospitalizations per year, with marked regional variation in hospitalization and mortality rates across macro-regions [1].</p>
<p>In the SUS, specialized outpatient pharmacotherapy for PD is organized through the Specialized Component of Pharmaceutical Assistance (CEAF) under the Ministry of Health's Clinical Protocol and Therapeutic Guidelines (PCDT). The updated PCDT published in August 2025 (Portaria Conjunta SAES/SECTICS nº 16/2025, revoking the 2017 guideline) defines diagnostic, treatment, and monitoring criteria and recommends pramipexole as the adjunct dopamine agonist—alongside rasagiline (MAO-B inhibitor) and entacapone (COMT inhibitor)—for managing levodopa-associated motor fluctuations within the public system [2]. Broad receptor-binding profiling helps explain why non-ergot D2/D3 agonists are preferred over ergot-derived agents, which exhibit off-target serotonergic (5-HT2B) and &alpha;1-adrenergic affinity linked to cardiac valvulopathy and fibrosis [3]. Consistent with this rationale, a larger published systematic review and Bayesian NMA of 20 RCTs (6,560 patients) confirmed improvements in off-time and motor scores with non-ergot dopamine agonists compared with placebo, while emphasizing caution when interpreting rank probabilities under overlapping confidence intervals [4].</p>
<p>Real-world evidence from Brazil highlights that national formulary availability does not guarantee uniform access across the territory. A recent claims-based cohort of 53,674 PD patients in the SUS (2013–2022) documented pramipexole as the most frequently dispensed APAC medication (45.6%), while nearly half of identified patients resided in the Southeast (48.8%) and basic therapies such as levodopa remained outside the APAC dataset [5]. Similarly, organizational assessments of the CEAF across Brazilian states have documented persistent interstate inequalities in service decentralization, specialist availability, and diagnostic infrastructure [6]. Yet few public analyses pair an external trial efficacy benchmark directly with a decade of matched national dispensing and inpatient lethality records.</p>
<p>This study addresses the following research question: <em>How does outpatient dopamine agonist dispensing (SIA/SUS Subgroup 0604) in Brazil's Unified Health System (SUS) from 2016 to 2025 compare with the off-time efficacy hierarchy of a 7-RCT network meta-analysis, and how do active-dose dispensing intensity and Parkinson's disease in-hospital case fatality (SIH/SUS ICD-10 G20) vary across Brazil's five macro-regions?</em></p>

<!-- ==================== 2. METHODS ==================== -->
<h2>2. Methods</h2>
<p>The analytical design combines an external randomized-trial efficacy benchmark with a 10-year observational audit of national public health records (2016–2025), clearly separating individual-level clinical evidence from aggregate ecological surveillance. Reproducible software details, procedure codes, and data-cleaning logs are documented separately in the <em>Code &amp; Reproducibility Availability</em> section.</p>

<h3>2.1 External Clinical Efficacy Benchmark</h3>
<p>A contrast-based network meta-analysis (NMA) was conducted using a pre-packaged, publicly curated benchmark dataset containing 7 RCTs, 5 comparators (placebo, pramipexole, ropinirole, bromocriptine, and cabergoline), 15 treatment arms, and 8 pairwise contrasts [7]. The primary outcome was mean daily off-time difference versus placebo, with negative values indicating greater off-time reduction. Trials 1–2 compared active drugs against placebo; Trial 3 was a three-arm study comparing both pramipexole and bromocriptine against placebo; Trials 4–5 compared bromocriptine against ropinirole; and Trials 6–7 compared cabergoline against bromocriptine, linking cabergoline to placebo solely through an indirect bridge. Multivariate synthesis accounted for shared-control covariance in the three-arm trial to avoid double-counting placebo [8–10]. Both fixed-effect and random-effects models were evaluated alongside treatment ranking probabilities (P-scores and Monte Carlo rankograms) [11], global heterogeneity statistics, and back-calculation node-splitting for direct-versus-indirect consistency [12]. Because this benchmark relied on a curated dataset rather than a new literature search, no <em>de novo</em> systematic search, protocol registration, or study-level risk-of-bias grading was performed.</p>

<h3>2.2 National and Regional SUS Audit Design</h3>
<p>Public records from Brazil's five macro-regions (North, Northeast, Southeast, South, and Central-West) were extracted from DATASUS/TabNet for the matched 2016–2025 period. Inpatient burden came from the Hospital Information System (SIH/SUS) for admissions and in-hospital deaths coded as ICD-10 G20, restricted strictly to 2016–2025 [13]. Outpatient dispensing came from the Ambulatory Information System (SIA/SUS, Subgroup 0604) by <em>year of attendance</em> for the four dopamine agonist preparations tracked under CEAF for PD: pramipexole (0.125 mg, 0.25 mg, and 1 mg tablets) and bromocriptine (2.5 mg tablets) [14].</p>
<p>The external NMA intersects the SUS audit strictly at the <strong>national formulary level</strong>—evaluating whether aggregate tablet shares prioritize the higher-ranked agonist over lower-ranked comparators. In contrast, the <strong>regional analysis is purely ecological</strong>, pairing macro-regional outpatient dispensing intensity with macro-regional in-hospital case fatality rates (CFR = 100 &times; deaths / hospitalizations), exact binomial 95% confidence intervals, and a global five-region chi-squared test of homogeneity. As a secondary administrative check, TabNet SIA/SUS reported monetary values (<em>Valor apresentado</em>) were queried across the same four preparations over the 2016–2025 processing window to assess public cost visibility.</p>

<h3>2.3 Active-Mass Standardization and Proxy Scope</h3>
<p>Because tablet counts alone conflate low-strength titration tablets (0.125 mg) with higher maintenance doses (1 mg), outpatient pramipexole volume in each macro-region was standardized into total active drug mass (milligrams) before dividing by regional PD hospitalizations:</p>
<div class="formula">Active pramipexole (mg/hosp.) = (0.125 &times; Q<sub>0.125</sub> + 0.25 &times; Q<sub>0.25</sub> + 1.0 &times; Q<sub>1</sub>) &divide; Hospitalizations<sub>G20</sub></div>
<p>This indicator serves strictly as a descriptive ecological proxy for regional specialty-care dispensing intensity relative to inpatient PD burden. It does not represent average daily dose per patient, patient-level adherence, or cumulative exposure among hospitalized individuals, because numerator and denominator originate from unlinked administrative tables and SIA/SUS aggregates do not filter by ICD-10 G20.</p>

<!-- ==================== 3. RESULTS ==================== -->
<h2>3. Results</h2>

<h3>3.1 Network Meta-Analysis Efficacy Hierarchy</h3>
<p>Across the 7-RCT network, fixed-effect and random-effects models converged identically with no detected heterogeneity or global inconsistency (Q = 2.289, df = 4, p = 0.6827; I&sup2; = 0.0%; &tau;&sup2; = 0.0000). Pramipexole showed the largest off-time difference versus placebo (&minus;1.81 [95% CI &minus;2.46, &minus;1.16]; p &lt; 0.0001), achieving a P-score of 98.7% and a 95.9% probability of ranking first (Figure 1; Table 1). In pairwise network comparisons, pramipexole differed significantly from ropinirole (&minus;1.33 [&minus;2.40, &minus;0.27]; p = 0.014) and bromocriptine (&minus;1.29 [&minus;2.31, &minus;0.26]; p = 0.014), whereas its indirect comparison with cabergoline (&minus;0.99 [&minus;2.09, 0.11]; p = 0.079) crossed the null. Node-splitting showed no statistically significant inconsistency across any closed loop (all p &ge; 0.4553).</p>

<div class="fig-wrap">
  {svg_forest_plot(width=620, height=205, compact=False, theme="light", show_title=False)}
  <div class="fig-caption"><strong>Figure 1.</strong> Contrast-based NMA forest plot of adjunct dopamine agonists versus placebo (<code>parkinsons_dopamine_list</code> [7]). Negative values favor active treatment on daily off-time difference. *Cabergoline connects to placebo solely via an indirect bromocriptine bridge (Trials 6–7).</div>
</div>

<div class="table-wrap">
  <div class="table-caption">Table 1. Network meta-analysis efficacy rankings and rank probabilities (7 RCTs, 15 arms, 8 contrasts)</div>
  <table>
    <thead>
      <tr>
        <th style="width:18%;">Treatment</th>
        <th style="width:18%;">Class</th>
        <th style="width:24%;">Diff. vs. Placebo [95% CI]</th>
        <th class="num" style="width:10%;">P-score</th>
        <th class="num" style="width:10%;">P(Rank 1)</th>
        <th class="num" style="width:10%;">P(Rank 2)</th>
        <th class="num" style="width:10%;">P(Rank 5)</th>
      </tr>
    </thead>
    <tbody>
      <tr><td class="nowrap"><strong>Pramipexole</strong></td><td class="nowrap">Non-ergot D2/D3</td><td class="nowrap">&minus;1.81 [&minus;2.46, &minus;1.16]</td><td class="num">98.7%</td><td class="num">95.9%</td><td class="num">3.2%</td><td class="num">0.0%</td></tr>
      <tr><td class="nowrap"><strong>Cabergoline*</strong></td><td class="nowrap">Ergot D2</td><td class="nowrap">&minus;0.82 [&minus;1.85, 0.20]</td><td class="num">68.1%</td><td class="num">3.8%</td><td class="num">71.9%</td><td class="num">1.1%</td></tr>
      <tr><td class="nowrap"><strong>Bromocriptine</strong></td><td class="nowrap">Ergot D2</td><td class="nowrap">&minus;0.52 [&minus;1.46, 0.41]</td><td class="num">37.5%</td><td class="num">0.0%</td><td class="num">4.2%</td><td class="num">8.2%</td></tr>
      <tr><td class="nowrap"><strong>Ropinirole</strong></td><td class="nowrap">Non-ergot D2/D3</td><td class="nowrap">&minus;0.48 [&minus;1.43, 0.48]</td><td class="num">36.8%</td><td class="num">0.3%</td><td class="num">16.5%</td><td class="num">12.4%</td></tr>
      <tr><td class="nowrap"><strong>Placebo</strong></td><td class="nowrap">Control</td><td class="nowrap">0.00 (Reference)</td><td class="num">8.9%</td><td class="num">0.0%</td><td class="num">4.2%</td><td class="num">78.3%</td></tr>
    </tbody>
  </table>
  <div class="table-note">Note: Negative mean differences indicate greater daily off-time reduction relative to placebo [8–10]. Global heterogeneity/inconsistency: Q = 2.289 (df = 4, p = 0.6827), I&sup2; = 0.0%, &tau;&sup2; = 0.0000. Node-splitting p-values: ropinirole vs. placebo p = 0.7133; pramipexole vs. placebo p = 0.7133; bromocriptine vs. placebo p = 0.4553; bromocriptine vs. ropinirole p = 0.7133. *Indirect-only bridge via bromocriptine.</div>
</div>

<h3>3.2 National Outpatient Dispensing (SIA/SUS, 2016–2025)</h3>
<p>Between 2016 and 2025 (by year of attendance), SIA/SUS recorded 329,901,614 approved dopamine agonist tablets across the four tracked preparations (Table 2). Pramipexole accounted for 329,352,318 tablets (99.83%), increasing 16.41% from 32,078,338 tablets in 2016 to 37,342,803 in 2025. By tablet strength, 0.25 mg represented 48.86%, 1 mg represented 43.91%, and 0.125 mg represented 7.06% (+72.42% from 2016 to 2025). Bromocriptine 2.5 mg accounted for 549,296 tablets (0.17%), decreasing from 172,963 in 2016 to 686 in 2022 and zero throughout 2023–2025. Ropinirole is not included in the public CEAF PD formulary.</p>

<div class="table-wrap">
  <div class="table-caption">Table 2. National outpatient dispensing of tracked dopamine agonists (SIA/SUS Subgroup 0604, 2016–2025 by year of attendance)</div>
  <table>
    <thead>
      <tr>
        <th style="width:28%;">Preparation</th>
        <th class="num" style="width:17%;">Tablets (2016–2025)</th>
        <th class="num" style="width:11%;">Share (%)</th>
        <th class="num" style="width:14%;">2016 Vol.</th>
        <th class="num" style="width:14%;">2025 Vol.</th>
        <th class="nowrap" style="width:16%;">Change</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>Pramipexole 0.25 mg</td><td class="num">161,192,570</td><td class="num">48.86%</td><td class="num">15,864,137</td><td class="num">18,578,985</td><td class="nowrap">+17.11%</td></tr>
      <tr><td>Pramipexole 1 mg</td><td class="num">144,868,696</td><td class="num">43.91%</td><td class="num">14,314,406</td><td class="num">15,488,195</td><td class="nowrap">+8.20%</td></tr>
      <tr><td>Pramipexole 0.125 mg</td><td class="num">23,291,052</td><td class="num">7.06%</td><td class="num">1,899,795</td><td class="num">3,275,623</td><td class="nowrap">+72.42%</td></tr>
      <tr class="subtotal"><td>Subtotal pramipexole</td><td class="num">329,352,318</td><td class="num">99.83%</td><td class="num">32,078,338</td><td class="num">37,342,803</td><td class="nowrap">+16.41%</td></tr>
      <tr><td>Bromocriptine 2.5 mg</td><td class="num">549,296</td><td class="num">0.17%</td><td class="num">172,963</td><td class="num">0</td><td class="nowrap">0 in 2023–2025</td></tr>
      <tr class="total"><td>Total (2016–2025)</td><td class="num">329,901,614</td><td class="num">100.00%</td><td class="num">32,251,301</td><td class="num">37,342,803</td><td class="nowrap">+15.79%</td></tr>
    </tbody>
  </table>
  <div class="table-note">Note: Counts exclude residual 2015 attendance records (110,619 tablets total across the four preparations) [14]. In a secondary TabNet query for reported monetary value (Valor apresentado, 2016–2025 processing window, which may include 336 residual 2015 bromocriptine tablets), only bromocriptine 2.5 mg returned values (R$ 885,971.07 total; 74.7% in the Southeast); all three pramipexole strengths returned no monetary record.</div>
</div>

<h3>3.3 Regional Dispensing Intensity and In-Hospital Case Fatality (2016–2025)</h3>
<p>From 2016 to 2025, SIH/SUS registered 11,641 PD hospitalizations and 692 in-hospital deaths nationwide (CFR 5.94%, 95% CI 5.52%–6.39%), with statistically significant heterogeneity across the five macro-regions (X&sup2; = 11.53, df = 4, p = 0.0212; Table 3). Total active pramipexole mass equaled 188,078,220 mg (national mean 16,157 mg/hosp.; pooled Southeast/South 15,950 mg/hosp.). Although pramipexole exceeded 99.7% of agonist tablet share in every region, the North exhibited the highest CFR (8.66%, 95% CI 5.96%–12.07%) together with the lowest dispensing intensity: 20,374 tablets/hosp. (28.4% below pooled Southeast/South at 28,460) and 12,404 mg active pramipexole/hosp. (22.2% below pooled Southeast/South at 15,950 mg; Figure 2).</p>

<div class="table-wrap">
  <div class="table-caption">Table 3. Macro-regional inpatient PD burden (SIH/SUS) and outpatient agonist dispensing (SIA/SUS), strictly 2016–2025</div>
  <table class="compact-table">
    <thead>
      <tr>
        <th style="width:14%;">Region</th>
        <th class="num" style="width:9%;">Hosp. (n)</th>
        <th class="num" style="width:8%;">Deaths</th>
        <th class="nowrap" style="width:17%;">CFR % (95% CI)</th>
        <th class="num" style="width:18%;">Pram. Tab. (%)</th>
        <th class="num" style="width:12%;">Bromo. Tab.</th>
        <th class="num" style="width:11%;">Tab./Hosp.</th>
        <th class="num" style="width:11%;">mg/Hosp.</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><strong>North</strong></td><td class="num">358</td><td class="num">31</td><td class="nowrap">8.66% (5.96–12.07)</td><td class="num">7,293,799 (100.0%)</td><td class="num">60</td><td class="num">20,374</td><td class="num">12,404</td></tr>
      <tr><td><strong>Northeast</strong></td><td class="num">1,729</td><td class="num">123</td><td class="nowrap">7.11% (5.95–8.43)</td><td class="num">48,283,169 (99.96%)</td><td class="num">17,747</td><td class="num">27,936</td><td class="num">16,301</td></tr>
      <tr><td><strong>Southeast</strong></td><td class="num">6,120</td><td class="num">341</td><td class="nowrap">5.57% (5.01–6.18)</td><td class="num">173,707,591 (99.76%)</td><td class="num">413,885</td><td class="num">28,451</td><td class="num">15,345</td></tr>
      <tr><td><strong>South</strong></td><td class="num">2,836</td><td class="num">158</td><td class="nowrap">5.57% (4.76–6.48)</td><td class="num">80,683,439 (99.90%)</td><td class="num">82,016</td><td class="num">28,479</td><td class="num">17,256</td></tr>
      <tr><td><strong>Central-West</strong></td><td class="num">598</td><td class="num">39</td><td class="nowrap">6.52% (4.68–8.81)</td><td class="num">19,384,320 (99.82%)</td><td class="num">35,588</td><td class="num">32,475</td><td class="num">21,075</td></tr>
      <tr class="total"><td>Brazil (Total)</td><td class="num">11,641</td><td class="num">692</td><td class="nowrap">5.94% (5.52–6.39)</td><td class="num">329,352,318 (99.83%)</td><td class="num">549,296</td><td class="num">28,340</td><td class="num">16,157</td></tr>
    </tbody>
  </table>
  <div class="table-note">Note: Strictly 2016–2025 by year of admission/death (SIH/SUS) [13] and year of attendance (SIA/SUS) [14]. Checksum: 329,352,318 pramipexole + 549,296 bromocriptine = 329,901,614 tablets (matches Table 2 exactly). Total active pramipexole mass: 188,078,220 mg. Global five-region chi-squared test on CFR: X&sup2; = 11.53, df = 4, p = 0.0212. Pooled Southeast/South reference stratum: 5.57% CFR, 28,460 tablets/hosp., and 15,950 mg/hosp.</div>
</div>

<div class="fig-wrap">
  {svg_regional_chart(width=620, height=215, compact=False, theme="light", show_title=False)}
  <div class="fig-caption"><strong>Figure 2.</strong> Macro-regional active pramipexole mass per hospitalization (SIA/SUS Subgroup 0604 [14]) paired with PD in-hospital case fatality rate (SIH/SUS ICD-10 G20 [13]), strictly 2016–2025. Descriptive ecological pairing across Brazil's five macro-regions.</div>
</div>

<!-- ==================== 4. DISCUSSION ==================== -->
<h2>4. Discussion</h2>

<h3>4.1 Principal Findings and Literature Context</h3>
<p>Nationally, outpatient dopamine agonist dispensing in Brazil's SUS between 2016 and 2025 closely reflects the external clinical efficacy benchmark. Pramipexole ranked first in the 7-RCT NMA and accounted for 99.83% of tracked tablets, while bromocriptine fell to zero from 2023 onward and ropinirole remained absent from the public CEAF PD formulary. These findings are broadly consistent with the larger 20-RCT systematic review and Bayesian NMA by Ruan et al. [4], which confirmed clinically meaningful off-time and motor gains for non-ergot dopamine agonists over placebo while noting that small networks and overlapping intervals warrant cautious ranking interpretation. In Brazil, pramipexole's dominance also mirrors the 2025 PCDT recommendation [2] and the real-world APAC cohort reported by Chehin et al. [5], in which pramipexole was the most frequently dispensed specialized PD medication.</p>
<p>At the subnational level, however, uniform drug selection did not coincide with uniform dispensing intensity or inpatient lethality. Even after standardizing tablet strengths into active milligrams, the North recorded the lowest dispensing intensity per hospitalization (12,404 mg/hosp.) alongside the highest in-hospital CFR (8.66%). Prior Brazilian literature provides important context for this pattern. Vasconcellos et al. [1] demonstrated lower population-adjusted PD hospitalization rates in the North compared with the South and Southeast (2008–2020), pointing to structural differences in diagnosis, referral, and aging profiles. Chehin et al. [5] similarly observed concentration of SUS PD claims in the Southeast (48.8%) and noted limited specialist density and geographic barriers in the North and Central-West. Beyond neurology specifically, Rover et al. [6] documented pronounced interstate inequalities in CEAF organization, pharmacy decentralization, and access to specialized consultations and diagnostic exams required to sustain PCDT-based care. Taken together, the regional gradient observed here is plausible as an indicator of unequal specialty-care reach rather than evidence of a direct causal effect of tablet supply on inpatient death.</p>
<p>As a secondary administrative observation, the TabNet SIA/SUS <em>Valor apresentado</em> query (2016–2025 processing window) returned monetary values exclusively for bromocriptine 2.5 mg (R$ 885,971.07) and none for any of the three pramipexole strengths. Because CEAF medicines are financed through tripartite federal–state mechanisms and centralized procurement frameworks [6], missing monetary entries in public TabNet summaries do <em>not</em> indicate zero public expenditure; rather, they reflect an administrative reporting limitation that prevents direct unit-cost auditing from aggregate outpatient tables alone.</p>

<h3>4.2 Limitations</h3>
<ul>
  <li><strong>Benchmark dataset scope:</strong> The 7-RCT NMA contains 1–2 trials per edge, limiting power for publication-bias assessment; cabergoline connects to placebo solely through an indirect bromocriptine bridge; and the curated dataset [7] lacks dosing regimens, follow-up duration, adverse-event rates, and risk-of-bias assessments.</li>
  <li><strong>Ecological SUS design (n = 5 macro-regions):</strong> SIH/SUS [13] records admission events rather than deduplicated patients and lacks adjustment for age, disease severity, comorbidities, or coding practices. With only five macro-regions, pairings between active dispensing intensity and CFR are descriptive and hypothesis-generating rather than causal.</li>
  <li><strong>Outpatient administrative boundaries:</strong> TabNet SIA/SUS production tables [14] do not filter by ICD-10 G20 (so residual bromocriptine dispensing may include non-PD endocrine indications), exclude other Subgroup 0604 drug classes, private-sector dispensing, and WHO Defined Daily Doses, and carry a six-month provisional update lag in 2025. Non-capture of basic-component PD therapies such as levodopa dispensed outside CEAF/APAC is a shared structural limitation of SUS administrative datasets [5], underscoring the need for improved data integration across primary and specialized care to evaluate comprehensive PD management. The secondary <em>Valor apresentado</em> query covers the 2016–2025 processing window rather than year of attendance and omits pramipexole monetary values.</li>
</ul>

<!-- ==================== 5. CONCLUSION ==================== -->
<h2>5. Conclusion</h2>
<p>Over 2016–2025, outpatient dopamine agonist dispensing in Brazil's SUS aligned nationally with the off-time efficacy hierarchy of the 7-RCT benchmark, concentrating nearly all approved volume on pramipexole while phasing out bromocriptine. Simultaneously, significant macro-regional disparities persisted in both standardized active-dose dispensing intensity and PD in-hospital case fatality, with the North facing the highest lethality alongside the lowest dispensing intensity per hospitalization. Linking SIH/SUS inpatient records with patient-level SIA-AM outpatient microdata restricted to ICD-10 G20—and incorporating primary-care levodopa and federal procurement prices—represents the key next step to evaluate individual treatment pathways, resource allocation, and clinical outcomes.</p>

<!-- ==================== CODE & REPRODUCIBILITY ==================== -->
<h2>Code &amp; Reproducibility Availability</h2>
<p>All analytical scripts (<code>01_tabnet_rwe_analysis.R</code>, <code>02_dopamine_agonist_nma.R</code>, and <code>03_siasus_dispensing_cost.R</code>), generated CSV/JSON datasets (including the clean <code>Procedure &times; Region &times; Year</code> matrix <code>tabnet_siasus_proc_region_year_2015_2025.csv</code>), 300 DPI figures, and PDF build sources are publicly archived under the MIT License at <a href="https://github.com/leticiarabeloc/neuroquest-parkinsons">github.com/leticiarabeloc/neuroquest-parkinsons</a>. The interactive companion dashboard is accessible at <a href="https://sites.google.com/view/dopamine-agonists-in-parkinson/full-page-embed">sites.google.com/view/dopamine-agonists-in-parkinson/full-page-embed</a>.</p>
<p><em>Technical execution details:</em> All models were run in <strong>R 4.3.3</strong>. The contrast-based multivariate NMA used <code>metafor::rma.mv()</code> (fixed-effect and REML random-effects, shared &tau;&sup2;, &rho; = 0.5) with exact shared-arm covariance <code>Cov = Var(Placebo) = 0.255</code> for three-arm Trial 3 and 20,000-draw Monte Carlo rankograms (<code>seed = 42</code>). Exact Clopper–Pearson 95% confidence intervals used <code>binom.test()</code>. The four queried SIGTAP codes were <code>0604030010</code> (bromocriptine 2.5 mg), <code>0604030045</code> (pramipexole 0.125 mg), <code>0604030053</code> (pramipexole 0.25 mg), and <code>0604030061</code> (pramipexole 1 mg), with cyproterone (<code>0604120010</code>) programmatically verified absent. Strict 2016–2025 reconciliation excluded 5 residual 2015 SIH/SUS deaths (1 North, 3 Southeast, 1 South) and 110,619 residual 2015 SIA/SUS tablets (0 North, 95,607 Northeast, 10,465 Southeast, 510 South, 4,037 Central-West), passing the exact checksum <code>329,901,614 == 329,901,614</code> (Table 2 = Table 3).</p>

<!-- ==================== REFERENCES (VANCOUVER [1]-[14]) ==================== -->
<h2>References</h2>
<ol class="refs-vancouver">
  <li>Vasconcellos PRO, Rizzotto MLF, Taglietti M. Hospitalization and mortality from Parkinson's disease in Brazil from 2008 to 2020. <em>Saude Debate</em>. 2023;47(137):196–206. doi:10.1590/0103-1104202313714I</li>
  <li>Brasil. Ministério da Saúde, Secretaria de Atenção Especializada à Saúde (SAES), Secretaria de Ciência, Tecnologia e Inovação e do Complexo Econômico-Industrial da Saúde (SECTICS). <em>Portaria Conjunta SAES/SECTICS nº 16, de 1 de agosto de 2025: aprova o Protocolo Clínico e Diretrizes Terapêuticas da Doença de Parkinson</em>. Brasília: Ministério da Saúde; 2025. Available from: https://www.gov.br/saude/pt-br/assuntos/pcdt/d/doenca-de-parkinson</li>
  <li>Millan MJ, Maiofiss L, Cussac D, Audinot V, Boutin JA, Newman-Tancredi A. Differential actions of antiparkinson agents at multiple classes of monoaminergic receptor. I. A multivariate analysis of the binding profiles of 14 drugs at 21 native and cloned human receptor subtypes. <em>J Pharmacol Exp Ther</em>. 2002;303(2):791–804. doi:10.1124/jpet.102.039867</li>
  <li>Ruan X, Lin F, Wu D, Chen L, Weng H, Yu J, et al. Comparative efficacy and safety of dopamine agonists in advanced Parkinson's disease with motor fluctuations: a systematic review and network meta-analysis of double-blind randomized controlled trials. <em>Front Neurosci</em>. 2021;15:728083. doi:10.3389/fnins.2021.728083</li>
  <li>Chehin AB, Abrahão LR, Fuga MAM, Almeida ABM, Santos AC, Parmera JB. Demographics, treatment patterns, and healthcare resource utilization in Parkinson's disease: a real-world data study using a claims database. <em>Arq Neuropsiquiatr</em>. 2026;84(1):s00451814375. doi:10.1055/s-0045-1814375</li>
  <li>Rover MRM, Faraco EB, Vargas-Peláez CM, Colussi CF, Storpirtis S, Farias MR, et al. Acesso a medicamentos de alto preço: desigualdades na organização e resultados entre estados brasileiros. <em>Cienc Saude Colet</em>. 2021;26(11). doi:10.1590/1413-812320212611.27402020</li>
  <li>Caceres Rossi R. <em>NeuroDataSets: A comprehensive collection of neuroscience and brain-related datasets</em>. Version 0.3.1 [R package; <code>parkinsons_dopamine_list</code>]. GitHub; 2026. Available from: https://github.com/lightbluetitan/neurodatasets</li>
  <li>Viechtbauer W. Conducting meta-analyses in R with the metafor package. <em>J Stat Softw</em>. 2010;36(3):1–48.</li>
  <li>Franchini AJ, Dias S, Ades AE, Jansen JP, Welton NJ. Accounting for correlation in network meta-analysis with multi-arm trials. <em>Res Synth Methods</em>. 2012;3(2):142–160.</li>
  <li>Dias S, Sutton AJ, Ades AE, Welton NJ. Evidence synthesis for decision making 1: introduction. <em>Med Decis Making</em>. 2013;33(5):597–606.</li>
  <li>R&uuml;cker G, Schwarzer G. Ranking treatments in frequentist network meta-analysis works without resampling methods. <em>BMC Med Res Methodol</em>. 2015;15:58.</li>
  <li>Dias S, Welton NJ, Caldwell DM, Ades AE. Checking consistency in mixed treatment comparison meta-analysis. <em>Stat Med</em>. 2010;29(7–8):932–944.</li>
  <li>Ministério da Saúde (BR), DATASUS/TabNet. <em>Sistema de Informações Hospitalares do SUS (SIH/SUS): Morbidade Hospitalar, CID-10 G20, 2016–2025</em> [excluding 5 residual 2015 deaths]. Brasília: Ministério da Saúde; 2025.</li>
  <li>Ministério da Saúde (BR), DATASUS/TabNet. <em>Sistema de Informações Ambulatoriais do SUS (SIA/SUS): Produção Ambulatorial — Subgrupo 0604 (CEAF: 4 tracked dopamine agonist preparations), Quantidade Aprovada por ano de atendimento (2016–2025) e Valor Apresentado por janela de processamento (2016–2025)</em>. Brasília: Ministério da Saúde; 2025. Available from: https://datasus.saude.gov.br/acesso-a-informacao/producao-ambulatorial-sia-sus/</li>
</ol>

</body>
</html>
"""

DEVPOST_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Dopamine Agonists in Parkinson's: Brazil's SUS Gaps — Summary v6</title>
<style>
  @page {{
    size: Letter;
    margin: 0.36in 0.46in 0.36in 0.46in;
    background: #ffffff;
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #111111;
    font-family: Arial, Helvetica, sans-serif;
    font-size: 8.3pt;
    line-height: 1.32;
  }}
  a {{ color: #1d4ed8; text-decoration: none; }}
  strong {{ color: #111111; }}

  .hero {{
    display: flex;
    align-items: center;
    gap: 12px;
    border-bottom: 1.5px solid #111111;
    padding-bottom: 8px;
    margin-bottom: 9px;
  }}
  .logo-box {{
    width: 44px;
    height: 44px;
    flex: 0 0 44px;
    border-radius: 5px;
    border: 1px solid #d1d5db;
    background: #ffffff;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .logo-box img {{
    width: 100%;
    height: 100%;
    aspect-ratio: 1 / 1;
    object-fit: contain;
    display: block;
  }}
  .eyebrow {{
    font-size: 6.9pt;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #4b5563;
    margin-bottom: 2px;
  }}
  .hero h1 {{
    margin: 0 0 2px 0;
    font-size: 14.5pt;
    line-height: 1.18;
    color: #111111;
    font-weight: 700;
  }}
  .hero .author {{
    margin: 0;
    font-size: 8.2pt;
    color: #374151;
  }}

  h2 {{
    font-size: 9.8pt;
    font-weight: 700;
    color: #111111;
    border-bottom: 0.8px solid #d1d5db;
    padding-bottom: 2px;
    margin: 7pt 0 3.5pt 0;
  }}
  p {{
    margin: 0 0 4.5pt 0;
    text-align: justify;
    hyphens: auto;
  }}
  ul {{
    margin: 2pt 0 5pt 0;
    padding-left: 15pt;
  }}
  li {{
    margin-bottom: 3.5pt;
    text-align: justify;
    hyphens: auto;
  }}

  .flow-row {{
    display: grid;
    grid-template-columns: 1fr 18px 1fr 18px 1fr;
    align-items: stretch;
    gap: 4px;
    margin: 5pt 0 6pt 0;
  }}
  .flow-box {{
    background: #f9fafb;
    border: 1px solid #d1d5db;
    border-top: 2px solid #1e3a8a;
    border-radius: 3px;
    padding: 6px 8px;
    font-size: 7.9pt;
    line-height: 1.32;
    text-align: left;
  }}
  .flow-title {{
    font-size: 7.6pt;
    font-weight: 700;
    color: #1e3a8a;
    margin-bottom: 2px;
    text-transform: uppercase;
    letter-spacing: 0.03em;
  }}
  .flow-arrow {{
    display: flex;
    align-items: center;
    justify-content: center;
    color: #4b5563;
    font-weight: 700;
    font-size: 11pt;
  }}

  .charts {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin: 6pt 0 4pt 0;
  }}
  .fig-cap {{
    font-size: 7.2pt;
    color: #4b5563;
    margin-top: 3px;
    line-height: 1.28;
    text-align: left;
  }}

  .footer {{
    border-top: 1px solid #d1d5db;
    padding-top: 6px;
    margin-top: 7px;
    font-size: 7.1pt;
    color: #374151;
    line-height: 1.34;
    text-align: left;
  }}
  .links-line {{
    font-size: 7.8pt;
    color: #111111;
    margin-bottom: 4px;
    text-align: left;
  }}
  .nowrap {{ white-space: nowrap; }}
</style>
</head>
<body>

<div class="hero">
  <div class="logo-box">
    <img src="{LOGO_DATA_URI}" alt="Project Logo" />
  </div>
  <div>
    <div class="eyebrow">NeuroQuest 2026 &middot; 1-Page Research Summary</div>
    <h1>Dopamine Agonists in Parkinson's: Brazil's SUS Gaps</h1>
    <p class="author"><strong>Letícia Emanuelle Rabelo Cruz</strong> (Universidade Tiradentes) &middot; Strictly 2016–2025 SUS Data &amp; 7-RCT Benchmark</p>
  </div>
</div>

<h2>1. Context &amp; Research Question</h2>
<p>Parkinson's disease (PD) affects an estimated 220,000 individuals in Brazil and generates ongoing specialized outpatient and hospital demand within the Unified Health System (SUS) [1]. Under the 2025 Brazilian clinical guideline (PCDT), pramipexole is the recommended adjunct dopamine agonist (alongside rasagiline and entacapone) dispensed via the Specialized Component of Pharmaceutical Assistance (CEAF) [2], yet regional disparities persist in specialized care and pharmacy coverage [5,6]. <strong>Research question:</strong> <em>How does outpatient dopamine agonist dispensing (SIA/SUS Subgroup 0604) in Brazil's Unified Health System (SUS) from 2016 to 2025 compare with the off-time efficacy hierarchy of a 7-RCT network meta-analysis, and how do active-dose dispensing intensity and Parkinson's disease in-hospital case fatality (SIH/SUS ICD-10 G20) vary across Brazil's five macro-regions?</em></p>

<h2>2. Analytical Workflow</h2>
<div class="flow-row">
  <div class="flow-box">
    <div class="flow-title">1. External 7-RCT Benchmark</div>
    Contrast-based NMA of 7 RCTs (5 comparators, 15 arms, 8 contrasts) ranking adjunct dopamine agonists by daily off-time difference versus placebo [7–12].
  </div>
  <div class="flow-arrow">&rarr;</div>
  <div class="flow-box">
    <div class="flow-title">2. National Formulary Check</div>
    10-year outpatient dispensing audit (SIA/SUS Subgroup 0604, 2016–2025 by year of attendance) across pramipexole (0.125, 0.25, 1 mg) and bromocriptine (2.5 mg) [14].
  </div>
  <div class="flow-arrow">&rarr;</div>
  <div class="flow-box">
    <div class="flow-title">3. Ecological Regional Audit</div>
    Standardized active pramipexole mass per hospitalization (mg/hosp.) paired descriptively with PD in-hospital case fatality (SIH/SUS ICD-10 G20, 2016–2025) across 5 macro-regions [13].
  </div>
</div>

<h2>3. Key Findings</h2>
<ul>
  <li><strong>National alignment with the efficacy hierarchy:</strong> In the 7-RCT NMA (zero heterogeneity, I&sup2; = 0.0%; all node-split p &ge; 0.4553), pramipexole ranked first (&minus;1.81 [&minus;2.46, &minus;1.16] vs. placebo; P-score 98.7%; 95.9% Rank 1 probability), outperforming ropinirole (&minus;1.33, p = 0.014) and bromocriptine (&minus;1.29, p = 0.014). Across <strong>329,901,614</strong> approved SUS tablets in 2016–2025 (matching both annual and regional tables exactly), pramipexole held <strong>99.83%</strong> (329,352,318 tablets; +16.41%), while ergot bromocriptine represented <strong>0.17%</strong> (549,296 tablets) and dropped to zero throughout 2023–2025.</li>
  <li><strong>Macro-regional disparity in dispensing intensity and lethality:</strong> Across <strong>11,641</strong> PD hospitalizations and <strong>692</strong> in-hospital deaths in 2016–2025 (national CFR <strong>5.94%</strong>), lethality varied significantly across Brazil's five macro-regions <span class="nowrap">(X&sup2; = 11.53, df = 4, p = 0.0212)</span>. The North had the highest CFR (<strong>8.66%</strong> vs. 5.57% pooled Southeast/South) alongside <strong>28.4%</strong> fewer tablets/hosp. (20,374 vs. 28,460) and <strong>22.2%</strong> less active pramipexole mass/hosp. (12,404 vs. 15,950 mg). As a secondary administrative note, TabNet's <em>Valor apresentado</em> query (2016–2025 processing window) reported monetary values only for bromocriptine 2.5 mg (R$ 885,971.07), while all three pramipexole strengths returned no monetary record (reporting gap, not zero cost).</li>
</ul>

<div class="charts">
  <div>
    {svg_forest_plot(width=420, height=162, compact=True, theme="light", show_title=False)}
    <div class="fig-cap"><strong>Figure 1.</strong> NMA daily off-time difference vs. placebo (<code>parkinsons_dopamine_list</code> [7]). *Indirect-only bridge via bromocriptine.</div>
  </div>
  <div>
    {svg_regional_chart(width=420, height=162, compact=True, theme="light", show_title=False)}
    <div class="fig-cap"><strong>Figure 2.</strong> Regional active pramipexole mass (mg/hosp.) vs. PD in-hospital CFR (%), strictly 2016–2025 [13,14].</div>
  </div>
</div>

<h2>4. Scope, Limitations &amp; Next Step</h2>
<p>The NMA relies on a curated 7-RCT benchmark without a new systematic search, dosing metadata, or risk-of-bias scoring; cabergoline links to placebo only via bromocriptine. SUS tables are ecological (n = 5 macro-regions; admission events rather than deduplicated patients; unlinked numerator/denominator with no ICD-10 G20 filter on outpatient tables), exclude basic-component levodopa [5] and private-sector dispensing, and carry a six-month 2025 provisional lag. Pairings are descriptive and hypothesis-generating rather than causal. Linking SIH/SUS inpatient records with patient-level SIA-AM microdata (ICD-10 G20) and centralized procurement prices is the next step.</p>

<div class="footer">
  <div class="links-line"><strong>Interactive Dashboard:</strong> <a href="https://sites.google.com/view/dopamine-agonists-in-parkinson/full-page-embed">sites.google.com/view/dopamine-agonists-in-parkinson/full-page-embed</a> &nbsp;|&nbsp; <strong>Full Paper, Code &amp; Data:</strong> <a href="https://github.com/leticiarabeloc/neuroquest-parkinsons">github.com/leticiarabeloc/neuroquest-parkinsons</a></div>
  <strong>References (Vancouver):</strong> [1] Vasconcellos PRO et al. <em>Saude Debate</em>. 2023;47(137):196–206. [2] Brasil MS, Portaria Conjunta SAES/SECTICS nº 16/2025 (PCDT Doença de Parkinson). [3] Millan MJ et al. <em>J Pharmacol Exp Ther</em>. 2002;303(2):791–804. [4] Ruan X et al. <em>Front Neurosci</em>. 2021;15:728083. [5] Chehin AB et al. <em>Arq Neuropsiquiatr</em>. 2026;84(1):s00451814375. [6] Rover MRM et al. <em>Cienc Saude Colet</em>. 2021;26(11). [7] Caceres Rossi R. <em>NeuroDataSets v0.3.1</em>. 2026. [8] Viechtbauer W. <em>J Stat Softw</em>. 2010;36(3):1–48. [9] Franchini AJ et al. <em>Res Synth Methods</em>. 2012;3(2):142–160. [10] Dias S et al. <em>Med Decis Making</em>. 2013;33(5):597–606. [11] R&uuml;cker G, Schwarzer G. <em>BMC Med Res Methodol</em>. 2015;15:58. [12] Dias S et al. <em>Stat Med</em>. 2010;29(7–8):932–944. [13–14] Ministério da Saúde (BR), DATASUS/TabNet: SIH/SUS ICD-10 G20 &amp; SIA/SUS Subgroup 0604 (2016–2025).
</div>

</body>
</html>
"""


def render_pdf(html_content: str, stem: str):
    html_path = DOCS_DIR / f"{stem}.html"
    pdf_path = DOCS_DIR / f"{stem}.pdf"
    html_path.write_text(html_content, encoding="utf-8")
    cmd = [
        "/usr/bin/google-chrome",
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    size = pdf_path.stat().st_size
    print(f"Generated {pdf_path} ({size:,} bytes)")
    if res.stderr.strip():
        print("  chrome stderr:", res.stderr.strip()[:250])


if __name__ == "__main__":
    render_pdf(PAPER_HTML, "parkinsons-nma-sus-paper-v31")
    render_pdf(DEVPOST_HTML, "devpost-summary-1page-v6")
