#!/usr/bin/env python3
"""LAMMPS runs whose outputs the MD-analysis skills read. Needs `pip install lammps mpich`. Every file written here is the raw output of a real LAMMPS run;
nothing is edited afterwards.

  python experiments/lammps_runs.py gk OUTDIR [SEED]               Green-Kubo heat-flux series for solid fcc argon (Lennard-Jones, 60 K, NVE)
  python experiments/lammps_runs.py nemd OUTDIR LX            Mueller-Plathe NEMD of fcc argon: temperature profile and the heat power, for a box LX unit cells long
  python experiments/lammps_runs.py polymer OUTDIR [SEED]         Kremer-Grest bead-spring melt (30 chains of 50 beads): density series at T* = 1.0 and a stepwise NPT cooling scan
  python experiments/lammps_runs.py cutoff OUT.csv            static energy per atom of fcc argon against the Lennard-Jones cutoff, 4 to 12 A (a convergence series)
  python experiments/lammps_runs.py water-npt OUTDIR          512 SPC/E water at 298.15 K and 1 bar: volume series (npt.csv), then an NVT run for the oxygen MSD (msd.csv)
  python experiments/lammps_runs.py water-eos OUTDIR T        512 SPC/E water at T kelvin and 1 bar: mean volume (eos_T.csv row)
"""
import csv, math, os, sys
import lammps
import numpy as np

EPS, SIG, MASS, RC = 0.0103, 3.405, 39.948, 8.5   # argon, metal units (eV, A, g/mol)
A0 = 5.30                                          # fcc lattice constant near 60 K, A


def new():
    return lammps.lammps(cmdargs=["-log", "none", "-screen", "none"])


def setup(L, nx, ny, nz, seed=12345, temp=60.0):
    L.commands_string(f"""
units metal
boundary p p p
atom_style atomic
lattice fcc {A0}
region box block 0 {nx} 0 {ny} 0 {nz}
create_box 1 box
create_atoms 1 box
mass 1 {MASS}
pair_style lj/cut {RC}
pair_coeff 1 1 {EPS} {SIG}
neighbor 2.0 bin
velocity all create {temp} {seed} dist gaussian
timestep 0.004
""")


def gk(out, seed=12345):
    os.makedirs(out, exist_ok=True)
    L = new(); setup(L, 6, 6, 6, seed=seed)
    L.commands_string("""
fix 1 all nvt temp 60 60 0.4
run 5000
unfix 1
""")
    # settle the volume at zero pressure first, then freeze the cell
    L.commands_string("""
fix 1 all npt temp 60 60 0.4 iso 0 0 4.0
run 10000
unfix 1
fix 1 all nve
reset_timestep 0
compute ke all ke/atom
compute pe all pe/atom
compute st all stress/atom NULL virial
compute flux all heat/flux ke pe st
thermo 5000
thermo_style custom step temp press vol
run 0
""")
    vol = L.get_thermo("vol")
    L.commands_string(f"""
fix 2 all ave/time 5 1 5 c_flux[1] c_flux[2] c_flux[3] file {out}/flux_raw.dat
run 400000
""")
    # LAMMPS writes comment lines; keep the three columns as Jx,Jy,Jz (eV A / ps, not divided by volume)
    rows = [l.split() for l in open(f"{out}/flux_raw.dat") if not l.startswith("#")]
    with open(f"{out}/flux.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Jx", "Jy", "Jz"])
        for r in rows: w.writerow(r[1:4])
    os.remove(f"{out}/flux_raw.dat")
    open(f"{out}/run.txt", "w").write(f"volume_A3 {vol:.3f}\ntemperature_K {L.get_thermo('temp'):.3f}\nsample_interval_ps {5 * 0.004:.3f}\nsamples {len(rows)}\n")


def nemd(out, lx):
    os.makedirs(out, exist_ok=True)
    L = new(); setup(L, lx, 4, 4)
    L.commands_string("""
fix 1 all nvt temp 60 60 0.4
run 5000
unfix 1
fix 1 all nve
""")
    slabs = 20 if lx >= 20 else 10          # swap slabs: even number, one hot (middle) and one cold (edge) slab
    L.commands_string(f"""
compute ctemp all chunk/atom bin/1d x lower {A0 / 2} units box
fix mp all thermal/conductivity 25 x {slabs}
fix prof all ave/chunk 10 2000 20000 ctemp temp file {out}/profile_raw.dat
thermo 5000
thermo_style custom step temp f_mp
run 20000
""")
    swapped0 = L.extract_fix("mp", 0, 0)
    L.command("run 20000")
    swapped1 = L.extract_fix("mp", 0, 0)
    ly = L.extract_global("boxyhi") - L.extract_global("boxylo"); lz = L.extract_global("boxzhi") - L.extract_global("boxzlo")
    t_run = 20000 * 0.004
    blocks, cur = [], None
    for line in open(f"{out}/profile_raw.dat"):
        if line.startswith("#"): continue
        p = line.split()
        if len(p) == 3: cur = []; blocks.append(cur)
        elif len(p) >= 4: cur.append((float(p[1]), float(p[3])))   # chunk coordinate (A), temperature (K)
    with open(f"{out}/profile.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["x_A", "T_K"]); w.writerows(blocks[-1])
    os.remove(f"{out}/profile_raw.dat")
    open(f"{out}/run.txt", "w").write(f"length_A {lx * A0:.3f}\narea_A2 {ly * lz:.3f}\nswap_energy_eV {swapped1 - swapped0:.6f}\nwindow_ps {t_run:.1f}\npower_eV_ps {(swapped1 - swapped0) / t_run:.6f}\n")


def polymer(out, seed=3, nchain=30, nbead=50, rho0=0.85):
    """Kremer-Grest melt in LJ units (FENE bonds, LJ cutoff 2.5, P* = 0.5). Writes thermo.csv (density every 0.5 tau at T* = 1.0) and cooling.csv (mean density per temperature)."""
    os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng(seed); n = nchain * nbead; box = (n / rho0) ** (1 / 3)
    atoms, bonds = [], []
    for c in range(nchain):
        p = rng.uniform(0, box, 3)
        for b in range(nbead):
            w = np.mod(p, box); img = np.floor(p / box).astype(int)
            atoms.append(f"{len(atoms) + 1} {c + 1} 1 {w[0]:.4f} {w[1]:.4f} {w[2]:.4f} {img[0]} {img[1]} {img[2]}")
            if b: bonds.append((len(atoms) - 1, len(atoms)))
            v = rng.normal(size=3); p = p + 0.97 * v / np.linalg.norm(v)
    txt = ["Kremer-Grest", "", f"{n} atoms", f"{len(bonds)} bonds", "1 atom types", "1 bond types", "", f"0 {box} xlo xhi", f"0 {box} ylo yhi", f"0 {box} zlo zhi", "", "Masses", "", "1 1.0", "", "Atoms", ""] + atoms
    txt += ["", "Bonds", ""] + [f"{i + 1} 1 {a} {b}" for i, (a, b) in enumerate(bonds)]
    open(f"{out}/chains.data", "w").write("\n".join(txt) + "\n")
    L = new()
    L.commands_string(f"""
units lj
atom_style bond
boundary p p p
read_data {out}/chains.data
bond_style fene
bond_coeff 1 30.0 1.5 1.0 1.0
special_bonds fene
pair_style soft 1.12246
pair_coeff 1 1 0.0
velocity all create 1.0 {seed} dist gaussian
timestep 0.005
fix 1 all nve/limit 0.05
fix 2 all langevin 1.0 1.0 1.0 {seed}
variable pre equal ramp(0.0,60.0)
fix 3 all adapt 1 pair soft a 1 1 v_pre
run 20000
unfix 3
pair_style lj/cut 1.12246
pair_coeff 1 1 1.0 1.0 1.12246
pair_modify shift yes
run 10000
unfix 1
unfix 2
pair_style lj/cut 2.5
pair_coeff 1 1 1.0 1.0 2.5
fix 1 all npt temp 1.0 1.0 1.0 iso 0.5 0.5 5.0
thermo_style custom step temp press density
""")
    rows = []
    for _ in range(400):                       # 200 tau at T* = 1.0, density every 0.5 tau
        L.command("run 100"); rows.append(L.get_thermo("density"))
    open(f"{out}/thermo.csv", "w").write("step,density\n" + "\n".join(f"{i},{d:.5f}" for i, d in enumerate(rows)) + "\n")
    cool = []
    for T in np.arange(1.2, 0.149, -0.025):     # 30000 steps (150 tau) per temperature, density averaged over the second half
        L.command("unfix 1"); L.command(f"fix 1 all npt temp {T:.3f} {T:.3f} 1.0 iso 0.5 0.5 5.0")
        L.command("run 15000"); d = []
        for _ in range(150): L.command("run 100"); d.append(L.get_thermo("density"))
        cool.append((T, float(np.mean(d))))
    open(f"{out}/cooling.csv", "w").write("T,density\n" + "\n".join(f"{T:.2f},{d:.5f}" for T, d in cool) + "\n")
    open(f"{out}/run.txt", "w").write(f"chains {nchain}\nbeads_per_chain {nbead}\npressure 0.5\ncooling_rate_per_tau {0.025 / 150:.6f}\nseed {seed}\n")


def cutoff(out):
    rows = []
    for rc in range(4, 13):
        L = new()
        L.commands_string(f"""
units metal
boundary p p p
lattice fcc {A0}
region box block 0 6 0 6 0 6
create_box 1 box
create_atoms 1 box
mass 1 {MASS}
pair_style lj/cut {rc}
pair_coeff 1 1 {EPS} {SIG}
thermo_style custom step pe
run 0
""")
        rows.append((rc, L.get_thermo("pe") / L.get_natoms()))
    open(out, "w").write("cutoff_A,energy_per_atom_eV\n" + "\n".join(f"{rc},{e:.6f}" for rc, e in rows) + "\n")


NW = 8   # 8^3 = 512 water molecules


def water_box(L, n=6, a=3.1, seed=1):
    """SPC/E: n^3 molecules on a cubic lattice with random orientations, rigid geometry (O-H 1.0 A, 109.47 deg), SHAKE, PPPM."""
    rng = np.random.default_rng(seed); box = n * a
    th = math.radians(109.47); h = np.array([[1.0, 0, 0], [math.cos(th), math.sin(th), 0]])
    atoms, bonds, angles = [], [], []
    for m, (i, j, k) in enumerate((i, j, k) for i in range(n) for j in range(n) for k in range(n)):
        q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        if np.linalg.det(q) < 0: q[:, 0] *= -1
        c = np.array([i + .5, j + .5, k + .5]) * a
        first = len(atoms) + 1
        for t, ch, p in ((1, -0.8476, c), (2, 0.4238, c + q @ h[0]), (2, 0.4238, c + q @ h[1])):
            atoms.append(f"{len(atoms) + 1} {m + 1} {t} {ch} {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}")
        bonds += [(first, first + 1), (first, first + 2)]; angles.append((first + 1, first, first + 2))
    txt = [f"SPC/E", "", f"{len(atoms)} atoms", f"{len(bonds)} bonds", f"{len(angles)} angles", "2 atom types", "1 bond types", "1 angle types", "",
           f"0 {box} xlo xhi", f"0 {box} ylo yhi", f"0 {box} zlo zhi", "", "Masses", "", "1 15.9994", "2 1.008", "", "Atoms", ""] + atoms
    txt += ["", "Bonds", ""] + [f"{i + 1} 1 {a_} {b_}" for i, (a_, b_) in enumerate(bonds)]
    txt += ["", "Angles", ""] + [f"{i + 1} 1 {a_} {b_} {c_}" for i, (a_, b_, c_) in enumerate(angles)]
    return "\n".join(txt) + "\n"


def water_setup(out, temp, seed):
    os.makedirs(out, exist_ok=True)
    open(f"{out}/water.data", "w").write(water_box(None, n=NW))
    L = new()
    L.commands_string(f"""
units real
atom_style full
boundary p p p
read_data {out}/water.data
pair_style lj/cut/coul/long 9.0
pair_coeff 1 1 0.1553 3.166
pair_coeff 2 2 0.0 0.0
pair_modify tail yes
kspace_style pppm 1e-5
bond_style harmonic
angle_style harmonic
bond_coeff 1 450 1.0
angle_coeff 1 55 109.47
special_bonds lj/coul 0.0 0.0 0.0
fix sh all shake 0.0001 20 0 b 1 a 1
minimize 1e-4 1e-4 100 1000
velocity all create {temp} {seed}
timestep 1.0
reset_timestep 0
thermo_style custom step temp press vol density pe
""")
    return L


def npt_fix(L, temp, name="t"):
    L.command(f"fix {name} all npt temp {temp} {temp} 100 iso 1 1 1000")


def water_npt(out):
    L = water_setup(out, 298.15, 1234)
    npt_fix(L, 298.15); L.command("run 100000")                       # 100 ps equilibration
    vols = []
    for _ in range(4000):                                              # 400 ps, volume every 0.1 ps
        L.command("run 100"); vols.append(L.get_thermo("vol"))
    with open(f"{out}/npt.csv", "w") as f:
        f.write("vol\n"); f.write("\n".join(f"{v:.4f}" for v in vols) + "\n")
    # NVT in the final box: oxygen positions every 0.5 ps, MSD averaged over many time origins
    L.command("unfix t"); L.command("fix t all nvt temp 298.15 298.15 100")
    L.command(f"dump d all custom 500 {out}/o.dump id type xu yu zu"); L.command("dump_modify d sort id")
    L.command("run 200000"); L.command("undump d")
    frames, cur = [], None
    for line in open(f"{out}/o.dump"):
        if line.startswith("ITEM: TIMESTEP"): cur = []; frames.append(cur); continue
        p = line.split()
        if len(p) == 5 and p[1] == "1": cur.append([float(p[2]), float(p[3]), float(p[4])])
    x = np.array(frames); n = len(x)
    with open(f"{out}/msd.csv", "w") as f:
        f.write("t_ps,msd_A2\n")
        for lag in range(0, 201):                                      # up to 100 ps
            d = x[lag:] - x[:n - lag]
            f.write(f"{lag * 0.5:.1f},{(d ** 2).sum(-1).mean():.4f}\n")
    box = L.extract_global("boxxhi") - L.extract_global("boxxlo")
    open(f"{out}/run.txt", "w").write(f"box_A {box:.4f}\nmolecules {NW ** 3}\nnpt_ps 400\nnvt_ps 200\n")
    os.remove(f"{out}/o.dump")


def water_eos(out, temp):
    L = water_setup(out, temp, 1234 + int(temp))
    npt_fix(L, temp); L.command("run 100000")
    vols = []
    for _ in range(1500):
        L.command("run 100"); vols.append(L.get_thermo("vol"))
    open(f"{out}/eos_{temp}.csv", "w").write(f"{temp},{np.mean(vols):.4f}\n")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "gk": gk(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12345)
    elif cmd == "nemd": nemd(sys.argv[2], int(sys.argv[3]))
    elif cmd == "cutoff": cutoff(sys.argv[2])
    elif cmd == "polymer": polymer(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    elif cmd == "water-npt": water_npt(sys.argv[2])
    elif cmd == "water-eos": water_eos(sys.argv[2], float(sys.argv[3]))
    else: sys.exit(__doc__)
