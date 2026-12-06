import json
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "profile.json"
STATS_FILE = ROOT / "stats.json"
OUT_DIR = ROOT / "assets"

THEMES = {
    "light": {
        "bg": "#DAD4BB",
        "scanline": "#454138",
        "scanline_op": "0.035",
        "trim": "#454138",
        "trim_op": ("0.45", "0.85", "0.55"),
        "vignette": "#454138",
        "vignette_op": "0.14",
        "reticle_op": "0.075",
        "panel_bg": "#E3DEC9",
        "panel_border": "#454138",
        "hd_bg": "#454138",
        "hd_fg": "#DAD4BB",
        "hd_accent": "#E07A62",
        "ink": "#454138",
        "ink_val": "#454138",
        "ink_soft": "#575247",
        "muted": "#6B6558",
        "divider": "#C4BDA4",
        "slot_empty": "#C6BFA7",
        "row_bg": "#D5CEB5",
        "row_border": "#BDB69C",
        "accent": "#B85A44",
        "shadow_op": "0.18",
        "hd_line_op": "0.85",
    },
    "dark": {
        "bg": "#1C1B18",
        "scanline": "#000000",
        "scanline_op": "0.14",
        "trim": "#DAD4BB",
        "trim_op": ("0.35", "0.75", "0.45"),
        "vignette": "#0B0A08",
        "vignette_op": "0.48",
        "reticle_op": "0.085",
        "panel_bg": "#24231E",
        "panel_border": "#454138",
        "hd_bg": "#DAD4BB",
        "hd_fg": "#1C1B18",
        "hd_accent": "#B85A44",
        "ink": "#DAD4BB",
        "ink_val": "#CFC9B2",
        "ink_soft": "#B3AD99",
        "muted": "#979180",
        "divider": "#38352E",
        "slot_empty": "#33302A",
        "row_bg": "#1E1D19",
        "row_border": "#36332C",
        "accent": "#C96A53",
        "shadow_op": "0.22",
        "hd_line_op": "0.55",
    },
}

FONT_CSS = """      .sans { font-family: 'Avenir Next', 'Segoe UI', 'Helvetica Neue', 'Noto Sans', Arial, sans-serif; }
      .mono { font-family: 'SF Mono', 'Cascadia Mono', 'Consolas', 'Liberation Mono', monospace; }"""


def esc(value: str) -> str:
    return xml_escape(str(value))


def render_profile_svg(data: dict, mode: str) -> str:
    t = THEMES[mode]
    hd = data["header"]
    pf = data["profile"]
    focus = data["current_focus"]
    ft = data["footer"]

    about_svg = "\n".join(
        f'      <text x="0" y="{18 + i * 17}" class="sans t-val c-ink">{esc(line)}</text>'
        for i, line in enumerate(pf["about_lines"][:3])
    )

    raw_interests = pf.get("interests", [])
    interest_lines = raw_interests if isinstance(raw_interests, list) else [raw_interests]
    interests_svg = "\n".join(
        f'      <text x="0" y="{212 + i * 17}" class="sans t-val c-soft">{esc(line)}</text>'
        for i, line in enumerate(interest_lines[:2])
    )

    stack_rows = []
    for i, row in enumerate(data["stack"][:4]):
        y = i * 36
        stack_rows.append(
            f'      <rect x="0" y="{y}" width="452" height="29" fill="{t["row_bg"]}" />\n'
            f'      <line x1="0" y1="{y + 29}" x2="452" y2="{y + 29}" stroke="{t["row_border"]}" stroke-width="1" />\n'
            f'      <rect x="12" y="{y + 12}" width="5" height="5" fill="{t["ink"]}" />\n'
            f'      <text x="27" y="{y + 18.5}" class="sans t-cat c-ink">{esc(row["category"])}</text>\n'
            f'      <text x="150" y="{y + 18.5}" class="sans t-items c-val">{esc(row["items"])}</text>'
        )
    stack_svg = "\n".join(stack_rows)

    status_label = focus.get("status", "ACTIVE")
    version_label = focus.get("version", "")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 450" width="860" height="450" role="img" aria-label="{esc(hd['title'])} ({mode})">
  <defs>
    <clipPath id="canvas-clip-{mode}">
      <rect width="860" height="450" />
    </clipPath>

    <pattern id="scanlines-{mode}" width="4" height="4" patternUnits="userSpaceOnUse">
      <line x1="0" y1="0" x2="4" y2="0" stroke="{t['scanline']}" stroke-width="1" opacity="{t['scanline_op']}" />
    </pattern>

    <pattern id="yorha-trim-{mode}" x="0" y="0" width="26.8" height="12" patternUnits="userSpaceOnUse">
      <line x1="0" y1="6" x2="26.8" y2="6" stroke="{t['trim']}" stroke-width="1" opacity="{t['trim_op'][0]}" />
      <polygon points="13.4,2.2 17.2,6 13.4,9.8 9.6,6" fill="{t['trim']}" opacity="{t['trim_op'][1]}" />
      <rect x="2.9" y="5" width="2" height="2" fill="{t['trim']}" opacity="{t['trim_op'][2]}" />
      <rect x="21.9" y="5" width="2" height="2" fill="{t['trim']}" opacity="{t['trim_op'][2]}" />
    </pattern>

    <radialGradient id="vignette-{mode}" cx="50%" cy="50%" r="68%">
      <stop offset="62%" stop-color="{t['bg']}" stop-opacity="0" />
      <stop offset="100%" stop-color="{t['vignette']}" stop-opacity="{t['vignette_op']}" />
    </radialGradient>

    <style>
{FONT_CSS}
      .t-title {{ font-size: 20px; font-weight: 600; letter-spacing: 4.5px; }}
      .t-sec {{ font-size: 11px; font-weight: 700; letter-spacing: 2.4px; }}
      .t-label {{ font-size: 9.5px; font-weight: 700; letter-spacing: 1.6px; }}
      .t-val {{ font-size: 12px; font-weight: 400; }}
      .t-val-b {{ font-size: 12px; font-weight: 600; }}
      .t-cat {{ font-size: 10.5px; font-weight: 700; letter-spacing: 1.1px; }}
      .t-items {{ font-size: 11.5px; font-weight: 400; }}
      .t-proj {{ font-size: 12px; font-weight: 700; letter-spacing: 2px; }}
      .t-desc {{ font-size: 11.5px; font-weight: 400; }}
      .t-meta {{ font-size: 10px; font-weight: 500; letter-spacing: 1.2px; }}

      .c-ink {{ fill: {t['ink']}; }}
      .c-val {{ fill: {t['ink_val']}; }}
      .c-soft {{ fill: {t['ink_soft']}; }}
      .c-muted {{ fill: {t['muted']}; }}
      .c-hd {{ fill: {t['hd_fg']}; }}
      .c-accent {{ fill: {t['accent']}; }}

      @keyframes yorha-pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.35; }}
      }}
      .pulse-dot {{ animation: yorha-pulse 2.6s ease-in-out infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .pulse-dot {{ animation: none; }}
      }}
    </style>
  </defs>

  <rect width="860" height="450" fill="{t['bg']}" />
  <rect width="860" height="450" fill="url(#scanlines-{mode})" />
  <rect width="860" height="450" fill="url(#vignette-{mode})" />

  <!-- Subtle YoRHa optical reticle watermark -->
  <g clip-path="url(#canvas-clip-{mode})" opacity="{t['reticle_op']}" fill="none" stroke="{t['ink']}">
    <circle cx="770" cy="235" r="175" stroke-width="1" />
    <circle cx="770" cy="235" r="132" stroke-width="0.8" stroke-dasharray="4 6" />
    <circle cx="770" cy="235" r="76" stroke-width="0.8" />
    <line x1="635" y1="100" x2="905" y2="370" stroke-width="0.6" />
    <line x1="635" y1="370" x2="905" y2="100" stroke-width="0.6" />
  </g>

  <!-- Corner optical brackets -->
  <g stroke="{t['ink']}" stroke-width="1" fill="none" opacity="0.35">
    <path d="M 14 24 L 14 12 L 26 12" />
    <path d="M 846 24 L 846 12 L 834 12" />
    <path d="M 14 426 L 14 438 L 26 438" />
    <path d="M 846 426 L 846 438 L 834 438" />
  </g>

  <g transform="translate(28, 16)">
    <rect x="0" y="0" width="804" height="12" fill="url(#yorha-trim-{mode})" />
  </g>

  <!-- Header -->
  <g transform="translate(28, 40)">
    <rect x="0" y="0" width="8" height="32" fill="{t['ink']}" />
    <rect x="12" y="0" width="3" height="32" fill="{t['ink']}" />

    <text x="27" y="24" class="sans t-title c-ink" opacity="{t['shadow_op']}">{esc(hd['title'])}</text>
    <text x="25" y="22" class="sans t-title c-ink">{esc(hd['title'])}</text>

    <text x="790" y="13" text-anchor="end" class="sans t-meta c-ink">{esc(hd['role'])}</text>
    <rect x="797" y="6.5" width="7" height="7" fill="{t['accent']}" />
    <text x="804" y="29" text-anchor="end" class="mono t-meta c-muted">{esc(hd['location'])}</text>

    <line x1="0" y1="44" x2="804" y2="44" stroke="{t['ink']}" stroke-width="1.2" opacity="{t['hd_line_op']}" />
  </g>

  <!-- Left Panel: Profile -->
  <g transform="translate(28, 100)">
    <rect x="3" y="3" width="302" height="296" fill="{t['ink']}" opacity="0.08" />
    <rect x="0" y="0" width="302" height="296" fill="{t['panel_bg']}" stroke="{t['panel_border']}" stroke-width="1" />
    <rect x="0" y="0" width="302" height="25" fill="{t['hd_bg']}" />
    <rect x="11" y="8.5" width="8" height="8" fill="{t['hd_fg']}" />
    <text x="27" y="16.5" class="sans t-sec c-hd">PROFILE</text>

    <g transform="translate(18, 46)">
      <text x="0" y="0" class="sans t-label c-muted">ABOUT</text>
{about_svg}

      <line x1="0" y1="64" x2="266" y2="64" stroke="{t['divider']}" stroke-width="1" />

      <text x="0" y="82" class="sans t-label c-muted">EDUCATION</text>
      <text x="0" y="99" class="sans t-val-b c-ink">{esc(pf['education_title'])}</text>
      <text x="0" y="115" class="mono t-meta c-muted">{esc(pf['education_meta'])}</text>

      <line x1="0" y1="128" x2="266" y2="128" stroke="{t['divider']}" stroke-width="1" />

      <text x="0" y="146" class="sans t-label c-muted">LANGUAGES</text>
      <text x="0" y="163" class="sans t-val c-ink">{esc(pf['languages'])}</text>

      <line x1="0" y1="176" x2="266" y2="176" stroke="{t['divider']}" stroke-width="1" />

      <text x="0" y="194" class="sans t-label c-muted">INTERESTS</text>
{interests_svg}
    </g>
  </g>

  <!-- Right Upper Panel: Technical Stack -->
  <g transform="translate(348, 100)">
    <rect x="3" y="3" width="484" height="190" fill="{t['ink']}" opacity="0.08" />
    <rect x="0" y="0" width="484" height="190" fill="{t['panel_bg']}" stroke="{t['panel_border']}" stroke-width="1" />
    <rect x="0" y="0" width="484" height="25" fill="{t['hd_bg']}" />
    <rect x="11" y="8.5" width="8" height="8" fill="{t['hd_fg']}" />
    <text x="27" y="16.5" class="sans t-sec c-hd">TECHNICAL STACK</text>

    <g transform="translate(16, 38)">
{stack_svg}
    </g>
  </g>

  <!-- Right Lower Panel: Current Focus (Primary Focal Point) -->
  <g transform="translate(348, 304)">
    <rect x="3" y="3" width="484" height="92" fill="{t['ink']}" opacity="0.08" />
    <rect x="0" y="0" width="484" height="92" fill="{t['panel_bg']}" stroke="{t['panel_border']}" stroke-width="1" />
    <rect x="0" y="0" width="484" height="24" fill="{t['hd_bg']}" />
    <rect x="11" y="8" width="8" height="8" fill="{t['hd_fg']}" />
    <text x="27" y="16" class="sans t-sec c-hd">CURRENT FOCUS</text>

    <circle cx="418" cy="12" r="3" fill="{t['hd_accent']}" class="pulse-dot" />
    <text x="470" y="15.5" text-anchor="end" class="mono t-meta c-hd">{esc(status_label)}</text>

    <!-- YoRHa selection pointer + inverted selected row -->
    <polygon points="13,43 21,48 13,53" fill="{t['accent']}" />
    <rect x="30" y="38" width="438" height="24" fill="{t['ink']}" opacity="0.16" />
    <rect x="28" y="36" width="438" height="24" fill="{t['ink']}" />
    <text x="38" y="52" class="sans t-proj c-hd">{esc(focus['title'])}</text>
    <text x="456" y="52" text-anchor="end" class="mono t-meta c-hd">{esc(version_label)}</text>

    <text x="28" y="79" class="sans t-desc c-soft">{esc(focus['description'])}</text>
  </g>

  <!-- Footer -->
  <text x="28" y="416" class="mono t-meta c-muted">{esc(ft['left'])}</text>
  <text x="832" y="416" text-anchor="end" class="mono t-meta c-ink">{esc(ft['right'])}</text>
  <g transform="translate(28, 426)">
    <rect x="0" y="0" width="804" height="12" fill="url(#yorha-trim-{mode})" />
  </g>
</svg>
"""


def render_button_svg(link: dict, mode: str) -> str:
    t = THEMES[mode]
    w = int(link["width"])
    h = 34
    bw = w - 3
    bh = h - 3
    primary = bool(link.get("primary"))

    bg = t["ink"] if primary else t["panel_bg"]
    fg = t["hd_fg"] if primary else t["ink"]
    sub_fg = t["hd_fg"] if primary else t["muted"]
    marker_fill = t["hd_accent"] if primary else t["ink"]

    if primary:
        marker = f'<polygon points="15,{bh / 2 - 4} 19,{bh / 2} 15,{bh / 2 + 4} 11,{bh / 2}" fill="{marker_fill}" />'
    else:
        marker = f'<rect x="11" y="{bh / 2 - 3.5}" width="7" height="7" fill="{marker_fill}" />'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(link['label'])}">
  <defs>
    <style>
{FONT_CSS}
      .btn-lbl {{ font-size: 10.5px; font-weight: 700; letter-spacing: 1.6px; fill: {fg}; }}
      .btn-sub {{ font-size: 9.5px; font-weight: 500; letter-spacing: 1px; fill: {sub_fg}; }}
    </style>
  </defs>
  <rect x="3" y="3" width="{bw}" height="{bh}" fill="{t['ink']}" opacity="0.16" />
  <rect x="0.5" y="0.5" width="{bw - 1}" height="{bh - 1}" fill="{bg}" stroke="{t['panel_border']}" stroke-width="1" />
  {marker}
  <text x="26" y="19.5" class="sans btn-lbl">{esc(link['label'])}</text>
  <text x="{bw - 10}" y="19.5" text-anchor="end" class="mono btn-sub" opacity="0.85">{esc(link['sublabel'])}</text>
</svg>
"""


def render_stats_svg(stats: dict, mode: str) -> str:
    t = THEMES[mode]
    metrics = stats.get("metrics", {})
    langs = stats.get("languages", [])[:4]
    updated_at = stats.get("updated_at", "")

    metric_items = [
        ("COMMITS", metrics.get("commits", 0), True),
        ("PULL REQUESTS", metrics.get("pull_requests", 0), False),
        ("REPOSITORIES", metrics.get("repositories", 0), False),
        ("STARS EARNED", metrics.get("stars", 0), False),
    ]

    metric_rows = []
    for i, (label, val, highlight) in enumerate(metric_items):
        y = i * 31
        dot_fill = t["accent"] if highlight else t["ink"]
        metric_rows.append(
            f'      <rect x="0" y="{y}" width="290" height="24" fill="{t["row_bg"]}" />\n'
            f'      <line x1="0" y1="{y + 24}" x2="290" y2="{y + 24}" stroke="{t["row_border"]}" stroke-width="1" />\n'
            f'      <rect x="11" y="{y + 9.5}" width="5" height="5" fill="{dot_fill}" />\n'
            f'      <text x="25" y="{y + 15.5}" class="sans t-cat c-ink">{esc(label)}</text>\n'
            f'      <text x="278" y="{y + 15.5}" text-anchor="end" class="mono t-stat c-ink">{esc(val)}</text>'
        )
    metrics_svg = "\n".join(metric_rows)

    lang_rows = []
    for i, lang in enumerate(langs):
        y = i * 31
        pct = float(lang.get("percent", 0))
        filled = max(1, min(16, round((pct / 100.0) * 16))) if pct > 0 else 0
        bar_fill = t["accent"] if i == 0 else t["ink"]

        blocks = []
        for slot in range(16):
            bx = 166 + slot * 15
            fill = bar_fill if slot < filled else t["slot_empty"]
            op = "0.92" if slot < filled else "0.7"
            blocks.append(f'<rect x="{bx}" y="{y + 7}" width="11" height="10" fill="{fill}" opacity="{op}" />')
        blocks_svg = "\n      ".join(blocks)

        lang_rows.append(
            f'      <rect x="0" y="{y}" width="485" height="24" fill="{t["row_bg"]}" />\n'
            f'      <line x1="0" y1="{y + 24}" x2="485" y2="{y + 24}" stroke="{t["row_border"]}" stroke-width="1" />\n'
            f'      <rect x="11" y="{y + 9.5}" width="5" height="5" fill="{bar_fill}" />\n'
            f'      <text x="25" y="{y + 15.5}" class="sans t-items c-ink">{esc(lang["name"])}</text>\n'
            f'      {blocks_svg}\n'
            f'      <text x="473" y="{y + 15.5}" text-anchor="end" class="mono t-pct c-val">{pct:.1f}%</text>'
        )
    langs_svg = "\n".join(lang_rows)

    sync_label = f"SYNC: {updated_at}" if updated_at else ""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 172" width="860" height="172" role="img" aria-label="GitHub Telemetry and Language Allocation ({mode})">
  <defs>
    <style>
{FONT_CSS}
      .t-sec {{ font-size: 11px; font-weight: 700; letter-spacing: 2.4px; }}
      .t-cat {{ font-size: 10px; font-weight: 700; letter-spacing: 1.1px; }}
      .t-items {{ font-size: 11px; font-weight: 600; }}
      .t-stat {{ font-size: 11.5px; font-weight: 700; letter-spacing: 0.6px; }}
      .t-pct {{ font-size: 10.5px; font-weight: 600; letter-spacing: 0.4px; }}
      .t-meta {{ font-size: 9.5px; font-weight: 500; letter-spacing: 1.1px; }}

      .c-ink {{ fill: {t['ink']}; }}
      .c-val {{ fill: {t['ink_val']}; }}
      .c-hd {{ fill: {t['hd_fg']}; }}
    </style>
  </defs>

  <!-- Left Panel: GitHub Telemetry -->
  <g transform="translate(0, 0)">
    <rect x="3" y="3" width="322" height="168" fill="{t['ink']}" opacity="0.14" />
    <rect x="0.5" y="0.5" width="321" height="167" fill="{t['panel_bg']}" stroke="{t['panel_border']}" stroke-width="1" />
    <rect x="0" y="0" width="322" height="25" fill="{t['hd_bg']}" />
    <rect x="11" y="8.5" width="8" height="8" fill="{t['hd_fg']}" />
    <text x="27" y="16.5" class="sans t-sec c-hd">GITHUB TELEMETRY</text>

    <g transform="translate(16, 37)">
{metrics_svg}
    </g>
  </g>

  <!-- Right Panel: Language Allocation -->
  <g transform="translate(340, 0)">
    <rect x="3" y="3" width="517" height="168" fill="{t['ink']}" opacity="0.14" />
    <rect x="0.5" y="0.5" width="516" height="167" fill="{t['panel_bg']}" stroke="{t['panel_border']}" stroke-width="1" />
    <rect x="0" y="0" width="517" height="25" fill="{t['hd_bg']}" />
    <rect x="11" y="8.5" width="8" height="8" fill="{t['hd_fg']}" />
    <text x="27" y="16.5" class="sans t-sec c-hd">LANGUAGE ALLOCATION</text>
    <text x="503" y="16" text-anchor="end" class="mono t-meta c-hd" opacity="0.75">{esc(sync_label)}</text>

    <g transform="translate(16, 37)">
{langs_svg}
    </g>
  </g>
</svg>
"""


def main() -> None:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    stats = json.loads(STATS_FILE.read_text(encoding="utf-8")) if STATS_FILE.exists() else None
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("light", "dark"):
        target = OUT_DIR / f"profile-{mode}.svg"
        target.write_text(render_profile_svg(data, mode), encoding="utf-8")
        print(f"Generated {target.relative_to(ROOT)}")

        if stats is not None:
            stats_target = OUT_DIR / f"stats-{mode}.svg"
            stats_target.write_text(render_stats_svg(stats, mode), encoding="utf-8")
            print(f"Generated {stats_target.relative_to(ROOT)}")

        for link in data.get("links", []):
            btn_target = OUT_DIR / f"btn-{link['id']}-{mode}.svg"
            btn_target.write_text(render_button_svg(link, mode), encoding="utf-8")
            print(f"Generated {btn_target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
