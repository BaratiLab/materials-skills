"""Run every skill's tests plus the CLI smoke test. Run: python tests/run_all.py   (exit 1 on any failure)"""
import glob, os, subprocess, sys
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
bad = 0
for t in sorted(glob.glob(os.path.join(root, "skills", "*", "tests", "test_*.py"))) + sorted(glob.glob(os.path.join(root, "tests", "test_*.py"))) + [os.path.join(root, "tests", "smoke_cli.py")]:
    r = subprocess.run([sys.executable, t], capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or [r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ""])[-1]
    print(("ok   " if r.returncode == 0 else "FAIL ") + os.path.relpath(t, root) + "  " + last)
    bad += r.returncode != 0
print("\nall passed" if not bad else f"\n{bad} FAILED"); sys.exit(1 if bad else 0)
