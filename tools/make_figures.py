#!/usr/bin/env python3
"""Figures for the README, the paper and the tour video. Every figure is drawn from files in docs/results/, which the experiments/*.sh scripts
produce by running the skills' own commands; nothing is typed in by hand except the experimental reference values in tools/summarize_relax.py.

    python tools/make_figures.py        # writes docs/img/fig_*.png        Needs: numpy, matplotlib
"""
import csv, glob, json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import ListedColormap

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RES = os.path.join(ROOT, "docs", "results"); OUT = os.path.join(ROOT, "docs", "img"); os.makedirs(OUT, exist_ok=True)
for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"):
    if os.path.exists(f): font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 14, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#64748b",
                     "axes.labelcolor": "#334155", "xtick.color": "#475569", "ytick.color": "#475569", "axes.titleweight": "bold", "axes.titlesize": 16})
INK = "#0f172a"; EMT = "#b45309"; MACE = "#0f766e"; GREY = "#94a3b8"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.25); plt.close(fig); print("wrote", name)


def rcsv(path): return list(csv.DictReader(open(path)))
def rjson(path): return json.load(open(path))


def fig_relax():
    rows = rcsv(os.path.join(RES, "relax_summary.csv")); mats = []
    for r in rows:
        if r["material"] not in mats: mats.append(r["material"])
    mats.sort(key=lambda m: (min(abs(float(r["error_pct"])) for r in rows if r["material"] == m)))
    fig, ax = plt.subplots(figsize=(11, 5.6)); x = np.arange(len(mats))
    for k, (calc, col) in enumerate((("emt", EMT), ("mace-mp", MACE))):
        v = [next((float(r["error_pct"]) for r in rows if r["material"] == m and r["calculator"] == calc), np.nan) for m in mats]
        ax.bar(x + (k - 0.5) * 0.38, v, 0.38, color=col, label={"emt": "EMT", "mace-mp": "MACE-MP-0"}[calc])
    ax.axhline(0, color=INK, lw=1); ax.set_xticks(x); ax.set_xticklabels(mats, rotation=60, ha="right"); ax.set_ylabel("lattice constant error vs experiment (%)")
    ax.set_title("Relaxed lattice constants: 21 cubic crystals, start 5% too large"); ax.legend(frameon=False)
    mae = {c: np.mean([abs(float(r["error_pct"])) for r in rows if r["calculator"] == c]) for c in ("emt", "mace-mp")}
    ax.text(0.99, 0.04, f"mean |error|  EMT {mae['emt']:.2f}% (7 metals)   MACE-MP-0 {mae['mace-mp']:.2f}% (21 crystals)", transform=ax.transAxes, ha="right", fontsize=12, color="#475569")
    save(fig, "fig_relax.png")


def fig_adsorption():
    rows = rcsv(os.path.join(RES, "adsorption_summary.csv")); metals = ["Ni", "Pd", "Pt", "Rh", "Ir", "Cu", "Ag", "Au"]
    fig, ax = plt.subplots(figsize=(10, 5.4)); x = np.arange(len(metals))
    for k, (calc, col) in enumerate((("emt", EMT), ("mace-mp", MACE))):
        for i, m in enumerate(metals):
            r = next((r for r in rows if r["metal"] == m and r["calculator"] == calc), None)
            if r is None: continue
            ax.bar(i + (k - 0.5) * 0.38, float(r["best_E_ads_eV"]), 0.38, color=col, label=({"emt": "EMT", "mace-mp": "MACE-MP-0"}[calc] if i == 0 or (calc == "mace-mp" and i == 0) else None))
            ax.text(i + (k - 0.5) * 0.38, float(r["best_E_ads_eV"]) - 0.06, r["best_final_site"], ha="center", va="top", fontsize=9, color="#334155", rotation=90)
    h, l = ax.get_legend_handles_labels(); ax.legend(dict(zip(l, h)).values(), dict(zip(l, h)).keys(), frameon=False, loc="lower right")
    ax.set_xticks(x); ax.set_xticklabels(metals); ax.set_ylabel("best CO adsorption energy (eV)"); ax.axhline(0, color=INK, lw=1); ax.set_ylim(-2.7, 0.15)
    ax.set_title("CO on fcc(111): lowest-energy site of six tried"); ax.text(0.01, 0.03, "no DFT reference was computed; see the paper for how to read this", transform=ax.transAxes, fontsize=11, color="#64748b", style="italic")
    save(fig, "fig_adsorption.png")


def fig_ml():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2)); models = ["mean", "knn", "ridge", "rf"]
    for ax, (ds, title, unit) in zip(axes, (("gap", "Experimental band gap (4604 compounds)", "MAE (eV)"), ("steels", "Steel yield strength (312 alloys)", "MAE (MPa)"))):
        for k, (split, col, lab) in enumerate((("random", "#94a3b8", "random 5-fold"), ("chemsys", "#7c3aed", "grouped by chemical system"))):
            v = []
            for m in models:
                d = rjson(os.path.join(RES, f"ml_{ds}_{split}_{m}.json"))["cv_mae"][m]; v.append((d["mae_mean"], d["mae_sd"]))
            ax.bar(np.arange(4) + (k - 0.5) * 0.38, [a for a, _ in v], 0.38, yerr=[b for _, b in v], color=col, label=lab, capsize=3, error_kw={"lw": 1.2, "color": INK})
        ax.set_xticks(range(4)); ax.set_xticklabels(["mean", "k-NN", "ridge", "random forest"], fontsize=12); ax.set_ylabel(unit); ax.set_title(title, fontsize=14)
    axes[0].legend(frameon=False, fontsize=11)
    fig.suptitle("Composition-only baselines: the split changes the answer", fontsize=17, fontweight="bold", y=1.02); save(fig, "fig_ml.png")


def fig_am():
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5)); cmap = ListedColormap(["#e2e8f0", "#fca5a5", "#86efac", "#fcd34d"]); idx = {"no melt": 0, "keyhole": 1, "conduction (no flag)": 2, "lack of fusion": 3}
    for ax, m in zip(axes, ("316L", "AlSi10Mg")):
        rows = rcsv(os.path.join(RES, "am", f"window_{m}.csv")); P = sorted({float(r["power_W"]) for r in rows}); V = sorted({float(r["speed_mm_s"]) for r in rows})
        Z = np.zeros((len(P), len(V)))
        for r in rows: Z[P.index(float(r["power_W"])), V.index(float(r["speed_mm_s"]))] = idx[r["regime"]]
        ax.imshow(Z, origin="lower", cmap=cmap, vmin=0, vmax=3, aspect="auto"); ax.set_xticks(range(len(V))); ax.set_xticklabels([f"{v:.0f}" for v in V], fontsize=10); ax.set_yticks(range(len(P))); ax.set_yticklabels([f"{p:.0f}" for p in P], fontsize=10)
        ax.set_xlabel("scan speed (mm/s)"); ax.set_ylabel("laser power (W)"); ax.set_title(m, fontsize=15)
        for i in range(len(P)):
            for j in range(len(V)): ax.text(j, i, {1: "K", 2: "C", 3: "L", 0: "-"}[int(Z[i, j])], ha="center", va="center", fontsize=11, color="#334155")
        for s in ax.spines.values(): s.set_visible(False)
    fig.text(0.5, -0.02, "K keyhole (Ke > 6)    C conduction, no flag    L lack of fusion    analytic Rosenthal model, table property values", ha="center", fontsize=12, color="#475569")
    fig.suptitle("Laser powder-bed process windows", fontsize=17, fontweight="bold", y=1.0); save(fig, "fig_am.png")


def fig_alloy():
    rows = rcsv(os.path.join(RES, "alloy", "enum_all.csv")); vec = np.array([float(r["vec"]) for r in rows]); dl = np.array([float(r["delta_pct"]) for r in rows])
    fig, ax = plt.subplots(figsize=(9.5, 5.8)); ax.scatter(vec, dl, s=14, color="#94a3b8", alpha=.6, label=f"{len(rows)} equimolar candidates (11 elements, 4 or 5 per alloy)")
    ax.axvspan(0, 6.87, color="#dbeafe", alpha=.6, zorder=0); ax.axvspan(8.0, 12, color="#fee2e2", alpha=.6, zorder=0); ax.axhline(6.6, color="#b91c1c", ls="--", lw=1.4)
    ax.text(5.0, 12.8, "bcc (VEC < 6.87)", color="#1d4ed8", ha="center", fontsize=12); ax.text(9.5, 12.8, "fcc (VEC >= 8)", color="#b91c1c", ha="center", fontsize=12); ax.text(11.9, 6.9, "size mismatch 6.6%", color="#b91c1c", ha="right", fontsize=11)
    for name, f in (("Cantor", "cantor"), ("NbMoTaW", "nbmotaw")):
        d = rjson(os.path.join(RES, "alloy", f + ".json")); ax.scatter([d["vec"]], [d["delta_pct"]], s=130, color=INK, zorder=5); ax.annotate(name, (d["vec"], d["delta_pct"]), xytext=(8, 8), textcoords="offset points", fontsize=12, fontweight="bold")
    ax.set_xlim(4.2, 11.2); ax.set_ylim(0, 14); ax.set_xlabel("valence electron concentration"); ax.set_ylabel("atomic size mismatch  delta (%)"); ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 0.9), fontsize=11)
    ax.set_title("High-entropy alloy screen: necessary conditions only"); save(fig, "fig_alloy.png")


def fig_mof():
    fig, ax = plt.subplots(figsize=(7.2, 5.4)); names = []; lcd = []; pld = []; vf = []
    for f in sorted(glob.glob(os.path.join(RES, "mof", "*_analyze.json"))):
        d = rjson(f); names.append("COD " + os.path.basename(f).split("_")[1].replace("COD", "")); lcd.append(d["lcd_A"]); pld.append(d["pld_A"]); vf.append(d["void_fraction_geometric"])
    x = np.arange(len(names)); ax.bar(x - .2, lcd, .4, color="#9333ea", label="largest cavity (LCD)"); ax.bar(x + .2, pld, .4, color="#c4b5fd", label="pore-limiting (PLD)")
    for i in range(len(names)): ax.text(i - .2, lcd[i] + .2, f"{lcd[i]:.1f}", ha="center", fontsize=12); ax.text(i + .2, pld[i] + .2, f"{pld[i]:.1f}", ha="center", fontsize=12)
    ax.set_xticks(x); ax.set_xticklabels(names); ax.set_ylabel("diameter (angstrom)"); ax.set_ylim(0, 19); ax.legend(frameon=False, loc="upper right", fontsize=12)
    ax.set_title("MOF-5, three experimental CIFs"); ax.text(0.5, -0.17, f"void fraction {min(vf):.2f}-{max(vf):.2f}   424 atoms per cell   density 0.59 g/cm3", transform=ax.transAxes, ha="center", fontsize=12, color="#475569")
    save(fig, "fig_mof.png")


def fig_membrane():
    fig, ax = plt.subplots(figsize=(8.2, 5.4)); sizes = ["2.0", "2.5", "3.0", "3.5", "4.0", "5.0"]; eff = [rjson(os.path.join(RES, "membrane", f"pore_{s}.json"))["effective_diameter_A"] for s in sizes]
    ax.plot(range(6), eff, "o-", color="#2563eb", lw=2.5, ms=9, zorder=3)
    ions = {i["species"]: i["hydrated_diameter_A"] for i in rjson(os.path.join(RES, "membrane", "sieve_5.0.json"))["ions"]}
    for sp, dia in ions.items():
        if sp in ("Na+", "Ca2+", "Cl-", "Mg2+"): ax.axhline(dia, color="#cbd5e1", lw=1, zorder=1); ax.text(5.15, dia, f"{sp} {dia:.1f}", va="center", fontsize=11, color="#475569")
    ax.axhline(2.65, color="#0891b2", lw=1.5, ls="--"); ax.text(-0.15, 2.65 + .15, "water 2.65", color="#0891b2", fontsize=11)
    ax.set_xticks(range(6)); ax.set_xticklabels(sizes); ax.set_xlim(-.3, 6.6); ax.set_xlabel("carve radius (angstrom)"); ax.set_ylabel("effective pore diameter (angstrom)"); ax.set_title("Graphene pores against hydrated-ion size")
    save(fig, "fig_membrane.png")


def fig_pipeline():
    proj = os.path.join(RES, "project_cubic_binaries"); rows = rcsv(os.path.join(proj, "candidates.csv")); fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2), gridspec_kw={"width_ratios": [1, 1.1]})
    ax = axes[0]; stages = ["scope", "generate", "triage", "relax", "predict", "report"]; alive = []; n = len(rows)
    for s in stages: alive.append(n - sum(r["dropped_at"] == s for r in rows) if s != "scope" else n); n = alive[-1]
    ax.barh(range(6)[::-1], alive, color="#1d4ed8"); [ax.text(a + .4, 5 - i, str(a), va="center", fontsize=13) for i, a in enumerate(alive)]
    ax.set_yticks(range(6)[::-1]); ax.set_yticklabels(stages); ax.set_xlabel("active candidates"); ax.set_xlim(0, 27); ax.set_title("crystal flow: 23 cubic binaries", fontsize=14)
    ax = axes[1]; lab = rcsv(os.path.join(RES, "pipeline_labelled_pred.csv")); y = [float(r["y_true"]) for r in lab]; p = [float(r["y_pred"]) for r in lab]
    ax.plot([0, 13], [0, 13], color=GREY, lw=1.2, ls="--"); ax.axhline(3, color="#b91c1c", lw=1, ls=":"); ax.scatter(y, p, s=90, color="#7c3aed", zorder=3)
    for r in lab: ax.annotate(r["composition"], (float(r["y_true"]), float(r["y_pred"])), xytext=(6, -3), textcoords="offset points", fontsize=11)
    ax.set_xlim(0, 13); ax.set_ylim(0, 13); ax.set_xlabel("experimental gap (eV)"); ax.set_ylabel("random-forest prediction (eV)"); ax.set_title("8 labelled candidates, held out of training", fontsize=14)
    save(fig, "fig_pipeline.png")


def fig_catalyst():
    rows = rcsv(os.path.join(ROOT, "experiments", "data", "catalyst_agent_orr.csv")); e = np.array([float(r["E_OH"]) for r in rows])
    cmp_ = rjson(os.path.join(RES, "published", "orr_vs_log.json")); co2 = rjson(os.path.join(RES, "published", "co2rr_vs_log.json"))
    fig, ax = plt.subplots(figsize=(10, 5.4)); bins = np.arange(-8.1, 2.6, 0.2)
    inwin = (e >= 0.9) & (e <= 1.1)
    ax.hist(e[~inwin], bins=bins, color=GREY, label="outside the window"); ax.hist(e[inwin], bins=bins, color="#a16207", label="0.9 to 1.1 eV (pass)")
    ax.axvspan(0.9, 1.1, color="#fde68a", alpha=0.6, zorder=0)
    ax.set_xlabel("*OH adsorption energy from Catalyst-Agent's ORR log (eV)"); ax.set_ylabel("facets")
    ax.set_title(f"{cmp_['facets']} facets of {cmp_['materials']} oxides re-screened: {cmp_['materials_passing_unmodified']} pass, all in the agent's success list", fontsize=13)
    ax.text(0.02, 0.95, f"CO2RR log: {co2['verdicts_agree']} of {co2['surfaces']} verdicts agree", transform=ax.transAxes, va="top", fontsize=13, color=INK)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.88), frameon=False); save(fig, "fig_catalyst.png")


def fig_phase():
    d = np.load(os.path.join(RES, "physics", "phase_fields.npz")); f, t = d["frames"].astype(float), d["times"]; c = rjson(os.path.join(RES, "physics", "phase_coarsen_from_0.4.json"))
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.6))
    for ax, k in zip(axes, range(3)):
        ax.imshow(f[k], cmap="RdBu_r", vmin=-1.1, vmax=1.1); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(f"t = {t[k]:.0f}", fontsize=14)
        for s in ax.spines.values(): s.set_visible(False)
    fig.suptitle(f"Cahn-Hilliard quench, 192 x 192, c0 = 0: coarsening exponent {c['alpha']:.2f} late in the run (1/3 expected asymptotically)", fontsize=14, y=0.98)
    save(fig, "fig_phase.png")


def fig_xc():
    import importlib.util
    spec = importlib.util.spec_from_file_location("xc", os.path.join(ROOT, "skills", "xc-functional-check", "scripts", "xc.py")); xc = importlib.util.module_from_spec(spec); spec.loader.exec_module(xc)
    s = np.linspace(0, 6, 601); fig, ax = plt.subplots(figsize=(9.5, 5.4))
    for name, col in (("pbe", "#1d4ed8"), ("revpbe", "#b91c1c")):
        fx = xc.compile_expr(*xc.FORMS[name]); r = rjson(os.path.join(RES, "published", f"xc_{name}.json"))
        lab = f"{'PBE' if name == 'pbe' else 'revPBE'}: max Fx {r['max_Fx_on_grid']:.3f}" + (f", crosses 1.804 at s = {r['first_violation_s']}" if r["first_violation_s"] else ", within the bound")
        ax.plot(s, [fx(x) for x in s], color=col, lw=2.6, label=lab)
    ax.axhline(1.804, color=INK, ls="--", lw=1.4); ax.text(0.1, 1.83, "local Lieb-Oxford bound 1.804", fontsize=12)
    ax.set_xlabel("reduced density gradient s"); ax.set_ylabel("exchange enhancement Fx(s)"); ax.set_ylim(0.95, 2.3); ax.legend(frameon=False, loc="lower right")
    ax.set_title("Exact-constraint check on two published exchange forms"); save(fig, "fig_xc.png")


def fig_water():
    d = rjson(os.path.join(RES, "published", "water_c34.json")); cs = d["comparisons"]
    lab = {"density_g_cm3": "density", "compressibility_per_bar": "compressibility", "expansion_per_K": "thermal expansion"}
    fig, ax = plt.subplots(figsize=(9.5, 4.8)); y = np.arange(len(cs))[::-1]
    err = [100 * x["rel_error"] for x in cs]; tol = [100 * x["tol"] for x in cs]
    ax.barh(y, err, color=["#0f766e" if x["pass"] else "#b91c1c" for x in cs], height=0.55)
    for yy, tt in zip(y, tol): ax.plot([-tt, tt], [yy, yy], color=INK, lw=0, marker="|", markersize=26)
    for yy, e_ in zip(y, err): ax.text(e_ - 1.5 if e_ < 0 else e_ + 1.5, yy, f"{e_:+.1f} %", va="center", ha="right" if e_ < 0 else "left", fontsize=13)
    ax.set_yticks(y); ax.set_yticklabels([lab.get(x["property"], x["property"]) for x in cs]); ax.axvline(0, color=GREY, lw=1); ax.set_xlim(-60, 25)
    ax.set_xlabel("error against experiment at 298.15 K (%); ticks mark the tolerance"); ax.set_title(f"Single-site water model c34, published fresh-run values: {d['passed']} of {d['graded']} pass")
    save(fig, "fig_water.png")


def fig_ions():
    rows = rcsv(os.path.join(RES, "physics", "ions_pb.csv")); j = rjson(os.path.join(RES, "physics", "ions_pb.json"))
    x = [float(r["x_nm"]) for r in rows]; fig, ax = plt.subplots(figsize=(9.5, 5.0))
    ax.plot(x, [float(r["c_counter_M"]) for r in rows], color="#4338ca", lw=2.6, label="counter-ions")
    ax.plot(x, [float(r["c_anion_M"]) for r in rows], color="#b45309", lw=2.6, label="co-ions"); ax.axhline(0.5, color=GREY, ls="--", lw=1.2)
    ax.set_xlabel("distance from the wall to the midplane of a 3 nm slit (nm)"); ax.set_ylabel("concentration (M)"); ax.legend(frameon=False)
    ax.set_title(f"Nonlinear Poisson-Boltzmann, 0.5 M, -0.05 C/m2: wall {j['wall_potential_mV']:.1f} mV vs Gouy-Chapman {j['gouy_chapman_single_wall_mV']:.1f} mV", fontsize=13)
    save(fig, "fig_ions.png")


if __name__ == "__main__":
    for f in (fig_relax, fig_adsorption, fig_ml, fig_am, fig_alloy, fig_mof, fig_membrane, fig_pipeline, fig_catalyst, fig_phase, fig_xc, fig_water, fig_ions): f()
