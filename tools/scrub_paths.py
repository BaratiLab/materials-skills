#!/usr/bin/env python3
"""Strip a run's working-directory prefix from recorded results, so a committed result never names a machine path.

    python tools/scrub_paths.py docs/results /path/to/workdir     # '<workdir>/' becomes '' in every text file under docs/results
"""
import os, sys


def main(out, work):
    work = os.path.abspath(work)
    prefixes = {work, os.path.realpath(work), "/private" + work}
    prefixes = sorted({p.rstrip("/") + "/" for p in prefixes}, key=len, reverse=True)
    changed = 0
    for root, _, files in os.walk(out):
        for f in files:
            if not f.endswith((".json", ".csv", ".txt", ".md")): continue
            p = os.path.join(root, f)
            try: s = open(p).read()
            except UnicodeDecodeError: continue
            new = s
            for pre in prefixes: new = new.replace(pre, "")
            if new != s: open(p, "w").write(new); changed += 1
    print(f"scrub_paths: {changed} files cleaned")


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit("usage: scrub_paths.py RESULTS_DIR WORKDIR")
    main(*sys.argv[1:])
