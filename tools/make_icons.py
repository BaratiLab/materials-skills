#!/usr/bin/env python3
"""Skill icons (SVG), the repo banner, and PNG rendering of the icons for the video.   python tools/make_icons.py"""
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ICONS = os.path.join(ROOT, "docs", "icons"); IMG = os.path.join(ROOT, "docs", "img")


def shade(hexc, f):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(c * f))) for c in (r, g, b))


W = '#fff'; Y = '#fde047'
# name, short title, accent, stage group, glyph (96x96 box, white strokes)
SKILLS = [
    ("materials-pipeline", "Pipeline", "#1d4ed8", "flow", f'<g fill="none" stroke="{W}" stroke-width="5" stroke-linecap="round"><path d="M16 28 H40 M56 28 H80 M80 28 V48 M80 48 H56 M40 48 H16 M16 48 V68 M16 68 H40 M56 68 H80"/></g><g fill="{W}"><circle cx="16" cy="28" r="8"/><circle cx="48" cy="28" r="8"/><circle cx="80" cy="48" r="8"/><circle cx="48" cy="48" r="8"/><circle cx="16" cy="68" r="8"/><circle cx="48" cy="68" r="8"/><circle cx="80" cy="68" r="8" opacity=".6"/></g>'),
    ("materials-literature-rag", "Literature RAG", "#334155", "scope", f'<path d="M22 10 h36 l16 16 v50 h-52 z" fill="{W}"/><path d="M58 10 v16 h16" fill="none" stroke="#334155" stroke-width="3"/><g stroke="#334155" stroke-width="3"><path d="M30 40 h28 M30 50 h28"/></g><circle cx="62" cy="68" r="12" fill="none" stroke="{Y}" stroke-width="6"/><path d="M71 77 l14 14" stroke="{Y}" stroke-width="6" stroke-linecap="round"/>'),
    ("materials-data", "Data", "#0f766e", "scope", f'<g fill="none" stroke="{W}" stroke-width="5"><ellipse cx="48" cy="24" rx="28" ry="10" fill="{W}"/><path d="M20 24 v48 a28 10 0 0 0 56 0 v-48"/><path d="M20 48 a28 10 0 0 0 56 0"/></g>'),
    ("crystal-structure-tools", "Crystal structures", "#0891b2", "generate", f'<g fill="none" stroke="{W}" stroke-width="4" stroke-linejoin="round"><path d="M48 12 L82 30 V66 L48 84 L14 66 V30 Z"/><path d="M48 48 L82 30 M48 48 L14 30 M48 48 V84"/></g><g fill="{W}"><circle cx="48" cy="48" r="7"/><circle cx="48" cy="12" r="5"/><circle cx="82" cy="30" r="5"/><circle cx="82" cy="66" r="5"/><circle cx="14" cy="30" r="5"/><circle cx="14" cy="66" r="5"/><circle cx="48" cy="84" r="5"/></g>'),
    ("alloy-design", "Alloys", "#b45309", "generate", f'<g><circle cx="36" cy="38" r="22" fill="{W}"/><circle cx="62" cy="38" r="17" fill="{Y}" opacity=".9"/><circle cx="48" cy="64" r="14" fill="{W}" opacity=".75"/></g>'),
    ("mof-design", "MOFs", "#9333ea", "generate", f'<g stroke="{W}" stroke-width="4" fill="none"><path d="M18 18 H78 V78 H18 Z M18 48 H78 M48 18 V78"/></g><g fill="{W}"><rect x="10" y="10" width="16" height="16" rx="3"/><rect x="70" y="10" width="16" height="16" rx="3"/><rect x="10" y="70" width="16" height="16" rx="3"/><rect x="70" y="70" width="16" height="16" rx="3"/><rect x="40" y="40" width="16" height="16" rx="3" fill="{Y}"/></g>'),
    ("polymer-design", "Polymers", "#be123c", "generate", f'<path d="M10 62 q10 -40 20 0 t20 0 t20 0 t20 0" stroke="{W}" stroke-width="6" fill="none" stroke-linecap="round"/><g fill="{W}"><circle cx="30" cy="62" r="6"/><circle cx="50" cy="62" r="6"/><circle cx="70" cy="62" r="6"/></g><path d="M10 28 h14 M40 28 h14 M70 28 h14" stroke="{Y}" stroke-width="5" stroke-linecap="round"/>'),
    ("membrane-nanopore", "Membranes", "#2563eb", "generate", f'<g fill="none" stroke="{W}" stroke-width="4" stroke-linejoin="round"><path d="M30 14 L56 14 L70 36 L56 58 L30 58 L16 36 Z" fill="none"/><path d="M42 58 L56 58 L70 80 L56 94 M30 58 L16 80 L30 94"/></g><circle cx="43" cy="36" r="9" fill="{Y}"/>'),
    ("crystal-property-ml", "Property ML", "#7c3aed", "predict", f'<g stroke="{W}" stroke-width="4" fill="none"><path d="M20 28 L50 18 L78 36 L66 72 L28 70 Z M50 18 L66 72 M20 28 L78 36 M28 70 L78 36"/></g><g fill="{W}"><circle cx="20" cy="28" r="7"/><circle cx="50" cy="18" r="7"/><circle cx="78" cy="36" r="7"/><circle cx="66" cy="72" r="7"/><circle cx="28" cy="70" r="7"/></g>'),
    ("mlip-relaxation", "Relaxation", "#15803d", "relax", f'<path d="M10 22 C30 22 34 78 52 78 S72 40 90 40" stroke="{W}" stroke-width="5" fill="none"/><g fill="{W}"><circle cx="16" cy="22" r="6"/><circle cx="52" cy="78" r="7" fill="{Y}"/></g>'),
    ("catalyst-adsorption", "Adsorption", "#ea580c", "adsorb", f'<g fill="{W}">' + "".join(f'<circle cx="{16+i*16}" cy="{74+(0 if True else 0)}" r="8"/>' for i in range(5)) + f'<circle cx="32" cy="58" r="8" opacity=".6"/><circle cx="64" cy="58" r="8" opacity=".6"/></g><g fill="{Y}"><circle cx="48" cy="34" r="8"/><circle cx="48" cy="16" r="6"/></g><path d="M48 44 V54" stroke="{Y}" stroke-width="4"/>'),
    ("catalyst-screening", "Reaction screening", "#a16207", "adsorb", f'<path d="M12 80 L48 22 L84 80" fill="none" stroke="{W}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/><path d="M14 84 H82" stroke="{W}" stroke-width="4" opacity=".6"/><rect x="36" y="40" width="24" height="44" fill="{Y}" opacity=".35"/><circle cx="48" cy="24" r="8" fill="{Y}"/>'),
    ("adsorption-energy-ml", "Adsorption ML", "#6d28d9", "predict", f'<g stroke="{W}" stroke-width="5" stroke-linecap="round"><path d="M14 18 h30 M14 32 h22 M52 18 h30 M44 32 h38"/></g><g fill="{W}">' + "".join(f'<circle cx="{16+i*16}" cy="78" r="8"/>' for i in range(5)) + f'</g><circle cx="48" cy="58" r="8" fill="{Y}"/><path d="M48 66 V72" stroke="{Y}" stroke-width="4"/>'),
    ("polymer-property-ml", "Polymer ML", "#9f1239", "predict", f'<path d="M10 40 q10 -26 20 0 t20 0 t20 0 t16 0" stroke="{W}" stroke-width="6" fill="none" stroke-linecap="round"/><g fill="{W}"><rect x="16" y="66" width="12" height="18" rx="2"/><rect x="34" y="58" width="12" height="26" rx="2"/><rect x="52" y="50" width="12" height="34" rx="2"/></g><rect x="70" y="44" width="12" height="40" rx="2" fill="{Y}"/>'),
    ("polymer-md", "Polymer MD", "#be185d", "relax", f'<path d="M12 70 q8 -20 16 0 t16 0 t16 0 t16 0" stroke="{W}" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M12 46 q8 -20 16 0 t16 0 t16 0 t16 0" stroke="{W}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".6"/><path d="M14 20 h30 l10 -8 h28" stroke="{Y}" stroke-width="5" fill="none" stroke-linecap="round"/>'),
    ("mlff-md-stability", "MLFF stability", "#0e7490", "relax", f'<path d="M10 74 L26 54 L38 64 L52 38 L64 48 L86 18" stroke="{W}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/><g fill="{W}"><circle cx="26" cy="54" r="5"/><circle cx="52" cy="38" r="5"/></g><circle cx="76" cy="72" r="12" fill="{Y}"/><path d="M70 72 l4 4 l8 -9" stroke="#0e7490" stroke-width="4" fill="none" stroke-linecap="round"/>'),
    ("thermal-transport-md", "Thermal transport", "#b91c1c", "relax", f'<rect x="10" y="40" width="16" height="16" rx="3" fill="{Y}"/><rect x="70" y="40" width="16" height="16" rx="3" fill="{W}" opacity=".6"/><path d="M30 48 H66" stroke="{W}" stroke-width="5" stroke-linecap="round"/><path d="M58 40 l8 8 l-8 8" stroke="{W}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M14 80 L82 20" stroke="{W}" stroke-width="3" opacity=".5"/>'),
    ("water-model-validation", "Water models", "#0369a1", "validate", f'<circle cx="48" cy="52" r="16" fill="{W}"/><circle cx="26" cy="32" r="9" fill="{W}" opacity=".8"/><circle cx="70" cy="32" r="9" fill="{W}" opacity=".8"/><path d="M34 40 l6 4 M62 40 l-6 4" stroke="{W}" stroke-width="4"/><path d="M36 80 h24" stroke="{Y}" stroke-width="6" stroke-linecap="round"/>'),
    ("ion-nanoconfinement", "Nanoconfined ions", "#4338ca", "generate", f'<rect x="10" y="12" width="76" height="8" rx="3" fill="{W}"/><rect x="10" y="76" width="76" height="8" rx="3" fill="{W}"/><g fill="{Y}"><circle cx="24" cy="30" r="6"/><circle cx="50" cy="30" r="6"/><circle cx="74" cy="66" r="6"/></g><g fill="{W}" opacity=".7"><circle cx="36" cy="50" r="5"/><circle cx="62" cy="48" r="5"/></g>'),
    ("xc-functional-check", "XC functionals", "#6d28d9", "validate", f'<path d="M12 78 C30 78 34 30 84 24" stroke="{W}" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M12 22 H84" stroke="{Y}" stroke-width="4" stroke-dasharray="6 5"/><text x="14" y="58" font-family="Helvetica" font-size="20" font-weight="700" fill="{W}">Fx</text>'),
    ("phase-field", "Phase field", "#047857", "generate", f'<rect x="12" y="12" width="72" height="72" rx="8" fill="{W}" opacity=".25"/><path d="M12 40 C28 20 44 60 60 36 S84 30 84 30 V84 H12 Z" fill="{W}"/><circle cx="64" cy="26" r="8" fill="{Y}"/>'),
    ("ionic-liquid-co2", "Ionic liquids", "#0f766e", "predict", f'<circle cx="32" cy="46" r="16" fill="{W}"/><text x="25" y="52" font-family="Helvetica" font-size="18" font-weight="700" fill="#0f766e">+</text><circle cx="66" cy="46" r="12" fill="{W}" opacity=".7"/><text x="61" y="52" font-family="Helvetica" font-size="18" font-weight="700" fill="#0f766e">-</text><g fill="{Y}"><circle cx="48" cy="80" r="5"/><circle cx="38" cy="80" r="4"/><circle cx="58" cy="80" r="4"/></g>'),
    ("crystal-augmentation", "Augmentation", "#0891b2", "predict", f'<g fill="none" stroke="{W}" stroke-width="4"><rect x="12" y="30" width="34" height="34" rx="2"/><rect x="50" y="22" width="34" height="34" rx="2" transform="rotate(15 67 39)"/></g><g fill="{Y}"><circle cx="29" cy="47" r="5"/><circle cx="67" cy="39" r="5"/></g><path d="M30 78 h36" stroke="{W}" stroke-width="4" stroke-linecap="round"/>'),
    ("crystal-text", "Crystal text", "#1e40af", "predict", f'<g stroke="{W}" stroke-width="5" stroke-linecap="round"><path d="M12 24 h44 M12 40 h56 M12 56 h40 M12 72 h50"/></g><g fill="none" stroke="{Y}" stroke-width="4"><path d="M70 50 L84 58 V74 L70 82 L56 74 V58 Z"/></g>'),
    ("additive-manufacturing", "Additive manufacturing", "#c2410c", "process", f'<path d="M48 6 L48 40" stroke="{Y}" stroke-width="6" stroke-linecap="round"/><circle cx="48" cy="44" r="7" fill="{Y}"/><g fill="{W}"><rect x="14" y="56" width="68" height="9" rx="3"/><rect x="14" y="68" width="68" height="9" rx="3" opacity=".8"/><rect x="14" y="80" width="68" height="9" rx="3" opacity=".6"/></g>'),
    ("materials-eval", "Evaluation", "#b91c1c", "predict", f'<g stroke="{W}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M16 26 l8 8 l14 -16"/><path d="M16 52 l8 8 l14 -16"/><path d="M16 78 l8 8 l14 -16"/><path d="M52 28 h32 M52 54 h32 M52 80 h32"/></g>'),
    ("simulation-input-lint", "Input lint", "#475569", "validate", f'<g stroke="{W}" stroke-width="5" stroke-linecap="round" fill="none"><path d="M14 22 h40 M14 40 h28 M14 58 h36 M14 76 h20"/></g><circle cx="70" cy="66" r="16" fill="{Y}"/><path d="M62 66 l6 6 l11 -12" stroke="#475569" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'),
    ("phase-stability", "Phase stability", "#a21caf", "validate", f'<path d="M10 70 L30 34 L52 56 L88 22" fill="none" stroke="{W}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/><path d="M10 70 L88 22" stroke="{Y}" stroke-width="3" stroke-dasharray="6 5" fill="none"/><g fill="{W}"><circle cx="10" cy="70" r="6"/><circle cx="30" cy="34" r="6"/><circle cx="52" cy="56" r="6"/><circle cx="88" cy="22" r="6"/></g><circle cx="66" cy="62" r="6" fill="{Y}"/>'),
    ("candidate-selection", "Candidate selection", "#0369a1", "predict", f'<g fill="{W}" opacity=".45"><circle cx="20" cy="70" r="6"/><circle cx="34" cy="58" r="6"/><circle cx="26" cy="40" r="6"/><circle cx="48" cy="66" r="6"/><circle cx="60" cy="48" r="6"/></g><path d="M16 84 V54 H34 V40 H52 V24 H72 V14 H86" fill="none" stroke="{Y}" stroke-width="4" stroke-linejoin="round"/><g fill="{W}"><circle cx="34" cy="40" r="7"/><circle cx="52" cy="24" r="7"/><circle cx="72" cy="14" r="7"/></g>'),
]


def icon_svg(name, size=96):
    s = next(x for x in SKILLS if x[0] == name); c = s[2]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" width="{size}" height="{size}" role="img" aria-label="{s[1]}"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{shade(c, 1.18)}"/><stop offset="1" stop-color="{shade(c, 0.78)}"/></linearGradient></defs><rect width="96" height="96" rx="21" fill="url(#g)"/>{s[4]}</svg>')


def write_icons():
    os.makedirs(ICONS, exist_ok=True)
    for f in os.listdir(ICONS):
        if f.endswith(".svg"): os.remove(os.path.join(ICONS, f))
    for s in SKILLS: open(os.path.join(ICONS, s[0] + ".svg"), "w").write(icon_svg(s[0]))


def write_banner():
    step = min(80.0, (1200 - 92 - 69) / max(1, len(SKILLS) - 1)); sc = round(0.72 * step / 80, 3)
    tiles = "".join(f'<g transform="translate({46+i*step:.1f},{232 + (0.72 - sc) * 48:.1f}) scale({sc})"><rect width="96" height="96" rx="21" fill="{c}"/>{g}</g>' for i, (_, _, c, _, g) in enumerate(SKILLS))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 340" width="1200" height="340" role="img" aria-label="Materials Skills: {len(SKILLS)} agent skills">
<defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#0b1220"/><stop offset="1" stop-color="#134e4a"/></linearGradient><pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity=".06"/></pattern></defs>
<rect width="1200" height="340" rx="24" fill="url(#g)"/><rect width="1200" height="340" rx="24" fill="url(#grid)"/>
<text x="46" y="98" font-family="Helvetica, Arial, sans-serif" font-size="58" font-weight="700" fill="#fff">Materials Skills</text>
<text x="46" y="146" font-family="Helvetica, Arial, sans-serif" font-size="25" fill="#cbd5e1">{len(SKILLS)} agent skills: discovery flows that find candidates, checks that test the tools</text>
<text x="46" y="188" font-family="Helvetica, Arial, sans-serif" font-size="18" fill="#94a3b8">Built around Barati Farimani Lab papers, Carnegie Mellon University</text>
{tiles}</svg>'''
    os.makedirs(IMG, exist_ok=True); open(os.path.join(IMG, "banner.svg"), "w").write(svg)


def icon_png(name, px):
    import io, resvg_py
    from PIL import Image
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=icon_svg(name, px), width=px, height=px)))).convert("RGBA")


# ---- compatibility layer for tools/make_video.py and tools/make_cartoon.py
G = {s[0]: s for s in SKILLS}


def tile(skill, size=96):
    """Icon markup with ids made unique per skill, so many icons can share one SVG."""
    return icon_svg(skill, size).replace('id="g"', f'id="g-{skill}"').replace("url(#g)", f"url(#g-{skill})")


_LABELS = {"flow": "Project conductor", "scope": "Scope", "target": "Target", "generate": "Generate", "optimize": "Optimize", "triage": "Triage",
           "dock": "Dock", "affinity": "Affinity", "validate": "Validate", "predict": "Predict", "relax": "Relax", "adsorb": "Adsorb", "process": "Process"}
AREAS = {}
for _s in SKILLS:
    AREAS.setdefault(_s[3], (shade(_s[2], 0.8), shade(_s[2], 1.15), _LABELS.get(_s[3], _s[3].title())))


if __name__ == "__main__":
    write_icons(); write_banner(); print(f"wrote {len(SKILLS)} icons and banner")
