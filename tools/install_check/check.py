#!/usr/bin/env python3
"""Installs one skill's tool on Linux with CPU packages and reports which steps work.

Runs the skill's own scripts/setup.sh (without model downloads), builds the environment the way the
skill page describes, and imports the packages or runs the light check. Nothing here uses a GPU, so a
pass means "installs and imports", not "runs".

Usage: check.py <skill> [--list] [--plan]
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(os.environ.get("INSTALL_CHECK_DIR", ROOT / ".install-check")).resolve()
os.environ["MATERIALS_SKILLS_HOME"] = str(WORK / "skills")


def venv(python, name="env"):
    path = WORK / name
    return path / "bin" / "python", f"uv venv -q --python {python} '{path}'"


def pip(py, args):
    return f"uv pip install -q --python '{py}' --torch-backend cpu {args}"


def imports(py, modules, prefix=""):
    code = "import importlib; " + "; ".join(f"importlib.import_module('{m}')" for m in modules.split())
    return f"{prefix}'{py}' -c \"{code}\""


def requirements(python, modules, req="requirements.txt", edit=None, extra=""):
    py, make = venv(python)
    steps = [("environment", make)]
    if edit:
        steps.append(("adjust requirements", f"sed '{edit}' {req} > requirements.adjusted.txt"))
        req = "requirements.adjusted.txt"
    steps += [("install", pip(py, f"-r {req} {extra}".strip())), ("import", imports(py, modules))]
    return steps


def adsorb(src):
    py = WORK / "skills" / "adsorb-agent-env" / "venv" / "bin" / "python"
    shims = ROOT / "skills" / "adsorb-agent" / "scripts" / "shims"
    env = f"PYTHONPATH='{shims}:{src / 'fairchem-forked' / 'src'}' "
    return [("env.sh (CPU)", f"ADSORB_TORCH_BACKEND=cpu sh '{ROOT}/skills/adsorb-agent/scripts/env.sh'"),
            ("import packages", imports(py, "torch torch_geometric torch_scatter torch_sparse torch_cluster ase "
                                            "fairchem.core langchain_openai langchain_anthropic langchain_deepseek")),
            ("import the agent", imports(py, "adsorb_agent", env))]


def catalyst(src):
    """uv sync per server, as the skill page says, so the authors' locked versions are used."""
    steps = []
    for server in ("cif_file_resource_server", "structure_retrieval_server", "structure_modification_server",
                   "energy_evaluation_server", "perplexity_deep_research"):
        py = src / server / ".venv" / "bin" / "python"
        path = f"{server}:fairchem/src" if server in ("structure_modification_server", "energy_evaluation_server") else server
        steps += [(f"{server}: uv sync", f"uv sync -q --python 3.11 --directory {server}"),
                  (f"{server}: import", imports(py, "main", f"PERPLEXITY_API_KEY=unused PYTHONPATH={path} "))]
    py = src / "structure_modification_server" / ".venv" / "bin" / "python"
    steps.append(("structure_modification_server without PYTHONPATH (expected to fail)",
                  imports(py, "main", "PYTHONPATH=structure_modification_server ")))
    return steps


def distmlip(src):
    steps = []
    for extra, module in (("mace", "mace"), ("fairchem", "fairchem.core")):
        py, make = venv("3.11", extra)
        steps += [(f"{extra}: environment", make), (f"{extra}: torch", pip(py, "torch 'setuptools<81'")),
                  (f"{extra}: install", pip(py, f"-e '.[{extra}]'")),
                  (f"{extra}: build", f"'{py}' setup.py -q build_ext --inplace"),
                  (f"{extra}: import", imports(py, f"DistMLIP {module}"))]
    return steps


def polymer(src):
    py = src / ".venv" / "bin" / "python"
    companions = "-e ./transpolymer-polyagent -e ./open_macromolecule-polyagent"
    return [("uv sync", "uv sync -q"), ("companion libraries", f"uv pip install -q --python '{py}' {companions}"),
            ("import packages", imports(py, "torch transformers rdkit mcp fastmcp")),
            # run from each server's folder
            ("import property server", imports(py, "main", "cd TransPolymer_mcp && ")),
            ("import generation server", imports(py, "main", "cd OMG_mcp && PYTHONPATH=tools "))]


CONDA = '"${CONDA:+$CONDA/bin/}conda"'  # $CONDA is where the workflow installs it, when set


def conda(spec, modules):
    env = WORK / "conda"
    return [("conda environment", f"{CONDA} env create -q -p '{env}' -f {spec}"),
            ("import", imports(env / "bin" / "python", modules))]


def roost(src):
    """The skill page's change: conda supplies the scikit-learn version that pip would otherwise build from source."""
    adjust = """awk '{print} /^dependencies:/{print "  - scikit-learn=1.0.1"}' environment.yml > environment.adjusted.yml"""
    env = WORK / "conda"
    create, load = conda("environment.adjusted.yml", "torch torch_geometric sklearn matbench")
    return [("adjust environment", adjust), create,
            ("patchelf", f"{CONDA} create -q -y -p '{WORK}/patchelf' --override-channels -c conda-forge 'patchelf>=0.18'"),
            ("clear executable stack", f"'{WORK}/patchelf/bin/patchelf' --clear-execstack '{env}'/lib/python3.10/site-packages/torch/lib/*.so*"),
            load]


def meltpool(src):
    """conda for Python 3.7, as the skill page says: uv has no 3.7 to offer on the runner."""
    env = WORK / "conda"
    py = env / "bin" / "python"
    return [("environment", f"{CONDA} create -q -y -p '{env}' --override-channels -c conda-forge python=3.7 pip"),
            ("install", f"'{py}' -m pip install -q -r requirements.txt"),
            ("import", imports(py, "numpy pandas scipy sklearn xgboost hyperopt mendeleev matplotlib"))]


def namd(src):
    env = WORK / "conda"
    py = env / "bin" / "python"
    mcp = "runtime/htmd-mcp-server"
    return [("conda environment", f"{CONDA} create -q -y -p '{env}' --override-channels "
                                  "--channel acellera --channel conda-forge --file requirements.txt"),
            ("unpack server", "mkdir -p runtime && unzip -q -o htmd-mcp-server.zip -d runtime"),
            ("README offline check", f"'{py}' -m py_compile {mcp}/main.py {mcp}/functions.py"),
            ("README import check", f"PYTHONPATH={mcp} HTMD_PYTHON='{py}' '{py}' -c 'import main'")]


def locked(extra_steps):
    return [("uv sync", "uv sync -q --locked")] + extra_steps


# skill -> function(clone folder) -> list of (step, shell command). Skills not listed are only fetched.
PLANS = {
    "adsorb-agent": adsorb,
    "catalyst-agent": catalyst,
    "distmlip": distmlip,
    "polymer-agent": polymer,
    "namd-agent": namd,
    "mofgpt": lambda s: requirements("3.9", "torch transformers rdkit numpy pandas scipy matplotlib seaborn tqdm wandb yaml torchmetrics", extra="torchmetrics"),
    "meltpoolnet": meltpool,
    "alloybert": lambda s: requirements("3.10", "torch transformers sklearn pandas numpy wandb matplotlib tqdm"),
    "matsci-llm-agents": lambda s: requirements("3.10", "torch ase bs4 emmet.core langchain_openai mp_api.client omegaconf openai pandas pymatgen.core selenium tiktoken",
                                                edit="s/^numpy==2.2.0.*/numpy<2/"),
    "auglichem": lambda s: [("environment", venv("3.9")[1]), ("install", pip(venv("3.9")[0], "torch torch-geometric auglichem")),
                            ("import", imports(venv("3.9")[0], "auglichem.crystal auglichem.molecule"))],
    "polyjarvis": lambda s: locked([("README test suite", "POLYJARVIS_MOL_PYTHON=\"$PWD/.venv/bin/python\" uv run pytest -q")]),
    "alloy-evaluation-agents": lambda s: locked([("installed packages", "uv run python -c \"import importlib.metadata as m; "
                                                  "[m.version(p) for p in ('additive-manufacturing', 'thermo-calc', 'workspace-agent')]\"")]),
    "material-database-agent": lambda s: [("README reproduction", "python3 analysis/reproduce.py --output build/")],
    "matinformer": lambda s: conda("environment.yml", "torch"),
    "pretrain-roost": roost,
    "ionnet": lambda s: conda("ionnet.yaml", "numpy"),
}

# Steps that do not affect the job's status.
KNOWN_FAILURES = {"catalyst-agent": "structure_modification_server without PYTHONPATH (expected to fail)"}


def skills():
    return sorted(p.parent.parent.name for p in (ROOT / "skills").glob("*/scripts/setup.sh"))


def run(name, cwd, command):
    print(f"::group::{name}\n$ {command}", flush=True)
    start = time.time()
    code = subprocess.run(command, shell=True, cwd=cwd).returncode
    print(f"::endgroup::\n{'ok' if code == 0 else 'FAIL'}: {name} ({time.time() - start:.0f} s)", flush=True)
    return code == 0


def main():
    if "--list" in sys.argv:
        print(json.dumps(skills()))
        return 0
    skill = sys.argv[1]
    if skill not in skills():
        raise SystemExit(f"unknown skill: {skill}")
    src = WORK / "skills" / skill
    plan = PLANS.get(skill, lambda s: [])(src)
    steps = [("setup.sh", f"sh '{ROOT}/skills/{skill}/scripts/setup.sh' --no-weights")] + plan
    if "--plan" in sys.argv:
        for name, command in steps:
            print(f"{name}: {command}")
        return 0
    WORK.mkdir(parents=True, exist_ok=True)
    results, failed_env = [], set()
    for name, command in steps:
        group = name.split(": ")[0] if ": " in name else ""
        if group in failed_env or "" in failed_env:
            results.append((name, "skipped"))
            continue
        ok = run(name, WORK if name == "setup.sh" else src, command)
        results.append((name, "ok" if ok else "FAIL"))
        if not ok and not name.startswith("import") and "expected to fail" not in name:
            failed_env.add(group)  # later steps of the same environment cannot work
    if not plan:
        results.append(("install", "not checked: no dependency file"))
    (WORK / "result.json").write_text(json.dumps({"skill": skill, "steps": results}))
    bad = [n for n, r in results if r == "FAIL" and KNOWN_FAILURES.get(skill) != n]
    for n, r in results:
        print(f"{skill} | {n} | {r}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
