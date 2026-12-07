#!/usr/bin/env python3
"""Laser powder-bed fusion process windows and G-code checks (standard library only).

  materials  python am.py materials                                              the property table (starting values, replace with measured ones)
  meltpool   python am.py meltpool 316L --power 200 --speed 800 [--layer 30 --hatch 100 --absorptivity 0.4 --preheat 300]
  window     python am.py window 316L --power 150 250 --speed 400 1600 [--n 7 --layer 30 --hatch 100] [--csv-out map.csv]
  gcode      python am.py gcode part.gcode [--bed 220 220 250 --max-feed 12000]      lint a 3D-printer G-code file

`meltpool` solves the steady Rosenthal moving-point-source temperature field for the melt pool length, width and depth, the keyhole number and Peclet number, and
classifies the track with two published screening rules: keyhole when Ke = eta P / (pi rho cp (Tl - T0) sqrt(alpha v r^3)) exceeds a threshold (6, after King et al. 2014 and
Gan et al. 2021; the Rosenthal depth cannot show a keyhole by itself, because it is always about half the width) and lack of fusion when (h/W)^2 + (t/(D+t))^2 > 1
(Tang, Pistorius and Beuth 2017). Pool length/width is reported but not used as a balling rule. These rules locate a window on an analytic model with constant properties; they do not predict a build.
Units: P in W, speed in mm/s, layer and hatch in um; lengths are returned in um.
"""
import argparse, csv, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MATERIALS = json.load(open(os.path.join(HERE, "..", "references", "materials.json")))
MATERIALS = {k: v for k, v in MATERIALS.items() if not k.startswith("_")}
KE_THRESHOLD = 6.0


def material(name, **override):
    if name not in MATERIALS: raise ValueError(f"unknown material '{name}'; known: {', '.join(MATERIALS)}")
    m = dict(MATERIALS[name]); m.update({k: v for k, v in override.items() if v is not None}); return m


def temp(xi, y, z, q, v, k, alpha, T0):
    R = math.sqrt(xi * xi + y * y + z * z)
    if R < 1e-12: return float("inf")
    return T0 + q / (2 * math.pi * k * R) * math.exp(-v * (R + xi) / (2 * alpha))


def _bisect(f, lo, hi, n=60):
    flo = f(lo)
    for _ in range(n):
        mid = 0.5 * (lo + hi); fm = f(mid)
        if (fm > 0) == (flo > 0): lo, flo = mid, fm
        else: hi = mid
    return 0.5 * (lo + hi)


def rosenthal(power, speed_mm_s, m, absorptivity=None, T0=300.0, n=240):
    """Melt pool length, width and depth in metres from the steady moving-point-source solution (isotherm T = T_liquidus)."""
    if power <= 0 or speed_mm_s <= 0: raise ValueError("power and speed must be positive")
    eta = absorptivity if absorptivity is not None else m["absorptivity"]
    if not 0 < eta <= 1: raise ValueError("absorptivity must be in (0, 1]")
    Tm = m["T_liquidus"]
    if Tm <= T0: raise ValueError("preheat temperature is above the liquidus")
    v = speed_mm_s * 1e-3; q = eta * power; k = m["k"]; alpha = k / (m["rho"] * m["cp"])
    d0 = q / (2 * math.pi * k * (Tm - T0)); big = 200 * d0 + 50 * alpha / v
    rear = d0                                                    # behind the source the exponential is 1, so T - T0 = q / (2 pi k |xi|)
    front = _bisect(lambda x: temp(x, 0, 0, q, v, k, alpha, T0) - Tm, 1e-12, big) if True else 0
    f = lambda xi, axis: (temp(xi, axis, 0, q, v, k, alpha, T0) - Tm, temp(xi, 0, axis, q, v, k, alpha, T0) - Tm)
    W = D = 0.0
    xs = [-rear * (1 + 4 * i / n) for i in range(n)] + [front * i / n for i in range(n)]
    xs = sorted(set(xs + [-0.5 * rear, -0.25 * rear, -2 * rear]))
    for xi in xs:
        for idx in (0, 1):
            g = lambda a: f(xi, a)[idx]
            if g(1e-12) <= 0: continue
            top = 1e-6
            while g(top) > 0 and top < big: top *= 2
            w = _bisect(g, 1e-12, top)
            if idx == 0: W = max(W, 2 * w)
            else: D = max(D, w)
    return {"length_m": rear + front, "rear_m": rear, "front_m": front, "width_m": W, "depth_m": D}


def keyhole_number(power, speed_mm_s, m, absorptivity=None, T0=300.0, beam_d_um=100.0):
    """Ke = eta P / (pi rho cp (Tl - T0) sqrt(alpha v sigma^3)), sigma = beam radius. Dimensionless; large Ke means the absorbed power outruns conduction."""
    eta = absorptivity if absorptivity is not None else m["absorptivity"]; alpha = m["k"] / (m["rho"] * m["cp"]); v = speed_mm_s * 1e-3; sigma = beam_d_um * 1e-6 / 2
    return eta * power / (math.pi * m["rho"] * m["cp"] * (m["T_liquidus"] - T0) * math.sqrt(alpha * v * sigma ** 3))


def classify(res, layer_um, hatch_um, ke, ke_threshold=KE_THRESHOLD):
    L, W, D = (res["length_m"] * 1e6, res["width_m"] * 1e6, res["depth_m"] * 1e6)
    if W <= 0 or D <= 0: return {"regime": "no melt", "flags": ["no melt pool at this power and speed"], "dw_ratio": 0.0, "lw_ratio": 0.0, "lof_index": float("inf")}
    lof = (hatch_um / W) ** 2 + (layer_um / (D + layer_um)) ** 2
    flags = (["keyhole"] if ke > ke_threshold else []) + (["lack of fusion"] if lof > 1 else [])
    regime = "keyhole" if "keyhole" in flags else "lack of fusion" if "lack of fusion" in flags else "conduction (no flag)"
    return {"regime": regime, "flags": flags, "dw_ratio": round(D / W, 3), "lw_ratio": round(L / W, 3), "lof_index": round(lof, 3)}


def meltpool(name, power, speed, layer=30.0, hatch=100.0, absorptivity=None, preheat=300.0, beam_d=100.0, ke_threshold=KE_THRESHOLD, **override):
    m = material(name, **override); r = rosenthal(power, speed, m, absorptivity, preheat)
    ke = keyhole_number(power, speed, m, absorptivity, preheat, beam_d); c = classify(r, layer, hatch, ke, ke_threshold); eta = absorptivity if absorptivity is not None else m["absorptivity"]
    ved = power / (speed * (hatch * 1e-3) * (layer * 1e-3))
    alpha = m["k"] / (m["rho"] * m["cp"]); pe = (speed * 1e-3) * (r["width_m"] / 2) / (2 * alpha) if r["width_m"] else 0
    return {"material": name, "power_W": power, "speed_mm_s": speed, "layer_um": layer, "hatch_um": hatch, "absorptivity": eta, "preheat_K": preheat,
            "length_um": round(r["length_m"] * 1e6, 1), "width_um": round(r["width_m"] * 1e6, 1), "depth_um": round(r["depth_m"] * 1e6, 1),
            "volumetric_energy_density_J_mm3": round(ved, 1), "keyhole_number": round(ke, 2), "peclet": round(pe, 2), **c,
            "note": "Rosenthal point source with constant properties; overestimates width and depth near the source and ignores keyhole physics. Use to locate a window."}


def window(name, p_range, v_range, n, layer, hatch, absorptivity=None, preheat=300.0):
    if n < 2: raise ValueError("--n must be at least 2")
    rows = []
    for i in range(n):
        P = p_range[0] + (p_range[1] - p_range[0]) * i / (n - 1)
        for j in range(n):
            V = v_range[0] + (v_range[1] - v_range[0]) * j / (n - 1); r = meltpool(name, P, V, layer, hatch, absorptivity, preheat)
            rows.append({k: r[k] for k in ("power_W", "speed_mm_s", "width_um", "depth_um", "length_um", "volumetric_energy_density_J_mm3", "keyhole_number", "regime", "dw_ratio", "lof_index")})
    return rows


# ---------------------------------------------------------------- G-code
KNOWN = {"G0", "G1", "G2", "G3", "G4", "G10", "G20", "G21", "G28", "G29", "G90", "G91", "G92", "M0", "M82", "M83", "M84", "M104", "M105", "M106", "M107", "M109", "M140", "M190", "M220", "M221", "M18", "M17", "M117", "M73", "M201", "M203", "M204", "M205", "M900", "M115", "M120", "M121", "M122", "M200", "M207", "M208", "M209", "M401", "M402", "M413", "M420", "M500", "M501", "M502", "M503", "M862.1"}


def lint_gcode(text, bed=(220, 220, 250), max_feed=12000.0):
    issues, stats = [], {"lines": 0, "moves": 0, "extrusion_moves": 0}
    abs_xyz, abs_e, unit_mm, hotend_ok, bed_ok = None, None, None, False, False
    x = y = z = e = 0.0; first_layer_z = None; max_z = 0.0; hot_target = 0.0; seen_end = False; feeds = []; coldex = 0; oob = 0; negz = 0
    for ln, raw in enumerate(text.splitlines(), 1):
        line = raw.split(";")[0].strip()
        if not line: continue
        stats["lines"] += 1
        parts = line.split(); cmd = parts[0].upper()
        if cmd not in KNOWN and re.fullmatch(r"[GM]\d+(\.\d+)?", cmd): issues.append({"line": ln, "severity": "warning", "msg": f"unrecognised command {cmd}"})
        args = {p[0].upper(): p[1:] for p in parts[1:] if p}
        def num(k):
            try: return float(args[k])
            except (KeyError, ValueError): return None
        if cmd == "G21": unit_mm = True
        elif cmd == "G20": unit_mm = False; issues.append({"line": ln, "severity": "warning", "msg": "inches selected (G20); bed and feed limits below assume millimetres"})
        elif cmd == "G90": abs_xyz = True
        elif cmd == "G91": abs_xyz = False
        elif cmd == "M82": abs_e = True
        elif cmd == "M83": abs_e = False
        elif cmd in ("M104", "M109"):
            s = num("S")
            if s is not None:
                hot_target = s; hotend_ok = s >= 150
                if s > 300: issues.append({"line": ln, "severity": "error", "msg": f"hotend target {s:g} C exceeds 300 C"})
        elif cmd in ("M140", "M190"):
            s = num("S"); bed_ok = bed_ok or (s is not None and s > 0)
            if s is not None and s > 120: issues.append({"line": ln, "severity": "error", "msg": f"bed target {s:g} C exceeds 120 C"})
        elif cmd == "G28": x = y = z = 0.0
        elif cmd == "G92":
            e = num("E") if num("E") is not None else e
        elif cmd in ("G0", "G1"):
            stats["moves"] += 1
            if abs_xyz is None: issues.append({"line": ln, "severity": "warning", "msg": "move before G90/G91 sets the positioning mode"}); abs_xyz = True
            nx, ny, nz = num("X"), num("Y"), num("Z"); ne = num("E"); f = num("F")
            if abs_xyz:
                x = nx if nx is not None else x; y = ny if ny is not None else y; z = nz if nz is not None else z
            else:
                x += nx or 0; y += ny or 0; z += nz or 0
            if f is not None:
                feeds.append(f)
                if f > max_feed: issues.append({"line": ln, "severity": "warning", "msg": f"feed rate F{f:g} exceeds {max_feed:g} mm/min"})
                if f <= 0: issues.append({"line": ln, "severity": "error", "msg": "non-positive feed rate"})
            if not (-1e-6 <= x <= bed[0] + 1e-6 and -1e-6 <= y <= bed[1] + 1e-6 and -1e-6 <= z <= bed[2] + 1e-6):
                oob += 1
                if oob <= 3: issues.append({"line": ln, "severity": "error", "msg": f"move to ({x:g}, {y:g}, {z:g}) is outside the {bed[0]:g}x{bed[1]:g}x{bed[2]:g} build volume"})
            if z < -1e-6: negz += 1
            max_z = max(max_z, z)
            if ne is not None:
                de = ne - e if abs_e is not False else ne
                if de > 1e-9 and (nx is not None or ny is not None):
                    stats["extrusion_moves"] += 1
                    if not hotend_ok:
                        coldex += 1
                        if coldex <= 3: issues.append({"line": ln, "severity": "error", "msg": f"extrusion before the hotend reached temperature (target {hot_target:g} C): cold extrusion"})
                    if first_layer_z is None: first_layer_z = z
                e = ne if abs_e is not False else e + ne
        if cmd in ("M84", "M18"): seen_end = True
    if abs_xyz is None: issues.append({"line": 0, "severity": "warning", "msg": "no G90/G91: positioning mode never set"})
    if unit_mm is None: issues.append({"line": 0, "severity": "warning", "msg": "no G21/G20: units never set"})
    if not stats["extrusion_moves"]: issues.append({"line": 0, "severity": "error", "msg": "no extruding moves found"})
    if stats["extrusion_moves"] and not bed_ok: issues.append({"line": 0, "severity": "warning", "msg": "bed temperature never set (M140/M190); ignore for printers with an unheated bed"})
    if first_layer_z is not None and not (0.05 <= first_layer_z <= 0.5): issues.append({"line": 0, "severity": "warning", "msg": f"first extruding layer at z={first_layer_z:g} mm (expected 0.05-0.5 mm)"})
    if not seen_end: issues.append({"line": 0, "severity": "warning", "msg": "no end sequence (M84): motors and heaters may stay on"})
    errors = sum(i["severity"] == "error" for i in issues)
    return {"ok": errors == 0, "errors": errors, "warnings": sum(i["severity"] == "warning" for i in issues), "stats": {**stats, "max_z_mm": round(max_z, 3), "first_layer_z_mm": first_layer_z, "max_feed_mm_min": max(feeds) if feeds else None}, "issues": issues[:40]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("materials")
    s = sub.add_parser("meltpool"); s.add_argument("material"); s.add_argument("--power", type=float, required=True); s.add_argument("--speed", type=float, required=True)
    for n, d in (("layer", 30.0), ("hatch", 100.0), ("preheat", 300.0), ("beam-d", 100.0)): s.add_argument(f"--{n}", type=float, default=d)
    s.add_argument("--absorptivity", type=float); s.add_argument("--k", type=float, help="override effective conductivity W/mK"); s.add_argument("--ke-threshold", type=float, default=KE_THRESHOLD)
    s = sub.add_parser("window"); s.add_argument("material"); s.add_argument("--power", nargs=2, type=float, required=True); s.add_argument("--speed", nargs=2, type=float, required=True); s.add_argument("--n", type=int, default=7)
    s.add_argument("--layer", type=float, default=30.0); s.add_argument("--hatch", type=float, default=100.0); s.add_argument("--absorptivity", type=float); s.add_argument("--preheat", type=float, default=300.0); s.add_argument("--csv-out")
    s = sub.add_parser("gcode"); s.add_argument("file"); s.add_argument("--bed", nargs=3, type=float, default=[220, 220, 250]); s.add_argument("--max-feed", type=float, default=12000.0)
    a = ap.parse_args()
    if a.cmd == "materials":
        for k, v in MATERIALS.items(): print(f"{k:10s} rho={v['rho']} cp={v['cp']} k={v['k']} Tl={v['T_liquidus']} eta={v['absorptivity']}  {v['family']}")
    elif a.cmd == "meltpool": print(json.dumps(meltpool(a.material, a.power, a.speed, a.layer, a.hatch, a.absorptivity, a.preheat, a.beam_d, a.ke_threshold, k=a.k), indent=1))
    elif a.cmd == "window":
        rows = window(a.material, a.power, a.speed, a.n, a.layer, a.hatch, a.absorptivity, a.preheat)
        if a.csv_out:
            with open(a.csv_out, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
        sym = {"conduction (no flag)": ".", "keyhole": "K", "lack of fusion": "L", "no melt": "-"}
        pw = sorted({r["power_W"] for r in rows}); sp = sorted({r["speed_mm_s"] for r in rows})
        print(f"{a.material}  (rows: power W, columns: speed mm/s;  . conduction  K keyhole  L lack of fusion  - no melt)")
        print("        " + " ".join(f"{v:7.0f}" for v in sp))
        for P in pw: print(f"{P:6.0f}  " + " ".join(f"{sym[next(r['regime'] for r in rows if r['power_W'] == P and r['speed_mm_s'] == V)]:>7s}" for V in sp))
        print(json.dumps({"points": len(rows), "by_regime": {k: sum(r["regime"] == k for r in rows) for k in sorted({r["regime"] for r in rows})}}))
    else:
        r = lint_gcode(open(a.file).read(), tuple(a.bed), a.max_feed); print(json.dumps(r, indent=1)); sys.exit(0 if r["ok"] else 1)


def _columns_hint():
    """name the columns of any CSV given on the command line, so a wrong column name is easy to fix"""
    try:
        import os
        return "".join(f"\n  {a} has the columns: " + ", ".join(h.strip() for h in open(a).readline().strip().replace("\t", ",").split(",")) for a in sys.argv[1:] if a.lower().endswith((".csv", ".tsv")) and os.path.isfile(a))
    except Exception: return ""


if __name__ == "__main__":
    try: main()
    except ImportError as e: sys.exit(f"error: this command needs the package {e.name or e}: pip install {(e.name or str(e)).replace('_', '-')}")
    except (ValueError, OSError) as e: sys.exit(f"error: {e}" + (_columns_hint() if "column" in str(e) else ""))
    except KeyError as e: sys.exit(f"error: missing column, key or name {e} in the input{_columns_hint()}\n  if your column has another name, pass it with the skill's column flag (see --help)")
    except (IndexError, StopIteration, EOFError) as e: sys.exit(f"error: input is empty or malformed ({type(e).__name__}{': ' + str(e) if str(e) else ''})")
    except Exception as e:
        if type(e).__name__ in ("UnknownFileTypeError", "BadZipFile", "UnpicklingError"): sys.exit(f"error: cannot read the input file ({type(e).__name__}: {e})")
        raise
