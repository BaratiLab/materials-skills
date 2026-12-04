# Tutorial: IonNet (ions in charged nanochannels)

**Skill:** [`ion-nanoconfinement`](https://github.com/BaratiLab/materials-skills/tree/main/skills/ion-nanoconfinement) · **Source:**
- Zhonglin Cao, Yuyang Wang, Cooper Lorsung, Amir Barati Farimani, *Neural Network Predicts Ion Concentration Profiles under Nanoconfinement*, arXiv 2023, [arXiv:2304.04896](https://arxiv.org/abs/2304.04896)

IonNet replaces MD for ion profiles in nanochannels. Before trusting either, compare with continuum theory and measure profiles the same way. The MD positions below are **synthetic** (contact peaks 4 A from each wall of a 3 nm channel).

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && npx skills add ./ --skill ion-nanoconfinement
pip install numpy
cd skills/ion-nanoconfinement
cp -r ../../docs/tutorials/data/ion-nanoconfinement/. .    # the tutorial's input files
```
Inputs used below (`ions.csv`) are in [`docs/tutorials/data/ion-nanoconfinement/`](data/ion-nanoconfinement/).

## 1. Scales
```bash
python scripts/ions.py debye --conc 0.5
```
```
{
 "debye_length_nm": 0.42994,
 "conc_M": 0.5,
 "valence": 1,
 "eps_r": 78.4,
 "T_K": 298.15,
 "bjerrum_length_nm": 0.7149
}
```

## 2. Poisson-Boltzmann reference
```bash
python scripts/ions.py pb --conc 0.5 --sigma -0.05 --width 3 --out pb.csv
```
```
{
 "debye_length_nm": 0.4299,
 "wall_potential_mV": -29.388,
 "midplane_potential_mV": -1.744,
 "gouy_chapman_single_wall_mV": -29.346,
 "electroneutrality_residual": 0.0,
 "overlapping_double_layers": false,
 "out": "pb.csv"
}
```

## 3. Profile from MD positions
```bash
python scripts/ions.py profile ions.csv --z z_A --width 30 --area 900 --frames 1000 --bin 0.2 --out prof.csv
```
```
{
 "bins": 150,
 "bin_A": 0.2,
 "mean_conc_M": 3.44408,
 "ions_per_frame": 56.0,
 "first_peak_from_wall_A": 4.1,
 "peak_over_mean": 6.37,
 "depleted_within_A": 3.1,
 "note": "IonNet models the profile as a probability distribution over bins; keep the bin width fixed when comparing",
 "out": "prof.csv"
}
```
