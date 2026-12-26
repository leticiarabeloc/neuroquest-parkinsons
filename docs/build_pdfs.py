#!/usr/bin/env python3
"""Build revised NeuroQuest 2026 PDFs:
- parkinsons-nma-sus-paper-v29.pdf (9-10 pages, dark-purple theme)
- devpost-summary-1page-v4.pdf (strictly 1 page, dark-purple theme)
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


def svg_forest_plot(width=520, height=225, compact=False):
    """Inline SVG forest plot for Pillar 1 NMA effects vs. Placebo."""
    # Data: (label, sublabel, est, low, high, color)
    rows = [
        ("Pramipexole", "P-score 98.7%", -1.81, -2.46, -1.16, "#c084fc"),
        ("Cabergoline*", "P-score 68.1%", -0.82, -1.85, 0.20, "#a78bfa"),
        ("Bromocriptine", "P-score 37.5%", -0.52, -1.46, 0.41, "#818cf8"),
        ("Ropinirole", "P-score 36.8%", -0.48, -1.43, 0.48, "#60a5fa"),
    ]
    pad_l = 128 if not compact else 110
    pad_r = 22
    pad_t = 30 if not compact else 28
    pad_b = 34 if not compact else 32
    x_min, x_max = -2.65, 0.70

    def sx(v):
        return pad_l + (v - x_min) / (x_max - x_min) * (width - pad_l - pad_r)

    row_step = (height - pad_t - pad_b) / len(rows)
    ticks = [-2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5]

    parts = [
        f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" '
        f'style="display:block;font-family:Inter,Segoe UI,Arial,sans-serif;">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="8" fill="#130b20" stroke="#3b2063" stroke-width="1"/>',
        f'<text x="{width/2}" y="17" text-anchor="middle" fill="#e9d5ff" font-size="{11.5 if not compact else 10.5}" font-weight="700">'
        'Dopamine Agonist Efficacy vs. Placebo (Network Meta-Analysis)</text>',
    ]

    # Grid lines & x-axis ticks
    for t in ticks:
        tx = sx(t)
        is_zero = abs(t) < 1e-9
        stroke = "#d8b4fe" if is_zero else "#2e1a4a"
        dash = 'stroke-dasharray="4,3"' if is_zero else ""
        sw = "1.2" if is_zero else "0.8"
        parts.append(f'<line x1="{tx:.1f}" y1="{pad_t}" x2="{tx:.1f}" y2="{height - pad_b}" stroke="{stroke}" stroke-width="{sw}" {dash}/>')
        parts.append(f'<text x="{tx:.1f}" y="{height - pad_b + 14}" text-anchor="middle" fill="#a78bfa" font-size="{9.5 if not compact else 8.8}">{t:.1f}</text>')

    parts.append(
        f'<text x="{(pad_l + width - pad_r)/2}" y="{height - 7}" text-anchor="middle" fill="#c4b5fd" font-size="{9.5 if not compact else 8.5}">'
        'Mean Off-Time Reduction vs. Placebo (More Negative = Better)</text>'
    )

    for i, (name, sub, est, lo, hi, col) in enumerate(rows):
        cy = pad_t + row_step * (i + 0.5)
        x_lo, x_hi, x_est = sx(lo), sx(hi), sx(est)
        # Left labels
        parts.append(f'<text x="{pad_l - 8}" y="{cy - 2}" text-anchor="end" fill="#f3f4f6" font-size="{10.5 if not compact else 9.5}" font-weight="600">{name}</text>')
        parts.append(f'<text x="{pad_l - 8}" y="{cy + 10}" text-anchor="end" fill="#a78bfa" font-size="{8.8 if not compact else 8.0}">({sub})</text>')
        # CI line and caps
        parts.append(f'<line x1="{x_lo:.1f}" y1="{cy:.1f}" x2="{x_hi:.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="2.4" stroke-linecap="round"/>')
        parts.append(f'<line x1="{x_lo:.1f}" y1="{cy-4:.1f}" x2="{x_lo:.1f}" y2="{cy+4:.1f}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'<line x1="{x_hi:.1f}" y1="{cy-4:.1f}" x2="{x_hi:.1f}" y2="{cy+4:.1f}" stroke="{col}" stroke-width="1.8"/>')
        # Diamond / circle estimate
        parts.append(f'<circle cx="{x_est:.1f}" cy="{cy:.1f}" r="4.5" fill="{col}" stroke="#0d0815" stroke-width="1.2"/>')
        # Value label above bar
        val_txt = f"{est:.2f} [{lo:.2f}, {hi:.2f}]"
        parts.append(f'<text x="{x_est:.1f}" y="{cy - 8:.1f}" text-anchor="middle" fill="#e5e7eb" font-size="{8.6 if not compact else 8.0}">{val_txt}</text>')

    parts.append("</svg>")
    return "\n".join(parts)


def svg_regional_chart(width=520, height=235, compact=False):
    """Inline SVG combo chart: Active Pramipexole mg/hosp (bars) vs. In-Hospital CFR % (line)."""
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
        f'style="display:block;font-family:Inter,Segoe UI,Arial,sans-serif;">',
        f'<rect x="0" y="0" width="{width}" height="{height}" rx="8" fill="#130b20" stroke="#3b2063" stroke-width="1"/>',
        f'<text x="{width/2}" y="16" text-anchor="middle" fill="#e9d5ff" font-size="{11.2 if not compact else 10.2}" font-weight="700">'
        'Active Pramipexole (mg/Hosp.) vs. In-Hospital CFR (%) by Region</text>',
        # Legend
        f'<rect x="{width/2 - 145}" y="22" width="8" height="7" rx="1" fill="#c084fc"/>'
        f'<text x="{width/2 - 133}" y="28.5" fill="#cbd5e1" font-size="8">North (lowest mg)</text>'
        f'<rect x="{width/2 - 48}" y="22" width="8" height="7" rx="1" fill="#6d28d9"/>'
        f'<text x="{width/2 - 36}" y="28.5" fill="#cbd5e1" font-size="8">Other regions</text>'
        f'<line x1="{width/2 + 34}" y1="25.5" x2="{width/2 + 48}" y2="25.5" stroke="#f5d0fe" stroke-width="2"/>'
        f'<circle cx="{width/2 + 41}" cy="25.5" r="2.5" fill="#f5d0fe"/>'
        f'<text x="{width/2 + 52}" y="28.5" fill="#cbd5e1" font-size="8">CFR (%)</text>',
    ]

    # Left y-axis grid (mg)
    for t in [0, 5000, 10000, 15000, 20000, 25000]:
        gy = sy_mg(t)
        parts.append(f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{width - pad_r}" y2="{gy:.1f}" stroke="#2e1a4a" stroke-width="0.8"/>')
        lbl = f"{int(t/1000)}k" if t > 0 else "0"
        parts.append(f'<text x="{pad_l - 6}" y="{gy + 3:.1f}" text-anchor="end" fill="#a78bfa" font-size="8.5">{lbl}</text>')

    # Right y-axis labels (CFR %)
    for t in [0, 2, 4, 6, 8, 10]:
        gy = sy_cfr(t)
        parts.append(f'<text x="{width - pad_r + 6}" y="{gy + 3:.1f}" text-anchor="start" fill="#f0abfc" font-size="8.5">{t}%</text>')

    # Axis titles
    parts.append(
        f'<text x="12" y="{pad_t + plot_h/2}" text-anchor="middle" fill="#a78bfa" font-size="8.6" '
        f'transform="rotate(-90 12 {pad_t + plot_h/2})">Active Pramipexole (mg/hosp.)</text>'
    )
    parts.append(
        f'<text x="{width - 9}" y="{pad_t + plot_h/2}" text-anchor="middle" fill="#f0abfc" font-size="8.6" '
        f'transform="rotate(90 {width - 9} {pad_t + plot_h/2})">In-Hospital CFR (%)</text>'
    )

    line_pts = []
    for i, (name, mg, cfr, highlight) in enumerate(regions):
        cx = pad_l + slot * (i + 0.5)
        bx = cx - bar_w / 2
        by = sy_mg(mg)
        bh = pad_t + plot_h - by
        fill = "#c084fc" if highlight else "#6d28d9"
        txt_col = "#140921" if highlight else "#f3e8ff"
        parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" fill="{fill}"/>')
        parts.append(f'<text x="{cx:.1f}" y="{by + bh/2 + 2:.1f}" text-anchor="middle" fill="{txt_col}" font-size="{8.6 if not compact else 8.0}" font-weight="700">{mg:,} mg</text>')
        parts.append(f'<text x="{cx:.1f}" y="{height - pad_b + 14:.1f}" text-anchor="middle" fill="#e5e7eb" font-size="{9.3 if not compact else 8.5}" font-weight="600">{name}</text>')
        line_pts.append((cx, sy_cfr(cfr), cfr))

    # CFR Line + markers + badges
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in line_pts)
    parts.append(f'<polyline points="{poly}" fill="none" stroke="#f5d0fe" stroke-width="2.2" stroke-linejoin="round"/>')
    for x, y, cfr in line_pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.0" fill="#0d0815" stroke="#f5d0fe" stroke-width="2"/>')
        parts.append(f'<rect x="{x - 19:.1f}" y="{y - 20:.1f}" width="38" height="14" rx="3" fill="#23123d" stroke="#a855f7" stroke-width="0.8"/>')
        parts.append(f'<text x="{x:.1f}" y="{y - 10:.1f}" text-anchor="middle" fill="#fdf4ff" font-size="8.4" font-weight="700">{cfr:.2f}%</text>')

    parts.append("</svg>")
    return "\n".join(parts)


PAPER_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>Parkinson's Drug Equity: NMA &amp; Access in Brazil (SUS) — v29</title>
<style>
  @page {{
    size: Letter;
    margin: 0.48in 0.56in 0.54in 0.56in;
    background: #0d0815;
    @top-right {{
      content: "Parkinson's Drug Equity: NMA & Access in Brazil (SUS)";
      color: #a78bfa;
      font-family: Inter, Segoe UI, Arial, sans-serif;
      font-size: 7.5pt;
    }}
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      color: #a78bfa;
      font-family: Inter, Segoe UI, Arial, sans-serif;
      font-size: 8pt;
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
    background: #0d0815;
    color: #e5e7eb;
    font-family: Inter, "Segoe UI", Roboto, Arial, sans-serif;
    font-size: 9.05pt;
    line-height: 1.44;
    text-align: left;
  }}
  .hero {{
    display: flex;
    align-items: center;
    gap: 16px;
    background: linear-gradient(135deg, #1b0f30 0%, #271347 100%);
    border: 1.5px solid #7e22ce;
    border-radius: 10px;
    padding: 15px 18px;
    margin-bottom: 12px;
  }}
  .logo-box {{
    width: 68px;
    height: 68px;
    flex: 0 0 68px;
    border-radius: 10px;
    border: 1.5px solid #c084fc;
    background: #2f1452;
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
    font-size: 7.4pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #c084fc;
    margin-bottom: 3px;
  }}
  .hero h1 {{
    margin: 0 0 4px 0;
    font-size: 17.5pt;
    line-height: 1.18;
    color: #faf5ff;
    font-weight: 800;
  }}
  .hero .subtitle {{
    font-size: 8.8pt;
    color: #d8b4fe;
    margin: 0 0 5px 0;
  }}
  .hero .meta {{
    font-size: 8pt;
    color: #cbd5e1;
    margin: 0;
  }}
  .hero .meta a {{
    color: #e9d5ff;
    text-decoration: none;
    border-bottom: 1px dotted #a855f7;
  }}

  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 9px;
    margin-bottom: 13px;
  }}
  .kpi-card {{
    background: #160e24;
    border: 1px solid #4c1d95;
    border-top: 3px solid #a855f7;
    border-radius: 7px;
    padding: 8px 10px;
  }}
  .kpi-label {{
    font-size: 6.7pt;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #c084fc;
  }}
  .kpi-val {{
    font-size: 13.5pt;
    font-weight: 800;
    color: #faf5ff;
    margin: 2px 0;
  }}
  .kpi-sub {{
    font-size: 7.2pt;
    color: #cbd5e1;
    line-height: 1.25;
  }}

  h2 {{
    font-size: 12pt;
    font-weight: 800;
    color: #e9d5ff;
    border-left: 4px solid #a855f7;
    background: linear-gradient(90deg, rgba(88, 28, 135, 0.36) 0%, rgba(13, 8, 21, 0) 100%);
    padding: 4px 10px;
    margin: 13px 0 7px 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 9.8pt;
    font-weight: 700;
    color: #d8b4fe;
    margin: 9px 0 4px 0;
    break-after: avoid;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 6.5px 0;
    color: #e5e7eb;
    text-align: left;
  }}
  ul, ol {{
    margin: 3px 0 7px 0;
    padding-left: 17px;
  }}
  li {{
    margin-bottom: 3.5px;
    color: #e5e7eb;
  }}
  strong {{
    color: #f5f3ff;
  }}
  .abstract-box {{
    background: #160e24;
    border: 1px solid #4c1d95;
    border-left: 4px solid #c084fc;
    border-radius: 8px;
    padding: 12px 15px;
    margin-top: 4px;
    break-inside: avoid;
  }}
  .abstract-box h2 {{
    margin-top: 0;
    margin-bottom: 7px;
    border-left: none;
    background: none;
    padding: 0;
    color: #d8b4fe;
    font-size: 11.2pt;
  }}
  .abstract-box p {{
    font-size: 8.75pt;
    line-height: 1.42;
    margin-bottom: 6px;
  }}
  .abstract-box p:last-child {{ margin-bottom: 0; }}

  .callout {{
    background: #180f29;
    border: 1px solid #6d28d9;
    border-left: 4px solid #c084fc;
    border-radius: 7px;
    padding: 8px 12px;
    margin: 7px 0 9px 0;
    font-size: 8.55pt;
    break-inside: avoid;
  }}
  .callout-title {{
    color: #e9d5ff;
    font-weight: 700;
    margin-bottom: 3px;
    font-size: 8.7pt;
  }}
  .gmm-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin: 5px 0 9px 0;
    break-inside: avoid;
  }}
  .gmm-card {{
    background: #160e24;
    border: 1px solid #4c1d95;
    border-radius: 7px;
    padding: 8px 10px;
    font-size: 8.2pt;
    line-height: 1.38;
  }}
  .gmm-tag {{
    display: inline-block;
    background: #4c1d95;
    color: #f3e8ff;
    font-size: 6.9pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 2px 6px;
    border-radius: 4px;
    margin-bottom: 4px;
  }}

  .table-wrap {{
    margin: 8px 0 11px 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .table-caption {{
    font-size: 8.25pt;
    font-weight: 700;
    color: #d8b4fe;
    margin-bottom: 4px;
    break-after: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.75pt;
    background: #140c22;
    border: 1px solid #5b21b6;
  }}
  th {{
    background: #4c1d95;
    color: #faf5ff;
    font-weight: 700;
    text-align: left;
    padding: 5px 6px;
    border-bottom: 1.5px solid #a855f7;
    vertical-align: bottom;
  }}
  td {{
    padding: 4.5px 6px;
    border-bottom: 1px solid #2e1a4a;
    color: #e5e7eb;
    vertical-align: top;
    text-align: left;
  }}
  tr:last-child td {{ border-bottom: none; }}
  tr.subtotal td {{
    background: #1e1233;
    font-weight: 700;
    color: #f5f3ff;
    border-top: 1px solid #6d28d9;
  }}
  tr.total td {{
    background: #271645;
    font-weight: 800;
    color: #faf5ff;
    border-top: 1.5px solid #a855f7;
  }}
  .nowrap {{ white-space: nowrap; }}
  .num {{ text-align: right; white-space: nowrap; }}
  .table-note {{
    font-size: 7.15pt;
    color: #a78bfa;
    font-style: italic;
    margin-top: 3px;
    line-height: 1.32;
  }}

  .fig-wrap {{
    margin: 8px 0 10px 0;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .fig-caption {{
    font-size: 7.8pt;
    color: #c4b5fd;
    margin-top: 4px;
    line-height: 1.34;
  }}
  .takeaway-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 9px;
    margin: 7px 0 9px 0;
    break-inside: avoid;
  }}
  .takeaway-card {{
    background: #160e24;
    border: 1px solid #6d28d9;
    border-top: 3px solid #c084fc;
    border-radius: 7px;
    padding: 9px 11px;
    font-size: 8.15pt;
    line-height: 1.38;
  }}
  .takeaway-num {{
    font-size: 7.2pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #c084fc;
    margin-bottom: 3px;
  }}
  .refs-vancouver {{
    margin: 6px 0 0 0;
    padding-left: 20px;
    font-size: 7.55pt;
    line-height: 1.36;
  }}
  .refs-vancouver li {{
    margin-bottom: 3.8px;
    color: #e5e7eb;
    text-align: left;
    overflow-wrap: anywhere;
  }}
  .refs-vancouver li::marker {{
    color: #c084fc;
    font-weight: 700;
  }}
  .page-break {{ page-break-before: always; break-before: page; }}
  .keywords {{
    font-size: 7.8pt;
    color: #c4b5fd;
    margin-top: 8px;
    padding-top: 6px;
    border-top: 1px solid #2e1a4a;
  }}
</style>
</head>
<body>

<!-- ==================== PAGE 1: TITLE, KPIs & COMPLETE ABSTRACT ==================== -->
<div class="hero">
  <div class="logo-box">
    <img src="{LOGO_DATA_URI}" alt="NeuroQuest Solo Project Logo" />
  </div>
  <div>
    <div class="eyebrow">NeuroQuest 2026 &middot; Scientific Research &amp; Public-Health Equity Audit</div>
    <h1>Parkinson's Drug Equity: NMA &amp; Access in Brazil (SUS)</h1>
    <p class="subtitle">Translating 7 Dopamine Agonist Randomized Controlled Trials into 10 Years of Brazilian Unified Health System Surveillance (2016–2025)</p>
    <p class="meta"><strong>Author:</strong> Letícia Rabelo (Solo Medical Student Submission, Brazil) &nbsp;|&nbsp; <strong>Code &amp; Data:</strong> <a href="https://github.com/leticiarabeloc/neuroquest-parkinsons">github.com/leticiarabeloc/neuroquest-parkinsons</a></p>
  </div>
</div>

<div class="kpi-row">
  <div class="kpi-card">
    <div class="kpi-label">NMA Efficacy Leader</div>
    <div class="kpi-val">Pramipexole</div>
    <div class="kpi-sub">P-score 98.7% &middot; &minus;1.81 vs. Placebo (I&sup2; = 0.0%)</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">SUS Outpatient Share</div>
    <div class="kpi-val">99.83%</div>
    <div class="kpi-sub">329.4M tablets (2016–2025); Bromocriptine = 0 since 2023</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">National Inpatient CFR</div>
    <div class="kpi-val">5.94%</div>
    <div class="kpi-sub">692 deaths / 11,641 admissions (+0.31 pp/yr, p = 0.0056)</div>
  </div>
  <div class="kpi-card">
    <div class="kpi-label">Cost-Reporting Gap</div>
    <div class="kpi-val">R$ 885.9k</div>
    <div class="kpi-sub">Only Bromocriptine billed in TabNet; Pramipexole unreported</div>
  </div>
</div>

<div class="abstract-box">
  <h2>Abstract</h2>
  <p><strong>Background:</strong> Choosing an adjunct dopamine agonist for Parkinson's disease (PD) means balancing clinical efficacy against class-specific toxicity—yet knowing which drug works best in trials does not tell us whether a public health system actually delivers it fairly, or records what it spends. This solo study pairs clinical trial evidence with 10 years of Brazilian Unified Health System (SUS) data to answer one practical question: <em>does Brazil's public system match the science?</em></p>
  <p><strong>Methods:</strong> This study connected two complementary analyses. <em>First,</em> a Network Meta-Analysis of 7 randomized controlled trials (5 treatments: Placebo, Pramipexole, Ropinirole, Bromocriptine, and Cabergoline) compared every drug head-to-head—even drugs never tested directly against each other—while statistically correcting for the shared control group in the 3-arm trial so no patient group was counted twice. Drugs were then ranked by their probability of best reducing daily off-time, and direct versus indirect trial results were tested for agreement. <em>Second,</em> 10 years (2016–2025) of public SUS records from DATASUS/TabNet were audited, pairing hospital admissions and deaths (SIH/SUS, ICD-10 G20) with outpatient dispensing and reported monetary values for Pramipexole and Bromocriptine (SIA/SUS, Subgroup 0604). To compare regions fairly without dose-size bias, tablet counts were converted into <strong>active Pramipexole milligrams per hospitalization</strong> and evaluated alongside in-hospital Case Fatality Rate (CFR%) across all five macro-regions. (Full R code, model specifications, and SIGTAP codes appear in Section 2.)</p>
  <p><strong>Results:</strong> Three clear findings emerged. <strong>(1) Efficacy:</strong> Pramipexole ranked #1 with zero disagreement across trials (P-score 98.7%, I&sup2; = 0.0%), reducing off-time significantly more than Placebo (&minus;1.81 [&minus;2.46, &minus;1.16], p &lt; 0.0001), Ropinirole (&minus;1.33, p = 0.014), and Bromocriptine (&minus;1.29, p = 0.014). <strong>(2) National Choice vs. Cost Blindness:</strong> Brazil's SUS strongly matched the evidence—Pramipexole made up 99.83% of 329.9M dispensed tablets (2016–2025 annual series, +16.41%), while ergot-derived Bromocriptine fell to zero by 2023–2025 and Ropinirole remained absent. Yet TabNet reported monetary values <em>only</em> for Bromocriptine (R$ 885,971.07) and nothing for Pramipexole, exposing a major public cost-reporting gap. <strong>(3) Regional Inequity:</strong> Among 11,641 PD hospitalizations, 692 patients died (5.94% CFR; rising +0.31 pp/yr, p = 0.0056; 4.65% pre-COVID to 6.84% post-COVID), with significant global disparity across the five macro-regions (X&sup2; = 11.53, df = 4, p = 0.0212). The North suffered the highest lethality (8.66% vs. 5.57% pooled Southeast/South) while receiving ~28% fewer tablets/hosp. (20,374 vs. ~28,461) and ~22% less active Pramipexole mass/hosp. (12,404 vs. ~15,951 mg).</p>
  <p><strong>Conclusions:</strong> Brazil's SUS gets <em>what</em> to prescribe right—converging on #1 Pramipexole and phasing out #3 ergot Bromocriptine—but falls short on <em>financial visibility</em> (unreported Pramipexole costs in TabNet) and <em>geographic equity</em> (lower outpatient access alongside higher inpatient lethality in the North). Linking hospital data with patient-level SIA-AM/APAC-M microdata restricted to ICD-10 G20 is the essential next step.</p>
  <div class="keywords"><strong>Keywords:</strong> Parkinson's disease &middot; Network Meta-Analysis &middot; Dopamine agonists &middot; SUS &middot; DATASUS/TabNet &middot; Health equity &middot; Cost transparency</div>
</div>

<!-- ==================== PAGE 2: INTRODUCTION ==================== -->
<div class="page-break"></div>

<h2>1. Introduction</h2>

<h3>1.1 Clinical Context</h3>
<p>Parkinson's disease (PD) is the second most common neurodegenerative disorder worldwide after Alzheimer's disease [1]. Oral levodopa remains the initial gold standard for motor control; however, as nigrostriatal degeneration progresses, chronic pulsatile levodopa exposure precipitates motor fluctuations and levodopa-induced dyskinesia (LID) in roughly 20% of patients within 5 years and 70–90% after 10 years, driving falls, disability, and health-system burden [2,3].</p>
<p>Within the international Navigate PD pathway, clinicians optimize non-invasive oral or transdermal therapy—levodopa paired with adjunct dopamine agonists, MAO-B inhibitors, or COMT inhibitors—before escalating to device-aided interventions such as deep brain stimulation (DBS), subcutaneous apomorphine, or levodopa-carbidopa intestinal gel (LCIG) [1,4]. In Brazil's Unified Health System (SUS), where advanced surgical and infusion centers are geographically concentrated, protecting this early-to-mid outpatient window is clinically critical.</p>

<h3>1.2 Theoretical &amp; Pharmacological Framework</h3>
<p>Selecting an adjunct dopamine agonist requires weighing controlled-trial efficacy against class-specific toxicity. Multivariate receptor-binding profiling across 21 monoaminergic subtypes separates selective <strong>non-ergot D2/D3 agonists</strong> (Pramipexole, Ropinirole) from broad-binding <strong>ergot-derived D2 agents</strong> (Cabergoline, Bromocriptine) [5]. Whereas Pramipexole displays high selectivity for hD3 (pKi = 7.98) and negligible serotonergic/adrenergic binding (pKi &lt; 5), ergot agents show potent off-target affinity at 5-HT2A/2B/2C receptors (and &alpha;1-adrenoceptors for Bromocriptine), mechanisms associated with cardiac valvulopathy, pleuropulmonary or retroperitoneal fibrosis, and cardiovascular adverse effects [5].</p>
<p>Simultaneously, conventional trial motor scales may miss disabling subjective non-motor symptoms such as internal tremor and anxiety [6], while non-motor progression—dysphagia, hallucinations, depression, and falls—accelerates hospitalization in late-stage PD [4]. Efficacy rankings therefore represent one layer of decision-making that must be interpreted alongside safety, formulary policy, and real-world delivery.</p>

<h3>1.3 Translational Bridge, Study Objective &amp; Hypotheses</h3>
<div class="callout">
  <div class="callout-title">Why Link <em>NeuroDataSets</em> (RCTs) with Brazil's <em>DATASUS/TabNet</em> (SUS)?</div>
  <p style="margin-bottom:0;">These two datasets are intentionally paired as an <strong>Evidence-to-Policy &amp; Equity Audit</strong> rather than a single patient-level dataset. <strong>Pillar 1 (RCT NMA)</strong> establishes the <em>clinical benchmark</em>—which dopamine agonist reduces off-time most effectively with the best receptor safety profile. <strong>Pillar 2 (SUS TabNet)</strong> audits the <em>real-world system</em>—asking whether Brazil's public formulary, reported TabNet expenditures, and macro-regional dispensing actually reflect that benchmark, or expose patients to suboptimal spending and unequal inpatient outcomes.</p>
</div>
<p><strong>Primary Objective:</strong> To evaluate how comparative trial efficacy of adjunct dopamine agonists translates into national formulary selection, TabNet monetary reporting, and macro-regional inpatient outcomes across Brazil's SUS between 2016 and 2025.</p>
<ol>
  <li><strong>H1 (Comparative Efficacy):</strong> Non-ergot Pramipexole ranks highest in adjunct off-time reduction with consistent trial evidence relative to Placebo and competing dopamine agonists.</li>
  <li><strong>H2 (Formulary &amp; Cost Alignment):</strong> Brazil's SUS outpatient dispensing concentrates on higher-ranked, receptor-selective non-ergot therapy rather than lower-ranked ergot agents, and TabNet monetary records allow auditing spending against efficacy.</li>
  <li><strong>H3 (Regional Equity):</strong> Outpatient dopamine agonist availability per hospitalization is distributed unequally across Brazil's five macro-regions, paralleling significant regional disparities in PD inpatient Case Fatality Rate (CFR).</li>
</ol>

<!-- ==================== METHODS ==================== -->
<h2>2. Methods (Groups &rarr; Method &rarr; Metric)</h2>

<h3>2.1 Pillar 1 — Contrast-Based Network Meta-Analysis of RCTs</h3>
<div class="gmm-grid">
  <div class="gmm-card">
    <div class="gmm-tag">Groups</div>
    <strong>7 RCTs, 5 treatments, 15 arms, 8 contrasts</strong> from <code>NeuroDataSets::parkinsons_dopamine_list</code> (v0.3.1) [7]: Placebo, Pramipexole, Ropinirole, Bromocriptine, and Cabergoline.<br />
    <em>Geometry:</em> 2-arm vs. Placebo (Studies 1–2), 3-arm Study 3 (Pramipexole &amp; Bromocriptine vs. Placebo), 2 head-to-head Bromocriptine vs. Ropinirole (Studies 4–5), and 2 Cabergoline vs. Bromocriptine (Studies 6–7, indirect bridge).
  </div>
  <div class="gmm-card">
    <div class="gmm-tag">Method</div>
    Contrast-based multivariate NMA in <strong>R 4.3.3</strong> using <code>metafor::rma.mv()</code> [8]. Both fixed-effect (<code>FE</code>) and random-effects (<code>REML</code>, shared &tau;&sup2;, &rho; = 0.5) models were fitted.<br />
    For 3-arm Study 3, the exact shared-arm covariance (<strong>Cov = Var(Placebo) = 0.255</strong>) prevented double-counting the common control arm [9,10].
  </div>
  <div class="gmm-card">
    <div class="gmm-tag">Metrics</div>
    &bull; <strong>Mean off-time difference</strong> (negative favors active drug; "mean lost work-time reduction").<br />
    &bull; <strong>P-scores</strong> [11] &amp; <strong>20,000-draw Monte Carlo rankograms</strong> (seed = 42).<br />
    &bull; <strong>Consistency:</strong> Cochran's Q, I&sup2;, and edge-level back-calculation node-splitting [12].
  </div>
</div>

<div class="table-wrap">
  <div class="table-caption">Table 1. PRISMA-NMA Reporting Checklist Mapping for Pillar 1 (Dopamine Agonist NMA)</div>
  <table>
    <thead>
      <tr>
        <th style="width:24%;">PRISMA-NMA Domain</th>
        <th style="width:36%;">Requirement</th>
        <th style="width:40%;">Manuscript Section &amp; Reporting Status</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><strong>Title &amp; Abstract</strong></td><td>Identify as NMA; structured summary.</td><td>Page 1: Contrast-based NMA of 7 RCTs paired with SUS RWE.</td></tr>
      <tr><td><strong>Rationale &amp; Objectives</strong></td><td>Clinical rationale, comparators, hypotheses.</td><td>Section 1: Context, receptor-binding framework [5], H1–H3.</td></tr>
      <tr><td><strong>Protocol &amp; Eligibility</strong></td><td>Registration and PICOS criteria.</td><td>Section 2.1: Pre-packaged <code>parkinsons_dopamine_list</code> [7]; no PROSPERO protocol or de novo search.</td></tr>
      <tr><td><strong>Information Sources</strong></td><td>Databases, dates, selection process.</td><td>Section 2.1 &amp; 6: Curated R benchmark (7 RCTs, 15 arms, 8 contrasts).</td></tr>
      <tr><td><strong>Network Geometry</strong></td><td>Direct vs. indirect links, multi-arm trials.</td><td>Section 2.1 &amp; 3.1: 3-arm Study 3; Cabergoline indirect bridge via Bromocriptine.</td></tr>
      <tr><td><strong>Risk of Bias (Within)</strong></td><td>Study-level RoB ratings.</td><td>Section 4: Not included in pre-packaged dataset; flagged as limitation.</td></tr>
      <tr><td><strong>Synthesis &amp; Ranking</strong></td><td>Effect measure, model, multi-arm covariance, ranking.</td><td>Section 2.1: <code>rma.mv()</code> (FE/REML), Cov = 0.255, P-scores, 20k rankograms.</td></tr>
      <tr><td><strong>Inconsistency &amp; Bias Across</strong></td><td>Closed-loop checks and small-study bias.</td><td>Section 3.1 &amp; 4: Q/I&sup2; and node-splitting; sparse network precludes funnel plots.</td></tr>
    </tbody>
  </table>
</div>

<h3>2.2 Pillar 2 — Brazilian Public-Health Reality (DATASUS/TabNet, 2016–2025) [13,14]</h3>
<div class="gmm-grid">
  <div class="gmm-card">
    <div class="gmm-tag">Groups</div>
    <strong>Brazil's 5 macro-regions</strong> (North, Northeast, Southeast, South, Central-West), 2016–2025 matched window:<br />
    &bull; <em>SIH/SUS (Inpatient):</em> ICD-10 G20 admissions &amp; deaths (5 deaths from 2015 excluded).<br />
    &bull; <em>SIA/SUS (Outpatient CEAF):</em> Targeted 4-code Subgroup 0604 subset: Pramipexole (<code>0604030045</code>, <code>0604030053</code>, <code>0604030061</code>) &amp; Bromocriptine (<code>0604030010</code>).
  </div>
  <div class="gmm-card">
    <div class="gmm-tag">Method</div>
    &bull; Linear regression of annual national CFR% and pre-COVID (2016–2019) vs. post-COVID (2022–2025) comparison.<br />
    &bull; <strong>Global 5-region chi-squared test</strong> and exact Clopper-Pearson 95% binomial CIs (<code>binom.test()</code>).<br />
    &bull; Dose standardization: active Pramipexole mass = <code>0.125&times;Q<sub>0.125</sub> + 0.25&times;Q<sub>0.25</sub> + 1.0&times;Q<sub>1</sub></code>.<br />
    &bull; SIA/SUS <em>Valor apresentado</em> query (2016–2025) for cost-reporting audit.
  </div>
  <div class="gmm-card">
    <div class="gmm-tag">Metrics</div>
    &bull; <strong>In-hospital CFR (%)</strong> = 100 &times; Deaths / Hospitalizations.<br />
    &bull; <strong>Tablets / hospitalization</strong> (utilization-to-burden ratio).<br />
    &bull; <strong>Active Pramipexole mg / hospitalization</strong> (dose-standardized proxy).<br />
    &bull; <strong>Presented monetary value (BRL)</strong> reported in TabNet SIA/SUS.
  </div>
</div>

<!-- ==================== RESULTS ==================== -->
<div class="page-break"></div>

<h2>3. Results</h2>

<h3>3.1 Pillar 1 — Comparative Efficacy: Pramipexole Ranks First (H1 Confirmed)</h3>
<p>Across the 7-RCT network, <strong>Pramipexole</strong> ranked #1 in off-time reduction (P-score 98.7%, 95.9% Rank 1 probability), significantly outperforming Placebo (&minus;1.81 [&minus;2.46, &minus;1.16], p &lt; 0.0001). In the pairwise league table, Pramipexole also outperformed Ropinirole (&minus;1.33 [&minus;2.40, &minus;0.27], p = 0.014) and Bromocriptine (&minus;1.29 [&minus;2.31, &minus;0.26], p = 0.014). Its contrast versus Cabergoline (&minus;0.99 [&minus;2.09, 0.11], p = 0.079) crossed the null and relies exclusively on an indirect Bromocriptine bridge.</p>

<div class="fig-wrap">
  {svg_forest_plot(width=620, height=225, compact=False)}
  <div class="fig-caption"><strong>Figure 1.</strong> Contrast-based Network Meta-Analysis forest plot of adjunct dopamine agonists vs. Placebo (<code>NeuroDataSets::parkinsons_dopamine_list</code>, v0.3.1). More negative values indicate greater daily off-time reduction. *Cabergoline connects to Placebo solely via an indirect Bromocriptine bridge (Studies 6–7).</div>
</div>

<div class="table-wrap">
  <div class="table-caption">Table 2. Network Meta-Analysis Efficacy Rankings and Posterior Rank Probabilities (7 RCTs, 15 Arms)</div>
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
  <div class="table-note">Note: Negative mean differences favor active treatment on adjunct off-time (lost work-time) reduction [9,10]. Global heterogeneity/inconsistency: Q = 2.289 (df = 4, p = 0.6827), I&sup2; = 0.0%, &tau;&sup2; = 0.0000 (FE and REML models converged identically). Back-calculation node-splitting p-values: Ropinirole vs. Placebo p = 0.7133; Pramipexole vs. Placebo p = 0.7133; Bromocriptine vs. Placebo p = 0.4553; Bromocriptine vs. Ropinirole p = 0.7133. *Indirect-only bridge via Bromocriptine.</div>
</div>

<div class="page-break"></div>

<h3>3.2 Pillar 2A — Brazilian Inpatient Burden &amp; Lethality Trend (SIH/SUS)</h3>
<p>Between 2016 and 2025, Brazil's SUS recorded <strong>11,641 PD hospitalizations</strong> and <strong>692 in-hospital deaths</strong> (national CFR <strong>5.94%</strong>, 95% CI [5.52%–6.39%]). Annual national CFR rose significantly at <strong>+0.31 percentage points/year</strong> (R&sup2; = 0.638, p = 0.0056), shifting from 4.65% pre-COVID (2016–2019; mean 1,182 hosp./yr) to 6.78% during COVID-19 (2020–2021; mean 877 hosp./yr) and 6.84% post-COVID (2022–2025; mean 1,290 hosp./yr).</p>
<p>A <strong>global chi-squared test across all five macro-regions</strong> confirmed statistically significant heterogeneity in inpatient lethality (<strong>X&sup2; = 11.53, df = 4, p = 0.0212</strong>). Descriptively, the North exhibited the highest CFR (8.66% [5.96%–12.07%])—3.09 percentage points above the pooled Southeast/South stratum (5.57%).</p>

<div class="table-wrap">
  <div class="table-caption">Table 3. In-Hospital Parkinson's Disease Burden Across All Five Brazilian Macro-Regions (SIH/SUS, ICD-10 G20, 2016–2025)</div>
  <table>
    <thead>
      <tr>
        <th style="width:18%;">Macro-Region</th>
        <th class="num" style="width:16%;">Hospitalizations (n)</th>
        <th class="num" style="width:20%;">Deaths 2016–2025 (incl. 2015)</th>
        <th class="nowrap" style="width:20%;">CFR % (95% CI)</th>
        <th style="width:26%;">Analytical Role</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><strong>North</strong></td><td class="num">358</td><td class="num">31 (32)</td><td class="nowrap">8.66% (5.96%–12.07%)</td><td>Highest regional CFR</td></tr>
      <tr><td><strong>Northeast</strong></td><td class="num">1,729</td><td class="num">123 (123)</td><td class="nowrap">7.11% (5.95%–8.43%)</td><td>Second-highest regional CFR</td></tr>
      <tr><td><strong>Central-West</strong></td><td class="num">598</td><td class="num">39 (39)</td><td class="nowrap">6.52% (4.68%–8.81%)</td><td>Intermediate regional CFR</td></tr>
      <tr><td><strong>Southeast</strong></td><td class="num">6,120</td><td class="num">341 (344)</td><td class="nowrap">5.57% (5.01%–6.18%)</td><td>Pooled SE/S reference (5.57%)</td></tr>
      <tr><td><strong>South</strong></td><td class="num">2,836</td><td class="num">158 (159)</td><td class="nowrap">5.57% (4.76%–6.48%)</td><td>Pooled SE/S reference (5.57%)</td></tr>
      <tr class="total"><td>Brazil (Total)</td><td class="num">11,641</td><td class="num">692 (697)</td><td class="nowrap">5.94% (5.52%–6.39%)</td><td>Global 5-region X&sup2; = 11.53, df = 4, p = 0.0212</td></tr>
    </tbody>
  </table>
  <div class="table-note">Note: Five deaths recorded in 2015 (1 North, 3 Southeast, 1 South) are excluded from the 2016–2025 CFR numerator so numerator and denominator match exactly. Exact Clopper-Pearson 95% binomial CIs computed via <code>binom.test()</code> in R.</div>
</div>

<h3>3.3 Pillar 2B — Outpatient Dispensing, Cost-Reporting Gap &amp; Regional Asymmetry (SIA/SUS)</h3>
<p><strong>Annual series (2016–2025, excluding 110,619 residual 2015 tablets):</strong> Across <strong>329,901,614</strong> approved dopamine agonist tablets in the targeted four-code Subgroup 0604 subset (Table 4), #1-ranked non-ergot <strong>Pramipexole</strong> accounted for <strong>99.83%</strong> (329,352,318 tablets; +16.41% from 2016 to 2025), led by 0.25 mg (48.86%) and 1 mg (43.91%). Ergot-derived <strong>Bromocriptine 2.5 mg</strong> represented <strong>0.17%</strong> (549,296 tablets), declining from 172,963 in 2016 to 686 in 2022 and <strong>zero in 2023–2025</strong>. Ropinirole (#4) is absent from CEAF 06.04.03, and Cabergoline 0.5 mg (<code>0604030037</code>) is primarily used for hyperprolactinemia.</p>

<div class="table-wrap">
  <div class="table-caption">Table 4. Annual Outpatient Dispensing &amp; TabNet Presented Monetary Value (SIA/SUS Subgroup 0604, 2016–2025)</div>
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
  <div class="table-note">Note: Annual series excludes 110,619 residual 2015 tablets (336 Bromocriptine; 8,040 Pramipexole 0.125 mg; 51,520 Pramipexole 0.25 mg; 50,723 Pramipexole 1 mg). *In the official TabNet SIA/SUS "Valor apresentado" query (2016–2025), all three Pramipexole codes returned no monetary record—an administrative reporting gap (not zero public cost).</div>
</div>

<p><strong>TabNet Cost-Reporting Gap:</strong> When querying SIA/SUS <em>Valor apresentado por Procedimento e Região</em> (2016–2025) across the exact same four codes, <strong>only Bromocriptine 2.5 mg returned monetary values</strong>, totaling <strong>R$ 885,971.07</strong> before being phased out in 2023–2025 (74.7% concentrated in the Southeast: R$ 662,177.39). All three Pramipexole codes returned no presented values—preventing direct BRL-per-efficacy auditing using TabNet alone.</p>

<p><strong>Consolidated regional cross-tabulation (2015–2025, retaining 110,619 residual 2015 tablets; n = 330,012,233):</strong> While Pramipexole exceeded 99.7% of agonist share in every region (Table 5), dispensing <em>intensity</em> diverged sharply (Figure 2). The North accounted for 3.08% of hospitalizations (358/11,641) but only 2.21% of tablets—receiving <strong>20,374 tablets/hosp.</strong> (~28% below the pooled Southeast/South average of ~28,461) and <strong>12,404 mg active Pramipexole/hosp.</strong> (~22% below pooled Southeast/South at ~15,951 mg, and below the national average of 16,162 mg).</p>

<div class="table-wrap">
  <div class="table-caption">Table 5. Macro-Regional Outpatient Dispensing, Bromocriptine Presented Value &amp; Inpatient Burden (Consolidated 2015–2025)</div>
  <table>
    <thead>
      <tr>
        <th style="width:14%;">Macro-Region</th>
        <th class="num" style="width:16%;">Pramipexole (%)</th>
        <th class="num" style="width:14%;">Bromocriptine (%)</th>
        <th class="num" style="width:14%;">Bromo. Value (R$)</th>
        <th class="num" style="width:11%;">SIH Hosp. (%)</th>
        <th class="num" style="width:15%;">Tab. / Hosp.</th>
        <th class="num" style="width:16%;">Pram. mg / Hosp.</th>
      </tr>
    </thead>
    <tbody>
      <tr><td><strong>North</strong></td><td class="num">7,293,799 (100.00%)</td><td class="num">60 (0.00%)</td><td class="num">82.80</td><td class="num">358 (3.08%)</td><td class="num">20,374</td><td class="num">12,404</td></tr>
      <tr><td><strong>Northeast</strong></td><td class="num">48,378,776 (99.96%)</td><td class="num">17,747 (0.04%)</td><td class="num">26,982.36</td><td class="num">1,729 (14.85%)</td><td class="num">27,991</td><td class="num">16,333</td></tr>
      <tr><td><strong>Southeast</strong></td><td class="num">173,717,748 (99.76%)</td><td class="num">414,193 (0.24%)</td><td class="num">662,177.39</td><td class="num">6,120 (52.57%)</td><td class="num">28,453</td><td class="num">15,346</td></tr>
      <tr><td><strong>South</strong></td><td class="num">80,683,949 (99.90%)</td><td class="num">82,016 (0.10%)</td><td class="num">138,348.20</td><td class="num">2,836 (24.36%)</td><td class="num">28,479</td><td class="num">17,256</td></tr>
      <tr><td><strong>Central-West</strong></td><td class="num">19,388,329 (99.82%)</td><td class="num">35,616 (0.18%)</td><td class="num">58,380.32</td><td class="num">598 (5.14%)</td><td class="num">32,482</td><td class="num">21,078</td></tr>
      <tr class="total"><td>Brazil (Total)</td><td class="num">329,462,601 (99.83%)</td><td class="num">549,632 (0.17%)</td><td class="num">885,971.07</td><td class="num">11,641 (100%)</td><td class="num">28,349</td><td class="num">16,162</td></tr>
    </tbody>
  </table>
  <div class="table-note">Note: Consolidated 2015–2025 regional totals (330,012,233 tablets) retain the 110,619 residual 2015 tablets excluded from Table 4. Active Pramipexole mass totals 188,142,828 mg nationally. Pooled Southeast/South reference averages: ~28,461 tablets/hosp. and ~15,951 mg/hosp. Presented BRL values reflect SIA/SUS 2016–2025 output (Bromocriptine only).</div>
</div>

<div class="fig-wrap">
  {svg_regional_chart(width=620, height=230, compact=False)}
  <div class="fig-caption"><strong>Figure 2.</strong> Regional active Pramipexole mass per hospitalization (SIA/SUS Subgroup 0604, 4 dopamine agonist codes) paired with in-hospital PD Case Fatality Rate (SIH/SUS ICD-10 G20, 2016–2025). The North displays the lowest active mass/hosp. (12,404 mg) alongside the highest CFR (8.66%).</div>
</div>

<!-- ==================== PAGE 5: DISCUSSION, LIMITATIONS & CONCLUSIONS ==================== -->
<div class="page-break"></div>

<h2>4. Discussion &amp; Methodological Limitations</h2>

<h3>4.1 Answering H1 &amp; H2 — Efficacy Alignment vs. TabNet Cost-Reporting Blind Spot</h3>
<p><strong>Efficacy and formulary alignment (H1 &amp; H2a):</strong> The NMA confirms Pramipexole as the #1 adjunct dopamine agonist for off-time reduction (P-score 98.7%, I&sup2; = 0.0%). This ranking aligns mechanistically with receptor-binding profiling showing selective D2/D3 affinity without the off-target 5-HT2B and &alpha;1-adrenergic liabilities of ergot agents [5]. Nationally, Brazil's SUS CEAF formulary mirrors this evidence closely: Pramipexole represents 99.83% of approved agonist tablets, ergot Bromocriptine dropped to zero in 2023–2025, and lower-ranked Ropinirole (#4) is absent. (Because TabNet lacks ICD-10 G20 filtering on outpatient tables, Bromocriptine's residual 0.17% likely includes non-PD endocrine indications.)</p>
<p><strong>Cost-transparency gap (H2b):</strong> Answering whether SUS investment favors less effective drugs is <em>only partially possible</em> from public TabNet aggregates. While TabNet documents <strong>R$ 885,971.07</strong> in presented billing for #3-ranked Bromocriptine before its 2023 phase-out, <strong>no monetary values appear for Pramipexole</strong>—despite 329.4M tablets approved. This does <em>not</em> mean Pramipexole is free; rather, it reflects a public administrative reporting gap in TabNet (e.g., centralized procurement or zero-tariff outpatient table billing), preventing transparent BRL-per-efficacy auditing without external procurement records.</p>

<h3>4.2 Answering H3 — Regional Inequity &amp; Clinical Relevance</h3>
<p>National drug choice does not guarantee equitable delivery. Even after dose-strength standardization, the North received <strong>~22% less active Pramipexole mass per hospitalization</strong> than the pooled Southeast/South (12,404 vs. ~15,951 mg) alongside the highest inpatient CFR (8.66% vs. 5.57%; global 5-region X&sup2; = 11.53, df = 4, p = 0.0212). In a system where surgical/infusion centers (DBS, apomorphine, LCIG) are concentrated, lower outpatient specialty-tier dispensing likely reflects neurologist scarcity, APAC/LME bottlenecks, and delayed referral—narrowing the therapeutic window before advancing age, dementia, or severe non-motor complications preclude device-aided care [4].</p>
<p><strong>Downstream parallel on value for money:</strong> A similar efficacy-cost tension persists after LID develops. Although extended-release amantadine (ADS-5102) reduced dyskinesia in the EASE LID trial, 20.6% discontinued due to adverse events and 23.8% reported hallucinations [2]; network evidence ranked standard generic immediate-release amantadine highest among oral antidyskinetics [1], underscoring the caution against adopting high-cost formulations without head-to-head superiority [3]—a principle directly relevant to SUS budget prioritization.</p>

<h3>4.3 Methodological Limitations</h3>
<ul>
  <li><strong>Sparse NMA network:</strong> Only 7 RCTs (1–2 per edge) inform the network, precluding formal publication-bias funnel plots; Cabergoline relies solely on an indirect Bromocriptine bridge; and <code>NeuroDataSets</code> omits dosing, follow-up duration, arm-level adverse events, and study-level risk-of-bias scores.</li>
  <li><strong>Narrow clinical endpoint:</strong> Trial contrasts capture visible motor/off-time scores, omitting subjective non-motor burdens such as internal tremor and anxiety [6].</li>
  <li><strong>Ecological SUS design (n = 5 regions):</strong> SIH/SUS counts admission events (not deduplicated patients) coded as ICD-10 G20, potentially undercounting PD admissions coded for falls or aspiration pneumonia, and unadjusted for age, comorbidities, or pandemic admission thresholds. Small regional count (n = 5) limits ecological correlation power; regional pairings are descriptive and hypothesis-generating.</li>
  <li><strong>SIA/SUS scope &amp; reporting lag:</strong> TabNet outpatient production excludes ICD-10 G20 filtering, other Subgroup 0604 classes (amantadine, MAO-B/COMT inhibitors, anticholinergics), municipal levodopa (CBAF), private/retail dispensing, and WHO Defined Daily Doses (DDD); the last 6 months of 2025 remain provisional, and Pramipexole monetary values are unreported in TabNet.</li>
</ul>

<div class="page-break"></div>

<h2>5. Conclusions — Main Take-Home Findings</h2>
<p>What did this study clearly demonstrate?</p>
<div class="takeaway-grid">
  <div class="takeaway-card">
    <div class="takeaway-num">Finding 1 &middot; Efficacy Leader</div>
    <strong>Pramipexole is #1</strong> among evaluated dopamine agonists for adjunct off-time reduction (P-score 98.7%, &minus;1.81 vs. Placebo, I&sup2; = 0.0%), combining peak trial efficacy with selective non-ergot D2/D3 binding.
  </div>
  <div class="takeaway-card">
    <div class="takeaway-num">Finding 2 &middot; Policy &amp; Cost Gap</div>
    <strong>National selection aligns, cost reporting lags.</strong> SUS converged on Pramipexole (99.83%) and phased out ergot Bromocriptine (0 since 2023). Yet TabNet reports R$ 885.9k only for Bromocriptine and nothing for Pramipexole—exposing a transparency blind spot.
  </div>
  <div class="takeaway-card">
    <div class="takeaway-num">Finding 3 &middot; Regional Equity Gap</div>
    <strong>Lethality is rising &amp; unequal.</strong> PD inpatient CFR grew +0.31 pp/yr (p = 0.0056) with significant 5-region disparity (p = 0.0212). The North faces the highest CFR (8.66%) with ~22% less active Pramipexole mg/hosp.
  </div>
</div>
<p><strong>Next Step:</strong> Future work should link SIH/SUS inpatient records with patient-level <strong>SIA-AM (APAC-M) microdata</strong> restricted to ICD-10 G20 across all Subgroup 0604 antiparkinsonian classes, complemented by centralized federal procurement price data to enable true patient-level cost-effectiveness and equity auditing.</p>

<h2>6. Reproducibility &amp; References</h2>
<p>All three reproducible R 4.3.3 scripts (<code>01_tabnet_rwe_analysis.R</code>, <code>02_dopamine_agonist_nma.R</code>, and <code>03_siasus_dispensing_cost.R</code>), generated CSV/JSON datasets, 300 DPI figures, PDF build source, and dashboard code are publicly archived at <a href="https://github.com/leticiarabeloc/neuroquest-parkinsons" style="color:#d8b4fe;">github.com/leticiarabeloc/neuroquest-parkinsons</a> [15].</p>

<ol class="refs-vancouver">
  <li>Yan R, Zheng X, Yin Y, Zhang J, Cui Y, Su D, et al. Treatment for dyskinesia in Parkinson's disease: a network meta-analysis of randomized controlled trials. <em>Mov Disord</em>. 2025;40(5):869–880. doi:10.1002/mds.30179</li>
  <li>Pahwa R, Tanner CM, Hauser RA, Isaacson SH, Nausieda PA, Truong DD, et al. ADS-5102 (amantadine) extended-release capsules for levodopa-induced dyskinesia in Parkinson disease (EASE LID study): a randomized clinical trial. <em>JAMA Neurol</em>. 2017. doi:10.1001/jamaneurol.2017.0943</li>
  <li>Wagle Shukla A. Extended-release amantadine—a smart pill for treatment of levodopa-induced dyskinesia but does the evidence justify the cost? <em>JAMA Neurol</em>. 2017. doi:10.1001/jamaneurol.2017.0954</li>
  <li>Odin P, Ray Chaudhuri K, Slevin JT, Volkmann J, Dietrichs E, Martinez-Martin P, et al. Collective physician perspectives on non-oral medication approaches for the management of clinically relevant unresolved issues in Parkinson's disease. <em>Parkinsonism Relat Disord</em>. 2015;21:1133–1144. doi:10.1016/j.parkreldis.2015.07.020</li>
  <li>Millan MJ, Maiofiss L, Cussac D, Audinot V, Boutin JA, Newman-Tancredi A. Differential actions of antiparkinson agents at multiple classes of monoaminergic receptor. I. A multivariate analysis of the binding profiles of 14 drugs at 21 native and cloned human receptor subtypes. <em>J Pharmacol Exp Ther</em>. 2002;303(2):791–804. doi:10.1124/jpet.102.039867</li>
  <li>Cochrane GD, Rizvi S, Abrantes A, Crabtree B, Cahill J, Friedman JH. Internal tremor in Parkinson's disease, multiple sclerosis, and essential tremor. <em>Parkinsonism Relat Disord</em>. 2015;21:1145–1147.</li>
  <li>Caceres Rossi R. <em>NeuroDataSets: A comprehensive collection of neuroscience and brain-related datasets</em>. Version 0.3.1 [R package; <code>parkinsons_dopamine_list</code>]. GitHub; 2026. Available from: https://github.com/lightbluetitan/neurodatasets</li>
  <li>Viechtbauer W. Conducting meta-analyses in R with the metafor package. <em>J Stat Softw</em>. 2010;36(3):1–48.</li>
  <li>Franchini AJ, Dias S, Ades AE, Jansen JP, Welton NJ. Accounting for correlation in network meta-analysis with multi-arm trials. <em>Res Synth Methods</em>. 2012;3(2):142–160.</li>
  <li>Dias S, Sutton AJ, Ades AE, Welton NJ. Evidence synthesis for decision making 1: introduction. <em>Med Decis Making</em>. 2013;33(5):597–606.</li>
  <li>R&uuml;cker G, Schwarzer G. Ranking treatments in frequentist network meta-analysis works without resampling methods. <em>BMC Med Res Methodol</em>. 2015;15:58.</li>
  <li>Dias S, Welton NJ, Caldwell DM, Ades AE. Checking consistency in mixed treatment comparison meta-analysis. <em>Stat Med</em>. 2010;29(7–8):932–944.</li>
  <li>Ministério da Saúde (BR), DATASUS/TabNet. <em>Sistema de Informações Hospitalares do SUS (SIH/SUS): Morbidade Hospitalar, CID-10 G20, 2015–2025</em>. Brasília: Ministério da Saúde; 2025.</li>
  <li>Ministério da Saúde (BR), DATASUS/TabNet. <em>Sistema de Informações Ambulatoriais do SUS (SIA/SUS): Produção Ambulatorial — Subgrupo 0604 (CEAF: 0604030010, 0604030045, 0604030053, 0604030061), Quantidade Aprovada e Valor Apresentado, 2015–2025</em>. Brasília: Ministério da Saúde; 2025. Available from: https://datasus.saude.gov.br/acesso-a-informacao/producao-ambulatorial-sia-sus/</li>
  <li>Rabelo L. <em>NeuroQuest 2026 — Parkinson's Drug Equity: NMA &amp; SUS RWE Repository</em>. GitHub; 2026. Available from: https://github.com/leticiarabeloc/neuroquest-parkinsons</li>
</ol>

</body>
</html>
"""

DEVPOST_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>NeuroQuest 2026 — Devpost 1-Page Summary (v4)</title>
<style>
  @page {{
    size: Letter;
    margin: 0.22in 0.32in 0.20in 0.32in;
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
    line-height: 1.27;
    text-align: left;
  }}
  .hero {{
    display: flex;
    align-items: center;
    gap: 12px;
    background: linear-gradient(135deg, #1b0f30 0%, #271347 100%);
    border: 1.4px solid #7e22ce;
    border-radius: 9px;
    padding: 9px 13px;
    margin-bottom: 8px;
  }}
  .logo-box {{
    width: 52px;
    height: 52px;
    flex: 0 0 52px;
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
    font-size: 6.4pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #c084fc;
    margin-bottom: 1.5px;
  }}
  .hero h1 {{
    margin: 0 0 2px 0;
    font-size: 15pt;
    line-height: 1.12;
    color: #faf5ff;
    font-weight: 800;
  }}
  .hero .sub {{
    margin: 0;
    font-size: 7.45pt;
    color: #d8b4fe;
  }}
  .hero .author {{
    margin: 2px 0 0 0;
    font-size: 6.9pt;
    color: #cbd5e1;
  }}

  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 7px;
    margin-bottom: 8px;
  }}
  .kpi {{
    background: #160e24;
    border: 1px solid #4c1d95;
    border-top: 2.8px solid #a855f7;
    border-radius: 6px;
    padding: 6px 8px;
  }}
  .kpi-label {{
    font-size: 6.0pt;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #c084fc;
  }}
  .kpi-val {{
    font-size: 13pt;
    font-weight: 800;
    color: #faf5ff;
    margin: 1px 0;
  }}
  .kpi-sub {{
    font-size: 6.35pt;
    color: #cbd5e1;
    line-height: 1.2;
  }}

  .card {{
    background: #160e24;
    border: 1px solid #4c1d95;
    border-radius: 7px;
    padding: 7px 10px;
    margin-bottom: 7px;
  }}
  .card-title {{
    font-size: 7.6pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #d8b4fe;
    border-bottom: 1px solid #3b2063;
    padding-bottom: 2.5px;
    margin-bottom: 4.5px;
  }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 7px;
  }}
  .two-col .card {{ margin-bottom: 0; }}
  p {{ margin: 0 0 3.5px 0; }}
  p:last-child {{ margin-bottom: 0; }}
  ul {{
    margin: 2px 0 0 0;
    padding-left: 14px;
  }}
  li {{ margin-bottom: 2.8px; }}
  strong {{ color: #f5f3ff; }}

  .charts {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin-bottom: 7px;
  }}
  .takeaway-bar {{
    background: linear-gradient(90deg, #241240 0%, #170d28 100%);
    border: 1px solid #7e22ce;
    border-left: 3.5px solid #c084fc;
    border-radius: 6px;
    padding: 6px 10px;
    margin-bottom: 6px;
    font-size: 7.35pt;
  }}
  .footer {{
    border-top: 1px solid #3b2063;
    padding-top: 5px;
    font-size: 6.55pt;
    color: #a78bfa;
    line-height: 1.3;
  }}
  .footer a {{ color: #e9d5ff; text-decoration: none; }}
  .repo-line {{
    font-size: 7.2pt;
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
    <img src="{LOGO_DATA_URI}" alt="NeuroQuest Solo Project Logo" />
  </div>
  <div>
    <div class="eyebrow">Parkinson's Disease Pharmacotherapy &middot; Comparative Efficacy, Cost Transparency &amp; Health Equity</div>
    <h1>Parkinson's Drug Equity: NMA &amp; Access in Brazil (SUS)</h1>
    <p class="sub">Translating 7 Dopamine Agonist Randomized Controlled Trials into 10 Years of Brazilian Public Health Surveillance (2016–2025)</p>
    <p class="author"><strong>Letícia Rabelo</strong> &middot; Solo Medical Student Submission &middot; NeuroQuest 2026 (Brazil)</p>
  </div>
</div>

<div class="kpi-row">
  <div class="kpi">
    <div class="kpi-label">Most Effective (NMA)</div>
    <div class="kpi-val">Pramipexole</div>
    <div class="kpi-sub">#1 rank (98.7% P-score); &minus;1.81 vs. Placebo (I&sup2; = 0.0%)</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">Most Used in SUS</div>
    <div class="kpi-val">99.83%</div>
    <div class="kpi-sub">329.4M Pramipexole tablets; Bromocriptine = 0 since 2023</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">National Inpatient CFR</div>
    <div class="kpi-val">5.94%</div>
    <div class="kpi-sub">692 / 11,641 admissions (+0.31 pp/yr, p = 0.0056)</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">TabNet Cost Gap</div>
    <div class="kpi-val">R$ 885.9k</div>
    <div class="kpi-sub">Only Bromocriptine reported; Pramipexole unreported</div>
  </div>
</div>

<div class="card">
  <div class="card-title">1. Clinical Context, Rationale &amp; Objective (Evidence-to-Policy Audit)</div>
  <p>Chronic levodopa triggers motor fluctuations and dyskinesia in most Parkinson's disease (PD) patients within 10 years, narrowing options before invasive device-aided therapies [2,4]. Choosing an adjunct dopamine agonist balances trial efficacy against receptor selectivity: non-ergot <strong>pramipexole/ropinirole</strong> target D2/D3 selectively, whereas ergot <strong>cabergoline/bromocriptine</strong> bind 5-HT2B and &alpha;1-adrenoceptors linked to valvulopathy and fibrosis [5].</p>
  <p><strong>Objective:</strong> Link an RCT <em>efficacy benchmark</em> (<code>NeuroDataSets</code> [7]) to 10 years of Brazilian SUS surveillance (<code>DATASUS/TabNet</code> [13,14]) to audit (1) drug-ranking convergence, (2) expenditure reporting, and (3) macro-regional access vs. inpatient lethality.</p>
</div>

<div class="two-col">
  <div class="card">
    <div class="card-title">2A. Pillar 1 — Trial NMA (Groups &rarr; Method &rarr; Metric)</div>
    <p><strong>Groups:</strong> 7 RCTs, 5 comparators (Placebo, Pramipexole, Ropinirole, Bromocriptine, Cabergoline*), 15 arms, 8 contrasts.</p>
    <p><strong>Method:</strong> Contrast-based multivariate NMA (<code>metafor::rma.mv()</code>, FE &amp; REML) modeling exact shared-arm covariance (Cov = 0.255) for 3-arm Study 3, plus node-splitting consistency checks.</p>
    <p><strong>Metric:</strong> Mean off-time reduction vs. Placebo, analytical P-scores, and 20,000-draw Monte Carlo rankograms (seed = 42).</p>
  </div>
  <div class="card">
    <div class="card-title">2B. Pillar 2 — SUS RWE (Groups &rarr; Method &rarr; Metric)</div>
    <p><strong>Groups:</strong> Brazil's 5 macro-regions (2016–2025): SIH/SUS inpatient ICD-10 G20 + SIA/SUS Subgroup 0604 (4 codes: Pramipexole 0.125/0.25/1 mg &amp; Bromocriptine 2.5 mg).</p>
    <p><strong>Method:</strong> Linear CFR trend, global 5-region chi-squared test, Clopper-Pearson 95% CIs, active-mass standardization, and SIA/SUS presented-value audit.</p>
    <p><strong>Metric:</strong> CFR%, tablets/hosp., active Pramipexole mg/hosp., and presented BRL value.</p>
  </div>
</div>

<div class="card">
  <div class="card-title">3. Key Findings — Efficacy, Formulary Alignment, Cost Gap &amp; Regional Equity</div>
  <ul>
    <li><strong>#1 Efficacy &amp; Formulary Alignment:</strong> Pramipexole led off-time reduction (P-score 98.7%, 95.9% Rank 1 prob.), beating Placebo <span class="nowrap">(&minus;1.81, p &lt; 0.0001)</span>, Ropinirole <span class="nowrap">(&minus;1.33, p = 0.014)</span>, and Bromocriptine <span class="nowrap">(&minus;1.29, p = 0.014)</span> with zero heterogeneity <span class="nowrap">(I&sup2; = 0.0%, all node-split p &ge; 0.455)</span>. Across 329.9M SUS tablets (2016–2025 annual series, excl. 110,619 residual 2015 tablets), Pramipexole held <strong>99.83%</strong> (+16.41%), Bromocriptine fell to <strong>zero in 2023–2025</strong>, and Ropinirole remained absent.</li>
    <li><strong>TabNet Cost-Transparency Blind Spot:</strong> In SIA/SUS <em>Valor apresentado</em> (2016–2025), <strong>only Bromocriptine returned monetary values (R$ 885,971.07)</strong> before its 2023 phase-out, while all 3 Pramipexole codes returned no monetary record—an administrative reporting gap that blocks direct BRL-per-efficacy auditing from TabNet alone.</li>
    <li><strong>Rising Lethality &amp; Regional Equity Gap:</strong> National CFR climbed from 4.65% pre-COVID to 6.84% post-COVID <span class="nowrap">(+0.31 pp/yr, p = 0.0056; 692/11,641 admissions)</span>, with significant <strong>global 5-region disparity</strong> <span class="nowrap">(X&sup2; = 11.53, df = 4, p = 0.0212)</span>. The North suffered the highest CFR (<strong>8.66%</strong> vs. 5.57% pooled Southeast/South) alongside ~28% fewer tablets/hosp. (20,374 vs. ~28,461) and ~22% less active Pramipexole mass/hosp. (12,404 vs. ~15,951 mg, consolidated 2015–2025 regional series).</li>
  </ul>
</div>

<div class="charts">
  <div>{svg_forest_plot(width=420, height=176, compact=True)}</div>
  <div>{svg_regional_chart(width=420, height=176, compact=True)}</div>
</div>

<div class="takeaway-bar">
  <strong>Main Takeaway:</strong> Brazil's SUS achieves strong <em>national drug choice</em> (Pramipexole 99.83%; ergot Bromocriptine phased out), but faces a <strong>cost-reporting gap</strong> in TabNet and persistent <strong>regional access inequity</strong> paralleling higher inpatient lethality in the North.
</div>

<div class="card" style="margin-bottom:6px;padding:6px 10px;">
  <div class="card-title">4. Scope Boundaries &amp; Next Steps</div>
  <p>NMA is small (7 RCTs; *Cabergoline indirect-only bridge; no dosing/adverse-event covariates or RoB scores). TabNet aggregates are ecological (no ICD-10 G20 filter on outpatient tables, exclude other Subgroup 0604 classes, municipal levodopa [CBAF], private sector, and carry a 6-month 2025 provisional lag; Pramipexole costs unreported). <strong>Next step:</strong> link SIH/SUS inpatient records with patient-level <strong>SIA-AM (APAC-M) microdata</strong> restricted to ICD-10 G20 plus centralized procurement pricing.</p>
</div>

<div class="footer">
  <div class="repo-line">Code &amp; Reproducibility: <a href="https://github.com/leticiarabeloc/neuroquest-parkinsons">https://github.com/leticiarabeloc/neuroquest-parkinsons</a></div>
  <strong>Key References (Vancouver):</strong> [1] Yan R et al. <em>Mov Disord</em>. 2025;40(5):869–880. [2] Pahwa R et al. <em>JAMA Neurol</em>. 2017; doi:10.1001/jamaneurol.2017.0943. [3] Wagle Shukla A. <em>JAMA Neurol</em>. 2017; doi:10.1001/jamaneurol.2017.0954. [4] Odin P et al. <em>Parkinsonism Relat Disord</em>. 2015;21:1133–1144. [5] Millan MJ et al. <em>J Pharmacol Exp Ther</em>. 2002;303(2):791–804. [6] Cochrane GD et al. <em>Parkinsonism Relat Disord</em>. 2015;21:1145–1147. [7] Caceres Rossi R. <em>NeuroDataSets v0.3.1</em>. 2026. [8] Viechtbauer W. <em>J Stat Softw</em>. 2010;36(3):1–48. [9] Franchini AJ et al. <em>Res Synth Methods</em>. 2012;3(2):142–160. [10] Dias S et al. <em>Med Decis Making</em>. 2013;33(5):597–606. [11] R&uuml;cker G, Schwarzer G. <em>BMC Med Res Methodol</em>. 2015;15:58. [12] Dias S et al. <em>Stat Med</em>. 2010;29(7–8):932–944. [13–14] Ministério da Saúde (BR), DATASUS/TabNet (SIH/SUS ICD-10 G20 &amp; SIA/SUS Subgroup 0604, Quantidade Aprovada &amp; Valor Apresentado, 2015–2025).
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
    render_pdf(PAPER_HTML, "parkinsons-nma-sus-paper-v29")
    render_pdf(DEVPOST_HTML, "devpost-summary-1page-v4")
