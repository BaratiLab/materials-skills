"""Run: python tests/test_screen.py   (standard library; the `modify` checks need ase and are skipped without it)
Fixture energies are the values Catalyst-Agent reported in its CO2RR and ORR runs (BaratiLab/Catalyst_agent, CO2RR.txt and ORR.txt)."""
import csv, json, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import screen as S

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

d = tempfile.mkdtemp(); p = os.path.join(d, "co2rr.csv")
rows = [("Pb3Y", "111", -0.7384, 0.3791, -0.287), ("Tl3La", "111", -0.6130, 0.2369, -0.347), ("X3Y", "111", -1.10, 0.50, -0.20), ("Z", "100", -0.60, "", -0.30)]
with open(p, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["material", "facet", "E_CO", "E_H", "formation_energy_eV_atom"]); w.writerows(rows)
o = S.screen(p, "CO2RR", out=os.path.join(d, "out.csv")); res = {r["material"]: r for r in csv.DictReader(open(os.path.join(d, "out.csv")))}
check("Pb3Y(111) passes CO2RR as Catalyst-Agent reported (CO* -0.74, H* +0.38)", res["Pb3Y"]["pass"] == "True")
check("Tl3La(111) pristine fails on H* too low (+0.24 < +0.33)", res["Tl3La"]["pass"] == "False" and "E_H" in res["Tl3La"]["reasons"])
check("CO* of -1.10 fails as binding too strongly", "binds too strongly" in res["X3Y"]["reasons"])
check("a missing descriptor fails instead of passing", res["Z"]["pass"] == "False" and "missing" in res["Z"]["reasons"])
check("summary counts one passing material and lists Tl3La as a near miss", o["materials_with_a_passing_facet"] == ["Pb3Y"] and o["near_misses"][0]["material"] == "Tl3La")
check("an override widens the H* window so Tl3La passes", "Tl3La" in S.screen(p, "CO2RR", ["E_H=0.2:"])["materials_with_a_passing_facet"])

# Tl3La after +5% compressive strain (Catalyst-Agent run 1): passes
check("Tl3La run 1 (+5% compressive) passes with H* +0.33", S.judge("CO2RR", {"E_CO": -0.619, "E_H": 0.3315, "formation_energy_eV_atom": -0.347}, S.windows("CO2RR"))["pass"])
check("ORR: SrTiO3(001) E_OH 1.06 is in the 0.9-1.1 window; ZrO2(001) -7.88 is not", S.judge("ORR", {"E_OH": 1.0608}, S.windows("ORR"))["pass"] and not S.judge("ORR", {"E_OH": -7.8835}, S.windows("ORR"))["pass"])
n = S.judge("NRR", {"E_N": -0.54, "E_N2": -0.65}, S.windows("NRR"))
check("NRR: CoNi(111) delta = E_N - E_N2 = +0.11 passes the delta rule", n["pass"] and abs(n["delta_N_minus_N2"] - 0.11) < 1e-6)
check("NRR without an E_N window says so", "E_N" in n["unwindowed"])
check("NRR with an explicit E_N window rejects -1.5", not S.judge("NRR", {"E_N": -1.5, "E_N2": -0.65}, S.windows("NRR", ["E_N=-0.8:-0.4"]))["pass"])
check("unknown reaction and malformed override raise", raises(S.windows, "OER") and raises(S.windows, "ORR", ["E_OH0.9"]))

# ORR thermodynamics (computational hydrogen electrode)
r = S.orr(0.8)
check("Pt-like dG_OH 0.8 eV: U_L 0.80 V, overpotential 0.43 V, *OH removal limits", abs(r["limiting_potential_V"] - 0.80) < 1e-6 and abs(r["overpotential_V"] - 0.43) < 1e-6 and r["potential_determining_step"] == "*OH -> H2O")
check("weak binder dG_OH 1.2: *OOH formation limits (U_L 0.52 V)", S.orr(1.2)["potential_determining_step"] == "O2 -> *OOH" and abs(S.orr(1.2)["limiting_potential_V"] - 0.52) < 1e-6)
check("volcano top at dG_OH = 0.86 eV, U_L 0.86 V", abs(S.orr(0.86)["limiting_potential_V"] - 0.86) < 1e-6)
check("step free energies sum to -4.92 eV at 0 V", abs(sum(S.orr(0.7, 1.9, 3.8)["step_dG_eV_at_0V"].values()) + 4.92) < 1e-6)
check("--from-electronic adds +0.35 eV to OH", abs(S.orr(0.5, from_electronic=True)["dG_OH"] - 0.85) < 1e-9)
check("HER: E_H -0.25 -> dG_H -0.01 eV, thermoneutral", abs(S.her(-0.25)["dG_H"] + 0.01) < 1e-9 and S.her(-0.25)["side"] == "thermoneutral")
check("HER: dG_H -0.5 binds too strongly", "too strongly" in S.her(g_h=-0.5)["side"])

s = S.suggest("ORR", {"E_OH": 1.25})
check("ORR E_OH 1.25: strengthen binding by 0.15 eV with tensile strain", s["advice"][0]["move"] == "strengthen binding" and abs(s["advice"][0]["by_eV"] - 0.15) < 1e-6 and "tensile" in s["advice"][0]["try"])
s = S.suggest("CO2RR", {"E_CO": -0.9, "E_H": 0.1, "formation_energy_eV_atom": -0.3})
check("CO2RR with both CO* and H* too strong: weaken binding, no conflict", {a["move"] for a in s["advice"]} == {"weaken binding"} and not s["conflict"])

log = os.path.join(d, "trials.jsonl")
S.trial(log, "CO2RR", "Tl3La", "111", 0, "", {"E_CO": -0.613, "E_H": 0.2369, "formation_energy_eV_atom": -0.347})
t = S.trial(log, "CO2RR", "Tl3La", "111", 1, "+5% compressive", {"E_CO": -0.619, "E_H": 0.3315, "formation_energy_eV_atom": -0.347})
check("trial log: second run passes, first pass at run 1", t["pass"] and t["runs_for_this_surface"] == 2 and t["first_pass_run"] == 1)

try:
    import ase, warnings  # noqa
    warnings.filterwarnings("ignore")
    from ase.build import fcc111
    from ase.io import write
    slab = fcc111("Pt", (2, 2, 3), vacuum=8.0); sp = os.path.join(d, "pt.cif"); write(sp, slab)
    m = S.modify(sp, 0.02, "Pt:Ni", os.path.join(d, "mod.cif"))
    from ase.io import read
    b = read(os.path.join(d, "mod.cif"))
    check("modify: 2% compressive shrinks a by 2% and one top-layer Pt becomes Ni", abs(b.cell.lengths()[0] / slab.cell.lengths()[0] - 0.98) < 1e-6 and b.get_chemical_symbols().count("Ni") == 1 and m["strain"]["type"] == "compressive")
    check("modify: dopant sits in the top layer", abs(m["dope"]["height_A"] - read(sp).positions[:, 2].max()) < 1e-3)
    check("modify: strain above 10% is refused", raises(S.modify, sp, 0.2, None, None))
except ImportError:
    print("SKIP modify checks: ase is not installed")
print(f"\n{ok} checks passed")
