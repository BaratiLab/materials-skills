#!/usr/bin/env python3
"""Keep three snapshots (early, middle, last) of a phase-field run as float16 for the figures: python tools/export_field.py run.npz out.npz"""
import sys
import numpy as np
d = np.load(sys.argv[1], allow_pickle=False); f, t = d["frames"], d["times"]; idx = [len(f) // 20, len(f) // 4, len(f) - 1]
np.savez_compressed(sys.argv[2], frames=f[idx].astype(np.float16), times=t[idx])
