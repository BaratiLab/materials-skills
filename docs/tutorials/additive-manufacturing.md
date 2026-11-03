# Tutorial: Agentic AM alloy evaluation and MeltpoolNet (process windows from power and speed)

**Skill:** [`additive-manufacturing`](https://github.com/BaratiLab/materials-skills/tree/main/skills/additive-manufacturing) · **Papers:**
- Peter Pak, Achuth Chandrasekhar, Amir Barati Farimani, *Agentic Additive Manufacturing Alloy Evaluation*, arXiv 2025, [arXiv:2510.02567](https://arxiv.org/abs/2510.02567)
- Parand Akbari, Francis Ogoke, Ning-Yu Kao, Kazem Meidani, Chun-Yu Yeh, William Lee, Amir Barati Farimani, *MeltpoolNet: Melt pool Characteristic Prediction in Metal Additive Manufacturing Using Machine Learning*, arXiv 2022, [arXiv:2201.11662](https://arxiv.org/abs/2201.11662)

Agentic additive-manufacturing alloy evaluation asks whether an alloy will print; MeltpoolNet predicts melt-pool geometry. This skill computes a Rosenthal melt pool, a keyhole number and a lack-of-fusion index from laser power, speed, layer and hatch, maps a power–speed window, and lints G-code. Material properties are rounded handbook values you can override.

## Use cases
- **Locating a process window** before a design of experiments.
- **Flagging keyhole and lack-of-fusion** settings for a new alloy.
- **G-code lint** against bed size and feed limits.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/additive-manufacturing ~/.claude/skills/   # or: npx skills add ./ --skill additive-manufacturing
# none: standard library only
cd skills/additive-manufacturing
```

## 1. Materials and where the numbers come from
The table lists density, specific heat, conductivity, liquidus and absorptivity.

```bash
python scripts/am.py materials
```
```
316L       rho=7900 cp=650 k=24.0 Tl=1700 eta=0.4  austenitic stainless steel
17-4PH     rho=7800 cp=600 k=25.0 Tl=1713 eta=0.4  precipitation-hardening stainless steel
Ti-6Al-4V  rho=4430 cp=750 k=18.0 Tl=1933 eta=0.35  titanium alloy
IN718      rho=8190 cp=650 k=22.0 Tl=1609 eta=0.4  nickel superalloy
IN625      rho=8440 cp=640 k=21.0 Tl=1623 eta=0.4  nickel superalloy
AlSi10Mg   rho=2670 cp=1000 k=140.0 Tl=870 eta=0.15  aluminium alloy (high reflectivity at 1 um)
Cu         rho=8960 cp=420 k=380.0 Tl=1358 eta=0.08  copper (very reflective at 1 um; green lasers absorb far better)
```

## 2. One setting
316L at 200 W and 800 mm/s: a conduction-mode melt pool, depth about 54 µm and width about 109 µm, no flag raised.

```bash
python scripts/am.py meltpool 316L --power 200 --speed 800 --layer 30 --hatch 100
```
```
{
 "material": "316L",
 "power_W": 200.0,
 "speed_mm_s": 800.0,
 "length_um": 396.8,
 "width_um": 108.9,
 "depth_um": 54.4,
 "volumetric_energy_density_J_mm3": 83.3,
 "keyhole_number": 5.18,
 "regime": "conduction (no flag)",
 "flags": [],
 "lof_index": 0.97
}
```

## 3. A window
49 settings. Conduction mode appears in 5, keyhole in 23 and lack of fusion in 21.

```bash
python scripts/am.py window 316L --power 100 400 --speed 400 1600 --n 7
```
```
316L  (rows: power W, columns: speed mm/s;  . conduction  K keyhole  L lack of fusion  - no melt)
            400     600     800    1000    1200    1400    1600
   100        L       L       L       L       L       L       L
   150        .       .       L       L       L       L       L
   200        K       .       .       L       L       L       L
   250        K       K       K       .       L       L       L
   300        K       K       K       K       K       L       L
   350        K       K       K       K       K       K       K
   400        K       K       K       K       K       K       K
{"points": 49, "by_regime": {"conduction (no flag)": 5, "keyhole": 23, "lack of fusion": 21}}
```

## What this does not show
- Rosenthal point source with constant properties; it overestimates width and depth near the source and ignores keyhole physics. Use it to locate a window, not to predict a build.
- No experimental melt pool was compared. The learned models of both papers are not included.

Run the skill's tests with `python skills/additive-manufacturing/tests/*.py`. [← Back to the skills](../index.md)
