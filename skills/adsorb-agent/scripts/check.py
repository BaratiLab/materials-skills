#!/usr/bin/env python3
"""Reports what Adsorb-Agent is still missing, and writes a config that uses local paths.

Calls no language model and runs no relaxation. Exit code 1 if anything is missing.
"""
import importlib
import os
import platform
import shutil
import sys
from pathlib import Path

BASE = Path(os.environ.get("MATERIALS_SKILLS_HOME", Path.home() / ".cache" / "materials-skills"))
SRC = BASE / "adsorb-agent"
WORK = BASE / "adsorb-agent-env" / "work"
PKLS = SRC / "fairchem-forked" / "src" / "fairchem" / "data" / "oc" / "databases" / "pkls"
MODULES = ["torch", "torch_geometric", "torch_scatter", "torch_sparse", "torch_cluster", "ase",
           "fairchem.core", "fairchem.data.oc", "langchain_openai", "langchain_anthropic",
           "langchain_deepseek", "yaml"]

missing = []


def report(ok, what, fix=""):
    print(("ok      " if ok else "MISSING ") + what + ("" if ok or not fix else f" -> {fix}"))
    if not ok:
        missing.append(what)


report(platform.system() == "Linux" and platform.machine() == "x86_64", "Linux x86_64", "use a Linux machine")
report((3, 9) <= sys.version_info[:2] <= (3, 12), f"Python {platform.python_version()}", "run env.sh")
for name in MODULES:
    try:
        importlib.import_module(name)
        report(True, f"import {name}")
    except Exception as e:  # a broken CUDA build raises OSError, not ImportError
        report(False, f"import {name}", f"{type(e).__name__}: {str(e)[:100]}")
try:
    import torch
    report(torch.cuda.is_available(), "CUDA GPU visible to torch", "needed for the relaxations")
except Exception:
    report(False, "CUDA GPU visible to torch", "torch did not import")
report(bool(os.environ.get("OPENAI_API_KEY")), "OPENAI_API_KEY", "the default config uses OpenAI")
for f in [SRC / "adsorb_agent.py", SRC / "reasoning" / "reasoning.txt", SRC / "reasoning" / "knowledge.txt",
          PKLS / "bulks.pkl", PKLS / "adsorbates.pkl"]:
    report(f.is_file(), str(f), "run setup.sh, then env.sh")

example = SRC / "config" / "example" / "NRR-1.yaml"
template = SRC / "config" / "adsorb_agent.yaml"
if example.is_file() and template.is_file():
    try:
        import yaml
        (WORK / "systems").mkdir(parents=True, exist_ok=True)
        shutil.copy(example, WORK / "systems" / example.name)
        config = yaml.safe_load(template.read_text())
        config["paths"] = {
            "question_path": str(SRC / "reasoning" / "reasoning.txt"),
            "knowledge_path": str(SRC / "reasoning" / "knowledge.txt"),
            "metadata_path": str(WORK / "unused.pkl"),  # read only when a system gives a system_id
            "bulk_db_path": str(PKLS / "bulks.pkl"),
            "ads_db_path": str(PKLS / "adsorbates.pkl"),
            "save_dir": str(WORK / "results"),
            "system_dir": str(WORK / "systems"),
        }
        (WORK / "adsorb_agent.yaml").write_text(yaml.safe_dump(config, sort_keys=False))
        print(f"\nLocal config written. Example run (uses your API key and the GPU):\n"
              f"  cd '{SRC}' && python adsorb_agent.py --path '{WORK / 'adsorb_agent.yaml'}'")
    except ImportError:
        print("\nLocal config not written: PyYAML is not installed.")

print(f"\n{len(missing)} item(s) missing." if missing else "\nNothing missing.")
sys.exit(1 if missing else 0)
