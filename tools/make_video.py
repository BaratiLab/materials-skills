#!/usr/bin/env python3
"""Launch video for Materials Skills (1920x1080, 30 fps, with a synthesized
soundtrack). Scenes are cut on the beat (120 BPM). Run: python tools/make_video.py [--out video.mp4]
[--still SCENE:FRAME] to draw single frames for checking."""
import io, math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import make_icons as M
from _video_compat import cairosvg, FFMPEG, F, MONO

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
IMG = os.path.join(ROOT, "docs", "img")
W, H, FPS = 1920, 1080, 30
BEAT = 0.5
NAVY = (11, 18, 32)

NAME = 'Materials Skills'
sys.path.insert(0, os.path.join(ROOT, "skills", "materials-pipeline", "scripts"))
import pipeline as PIPE
from skill_groups import GROUPS
INFO = {  # skill: (paper chip or None for a workflow skill, tagline, image)
    'materials-pipeline': (None, 'One candidates table, seven flows, and a reason for every drop.', 'fig_pipeline.png'),
    'materials-literature-rag': ('AMGPT · Material Database Agent', 'Page-cited answers from your own materials papers.', None),
    'materials-data': (None, 'Matbench tasks, duplicate labels and filters before any model.', None),
    'materials-eval': (None, 'The mean baseline, a paired bootstrap and generator scores.', None),
    'crystal-structure-tools': ('Materials Knowledge Navigation Agent', 'Parse a CIF, check symmetry, distances and charge.', None),
    'alloy-design': ('AlloyBERT', 'VEC, size mismatch and phase rules for alloy palettes.', 'fig_alloy.png'),
    'mlip-relaxation': ('DistMLIP', 'Relax with EMT or MACE-MP-0 and name the calculator.', 'fig_relax.png'),
    'crystal-property-ml': ('MatInformer · Crystal Twins', 'Chemical-system splits and baselines you can trust.', 'fig_ml.png'),
    'crystal-augmentation': ('AugLiChem', 'Augment crystals, keep lineage, audit for leakage.', None),
    'crystal-text': ('Text to Band Gap', 'Crystal descriptions for language models, scanned for leaks.', None),
    'additive-manufacturing': ('Agentic AM alloy evaluation', 'Keyhole, lack-of-fusion and conduction windows from power and speed.', 'fig_am.png'),
    'catalyst-adsorption': ('Adsorb-Agent · Catalyst-Agent', 'Adsorption sites on slabs, relaxed and ranked.', 'fig_adsorption.png'),
    'adsorption-energy-ml': ('CatBERTa · Multimodal · Explainable', 'Adsorption text, out-of-distribution splits and the baseline to beat.', None),
    'catalyst-screening': ('Catalyst-Agent', 'ORR, NRR, CO2RR and HER windows, with strain and dopant nudges.', 'fig_catalyst.png'),
    'mof-design': ('MOFGPT · MOFormer', 'Void fraction, largest cavity and pore-limiting diameter.', 'fig_mof.png'),
    'membrane-nanopore': ('Graphene-nanopore RL', 'Carve pores and test hydrated-ion sieving.', 'fig_membrane.png'),
    'ion-nanoconfinement': ('IonNet', 'Ion profiles in nanochannels against Poisson-Boltzmann.', 'fig_ions.png'),
    'polymer-design': ('Polymer-Agent', 'Validate repeat units, descriptors and capped oligomers.', None),
    'polymer-property-ml': ('TransPolymer', 'Polymer tokens, sequences and splits that do not leak.', None),
    'polymer-md': ('PolyJarvis', 'Cell size, convergence gate, Tg and modulus, graded.', None),
    'ionic-liquid-co2': ('CO2 in ionic liquids', 'Cation and anion bookkeeping, ion-grouped splits.', None),
    'simulation-input-lint': (None, 'Lint DFT, MD and G-code inputs before anything runs.', None),
    'xc-functional-check': ('Agent-discovered XC functionals', 'Exact constraints first, then held-out errors.', 'fig_xc.png'),
    'mlff-md-stability': ('Beyond Force Metrics', 'Low force error is not stable MD. Measure both.', None),
    'water-model-validation': ('Single-site water agents', 'Grade a water model against experiment, property by property.', 'fig_water.png'),
    'thermal-transport-md': ('MoS2 thermal transport', 'Green-Kubo, NEMD and interface conductance, units right.', None),
    'phase-field': ('Deep learning phase segregation', 'Cahn-Hilliard fields and the statistics a surrogate must match.', 'fig_phase.png'),
}
GROUP_COLORS = [('#173eac', '#2159f8'), ('#06748e', '#09a6cc'), ('#bb4609', '#ff650d'), ('#106630', '#189346'), ('#632ebd', '#8e42ff'), ('#92400e', '#f59e0b')]
ORDER = [(g, k) for g, grp in enumerate(GROUPS) for k in grp[3]]   # (group index, skill) in tour order
assert sorted(k for _, k in ORDER) == sorted(INFO), "every skill needs a card"


def where(skill):
    """Short 'where this runs' line, from the pipeline itself: the first flow stage it runs, then its trust rung."""
    if skill == "materials-pipeline": return f"runs all {len(PIPE.FLOWS)} flows"
    flows = {}
    for flow, stages in PIPE.FLOWS.items():
        for stage, sks, _, _ in stages:
            if skill in sks and stage not in ("scope", "report") and flow not in flows: flows[flow] = stage
    rung = next((r for r, sks, _ in PIPE.CHECKS if skill in sks), None)
    if not flows:   # only at scope or report
        hits = [(fl, st) for fl, stages in PIPE.FLOWS.items() for st, sks, _, _ in stages if skill in sks]
        if hits:
            n = len({fl for fl, _ in hits}); gs = " and ".join(sorted({st for _, st in hits}, key=["scope", "report"].index))
            first = f"{gs} · " + ("every flow" if n == len(PIPE.FLOWS) else f"{n} flows")
            return first + (f"   |   trust · {rung}" if rung else "")
    parts = [f"{fl} flow · {st}" for fl, st in flows.items()][:1 if rung else 2] + ([f"trust · {rung}"] if rung else [])
    more = len(flows) - (1 if rung else 2)
    return "   |   ".join(parts) + (f"   +{more} flow" + ("s" if more > 1 else "") if more > 0 else "")


PER = 3   # beats per skill card (1.5 s)
GROUP_BEATS = 4   # beats per group title card (2 s)
VOICE = {'request': 'Will 316L melt in conduction mode at 200 W and 800 mm/s?', 'skills': ['additive-manufacturing'], 'image': 'fig_am.png', 'result': 'Conduction mode, no flag'}
N_SKILLS = len([d for d in os.listdir(os.path.join(ROOT, 'skills')) if os.path.exists(os.path.join(ROOT, 'skills', d, 'SKILL.md'))])
N_PAPERS = sum(1 for _ in open(os.path.join(ROOT, 'skills', 'materials-literature-rag', 'references', 'lab_materials_corpus.csv'), encoding='utf-8-sig')) - 1
STATS = [(str(N_SKILLS), 'skills'), (str(len(PIPE.FLOWS)), 'discovery flows'), (str(len(PIPE.CHECKS)), 'rungs of trust checks'), (str(N_PAPERS), 'lab papers indexed')]
URL = 'github.com/BaratiLab/materials-skills/tree/main'

# timeline in beats (0.5 s): title 8, voice 10, structure 14, then each group's title card and its skill cards, numbers 12, end 18
SCENES = [("title", 8), ("voice", 10), ("structure", 14)]
for _g, _grp in enumerate(GROUPS):
    SCENES.append((f"group{_g}", GROUP_BEATS))
    SCENES += [(f"skill{_i}", PER) for _i, (_gg, _) in enumerate(ORDER) if _gg == _g]
SCENES += [("numbers", 12), ("end", 18)]
TOTAL = sum(b for _, b in SCENES) * BEAT
START = {}
_t = 0.0
for _n, _b in SCENES: START[_n] = _t; _t += _b * BEAT
SK_START, SK_END = START["structure"], START["numbers"]


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def ease_back(t, s=1.7):
    t = min(max(t, 0), 1) - 1; return t * t * ((s + 1) * t + s) + 1
def clamp01(t): return min(max(t, 0.0), 1.0)


_icon_cache = {}
def icon(skill, size):
    k = (skill, size)
    if k not in _icon_cache:
        png = cairosvg.svg2png(bytestring=M.tile(skill).encode(), output_width=size, output_height=size)
        _icon_cache[k] = Image.open(io.BytesIO(png)).convert("RGBA")
    return _icon_cache[k]


def scaled(im, s):
    s = max(s, 0.01)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def paste_center(base, im, cx, cy, alpha=1.0):
    if alpha < 1:
        im = im.copy(); a = im.getchannel("A").point(lambda v: int(v * alpha)); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def text_img(txt, font, fill=(255, 255, 255)):
    bbox = font.getbbox(txt)
    im = Image.new("RGBA", (bbox[2] + 8, bbox[3] + 12), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 0), txt, font=font, fill=fill)
    return im


def put_text(base, txt, font, x, y, fill=(255, 255, 255), alpha=1.0, dx=0, anchor="l"):
    im = text_img(txt, font, fill)
    if alpha < 1:
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    if anchor == "c":
        x = x - im.width / 2
    base.alpha_composite(im, (int(x + dx), int(y)))


def wrap(txt, font, width):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) > width and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur]


_bg = None
def background(t, glow=None, gx=0.25, gy=0.45):
    """Dark navy gradient + slowly drifting blueprint grid + optional coloured glow."""
    global _bg
    if _bg is None:
        y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
        g = 1 - 0.55 * np.hypot(x - 0.5, y - 0.5)
        arr = np.stack([NAVY[i] + (30, 41, 59)[i] * (g - 0.4) for i in range(3)], -1)
        _bg = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    im = _bg.copy()
    d = ImageDraw.Draw(im)
    off = (t * 18) % 80
    for x in np.arange(-80, W + 80, 80):
        d.line([(x + off, 0), (x + off, H)], fill=(148, 163, 184, 14), width=1)
    for y in np.arange(-80, H + 80, 80):
        d.line([(0, y + off * 0.5), (W, y + off * 0.5)], fill=(148, 163, 184, 14), width=1)
    if glow:
        im.alpha_composite(glow_img(glow), (int(gx * W - 700), int(gy * H - 700)))
    return im


_glow_cache = {}
def glow_img(color):
    if color not in _glow_cache:
        r = 700; y, x = np.mgrid[-r:r, -r:r]
        a = np.clip(1 - np.hypot(x, y) / r, 0, 1) ** 2 * 120
        c = hexrgb(color)
        arr = np.zeros((2 * r, 2 * r, 4), np.uint8); arr[..., :3] = c; arr[..., 3] = a.astype(np.uint8)
        _glow_cache[color] = Image.fromarray(arr, "RGBA")
    return _glow_cache[color]


def rounded_card(w, h, fill=(255, 255, 255, 255), r=28, shadow=True):
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + w, 40 + h), r, fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(im).rounded_rectangle((30, 30, 30 + w, 30 + h), r, fill=fill)
    return im


def pill(txt, font, fg, bg, pad=(22, 10)):
    w = int(font.getlength(txt)) + 2 * pad[0]; h = font.size + 2 * pad[1] + 6
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg)
    d.text((pad[0], pad[1]), txt, font=font, fill=fg)
    return im


# ------------------------------------------------------------------------------------------------
def scene_title(f, n):
    t = f / FPS
    im = background(t, "#3b82f6", 0.5, 0.3)
    order = list(M.G)
    rng = random.Random(3)
    starts = [(rng.uniform(-200, W + 200), rng.uniform(-200, H + 200)) for _ in order]
    cols, size, gap = (len(order) + 1) // 2, 92, 18
    for i, s in enumerate(order):
        r, c = divmod(i, cols)
        nrow = min(cols, len(order) - r * cols)
        x0 = (W - (nrow * size + (nrow - 1) * gap)) / 2
        tx, ty = x0 + c * (size + gap) + size / 2, 640 + r * (size + gap) + size / 2
        p = ease_out((f - i * 0.7) / 34)
        sx, sy = starts[i]
        x, y = sx + (tx - sx) * p, sy + (ty - sy) * p
        paste_center(im, scaled(icon(s, 160), (size / 160) * (0.4 + 0.6 * p)), x, y, alpha=clamp01(p * 1.5))
    a = clamp01((f - 22) / 14); dy = (1 - ease_out((f - 22) / 18)) * 40
    put_text(im, NAME, F("Inter-ExtraBold.otf", 104), W / 2, 270 + dy, alpha=a, anchor="c")
    a2 = clamp01((f - 40) / 14)
    put_text(im, f'{N_SKILLS} agent skills: find candidates, then check the tools', F("Inter-Medium.otf", 42), W / 2, 410,
             (203, 213, 225), alpha=a2, anchor="c")
    a3 = clamp01((f - 62) / 14)
    put_text(im, "BARATI FARIMANI LAB  ·  CARNEGIE MELLON UNIVERSITY", F("Inter-SemiBold.otf", 26), W / 2, 490,
             (125, 211, 252), alpha=a3, anchor="c")
    if f < 6:   # opening flash
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - f / 6)))))
    return im


def scene_voice(f, n):
    t = f / FPS
    im = background(t, "#d97757", 0.5, 0.35)
    put_text(im, "Ask by voice or text.", F("Inter-ExtraBold.otf", 72), W / 2, 56, alpha=clamp01(f / 10), anchor="c")
    sub = "Claude picks the skill, runs the tools and checks the answer."
    put_text(im, sub, F("Inter-Medium.otf", 38), W / 2, 930, (203, 213, 225), alpha=clamp01((f - 60) / 14), anchor="c")
    cy = 500
    # left: the request, typed
    pe = ease_out(f / 16)
    card = rounded_card(560, 420)
    d = ImageDraw.Draw(card)
    card.alpha_composite(pill("VOICE", F("Inter-Bold.otf", 22), (255, 255, 255), (2, 132, 199, 255)), (60, 60))
    font = F("Inter-Bold.otf", 36)
    shown = int(len(VOICE["request"]) * clamp01((f - 8) / 40))
    typed, y0, used = VOICE["request"][:shown], 130, 0
    for k, line in enumerate(wrap(VOICE["request"], font, 480)):
        seg = typed[used:used + len(line) + 1].strip()
        d.text((60, y0 + k * 52), seg, font=font, fill=(15, 23, 42, 255))
        used += len(line) + 1
    paste_center(im, card, 330 - (1 - pe) * 360, cy, alpha=pe)
    mx, my = 330 + 270, cy - 110
    for k in range(3):
        ph = ((t * 1.6 + k / 3) % 1); rr = 14 + ph * 60
        ImageDraw.Draw(im).arc((mx - rr, my - rr, mx + rr, my + rr), -50, 50, fill=(56, 189, 248, int(200 * (1 - ph))), width=5)
    # middle: Claude and the skills it loads
    pm = ease_back((f - 16) / 18)
    if f > 16:
        hub = rounded_card(520, 420, fill=(255, 247, 237, 255))
        hd = ImageDraw.Draw(hub)
        ph = (t * 1.2) % 1
        hd.ellipse((30 + 260 - 70 - 40 * ph, 30 + 100 - 70 - 40 * ph, 30 + 260 + 70 + 40 * ph, 30 + 100 + 70 + 40 * ph), outline=(217, 119, 87, int(160 * (1 - ph))), width=5)
        hd.ellipse((30 + 260 - 70, 30 + 100 - 70, 30 + 260 + 70, 30 + 100 + 70), fill=(217, 119, 87, 255))
        for a_ in range(8):
            ang = a_ * math.pi / 4
            hd.line((290, 130, 290 + 44 * math.cos(ang), 130 + 44 * math.sin(ang)), fill=(255, 255, 255, 255), width=10)
        hd.text((290 - F("Inter-ExtraBold.otf", 40).getlength("Claude") / 2, 215), "Claude", font=F("Inter-ExtraBold.otf", 40), fill=(154, 52, 18, 255))
        for k, sk in enumerate(VOICE["skills"]):
            p_ = ease_back((f - 36 - k * 6) / 10)
            ic = scaled(icon(sk, 120), 0.3 + 0.7 * p_)
            hub.alpha_composite(ic, (int(290 - 60 * len(VOICE["skills"]) + k * 128 + (120 - ic.width) / 2), 300 + int((120 - ic.height) / 2) - 20))
        paste_center(im, scaled(hub, max(pm, 0.05)), W / 2, cy, alpha=clamp01((f - 16) / 8))
    # right: the result with its check
    pr = ease_out((f - 60) / 18)
    if f > 60:
        res = rounded_card(560, 420)
        p = Image.open(os.path.join(IMG, VOICE["image"])).convert("RGBA")
        g = np.asarray(p.convert("L")); ys, xs = np.where(g < 245)
        if len(xs):
            p = p.crop((max(xs.min() - 10, 0), max(ys.min() - 10, 0), min(xs.max() + 10, p.width), min(ys.max() + 10, p.height)))
        s_ = min(500 / p.width, 300 / p.height); pic = scaled(p, s_)
        res.alpha_composite(pic, (int(30 + (560 - pic.width) / 2), 50))
        chk = pill(VOICE["result"], F("Inter-Bold.otf", 30), (20, 83, 45), (220, 252, 231, 255), pad=(26, 12))
        res.alpha_composite(chk, (int(30 + (560 - chk.width) / 2), 30 + 340))
        paste_center(im, res, W - 330 + (1 - pr) * 360, cy, alpha=pr)
    d = ImageDraw.Draw(im)
    for x0, x1, a0 in ((630, 690, 30), (1230, 1290, 70)):
        if f > a0:
            al = int(255 * clamp01((f - a0) / 8))
            d.line((x0, cy, x1, cy), fill=(203, 213, 225, al), width=6); d.polygon([(x1 + 16, cy), (x1 - 6, cy - 14), (x1 - 6, cy + 14)], fill=(203, 213, 225, al))
    return im


def scene_skill(i):
    g, skill = ORDER[i]
    paper, tagline, img = INFO[skill]
    half, title = GROUPS[g][0], GROUPS[g][1]
    dark, light = GROUP_COLORS[g]
    label = f"{half.upper()}  ·  {title.upper()}"
    pic = None
    if img:
        p = Image.open(os.path.join(IMG, img)).convert("RGBA")
        g = np.asarray(p.convert("L")); ys, xs = np.where(g < 245)   # trim white margins
        if len(xs):
            p = p.crop((max(xs.min() - 12, 0), max(ys.min() - 12, 0), min(xs.max() + 12, p.width), min(ys.max() + 12, p.height)))
        bw, bh = 800, 600
        s = min((bw - 40) / p.width, (bh - 40) / p.height)
        pic = scaled(p, s)

    def draw(f, n):
        t = f / FPS
        im = background(t + i * 1.5, light, 0.22, 0.5)
        # header
        put_text(im, NAME.upper(), F("Inter-SemiBold.otf", 24), 110, 58, (148, 163, 184))
        put_text(im, f"{i + 1:02d} / {len(ORDER)}", F("Inter-Bold.otf", 30), W - 110 - 120, 52, hexrgb(light))
        ch = pill(label, F("Inter-Bold.otf", 22), (255, 255, 255), hexrgb(dark) + (255,))
        im.alpha_composite(ch, (110, 120))
        wp = pill(where(skill), MONO(22), (226, 232, 240), (30, 41, 59, 255))
        wp.putalpha(wp.getchannel("A").point(lambda v: int(v * clamp01((f - 3) / 6))))
        im.alpha_composite(wp, (110 + ch.width + 16, 120 + (ch.height - wp.height) // 2))
        # icon pop
        p_ic = ease_back(f / 11)
        paste_center(im, scaled(icon(skill, 300), 0.3 + 0.7 * p_ic), 110 + 130, 380, alpha=clamp01(f / 5))
        # name
        a = clamp01((f - 4) / 8); dx = (1 - ease_out((f - 4) / 10)) * -40
        put_text(im, skill, MONO(52), 110, 560, alpha=a, dx=dx)
        # paper chip
        if f >= 8:
            cp = pill(("Paper: " + paper) if paper else "Workflow skill", F("Inter-SemiBold.otf", 26), (255, 255, 255), hexrgb(light) + (255,) if paper else (71, 85, 105, 255))
            cp.putalpha(cp.getchannel("A").point(lambda v: int(v * clamp01((f - 8) / 6))))
            im.alpha_composite(cp, (110, 650))
        # tagline
        a = clamp01((f - 11) / 8)
        for k, line in enumerate(wrap(tagline, F("Inter-Bold.otf", 46), 780)):
            put_text(im, line, F("Inter-Bold.otf", 46), 110, 740 + k * 60, alpha=a)
        # visual card
        pc = ease_out((f - 2) / 14)
        cx, cy = 1400 + (1 - pc) * 300, 520
        if pic is not None:
            z = 1 + 0.05 * f / n
            card = rounded_card(840, 640)
            inner = scaled(pic, z)
            box = Image.new("RGBA", (800, 600), (255, 255, 255, 255))
            box.alpha_composite(inner, (int((800 - inner.width) / 2), int((600 - inner.height) / 2)))
            mask = Image.new("L", (800, 600), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, 799, 599), 18, fill=255)
            card.paste(box, (50, 50), mask)
        else:
            card = rounded_card(840, 640, fill=hexrgb(dark) + (255,))
            d = ImageDraw.Draw(card)
            for k in range(4):
                ph = ((t * 0.8 + k / 4) % 1); rr = 120 + ph * 260
                d.ellipse((450 - rr, 350 - rr, 450 + rr, 350 + rr), outline=(255, 255, 255, int(120 * (1 - ph))), width=5)
            ic = icon(skill, 340); card.alpha_composite(ic, (450 - 170, 350 - 170))
        paste_center(im, card, cx, cy, alpha=clamp01((f - 2) / 6))
        # progress bar
        seg = (W - 220) / len(ORDER)
        d = ImageDraw.Draw(im)
        for k in range(len(ORDER)):
            col = hexrgb(GROUP_COLORS[ORDER[k][0]][1]) + (255,) if k < i else ((255, 255, 255, 255) if k == i else (71, 85, 105, 255))
            w = seg - 8
            if k == i:
                w = (seg - 8) * clamp01(f / n * 1.05)
                d.rounded_rectangle((110 + k * seg, 1010, 110 + k * seg + seg - 8, 1018), 4, fill=(71, 85, 105, 255))
            d.rounded_rectangle((110 + k * seg, 1010, 110 + k * seg + max(w, 1), 1018), 4, fill=col)
        if f < 3:   # cut flash
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(70 * (1 - f / 3)))))
        return im
    return draw


def scene_structure(f, n):
    """Two questions about every number: Discover (the flows) and Trust (the ladder)."""
    t = f / FPS
    im = background(t, "#3b82f6", 0.5, 0.35)
    put_text(im, "Two questions about every number", F("Inter-ExtraBold.otf", 68), W / 2, 70, alpha=clamp01(f / 10), anchor="c")
    # left: Discover, the seven flows
    a = clamp01((f - 8) / 10)
    put_text(im, "DISCOVER", F("Inter-Black.otf", 44), 110, 210, (96, 165, 250), alpha=a)
    put_text(im, "Is this candidate worth keeping?", F("Inter-SemiBold.otf", 30), 110, 268, (226, 232, 240), alpha=a)
    for k, (flow, stages) in enumerate(PIPE.FLOWS.items()):
        st = 14 + k * 4
        if f < st: continue
        al = clamp01((f - st) / 6); dx = (1 - ease_out((f - st) / 10)) * -30
        y = 340 + k * 86
        put_text(im, flow, MONO(30), 110, y + 6, (148, 163, 184), alpha=al, dx=dx)
        x = 290
        for q, (stage, _, _, _) in enumerate(stages):
            c = pill(stage, F("Inter-SemiBold.otf", 22), (255, 255, 255), (30, 64, 175, 255) if stage not in ("scope", "report") else (51, 65, 85, 255), (14, 8))
            c.putalpha(c.getchannel("A").point(lambda v, al=al: int(v * al)))
            im.alpha_composite(c, (int(x + dx), y))
            x += c.width + 10
    # right: Trust, the ladder drawn bottom-up
    a = clamp01((f - 40) / 10)
    put_text(im, "TRUST", F("Inter-Black.otf", 44), 1290, 210, (251, 191, 36), alpha=a)
    put_text(im, "Can the tool behind it be trusted?", F("Inter-SemiBold.otf", 30), 1290, 268, (226, 232, 240), alpha=a)
    d = ImageDraw.Draw(im)
    for k, (rung, sks, _) in enumerate(PIPE.CHECKS):
        st = 46 + k * 5
        if f < st: continue
        al = clamp01((f - st) / 6); rise = (1 - ease_out((f - st) / 10)) * 30
        y = 340 + (len(PIPE.CHECKS) - 1 - k) * 98 + rise
        d.rounded_rectangle((1290, y, 1810, y + 78), 14, fill=(146, 64, 14, int(255 * al)))
        put_text(im, f"{k + 1}  {rung}", F("Inter-Bold.otf", 30), 1312, y + 8, (255, 255, 255), alpha=al)
        put_text(im, f"{len(sks)} skill" + ("s" if len(sks) > 1 else ""), F("Inter-Medium.otf", 22), 1312, y + 46, (253, 230, 138), alpha=al)
    return im


def scene_group(g):
    half, title, blurb, skills = GROUPS[g]
    dark, light = GROUP_COLORS[g]

    def draw(f, n):
        t = f / FPS
        im = background(t + g, light, 0.5, 0.45)
        put_text(im, half.upper(), F("Inter-Black.otf", 34), W / 2, 200, hexrgb(light), alpha=clamp01(f / 6), anchor="c")
        a = clamp01((f - 2) / 8); dy = (1 - ease_out((f - 2) / 12)) * 30
        put_text(im, title, F("Inter-ExtraBold.otf", 84), W / 2, 260 + dy, alpha=a, anchor="c")
        for k, line in enumerate(wrap(blurb.replace("`", ""), F("Inter-Medium.otf", 34), 1300)):
            put_text(im, line, F("Inter-Medium.otf", 34), W / 2, 400 + k * 48, (203, 213, 225), alpha=clamp01((f - 8) / 10), anchor="c")
        size, gap = 150, 50
        x0 = (W - (len(skills) * size + (len(skills) - 1) * gap)) / 2
        for k, sk in enumerate(skills):
            st = 10 + k * 3
            if f < st: continue
            p = ease_back((f - st) / 10)
            paste_center(im, scaled(icon(sk, size), 0.3 + 0.7 * p), x0 + k * (size + gap) + size / 2, 720, alpha=clamp01((f - st) / 5))
        if f < 3:
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * (1 - f / 3)))))
        return im
    return draw


def scene_numbers(f, n):
    t = f / FPS
    im = background(t, "#8b5cf6", 0.5, 0.5)
    stats = STATS
    put_text(im, 'Find the candidates. Trust the numbers.', F("Inter-ExtraBold.otf", 68), W / 2, 150, alpha=clamp01(f / 10), anchor="c")
    for k, (num, lab) in enumerate(stats):
        st = 12 + k * 18
        if f < st:
            continue
        p = ease_back((f - st) / 12)
        val = int(num); shown = str(int(round(val * clamp01((f - st) / 14)))) if val > 1 else num
        cx = W / 2 + (k - 1.5) * 420
        big = scaled(text_img(shown, F("Inter-Black.otf", 190), hexrgb(["#60a5fa", "#2dd4bf", "#fbbf24", "#f472b6"][k])), 0.5 + 0.5 * p)
        paste_center(im, big, cx, 520, alpha=clamp01((f - st) / 5))
        put_text(im, lab, F("Inter-SemiBold.otf", 36), cx, 660, (226, 232, 240), alpha=clamp01((f - st - 4) / 8), anchor="c")
    a = clamp01((f - 96) / 12)
    put_text(im, "Ask by voice or text in Claude. The tools compute. Every answer comes with its check.",
             F("Inter-Medium.otf", 36), W / 2, 830, (203, 213, 225), alpha=a, anchor="c")
    return im


_banner = None
def scene_end(f, n):
    global _banner
    t = f / FPS
    im = background(t, "#3b82f6", 0.5, 0.42)
    if _banner is None:
        png = cairosvg.svg2png(url=os.path.join(ROOT, "docs", "img", "banner.svg"), output_width=1680)
        _banner = Image.open(io.BytesIO(png)).convert("RGBA")
    z = 0.92 + 0.08 * ease_out(f / 30) + 0.02 * f / n
    paste_center(im, scaled(_banner, z), W / 2, 420, alpha=clamp01(f / 12))
    url = URL
    k = int(len(url) * clamp01((f - 30) / 45))
    put_text(im, url[:k] + ("▏" if (f // 8) % 2 == 0 and k < len(url) + 1 else ""), MONO(44), W / 2 - MONO(44).getlength(url) / 2, 800, (125, 211, 252))
    put_text(im, "Barati Farimani Lab  ·  Carnegie Mellon University", F("Inter-SemiBold.otf", 32), W / 2, 890,
             (203, 213, 225), alpha=clamp01((f - 80) / 15), anchor="c")
    if f > n - 24:
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * clamp01((f - (n - 24)) / 24)))))
    return im


def drawer(name):
    if name.startswith("skill"):
        return scene_skill(int(name[5:]))
    if name.startswith("group"):
        return scene_group(int(name[5:]))
    return {"title": scene_title, "voice": scene_voice, "structure": scene_structure, "numbers": scene_numbers, "end": scene_end}[name]


# ------------------------------------------------------------------------------------------------
def soundtrack(path, seconds=TOTAL, sr=44100):
    """120 BPM electronic bed: kick, clap, hats, bass and pad on Am-F-C-G, a riser into the skill
    section and a tick on every skill cut."""
    n = int(seconds * sr); t = np.arange(n) / sr; out = np.zeros(n)
    beat = BEAT
    def env(length, decay):
        x = np.arange(int(length * sr)) / sr; return np.exp(-x / decay)
    def add(sig, start):
        i = int(start * sr); j = min(n, i + len(sig))
        if i < n: out[i:j] += sig[:j - i]
    kick_len = 0.35; kt = np.arange(int(kick_len * sr)) / sr
    kick = np.sin(2 * np.pi * (50 * kt + 60 * (1 - np.exp(-kt / 0.03)) * 0.03 * 10)) * env(kick_len, 0.12)
    rng = np.random.default_rng(0)
    clap = rng.standard_normal(int(0.2 * sr)) * env(0.2, 0.05)
    hat = np.diff(rng.standard_normal(int(0.05 * sr) + 1)) * env(0.05, 0.012)
    chords = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]   # Am F C G (MIDI)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    nb = int(seconds / beat)
    for b in range(nb):
        st = b * beat; sect = st
        intro = sect < 4.0; outro = sect > seconds - 2.5
        if not intro and not outro:
            add(kick * 0.9, st)
            if b % 2 == 1:
                add(clap * 0.25, st)
            add(hat * 0.18, st + beat / 2)
        elif intro and b % 2 == 0:
            add(kick * 0.5, st)
        ch = chords[(b // 8) % 4]
        root = hz(ch[0] - 24)
        bl = np.arange(int(beat * sr)) / sr
        bass = np.sign(np.sin(2 * np.pi * root * bl)) * 0.5 + np.sin(2 * np.pi * root * bl)
        add(bass * env(beat, 0.18) * (0.10 if not outro else 0.05), st)
        if b % 8 == 0:   # pad for 4 s
            pl = np.arange(int(4.0 * sr)) / sr
            pad = sum(np.sin(2 * np.pi * hz(m) * pl) + 0.5 * np.sin(2 * np.pi * hz(m) * 1.003 * pl) for m in ch)
            pad *= np.minimum(1, pl / 0.4) * np.minimum(1, (4.0 - pl) / 0.6) * 0.045
            add(pad, st)
        # arpeggio 16ths during the skill section
        if SK_START <= st < SK_END or SK_END + 1.0 <= st < seconds - 9:
            for q in range(4):
                m = ch[(b * 4 + q) % 3] + 12
                al = np.arange(int(beat / 4 * sr)) / sr
                add(np.sin(2 * np.pi * hz(m) * al) * env(beat / 4, 0.05) * 0.06, st + q * beat / 4)
    # riser into the skill section and into the end card
    for s0, s1 in ((SK_START - 2.0, SK_START), (seconds - 11.0, seconds - 9.0)):
        rl = np.arange(int((s1 - s0) * sr)) / sr
        noise = rng.standard_normal(len(rl)) * (rl / rl[-1]) ** 2 * 0.12
        sweep = np.sin(2 * np.pi * (200 * rl + 400 * rl ** 2 / (s1 - s0))) * (rl / rl[-1]) ** 2 * 0.05
        add(noise + sweep, s0)
    tl = np.arange(int(0.06 * sr)) / sr
    for name, st0 in START.items():   # tick on each skill cut, a lower one on each group card
        if name.startswith("skill"): add(np.sin(2 * np.pi * 1760 * tl) * env(0.06, 0.015) * 0.12, st0)
        elif name.startswith("group"): add(np.sin(2 * np.pi * 880 * tl) * env(0.06, 0.02) * 0.16, st0)
    out *= np.minimum(1, (seconds - t) / 2.5)
    out = np.tanh(out * 1.4) / np.tanh(1.4)
    out = (out / max(1e-9, np.abs(out).max()) * 0.85 * 32767).astype(np.int16)
    st = np.stack([out, out], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())


def render_scene(name, beats, out):
    n = int(round(beats * BEAT * FPS))
    draw = drawer(name)
    tmp = out + ".part.mp4"
    p = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(draw(f, n).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
    else:
        raise RuntimeError(name)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="ms_launch.mp4")
    ap.add_argument("--work", default="/tmp/ms_video")
    ap.add_argument("--still", nargs="*", help="name:frame ... -> PNGs for checking")
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    if a.still:
        for s in a.still:
            name, fr = s.split(":")
            beats = dict(SCENES)[name]; n = int(round(beats * BEAT * FPS))
            drawer(name)(int(fr), n).convert("RGB").save(os.path.join(a.work, f"still_{name}_{fr}.png"))
        return
    files = []
    for k, (name, beats) in enumerate(SCENES):
        out = os.path.join(a.work, f"{k:02d}_{name}.mp4")
        render_scene(name, beats, out); files.append(out)
        print("rendered", name, file=sys.stderr)
    lst = os.path.join(a.work, "list.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    soundtrack(os.path.join(a.work, "music.wav"))
    silent = os.path.join(a.work, "silent.mp4")
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", silent, "-i", os.path.join(a.work, "music.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out], check=True)
    print(a.out)


if __name__ == "__main__":
    main()
