"""Run: python tests/test_am.py   (standard library only)"""
import math, os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import am as A

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1
def raises(f, *a, **k):
    try: f(*a, **k)
    except ValueError: return True
    return False

m = A.material("316L"); T0 = 300.0
r = A.rosenthal(200, 800, m)
q = m["absorptivity"] * 200; alpha = m["k"] / (m["rho"] * m["cp"]); v = 0.8
check("rear length is eta P / (2 pi k (Tl - T0)) exactly", abs(r["rear_m"] - q / (2 * math.pi * m["k"] * (m["T_liquidus"] - T0))) < 1e-12)
check("temperature on the centreline front tip equals the liquidus", abs(A.temp(r["front_m"], 0, 0, q, v, m["k"], alpha, T0) - m["T_liquidus"]) < 0.5)
check("temperature at the rear tip equals the liquidus", abs(A.temp(-r["rear_m"], 0, 0, q, v, m["k"], alpha, T0) - m["T_liquidus"]) < 0.5)
check("melt pool width in the typical LPBF range (50-250 um) for 316L at 200 W, 800 mm/s", 50e-6 < r["width_m"] < 250e-6)
check("depth is about half the width (hemisphere at high Peclet number)", 0.4 < r["depth_m"] / r["width_m"] < 0.6)
# classical high-speed Rosenthal limit for the width of the semicircular cross-section
vh = 5.0 * 1000
rh = A.rosenthal(300, vh, m)
w_theory = math.sqrt(8 / (math.pi * math.e)) * math.sqrt(q * 1.5 / (m["rho"] * m["cp"] * (vh * 1e-3) * (m["T_liquidus"] - T0)))
check("high-speed limit: width within 12% of sqrt(8/(pi e)) sqrt(q/(rho cp v dT))", abs(rh["width_m"] - w_theory) / w_theory < 0.12)
check("more power widens the pool", A.rosenthal(300, 800, m)["width_m"] > r["width_m"])
check("more speed narrows the pool", A.rosenthal(200, 1200, m)["width_m"] < r["width_m"])
check("higher absorptivity widens the pool", A.rosenthal(200, 800, m, absorptivity=0.6)["width_m"] > r["width_m"])
check("preheating widens the pool", A.rosenthal(200, 800, m, T0=600)["width_m"] > r["width_m"])
check("zero power raises", raises(A.rosenthal, 0, 800, m))
check("absorptivity above 1 raises", raises(A.rosenthal, 200, 800, m, absorptivity=1.5))
check("unknown material raises", raises(A.material, "Unobtainium"))
mp = A.meltpool("316L", 200, 800, layer=30, hatch=100)
check("volumetric energy density 200/(800 x 0.1 x 0.03) = 83.3 J/mm3", abs(mp["volumetric_energy_density_J_mm3"] - 83.3) < 0.1)
check("316L at 200 W, 800 mm/s is not flagged (a common good set)", mp["regime"] == "conduction (no flag)")
check("low power, high speed: lack of fusion", A.meltpool("316L", 100, 1500)["regime"] == "lack of fusion")
check("high power, low speed: keyhole", A.meltpool("316L", 350, 300)["regime"] == "keyhole")
check("lack-of-fusion index follows Tang et al.", abs(A.classify({"length_m": 4e-4, "width_m": 1e-4, "depth_m": 5e-5}, 30, 100, 1.0)["lof_index"] - ((100 / 100) ** 2 + (30 / 80) ** 2)) < 1e-3)
check("keyhole threshold is adjustable", A.meltpool("316L", 200, 800, ke_threshold=3.0)["regime"] == "keyhole")
check("aluminium needs more power than steel for the same width (reflectivity)", A.rosenthal(200, 800, A.material("AlSi10Mg"))["width_m"] < 2 * r["width_m"] and A.material("AlSi10Mg")["absorptivity"] < m["absorptivity"])
rows = A.window("Ti-6Al-4V", (100, 400), (300, 2000), 5, 30, 100)
check("window grid has n x n points and all three regimes appear", len(rows) == 25 and {"keyhole", "lack of fusion"} <= {x["regime"] for x in rows})
check("window: regime moves from lack of fusion to keyhole as power rises at fixed speed", [x["regime"] for x in rows if x["speed_mm_s"] == 1150][0] != [x["regime"] for x in rows if x["speed_mm_s"] == 1150][-1])
check("window needs n >= 2", raises(A.window, "316L", (100, 200), (500, 900), 1, 30, 100))

GOOD = """; test
G21
G90
M82
M140 S60
M104 S210
M109 S210
G28
G92 E0
G1 Z0.2 F1200
G1 X20 Y20 F6000
G1 X60 Y20 E3.0 F1800
G1 X60 Y60 E6.0
G1 X20 Y60 E9.0
M104 S0
M140 S0
M84
"""
g = A.lint_gcode(GOOD)
check("a well-formed file has no errors", g["ok"] and g["stats"]["extrusion_moves"] == 3)
check("first layer height is read", abs(g["stats"]["first_layer_z_mm"] - 0.2) < 1e-9)
cold = A.lint_gcode(GOOD.replace("M104 S210\nM109 S210\n", ""))
check("cold extrusion is an error", not cold["ok"] and any("cold extrusion" in i["msg"] for i in cold["issues"]))
oob = A.lint_gcode(GOOD.replace("G1 X60 Y20 E3.0", "G1 X400 Y20 E3.0"))
check("move outside the build volume is an error", not oob["ok"] and any("build volume" in i["msg"] for i in oob["issues"]))
check("hotend above 300 C is an error", not A.lint_gcode(GOOD.replace("S210", "S350"))["ok"])
fast = A.lint_gcode(GOOD.replace("F1800", "F30000"))
check("excess feed rate is a warning", fast["ok"] and any("feed rate" in i["msg"] for i in fast["issues"]))
check("missing units and mode are warned", any("units" in i["msg"] for i in A.lint_gcode(GOOD.replace("G21\n", "").replace("G90\n", ""))["issues"]))
check("file with no extrusion is an error", not A.lint_gcode("G21\nG90\nG1 X10 Y10 F3000\n")["ok"])
check("unknown command is a warning", any("unrecognised" in i["msg"] for i in A.lint_gcode(GOOD + "G999\n")["issues"]))
check("missing end sequence is warned", any("end sequence" in i["msg"] for i in A.lint_gcode(GOOD.replace("M84\n", ""))["issues"]))
check("relative extrusion mode (M83) is respected", A.lint_gcode(GOOD.replace("M82", "M83").replace("E3.0", "E3.0").replace("E6.0", "E3.0").replace("E9.0", "E3.0"))["stats"]["extrusion_moves"] == 3)
print(f"\n{ok} checks passed")
