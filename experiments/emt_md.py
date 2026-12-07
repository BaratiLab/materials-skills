#!/usr/bin/env python3
"""Short ASE molecular dynamics with the EMT potential, as input for mlff-md-stability. Needs ase.

  python experiments/emt_md.py traj OUT.npz --T 300 --steps 4000      Langevin NVT of a 4x4x4 fcc Cu cell (256 atoms); positions every 40 steps
  python experiments/emt_md.py nve OUT.csv --T 300 --steps 4000       NVE after a 1 ps thermalisation; total energy every 10 steps (t_ps, etot_eV)
"""
import argparse
import numpy as np
from ase import units
from ase.build import bulk
from ase.calculators.emt import EMT
from ase.md.langevin import Langevin
from ase.md.velocitydistribution import MaxwellBoltzmannDistribution
from ase.md.verlet import VelocityVerlet

DT_FS = 2.0


def cell(T):
    a = bulk("Cu", "fcc", a=3.61, cubic=True).repeat((4, 4, 4)); a.calc = EMT()
    MaxwellBoltzmannDistribution(a, temperature_K=T, rng=np.random.default_rng(7))
    return a


def main():
    p = argparse.ArgumentParser(); p.add_argument("mode", choices=["traj", "nve"]); p.add_argument("out")
    p.add_argument("--T", type=float, default=300); p.add_argument("--steps", type=int, default=4000)
    a = p.parse_args(); at = cell(a.T)
    if a.mode == "traj":
        dyn = Langevin(at, DT_FS * units.fs, temperature_K=a.T, friction=0.01 / units.fs, rng=np.random.default_rng(7))
        frames = [at.get_positions().copy()]
        dyn.attach(lambda: frames.append(at.get_positions().copy()), interval=40); dyn.run(a.steps)
        np.savez(a.out, positions=np.array(frames), cell=np.array(at.cell), symbols=np.array(at.get_chemical_symbols()))
    else:
        Langevin(at, DT_FS * units.fs, temperature_K=a.T, friction=0.01 / units.fs, rng=np.random.default_rng(7)).run(500)
        dyn = VelocityVerlet(at, DT_FS * units.fs); rows = []
        dyn.attach(lambda: rows.append((len(rows) * 10 * DT_FS / 1000, at.get_total_energy())), interval=10); dyn.run(a.steps)
        open(a.out, "w").write("t_ps,etot_eV\n" + "\n".join(f"{t:.3f},{e:.6f}" for t, e in rows) + "\n")


main()
