#!/usr/bin/env python3
"""Build single-focus NeuroQuest 2026 PDFs:
- parkinsons-nma-sus-paper-v30.pdf (8 pages, white academic Arial 12pt theme, Vancouver [1]-[9])
- devpost-summary-1page-v5.pdf (strictly 1 page, dark-purple theme, Vancouver [1]-[9])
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


def svg_forest_plot(width=520, height=225, compact=False, theme="dark"):
    """Inline SVG forest plot for NMA effects vs. Placebo."""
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
    pad_l = 128 if not compact else 108
    pad_r = 22
    pad_t = 30 if not compact else 28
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
        f'<text x="{width/2}" y="17" text-anchor="middle" fill="{title_col}" font-size="{11.5 if not compact else 10.5}" font-weight="700">'
        'Dopamine Agonist Efficacy vs. Placebo (Network Meta-Analysis)</text>',
    ]

    for t in ticks:
        tx = sx(t)
        is_zero = abs(t) < 1e-9
        stroke = zero_col if is_zero else grid_col
        dash = 'stroke-dasharray="4,3"' if is_zero else ""
        sw = "1.2" if is_zero else "0.8"
        parts.append(f'<line x1="{tx:.1f}" y1="{pad_t}" x2="{tx:.1f}" y2="{height - pad_b}" stroke="{stroke}" stroke-width="{sw}" {dash}/>')
        parts.append(f'<text x="{tx:.1f}" y="{height - pad_b + 13}" text-anchor="middle" fill="{tick_col}" font-size="{9.5 if not compact else 8.6}">{t:.1f}</text>')

    parts.append(
        f'<text x="{(pad_l + width - pad_r)/2}" y="{height - 6}" text-anchor="middle" fill="{sub_col if light else "#c4b5fd"}" font-size="{9.4 if not compact else 8.4}">'
        'Mean Off-Time Reduction vs. Placebo (More Negative = Better)</text>'
    )

    for i, (name, sub, est, lo, hi, col) in enumerate(rows):
        cy = pad_t + row_step * (i + 0.5)
        x_lo, x_hi, x_est = sx(lo), sx(hi), sx(est)
        parts.append(f'<text x="{pad_l - 8}" y="{cy - 2}" text-anchor="end" fill="{label_col}" font-size="{10.5 if not compact else 9.4}" font-weight="600">{name}</text>')
        parts.append(f'<text x="{pad_l - 8}" y="{cy + 10}" text-anchor="end" fill="{sub_col}" font-size="{8.7 if not compact else 7.9}">({sub})</text>')
        parts.append(f'<line x1="{x_lo:.1f}" y1="{cy:.1f}" x2="{x_hi:.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>')
        parts.append(f'<line x1="{x_lo:.1f}" y1="{cy-4:.1f}" x2="{x_lo:.1f}" y2="{cy+4:.1f}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'<line x1="{x_hi:.1f}" y1="{cy-4:.1f}" x2="{x_hi:.1f}" y2="{cy+4:.1f}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{x_est:.1f}" cy="{cy:.1f}" r="4.5" fill="{col}" stroke="{dot_stroke}" stroke-width="1.2"/>')
        val_txt = f"{est:.2f} [{lo:.2f}, {hi:.2f}]"
        parts.append(f'<text x="{x_est:.1f}" y="{cy - 8:.1f}" text-anchor="middle" fill="{val_col}" font-size="{8.6 if not compact else 7.9}">{val_txt}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def svg_regional_chart(width=520, height=230, compact=False, theme="dark"):
    """Inline SVG combo chart: Active Pramipexole mg/hosp (bars) vs. In-Hospital CFR % (line)."""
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
    regions = [
        ("North", 12404, 8.66, True),
        ("Northeast", 16333, 7.11, False),
        ("Southeast", 15346, 5.57, False),
        ("South", 17256, 5.57, False),
        ("Central-West", 21078, 6.52, False),
    ]
    pad_l = 48 if not compact else 42
    pad_r = 40 if not compact else 36
    pad_t = 34 if not compact else 30
    pad_b = 34 if not compact else 30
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
        f'<text x="{width/2}" y="16" text-anchor="middle" fill="{title_col}" font-size="{11.2 if not compact else 10.2}" font-weight="700">'
        'Active Pramipexole (mg/Hosp.) vs. In-Hospital CFR (%) by Region</text>',
        f'<rect x="{width/2 - 145}" y="22" width="8" height="7" rx="1" fill="{bar_hi}"/>'
        f'<text x="{width/2 - 133}" y="28.5" fill="{legend_col}" font-size="8">North (lowest mg)</text>'
        f'<rect x="{width/2 - 48}" y="22" width="8" height="7" rx="1" fill="{bar_lo}"/>'
        f'<text x="{width/2 - 36}" y="28.5" fill="{legend_col}" font-size="8">Other regions</text>'
        f'<line x1="{width/2 + 34}" y1="25.5" x2="{width/2 + 48}" y2="25.5" stroke="{line_col}" stroke-width="2"/>'
        f'<circle cx="{width/2 + 41}" cy="25.5" r="2.5" fill="{line_col}"/>'
        f'<text x="{width/2 + 52}" y="28.5" fill="{legend_col}" font-size="8">CFR (%)</text>',
    ]

    for t in [0, 5000, 10000, 15000, 20000, 25000]:
        gy = sy_mg(t)
        parts.append(f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{width - pad_r}" y2="{gy:.1f}" stroke="{grid_col}" stroke-width="0.8"/>')
        lbl = f"{int(t/1000)}k" if t > 0 else "0"
        parts.append(f'<text x="{pad_l - 6}" y="{gy + 3:.1f}" text-anchor="end" fill="{axis_l_col}" font-size="8.5">{lbl}</text>')

    for t in [0, 2, 4, 6, 8, 10]:
        gy = sy_cfr(t)
        parts.append(f'<text x="{width - pad_r + 6}" y="{gy + 3:.1f}" text-anchor="start" fill="{axis_r_col}" font-size="8.5">{t}%</text>')

    parts.append(
        f'<text x="12" y="{pad_t + plot_h/2}" text-anchor="middle" fill="{axis_l_col}" font-size="8.5" '
        f'transform="rotate(-90 12 {pad_t + plot_h/2})">Active Pramipexole (mg/hosp.)</text>'
    )
    parts.append(
        f'<text x="{width - 9}" y="{pad_t + plot_h/2}" text-anchor="middle" fill="{axis_r_col}" font-size="8.5" '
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
        parts.append(f'<text x="{cx:.1f}" y="{by + bh/2 + 2:.1f}" text-anchor="middle" fill="{txt_col}" font-size="{8.6 if not compact else 8.0}" font-weight="700">{mg:,} mg</text>')
        parts.append(f'<text x="{cx:.1f}" y="{height - pad_b + 14:.1f}" text-anchor="middle" fill="{region_col}" font-size="{9.3 if not compact else 8.4}" font-weight="600">{name}</text>')
        line_pts.append((cx, sy_cfr(cfr), cfr))

    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in line_pts)
    parts.append(f'<polyline points="{poly}" fill="none" stroke="{line_col}" stroke-width="2.2" stroke-linejoin="round"/>')
    for x, y, cfr in line_pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.0" fill="{dot_fill}" stroke="{line_col}" stroke-width="2"/>')
        parts.append(f'<rect x="{x - 19:.1f}" y="{y - 20:.1f}" width="38" height="14" rx="3" fill="{lbl_bg}" stroke="{lbl_border}" stroke-width="0.8"/>')
        parts.append(f'<text x="{x:.1f}" y="{y - 10:.1f}" text-anchor="middle" fill="{lbl_txt}" font-size="8.4" font-weight="700">{cfr:.2f}%</text>')

    parts.append("</svg>")
    return "\n".join(parts)


PAPER_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Agonists &amp; Regional Gaps in Brazil's SUS Parkinson Care — v30</title>
<style>
  @page {{
    size: Letter;
    margin: 0.8in 0.8in 0.8in 0.8in;
    background: #ffffff;
    @top-right {{
      content: "Agonists & Regional Gaps in Brazil's SUS Parkinson Care";
      color: #4b5563;
      font-family: Arial, Helvetica, sans-serif;
      font-size: 8.5pt;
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
    line-height: 1.45;
    text-align: left;
  }}
  a {{
    color: #1d4ed8;
    text-decoration: none;
  }}
  code {{
    font-family: "Courier New", Courier, monospace;
    font-size: 10.2pt;
    background: #f3f4f6;
    color: #111827;
    padding: 0.5pt 2.5pt;
    border-radius: 2px;
  }}
  strong {{ color: #111111; }}

  .hero {{
    display: flex;
    align-items: center;
    gap: 14px;
    background: #ffffff;
    border: none;
    border-bottom: 1.5px solid #111111;
    padding: 0 0 10pt 0;
    margin-bottom: 12pt;
  }}
  .logo-box {{
    width: 52px;
    height: 52px;
    flex: 0 0 52px;
    border-radius: 6px;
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
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #4b5563;
    margin-bottom: 2pt;
    text-align: left;
  }}
  .hero h1 {{
    margin: 0 0 3pt 0;
    font-size: 15.5pt;
    line-height: 1.2;
    color: #111111;
    font-weight: 700;
    text-align: left;
  }}
  .hero .subtitle {{
    font-size: 10.5pt;
    color: #374151;
    margin: 0 0 4pt 0;
    text-align: left;
  }}
  .hero .meta {{
    font-size: 9.5pt;
    color: #374151;
    margin: 0;
    text-align: left;
  }}
  .hero .meta a {{
    color: #1d4ed8;
    text-decoration: none;
  }}

  .abstract-box {{
    background: #ffffff;
    border: none;
    border-bottom: 1px solid #d1d5db;
    padding: 0 0 10pt 0;
    margin-bottom: 14pt;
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
    font-size: 11.2pt;
    line-height: 1.44;
    margin: 0 0 8pt 0;
    text-align: justify;
    hyphens: auto;
    color: #111111;
  }}
  .keywords {{
    font-size: 10pt;
    color: #374151;
    margin-top: 6pt;
    padding-top: 0;
    border-top: none;
    text-align: left;
    line-height: 1.38;
  }}

  h2 {{
    font-size: 13pt;
    font-weight: 700;
    color: #111111;
    border: none;
    border-bottom: 1px solid #d1d5db;
    background: none;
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
    border-left: none;
    border-right: none;
  }}
  table.compact-table {{
    font-size: 7.7pt;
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
    padding: 4pt 3pt;
  }}
  td {{
    padding: 4pt 4pt;
    border-bottom: 0.5px solid #e5e7eb;
    color: #111111;
    vertical-align: top;
  }}
  td code {{
    font-size: 8.2pt;
    background: none;
    padding: 0;
  }}
  tr.subtotal td {{
    background: #f9fafb;
    font-weight: 700;
    color: #111111;
    border-top: 0.8px solid #9ca3af;
    border-bottom: 0.8px solid #9ca3af;
  }}
  tr.total td {{
    background: #f3f4f6;
    font-weight: 700;
    color: #111111;
    border-top: 1px solid #111111;
    border-bottom: none;
  }}
  .nowrap {{ white-space: nowrap; }}
  .num {{ text-align: right; white-space: nowrap; }}
  .table-note {{
    font-size: 8.8pt;
    color: #4b5563;
    font-style: italic;
    margin-top: 4pt;
    line-height: 1.35;
    text-align: left;
  }}

  .fig-wrap {{
    margin: 10pt 0 12pt 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .fig-caption {{
    font-size: 9.5pt;
    color: #374151;
    margin-top: 4pt;
    line-height: 1.38;
    text-align: left;
  }}

  .refs-vancouver {{
    margin: 6pt 0 0 0;
    padding-left: 20pt;
    font-size: 10pt;
    line-height: 1.4;
  }}
  .refs-vancouver li {{
    margin-bottom: 5pt;
    color: #111111;
    text-align: left;
    overflow-wrap: anywhere;
  }}
  .refs-vancouver li::marker {{
    color: #111111;
    font-weight: 700;
  }}
  .page-break {{ page-break-before: always; break-before: page; }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: TITLE, ABSTRACT & INTRODUCTION ==================== -->
<div class="hero">
  <div class="logo-box">
    <img src="{LOGO_DATA_URI}" alt="NeuroQuest Project Logo" />
  </div>
  <div>
    <div class="eyebrow">NeuroQuest 2026 &middot; Public Health Systems Research</div>
    <h1>Agonists &amp; Regional Gaps in Brazil's SUS Parkinson Care</h1>
    <p class="subtitle">Dopamine Agonist Efficacy vs. Real-World Access and Cost Transparency in Parkinson's Disease (2016–2025)</p>
    <p class="meta"><strong>Author:</strong> Letícia Emanuelle Rabelo Cruz (Brazil) &nbsp;|&nbsp; <strong>Code &amp; Data:</strong> <a href="https://github.com/leticiarabeloc/neuroquest-parkinsons">github.com/leticiarabeloc/neuroquest-parkinsons</a></p>
  </div>
</div>

<div class="abstract-box">
  <h2>Abstract</h2>
  <p>Pramipexole shows substantially stronger efficacy evidence than competing adjunct dopamine agonists in Parkinson's disease (PD) randomized controlled trials (RCTs) while avoiding the off-target safety liabilities of ergot derivatives, yet trial rankings alone cannot confirm whether a universal public health system translates that evidence into practice. To evaluate how evidence-aligned, transparent, and equitable the current pharmaceutical strategy of Brazil's Unified Health System (SUS) is for Parkinson's disease, a contrast-based Network Meta-Analysis (NMA) of 7 RCTs (5 comparators, 15 arms, 8 contrasts; accounting for exact shared-arm covariance in the 3-arm trial, ranking treatments by efficacy probability, and testing direct-versus-indirect consistency) was audited against 10 years (2016–2025) of DATASUS/TabNet records pairing outpatient agonist dispensing and reported monetary values (SIA/SUS Subgroup 0604) with in-hospital PD admissions and deaths (SIH/SUS ICD-10 G20) across Brazil's five macro-regions, standardized into active pramipexole milligrams per hospitalization. In the NMA, pramipexole ranked #1 with zero heterogeneity (P-score 98.7%, 95.9% Rank 1 probability, I&sup2; = 0.0%), outperforming Placebo (&minus;1.81 [&minus;2.46, &minus;1.16], p &lt; 0.0001), ropinirole (&minus;1.33, p = 0.014), and bromocriptine (&minus;1.29, p = 0.014). Nationally, SUS mirrored this hierarchy across 329.9M tablets (2016–2025 annual series), with pramipexole at 99.83% (+16.41%), ergot bromocriptine falling to zero in 2023–2025, and ropinirole absent; however, TabNet reported monetary values <em>only</em> for bromocriptine (R$ 885,971.07) and none for pramipexole, exposing an administrative cost-reporting blind spot. Across 11,641 PD hospitalizations (692 deaths; 5.94% national Case Fatality Rate [CFR]), lethality varied significantly across all five macro-regions (X&sup2; = 11.53, df = 4, p = 0.0212), with the North recording the highest CFR (8.66% vs. 5.57% pooled Southeast/South) alongside ~28% fewer tablets/hosp. (20,374 vs. ~28,461) and ~22% less active pramipexole mass/hosp. (12,404 vs. ~15,951 mg). SUS's current pharmaceutical strategy is evidence-aligned in national drug selection but remains constrained by a public cost-transparency blind spot and persistent regional inequity.</p>
  <div class="keywords"><strong>Keywords:</strong> Parkinson Disease &middot; Network Meta-Analysis [Publication Type] &middot; Dopamine Agonists [Pharmacological Action] &middot; Public Health Systems Research</div>
</div>

<h2>1. Introduction</h2>
<p>In Parkinson's disease (PD), chronic levodopa eventually leads to motor fluctuations, prompting clinicians to add an adjunct dopamine agonist. Choosing among agonists requires balancing efficacy against receptor selectivity: multivariate binding profiling across 21 monoaminergic subtypes separates selective <strong>non-ergot D2/D3 agonists</strong> (pramipexole, ropinirole) from broad-binding <strong>ergot-derived D2 agents</strong> (cabergoline, bromocriptine) [1]. Whereas pramipexole exhibits high selectivity for hD3 (pKi = 7.98) and negligible serotonergic/adrenergic affinity (pKi &lt; 5), ergot derivatives bind potently to 5-HT2A/2B/2C receptors (and &alpha;1-adrenoceptors for bromocriptine)—profiles linked to cardiac valvulopathy, fibrosis, and cardiovascular adverse effects [1].</p>
<p>When one medication demonstrates markedly stronger efficacy evidence and cleaner receptor selectivity than competing options, a universal public health system should prioritize it—and deliver it fairly. This study addresses a single overarching question: <em>How evidence-aligned, transparent, and equitable is the current pharmaceutical strategy of Brazil's Unified Health System (SUS) for Parkinson's disease?</em> To answer this question coherently, a clinical efficacy benchmark (NMA of 7 RCTs) is audited against 10 years of Brazilian SUS data (DATASUS/TabNet, 2016–2025) across three linked checks: drug selection (whether SUS dispenses the #1 agonist and phases out weaker ergot agents), cost visibility (whether public TabNet records allow auditing BRL spent against efficacy), and regional equity (whether active-dose access reaches all five macro-regions equitably relative to inpatient lethality).</p>

<h2>2. Methods</h2>
<p>The study links a contrast-based NMA of publicly curated RCT data [2–7] with national DATASUS/TabNet surveillance records [8,9] in a single unified audit. Because the NMA uses a pre-packaged benchmark dataset (<code>NeuroDataSets::parkinsons_dopamine_list</code>, v0.3.1 [2]), no de novo literature search, PROSPERO registration, or study-level risk-of-bias scoring was performed.</p>

<h3>2.1 Clinical Efficacy Benchmark (RCT Network Meta-Analysis)</h3>
<p>The benchmark dataset comprises <strong>7 RCTs, 5 treatments, 15 arms, and 8 contrasts</strong> [2] comparing Placebo, pramipexole, ropinirole, bromocriptine, and cabergoline. Studies 1–2 compare active drugs against Placebo; Study 3 is a 3-arm trial (pramipexole and bromocriptine vs. Placebo); Studies 4–5 compare bromocriptine vs. ropinirole; and Studies 6–7 compare cabergoline vs. bromocriptine, providing an indirect bridge from cabergoline to Placebo. A contrast-based multivariate NMA was fitted in <strong>R 4.3.3</strong> using <code>metafor::rma.mv()</code> [3] under both fixed-effect (FE) and random-effects (REML, shared &tau;&sup2;, &rho; = 0.5) specifications. For 3-arm Study 3, the exact shared-arm covariance (<strong>Cov = Var(Placebo) = 0.255</strong>) prevented double-counting the control arm [4,5]. Primary outcomes were mean off-time difference versus Placebo (negative values favoring active treatment), P-scores [6], and 20,000-draw Monte Carlo rankograms (seed = 42). Heterogeneity and consistency were assessed via Cochran's Q, I&sup2;, and back-calculation node-splitting [7].</p>

<h3>2.2 Brazilian SUS Public-Health Audit (DATASUS/TabNet, 2016–2025)</h3>
<p>Ten years of public SUS records across Brazil's five macro-regions (North, Northeast, Southeast, South, Central-West) were extracted from DATASUS/TabNet. Inpatient burden came from SIH/SUS [8] for ICD-10 G20 admissions and deaths (2016–2025; 5 deaths from 2015 excluded so numerator and denominator align exactly). Outpatient dispensing and monetary reporting came from SIA/SUS CEAF Subgroup 0604 [9] across the targeted four-code subset: pramipexole (<code>0604030045</code> [0.125 mg], <code>0604030053</code> [0.25 mg], and <code>0604030061</code> [1 mg]) and bromocriptine (<code>0604030010</code> [2.5 mg]). The annual 2016–2025 volume audit (excluding 110,619 residual 2015 tablets) was analyzed separately from the consolidated 2015–2025 regional cross-tabulation. To remove dose-size bias across tablet strengths, active pramipexole mass was standardized as <code>0.125&times;Q<sub>0.125</sub> + 0.25&times;Q<sub>0.25</sub> + 1.0&times;Q<sub>1</sub></code>. Regional lethality differences were tested with a global 5-region chi-squared test and exact Clopper-Pearson 95% confidence intervals (<code>binom.test()</code>), paired with an SIA/SUS <em>Valor apresentado</em> query (2016–2025). Primary SUS metrics were formulary share (%) and 2016–2025 trajectory, presented monetary value (BRL), in-hospital Case Fatality Rate (CFR = 100 &times; Deaths / Hospitalizations), tablets per hospitalization, and active pramipexole milligrams per hospitalization.</p>


<h2>3. Results</h2>

<h3>3.1 Clinical Benchmark: Pramipexole Clearly Leads the Evidence</h3>
<p>Across the 7-RCT network, <strong>pramipexole</strong> demonstrated substantially stronger efficacy than every direct comparator, ranking #1 with a <strong>P-score of 98.7%</strong> and a <strong>95.9% probability of being the best treatment</strong>. Versus Placebo, pramipexole achieved a mean off-time difference of <strong>&minus;1.81 [&minus;2.46, &minus;1.16]</strong> (p &lt; 0.0001). In pairwise network comparisons, pramipexole also outperformed ropinirole (&minus;1.33 [&minus;2.40, &minus;0.27], p = 0.014) and bromocriptine (&minus;1.29 [&minus;2.31, &minus;0.26], p = 0.014). Its contrast versus cabergoline (&minus;0.99 [&minus;2.09, 0.11], p = 0.079) crossed the null and rests solely on an indirect bromocriptine bridge.</p>

<div class="fig-wrap">
  {svg_forest_plot(width=620, height=235, compact=False, theme="light")}
  <div class="fig-caption"><strong>Figure 1.</strong> Contrast-based NMA forest plot of adjunct dopamine agonists vs. Placebo (<code>NeuroDataSets::parkinsons_dopamine_list</code>, v0.3.1 [2]). More negative values indicate greater daily off-time reduction. *Cabergoline connects to Placebo solely via an indirect bromocriptine bridge (Studies 6–7).</div>
</div>

<div class="table-wrap">
  <div class="table-caption">Table 1. Network Meta-Analysis Efficacy Rankings and Posterior Rank Probabilities (7 RCTs, 15 Arms)</div>
  <table>
    <thead>
      <tr>
        <th style="width:18%;">Treatment</th>
        <th style="width:16%;">Class</th>
        <th style="width:24%;">Effect vs. Placebo [95% CI]</th>
        <th class="num" style="width:10%;">P-score</th>
        <th class="num" style="width:10%;">P(Rank 1)</th>
        <th class="num" style="width:10%;">P(Rank 2)</th>
        <th class="num" style="width:12%;">P(Rank 5)</th>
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
  <div class="table-note">Note: Negative mean differences favor active treatment on adjunct off-time reduction [4,5]. Global heterogeneity/inconsistency: Q = 2.289 (df = 4, p = 0.6827), I&sup2; = 0.0%, &tau;&sup2; = 0.0000 (FE and REML converged identically). Back-calculation node-splitting p-values: ropinirole vs. Placebo p = 0.7133; pramipexole vs. Placebo p = 0.7133; bromocriptine vs. Placebo p = 0.4553; bromocriptine vs. ropinirole p = 0.7133. *Indirect-only bridge via bromocriptine.</div>
</div>


<h3>3.2 National SUS Alignment &amp; Cost-Reporting Gap (SIA/SUS)</h3>
<p><strong>Annual dispensing (2016–2025, excluding 110,619 residual 2015 tablets):</strong> Across <strong>329,901,614</strong> approved dopamine agonist tablets in the targeted four-code Subgroup 0604 subset (Table 2), Brazil's SUS strongly matched the NMA hierarchy. #1-ranked non-ergot <strong>pramipexole</strong> held <strong>99.83%</strong> of total volume (329,352,318 tablets; +16.41% from 2016 to 2025), led by 0.25 mg (48.86%) and 1 mg (43.91%). #3-ranked ergot <strong>bromocriptine 2.5 mg</strong> accounted for <strong>0.17%</strong> (549,296 tablets), declining from 172,963 in 2016 to 686 in 2022 and <strong>zero in 2023–2025</strong>. Ropinirole (#4) is absent from CEAF 06.04.03, and cabergoline 0.5 mg (<code>0604030037</code>) is primarily used for hyperprolactinemia.</p>

<div class="table-wrap">
  <div class="table-caption">Table 2. Annual Outpatient Dispensing &amp; TabNet Presented Monetary Value (SIA/SUS Subgroup 0604, 2016–2025)</div>
  <table>
    <thead>
      <tr>
        <th style="width:28%;">SIGTAP Procedure (Code)</th>
        <th class="num" style="width:14%;">Tablets (2016–25)</th>
        <th class="num" style="width:9%;">Share</th>
        <th class="num" style="width:12%;">2016 Vol.</th>
        <th class="num" style="width:12%;">2025 Vol.</th>
        <th style="width:12%;">Trajectory</th>
        <th class="num" style="width:13%;">Presented Value</th>
      </tr>
    </thead>
    <tbody>
      <tr><td>Pramipexole 0.25 mg (<code>0604030053</code>)</td><td class="num">161,192,570</td><td class="num">48.86%</td><td class="num">15,864,137</td><td class="num">18,578,985</td><td class="nowrap">+17.11%</td><td class="num">Unreported*</td></tr>
      <tr><td>Pramipexole 1 mg (<code>0604030061</code>)</td><td class="num">144,868,696</td><td class="num">43.91%</td><td class="num">14,314,406</td><td class="num">15,488,195</td><td class="nowrap">+8.20%</td><td class="num">Unreported*</td></tr>
      <tr><td>Pramipexole 0.125 mg (<code>0604030045</code>)</td><td class="num">23,291,052</td><td class="num">7.06%</td><td class="num">1,899,795</td><td class="num">3,275,623</td><td class="nowrap">+72.42%</td><td class="num">Unreported*</td></tr>
      <tr class="subtotal"><td>Subtotal Pramipexole (3 doses)</td><td class="num">329,352,318</td><td class="num">99.83%</td><td class="num">32,078,338</td><td class="num">37,342,803</td><td class="nowrap">+16.41%</td><td class="num">Unreported*</td></tr>
      <tr><td>Bromocriptine 2.5 mg (<code>0604030010</code>)</td><td class="num">549,296</td><td class="num">0.17%</td><td class="num">172,963</td><td class="num">0</td><td class="nowrap">0 since 2023</td><td class="num">R$ 885,971.07</td></tr>
      <tr class="total"><td>Total (2016–2025 Annual Series)</td><td class="num">329,901,614</td><td class="num">100.00%</td><td class="num">32,251,301</td><td class="num">37,342,803</td><td class="nowrap">+15.79%</td><td class="num">R$ 885,971.07*</td></tr>
    </tbody>
  </table>
  <div class="table-note">Note: Annual series excludes 110,619 residual 2015 tablets (336 bromocriptine; 8,040 pramipexole 0.125 mg; 51,520 pramipexole 0.25 mg; 50,723 pramipexole 1 mg) [9]. *In TabNet SIA/SUS "Valor apresentado" (2016–2025), all three pramipexole codes returned no monetary value—an administrative reporting gap, not zero public cost.</div>
</div>

<p><strong>Cost-reporting blind spot:</strong> When querying SIA/SUS <em>Valor apresentado por Procedimento e Região</em> (2016–2025) across those same four codes, <strong>only bromocriptine 2.5 mg returned monetary values</strong>, totaling <strong>R$ 885,971.07</strong> before its 2023 phase-out (74.7% in the Southeast: R$ 662,177.39). All three pramipexole codes returned no monetary record—preventing direct BRL-per-efficacy auditing from TabNet alone.</p>

<h3>3.3 Regional Delivery vs. In-Hospital Lethality (Unified Regional Audit)</h3>
<p>Between 2016 and 2025, Brazil's SUS recorded <strong>11,641 PD hospitalizations</strong> and <strong>692 in-hospital deaths</strong> (national CFR <strong>5.94%</strong>, 95% CI [5.52%–6.39%]), with significant global heterogeneity across the five macro-regions (<strong>X&sup2; = 11.53, df = 4, p = 0.0212</strong>). Although pramipexole exceeded 99.7% of agonist share in every region (Table 3), <em>delivery intensity</em> diverged sharply: the North suffered the highest CFR (<strong>8.66%</strong> vs. <strong>5.57%</strong> pooled Southeast/South) while receiving <strong>20,374 tablets/hosp.</strong> (~28% below pooled Southeast/South at ~28,461) and <strong>12,404 mg active pramipexole/hosp.</strong> (~22% below pooled Southeast/South at ~15,951 mg, and below the national average of 16,162 mg).</p>

<div class="table-wrap">
  <div class="table-caption">Table 3. Unified Macro-Regional Audit: Inpatient Burden (SIH/SUS 2016–2025) vs. Outpatient Dispensing &amp; Bromocriptine Value (SIA/SUS 2015–2025)</div>
  <table class="compact-table">
    <thead>
      <tr>
        <th style="width:12%;">Region</th>
        <th class="num" style="width:8%;">Hosp. (n)</th>
        <th class="num" style="width:9%;">Deaths*</th>
        <th class="nowrap" style="width:15%;">CFR % (95% CI)</th>
        <th class="num" style="width:15%;">Pram. Tab. (%)</th>
        <th class="num" style="width:12%;">Bromo. Tab.</th>
        <th class="num" style="width:11%;">Bromo. R$</th>
        <th class="num" style="width:9%;">Tab./Hosp.</th>
        <th class="num" style="width:9%;">mg/Hosp.</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><strong>North</strong></td><td class="num">358</td><td class="num">31</td><td class="nowrap">8.66% (5.96–12.07)</td><td class="num">7,293,799 (100.0%)</td><td class="num">60</td><td class="num">82.80</td><td class="num">20,374</td><td class="num">12,404</td></tr>
      <tr><td><strong>Northeast</strong></td><td class="num">1,729</td><td class="num">123</td><td class="nowrap">7.11% (5.95–8.43)</td><td class="num">48,378,776 (99.96%)</td><td class="num">17,747</td><td class="num">26,982.36</td><td class="num">27,991</td><td class="num">16,333</td></tr>
      <tr><td><strong>Southeast</strong></td><td class="num">6,120</td><td class="num">341</td><td class="nowrap">5.57% (5.01–6.18)</td><td class="num">173,717,748 (99.76%)</td><td class="num">414,193</td><td class="num">662,177.39</td><td class="num">28,453</td><td class="num">15,346</td></tr>
      <tr><td><strong>South</strong></td><td class="num">2,836</td><td class="num">158</td><td class="nowrap">5.57% (4.76–6.48)</td><td class="num">80,683,949 (99.90%)</td><td class="num">82,016</td><td class="num">138,348.20</td><td class="num">28,479</td><td class="num">17,256</td></tr>
      <tr><td><strong>Central-West</strong></td><td class="num">598</td><td class="num">39</td><td class="nowrap">6.52% (4.68–8.81)</td><td class="num">19,388,329 (99.82%)</td><td class="num">35,616</td><td class="num">58,380.32</td><td class="num">32,482</td><td class="num">21,078</td></tr>
      <tr class="total"><td>Brazil (Total)</td><td class="num">11,641</td><td class="num">692</td><td class="nowrap">5.94% (5.52–6.39)</td><td class="num">329,462,601 (99.83%)</td><td class="num">549,632</td><td class="num">885,971.07</td><td class="num">28,349</td><td class="num">16,162</td></tr>
    </tbody>
  </table>
  <div class="table-note">Note: *Excludes 5 deaths from 2015 (1 North, 3 Southeast, 1 South) so CFR numerator and denominator match 2016–2025 exactly [8]. Global 5-region chi-squared test: X&sup2; = 11.53, df = 4, p = 0.0212. Consolidated regional SIA/SUS totals (330,012,233 tablets; 188,142,828 mg active pramipexole) retain the 110,619 residual 2015 tablets excluded from Table 2 [9]. Pooled Southeast/South reference averages: ~28,461 tablets/hosp., ~15,951 mg/hosp., and 5.57% CFR. Presented BRL values reflect SIA/SUS 2016–2025 output (bromocriptine only).</div>
</div>


<div class="fig-wrap">
  {svg_regional_chart(width=620, height=235, compact=False, theme="light")}
  <div class="fig-caption"><strong>Figure 2.</strong> Regional active pramipexole mass per hospitalization (SIA/SUS Subgroup 0604, 4 dopamine agonist codes [9]) paired with in-hospital PD Case Fatality Rate (SIH/SUS ICD-10 G20, 2016–2025 [8]). The North shows the lowest active mass/hosp. (12,404 mg) alongside the highest CFR (8.66%).</div>
</div>

<h2>4. Discussion</h2>

<h3>4.1 Principal Findings</h3>
<p><strong>Drug selection:</strong> Pramipexole's clear lead in the NMA (P-score 98.7%, I&sup2; = 0.0%) aligns with its selective non-ergot D2/D3 binding profile without the serotonergic valvulopathy or &alpha;1-adrenergic liabilities of ergot agents [1]. Brazil's SUS CEAF formulary matches this evidence: pramipexole represents 99.83% of approved agonist tablets, ergot bromocriptine dropped to zero in 2023–2025, and lower-ranked ropinirole (#4) is absent. Because TabNet lacks ICD-10 G20 filtering on outpatient tables, bromocriptine's residual 0.17% likely includes non-PD endocrine indications.</p>
<p><strong>Cost transparency:</strong> Determining whether SUS spending favors less effective drugs is <em>only partially possible</em> from public TabNet aggregates. While TabNet records <strong>R$ 885,971.07</strong> in presented billing for #3-ranked bromocriptine prior to 2023, <strong>all three pramipexole codes return no monetary value</strong> despite 329.4M tablets approved. This does <em>not</em> imply pramipexole is free; it exposes an administrative reporting gap in TabNet (e.g., centralized procurement or zero-tariff billing) that blocks direct BRL-per-efficacy auditing without external procurement records.</p>
<p><strong>Regional equity:</strong> Choosing the right drug nationally does not guarantee equal delivery. Even after standardizing across 0.125, 0.25, and 1 mg tablet strengths into active milligrams, the North received <strong>~22% less pramipexole mass per hospitalization</strong> than pooled Southeast/South (12,404 vs. ~15,951 mg) alongside the highest inpatient CFR (8.66% vs. 5.57%; global 5-region X&sup2; = 11.53, df = 4, p = 0.0212). As an ecological proxy for specialty-care reach, this gap points to regional barriers in neurologist access, APAC/LME authorization, and outpatient follow-up.</p>

<h3>4.2 Limitations</h3>
<ul>
  <li><strong>Sparse NMA benchmark:</strong> Seven RCTs (1–2 per edge) limit power for publication-bias testing; cabergoline connects to Placebo solely via bromocriptine; and <code>NeuroDataSets</code> [2] omits dosing, follow-up duration, adverse events, and risk-of-bias scores.</li>
  <li><strong>Ecological SUS design (n = 5 regions):</strong> SIH/SUS [8] counts admission events (not deduplicated patients) coded as ICD-10 G20, unadjusted for age, comorbidities, or coding practices. With only 5 macro-regions, pairings between active mg/hosp. and CFR are descriptive and hypothesis-generating rather than causal.</li>
  <li><strong>SIA/SUS scope &amp; reporting lag:</strong> TabNet outpatient production [9] cannot filter by ICD-10 G20, excludes other Subgroup 0604 classes, municipal levodopa (CBAF), private/retail dispensing, and WHO Defined Daily Doses (DDD), carries a 6-month provisional lag in 2025, and omits pramipexole monetary values.</li>
</ul>


<h2>5. Conclusion</h2>
<p>Brazil's Unified Health System is evidence-aligned on national drug selection—concentrating <strong>99.83%</strong> of dopamine agonist volume on #1-ranked pramipexole (P-score 98.7%, I&sup2; = 0.0%) and phasing out ergot bromocriptine by 2023–2025—yet falls short on public cost transparency and regional equity. In TabNet, monetary reporting captures <strong>R$ 885,971.07</strong> solely for bromocriptine while omitting all three pramipexole codes, preventing BRL-per-efficacy auditing from public aggregates alone. Simultaneously, significant regional heterogeneity in inpatient lethality persists (global 5-region X&sup2; = 11.53, df = 4, p = 0.0212), with the North facing the highest CFR (<strong>8.66%</strong> vs. 5.57% pooled Southeast/South) while receiving <strong>~22% less active pramipexole mg/hosp.</strong> Linking SIH/SUS inpatient records with patient-level <strong>SIA-AM (APAC-M) microdata</strong> restricted to ICD-10 G20—paired with centralized federal procurement prices—is the logical next step to evaluate causal links between access, cost-effectiveness, and mortality.</p>

<h2>Data, Code &amp; Dashboard Availability</h2>
<p>All three reproducible R 4.3.3 scripts (<code>01_tabnet_rwe_analysis.R</code>, <code>02_dopamine_agonist_nma.R</code>, and <code>03_siasus_dispensing_cost.R</code>), generated CSV/JSON datasets, 300 DPI figures, and PDF build sources are publicly archived at <a href="https://github.com/leticiarabeloc/neuroquest-parkinsons">github.com/leticiarabeloc/neuroquest-parkinsons</a> (MIT License). The interactive web dashboard is publicly accessible at <a href="https://sites.google.com/view/sus-and-science/full-page-embed">sites.google.com/view/sus-and-science/full-page-embed</a>.</p>

<h2>References</h2>
<ol class="refs-vancouver">
  <li>Millan MJ, Maiofiss L, Cussac D, Audinot V, Boutin JA, Newman-Tancredi A. Differential actions of antiparkinson agents at multiple classes of monoaminergic receptor. I. A multivariate analysis of the binding profiles of 14 drugs at 21 native and cloned human receptor subtypes. <em>J Pharmacol Exp Ther</em>. 2002;303(2):791–804. doi:10.1124/jpet.102.039867</li>
  <li>Caceres Rossi R. <em>NeuroDataSets: A comprehensive collection of neuroscience and brain-related datasets</em>. Version 0.3.1 [R package; <code>parkinsons_dopamine_list</code>]. GitHub; 2026. Available from: https://github.com/lightbluetitan/neurodatasets</li>
  <li>Viechtbauer W. Conducting meta-analyses in R with the metafor package. <em>J Stat Softw</em>. 2010;36(3):1–48.</li>
  <li>Franchini AJ, Dias S, Ades AE, Jansen JP, Welton NJ. Accounting for correlation in network meta-analysis with multi-arm trials. <em>Res Synth Methods</em>. 2012;3(2):142–160.</li>
  <li>Dias S, Sutton AJ, Ades AE, Welton NJ. Evidence synthesis for decision making 1: introduction. <em>Med Decis Making</em>. 2013;33(5):597–606.</li>
  <li>R&uuml;cker G, Schwarzer G. Ranking treatments in frequentist network meta-analysis works without resampling methods. <em>BMC Med Res Methodol</em>. 2015;15:58.</li>
  <li>Dias S, Welton NJ, Caldwell DM, Ades AE. Checking consistency in mixed treatment comparison meta-analysis. <em>Stat Med</em>. 2010;29(7–8):932–944.</li>
  <li>Ministério da Saúde (BR), DATASUS/TabNet. <em>Sistema de Informações Hospitalares do SUS (SIH/SUS): Morbidade Hospitalar, CID-10 G20, 2015–2025</em>. Brasília: Ministério da Saúde; 2025.</li>
  <li>Ministério da Saúde (BR), DATASUS/TabNet. <em>Sistema de Informações Ambulatoriais do SUS (SIA/SUS): Produção Ambulatorial — Subgrupo 0604 (CEAF: 0604030010, 0604030045, 0604030053, 0604030061), Quantidade Aprovada e Valor Apresentado, 2015–2025</em>. Brasília: Ministério da Saúde; 2025. Available from: https://datasus.saude.gov.br/acesso-a-informacao/producao-ambulatorial-sia-sus/</li>
</ol>

</body>
</html>
"""

DEVPOST_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Agonists &amp; Regional Gaps in Brazil's SUS Parkinson Care — Devpost v5</title>
<style>
  @page {{
    size: Letter;
    margin: 0.20in 0.30in 0.18in 0.30in;
    background: #0d0815;
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    margin: 0;
    padding: 0;
    background: #0d0815;
    color: #e5e7eb;
    font-family: Inter, "Segoe UI", Roboto, Arial, sans-serif;
    font-size: 7.45pt;
    line-height: 1.28;
    text-align: left;
  }}
  .hero {{
    display: flex;
    align-items: center;
    gap: 13px;
    background: linear-gradient(135deg, #1b0f30 0%, #271347 100%);
    border: 1.4px solid #7e22ce;
    border-radius: 9px;
    padding: 10px 14px;
    margin-bottom: 9px;
  }}
  .logo-box {{
    width: 54px;
    height: 54px;
    flex: 0 0 54px;
    border-radius: 8px;
    border: 1.5px solid #c084fc;
    background: #2f1452;
    overflow: hidden;
  }}
  .logo-box img {{
    width: 100%;
    height: 100%;
    aspect-ratio: 1 / 1;
    object-fit: contain;
    display: block;
  }}
  .eyebrow {{
    font-size: 6.5pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #c084fc;
    margin-bottom: 2px;
  }}
  .hero h1 {{
    margin: 0 0 2px 0;
    font-size: 14.8pt;
    line-height: 1.14;
    color: #faf5ff;
    font-weight: 800;
  }}
  .hero .sub {{
    margin: 0;
    font-size: 7.5pt;
    color: #d8b4fe;
  }}
  .hero .author {{
    margin: 2.5px 0 0 0;
    font-size: 7pt;
    color: #cbd5e1;
  }}

  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 7px;
    margin-bottom: 9px;
  }}
  .kpi {{
    background: #160e24;
    border: 1px solid #4c1d95;
    border-top: 2.8px solid #a855f7;
    border-radius: 6px;
    padding: 7px 9px;
  }}
  .kpi-label {{
    font-size: 6.1pt;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #c084fc;
  }}
  .kpi-val {{
    font-size: 13pt;
    font-weight: 800;
    color: #faf5ff;
    margin: 1.5px 0;
  }}
  .kpi-sub {{
    font-size: 6.45pt;
    color: #cbd5e1;
    line-height: 1.22;
  }}

  .card {{
    background: #160e24;
    border: 1px solid #4c1d95;
    border-radius: 7px;
    padding: 8px 11px;
    margin-bottom: 8px;
  }}
  .card-title {{
    font-size: 7.65pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #d8b4fe;
    border-bottom: 1px solid #3b2063;
    padding-bottom: 3px;
    margin-bottom: 5px;
  }}
  .gmm-row {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }}
  .gmm-item {{
    background: #120a1f;
    border: 1px solid #3b2063;
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 7.25pt;
    line-height: 1.3;
  }}
  .gmm-tag {{
    display: inline-block;
    background: #4c1d95;
    color: #f3e8ff;
    font-size: 6.1pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 1.5px 5px;
    border-radius: 3px;
    margin-bottom: 3px;
  }}
  p {{ margin: 0 0 4px 0; }}
  p:last-child {{ margin-bottom: 0; }}
  ul {{ margin: 2px 0 0 0; padding-left: 14px; }}
  li {{ margin-bottom: 3.5px; }}
  strong {{ color: #f5f3ff; }}

  .charts {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 8px;
  }}
  .verdict-bar {{
    background: linear-gradient(90deg, #241240 0%, #170d28 100%);
    border: 1px solid #7e22ce;
    border-left: 3.5px solid #c084fc;
    border-radius: 6px;
    padding: 7px 11px;
    margin-bottom: 7px;
    font-size: 7.5pt;
  }}
  .footer {{
    border-top: 1px solid #3b2063;
    padding-top: 6px;
    font-size: 6.7pt;
    color: #a78bfa;
    line-height: 1.34;
  }}
  .footer a {{ color: #e9d5ff; text-decoration: none; }}
  .repo-line {{
    font-size: 7.3pt;
    color: #e9d5ff;
    margin-bottom: 3px;
    font-weight: 700;
  }}
  .nowrap {{ white-space: nowrap; }}
</style>
</head>
<body>

<div class="hero">
  <div class="logo-box">
    <img src="{LOGO_DATA_URI}" alt="NeuroQuest Project Logo" />
  </div>
  <div>
    <div class="eyebrow">NeuroQuest 2026 &middot; Public Health Systems Research</div>
    <h1>Agonists &amp; Regional Gaps in Brazil's SUS Parkinson Care</h1>
    <p class="sub">Dopamine Agonist Efficacy vs. Real-World Access and Cost Transparency in Parkinson's Disease (2016–2025)</p>
    <p class="author"><strong>Letícia Emanuelle Rabelo Cruz</strong> &middot; NeuroQuest 2026 (Brazil)</p>
  </div>
</div>

<div class="kpi-row">
  <div class="kpi">
    <div class="kpi-label">#1 In Science (NMA)</div>
    <div class="kpi-val">Pramipexole</div>
    <div class="kpi-sub">P-score 98.7% &middot; &minus;1.81 vs. Placebo (I&sup2; = 0.0%)</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">SUS Formulary Match</div>
    <div class="kpi-val">99.83%</div>
    <div class="kpi-sub">329.4M tablets; Bromocriptine = 0 since 2023</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">TabNet Cost Gap</div>
    <div class="kpi-val">R$ 885.9k</div>
    <div class="kpi-sub">Only Bromocriptine billed; Pramipexole unreported</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">Regional Equity Gap</div>
    <div class="kpi-val">8.66% vs 5.57%</div>
    <div class="kpi-sub">North vs. SE/S CFR &middot; ~22% less mg/hosp.</div>
  </div>
</div>

<div class="card">
  <div class="card-title">1. Research Question &amp; Pharmacological Rationale</div>
  <p>In Parkinson's disease (PD), selective <strong>non-ergot D2/D3 agonists</strong> (pramipexole, ropinirole) avoid the off-target 5-HT2B and &alpha;1-adrenergic liabilities linked to valvulopathy and fibrosis with <strong>ergot agents</strong> (cabergoline, bromocriptine) [1]. When one medication shows markedly stronger efficacy evidence than competing options, a universal public health system should prioritize it transparently and equitably. This study audits 10 years of Brazilian SUS data (2016–2025) against randomized controlled trial (RCT) evidence to answer: <strong>How evidence-aligned, transparent, and equitable is the current pharmaceutical strategy of Brazil's Unified Health System (SUS) for Parkinson's disease?</strong></p>
</div>

<div class="card">
  <div class="card-title">2. Unified Methodology (Groups &rarr; Method &rarr; Metric)</div>
  <div class="gmm-row">
    <div class="gmm-item">
      <div class="gmm-tag">Groups</div>
      <strong>RCTs:</strong> 7 trials, 5 treatments (Placebo, pramipexole, ropinirole, bromocriptine, cabergoline*), 15 arms, 8 contrasts [2].<br />
      <strong>SUS (2016–2025):</strong> Brazil's 5 macro-regions — SIH/SUS ICD-10 G20 [8] + SIA/SUS Subgroup 0604 (4 codes: pramipexole 0.125/0.25/1 mg &amp; bromocriptine 2.5 mg) [9].
    </div>
    <div class="gmm-item">
      <div class="gmm-tag">Method</div>
      Contrast-based multivariate NMA (<code>metafor::rma.mv()</code>, FE/REML [3]) correcting shared-arm covariance (Cov = 0.255) in 3-arm Study 3 [4,5] with node-splitting [7]. SUS audit uses global 5-region chi-squared, Clopper-Pearson 95% CIs, active-mass standardization, and SIA/SUS <em>Valor apresentado</em> query.
    </div>
    <div class="gmm-item">
      <div class="gmm-tag">Metrics</div>
      Mean off-time reduction vs. Placebo, P-scores [6], and 20k rankograms (seed = 42); SUS formulary share (%), TabNet presented BRL value, in-hospital CFR%, tablets/hosp., and active pramipexole mg/hosp.
    </div>
  </div>
</div>

<div class="card">
  <div class="card-title">3. Key Findings — A Clear Three-Part Verdict</div>
  <ul>
    <li><strong>Drug Selection — Yes:</strong> Pramipexole ranked #1 with zero trial heterogeneity <span class="nowrap">(P-score 98.7%, I&sup2; = 0.0%, all node-split p &ge; 0.455)</span>, outperforming Placebo <span class="nowrap">(&minus;1.81, p &lt; 0.0001)</span>, ropinirole <span class="nowrap">(&minus;1.33, p = 0.014)</span>, and bromocriptine <span class="nowrap">(&minus;1.29, p = 0.014)</span>. Brazil's SUS mirrored this science: across 329.9M tablets (2016–2025 annual series), pramipexole held <strong>99.83%</strong> (+16.41%), ergot bromocriptine fell to <strong>zero in 2023–2025</strong>, and ropinirole remained absent.</li>
    <li><strong>Cost Transparency — Blind Spot:</strong> In SIA/SUS <em>Valor apresentado</em> (2016–2025), <strong>only bromocriptine returned monetary values (R$ 885,971.07)</strong> before its 2023 phase-out, while all three pramipexole codes returned no monetary record—an administrative reporting gap preventing direct BRL-per-efficacy auditing from TabNet alone.</li>
    <li><strong>Regional Equity — Unequal:</strong> Across 11,641 PD hospitalizations (692 deaths; <strong>5.94%</strong> CFR), lethality varied significantly across all five macro-regions <span class="nowrap">(X&sup2; = 11.53, df = 4, p = 0.0212)</span>. The North suffered the highest CFR (<strong>8.66%</strong> vs. 5.57% pooled Southeast/South) alongside ~28% fewer tablets/hosp. (20,374 vs. ~28,461) and ~22% less active pramipexole mass/hosp. (12,404 vs. ~15,951 mg, consolidated 2015–2025 regional series).</li>
  </ul>
</div>

<div class="charts">
  <div>{svg_forest_plot(width=420, height=176, compact=True)}</div>
  <div>{svg_regional_chart(width=420, height=176, compact=True)}</div>
</div>

<div class="verdict-bar">
  <strong>Verdict:</strong> SUS's pharmaceutical strategy is evidence-aligned on <em>what</em> to prescribe (<strong>99.83% pramipexole</strong>), but falls short on <strong>cost visibility</strong> (unreported pramipexole values in TabNet) and <strong>geographic equity</strong> (higher inpatient lethality with lower active-dose access in the North).
</div>

<div class="card" style="margin-bottom:7px;padding:7px 11px;">
  <div class="card-title">4. Scope Boundaries &amp; Next Step</div>
  <p>NMA includes 7 RCTs (*cabergoline indirect-only bridge; no dosing, adverse-event, or RoB metadata). TabNet counts are ecological (n = 5 regions; no ICD-10 G20 filter on outpatient tables; exclude other Subgroup 0604 classes, municipal levodopa [CBAF], and private sector; 6-month provisional lag in 2025; pramipexole costs unreported). <strong>Next step:</strong> link SIH/SUS inpatient data with patient-level <strong>SIA-AM (APAC-M) microdata</strong> restricted to ICD-10 G20 plus centralized procurement prices.</p>
</div>

<div class="footer">
  <div class="repo-line"><strong>Interactive Dashboard:</strong> <a href="https://sites.google.com/view/sus-and-science/full-page-embed">sites.google.com/view/sus-and-science/full-page-embed</a> &nbsp;|&nbsp; <strong>Code &amp; Data:</strong> <a href="https://github.com/leticiarabeloc/neuroquest-parkinsons">github.com/leticiarabeloc/neuroquest-parkinsons</a></div>
  <strong>References (Vancouver):</strong> [1] Millan MJ et al. <em>J Pharmacol Exp Ther</em>. 2002;303(2):791–804. doi:10.1124/jpet.102.039867. [2] Caceres Rossi R. <em>NeuroDataSets v0.3.1</em>. 2026. [3] Viechtbauer W. <em>J Stat Softw</em>. 2010;36(3):1–48. [4] Franchini AJ et al. <em>Res Synth Methods</em>. 2012;3(2):142–160. [5] Dias S et al. <em>Med Decis Making</em>. 2013;33(5):597–606. [6] R&uuml;cker G, Schwarzer G. <em>BMC Med Res Methodol</em>. 2015;15:58. [7] Dias S et al. <em>Stat Med</em>. 2010;29(7–8):932–944. [8–9] Ministério da Saúde (BR), DATASUS/TabNet (SIH/SUS ICD-10 G20 &amp; SIA/SUS Subgroup 0604, Quantidade Aprovada e Valor Apresentado, 2015–2025).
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
    render_pdf(PAPER_HTML, "parkinsons-nma-sus-paper-v30")
    render_pdf(DEVPOST_HTML, "devpost-summary-1page-v5")
