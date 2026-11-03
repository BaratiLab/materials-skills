"""Run: python tests/test_alloy.py   (standard library only)"""
import csv, json, math, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import alloy as A

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

c = A.parse("CoCrFeMnNi")
check("equimolar parse gives 0.2 each", all(abs(v - 0.2) < 1e-12 for v in c.values()) and len(c) == 5)
check("fractions are normalised", abs(sum(A.parse("Al0.5CoCrFeNi").values()) - 1) < 1e-12 and abs(A.parse("Al0.5CoCrFeNi")["Al"] - 0.5 / 4.5) < 1e-12)
check("unknown element raises", raises(A.parse, "CoXxFe"))
check("junk raises", raises(A.parse, "co-cr"))
d = A.descriptors(c)
check("Cantor alloy: VEC = (9+6+8+7+10)/5 = 8.0", d["vec"] == 8.0)
check("Cantor alloy: ideal mixing entropy ln5 = 1.609 R", abs(d["dS_mix_R"] - math.log(5)) < 1e-3)
check("Cantor alloy: 13.38 J/mol/K", abs(d["dS_mix_J_mol_K"] - 13.38) < 0.01)
check("Cantor alloy: size mismatch about 1% (literature 1.1-1.2%)", 0.9 < d["delta_pct"] < 1.4)
check("Cantor alloy is predicted fcc by the VEC rule (it is single-phase fcc)", d["rules"]["vec_phase_hint"] == "fcc")
check("Cantor alloy: density about 8.0 g/cm3", 7.9 < d["density_g_cm3"] < 8.2)
check("Cantor alloy is high-entropy", d["rules"]["entropy_class"] == "high")
a = A.descriptors(A.parse("AlCoCrFeNi"))
check("AlCoCrFeNi: VEC 7.2 -> mixed fcc+bcc range (the alloy is bcc/B2 + fcc)", abs(a["vec"] - 7.2) < 1e-9 and a["rules"]["vec_phase_hint"] == "fcc+bcc mixture")
check("AlCoCrFeNi: large Al mismatch (5-6%)", 5.0 < a["delta_pct"] < 6.0)
check("NbMoTaW is bcc by the VEC rule (VEC 5.5)", A.descriptors(A.parse("NbMoTaW"))["rules"]["vec_phase_hint"] == "bcc")
check("TiZrNbHfTa is bcc (VEC 4.4)", A.descriptors(A.parse("TiZrNbHfTa"))["rules"]["vec_phase_hint"] == "bcc")
check("a binary has lower entropy than a quinary", A.descriptors(A.parse("FeNi"))["dS_mix_R"] < d["dS_mix_R"] and abs(A.descriptors(A.parse("FeNi"))["dS_mix_R"] - math.log(2)) < 1e-3)
check("single-element alloy has zero mismatch and entropy", A.descriptors({"Fe": 1.0})["delta_pct"] == 0 and A.descriptors({"Fe": 1.0})["dS_mix_R"] == 0)
check("huge size mismatch is flagged (Fe + Cs)", not A.descriptors(A.parse("FeCs"))["rules"]["size_mismatch_ok"])
pairs = {"Fe-Ni": -2.0}
p = A.descriptors(A.parse("FeNi"), pairs)
check("pair enthalpy: dH = 4 H c_i c_j = H for an equiatomic binary", abs(p["dH_mix_kJ_mol"] + 2.0) < 1e-9)
check("Omega = Tm dS / |dH|", abs(p["omega"] - p["Tm_mix_K"] * A.R_GAS * math.log(2) / 2000) < 0.01)
check("Omega rule uses 1.1", p["rules"]["omega_ok"] is True and A.descriptors(A.parse("FeNi"), {"Fe-Ni": -200.0})["rules"]["omega_ok"] is False)
check("missing pair enthalpy raises", raises(A.descriptors, A.parse("FeNiCo"), {"Fe-Ni": -2.0}))
check("pair order does not matter", A.descriptors(A.parse("FeNi"), {"Ni-Fe": -2.0})["dH_mix_kJ_mol"] == -2.0)
rows = A.enumerate_alloys(["Co", "Cr", "Fe", "Mn", "Ni", "Al"], [4, 5], require=["Fe"], rule="fcc", top=50)
names = {r["composition"] for r in rows}
check("enumerate finds the Cantor alloy under the fcc rule", "CoCrFeMnNi" in names)
check("enumerate respects --require", all("Fe" in r["composition"] for r in rows))
check("fcc rule removes the Al-rich bcc-leaning alloys", "AlCoCrFeNi" not in names)
check("enumerate is sorted by size mismatch (acceptable ones first)", [(not r["size_mismatch_ok"], r["delta_pct"]) for r in rows] == sorted((not r["size_mismatch_ok"], r["delta_pct"]) for r in rows))
check("enumerate size out of range raises", raises(A.enumerate_alloys, ["Fe", "Ni"], [5]))
check("enumerate unknown element raises", raises(A.enumerate_alloys, ["Fe", "Zz"], [2]))
tmp = tempfile.mkdtemp(); bad = os.path.join(tmp, "p.json"); json.dump([1, 2], open(bad, "w"))
check("pairs file must be a JSON object", raises(A.load_pairs, bad))
print(f"\n{ok} checks passed")
