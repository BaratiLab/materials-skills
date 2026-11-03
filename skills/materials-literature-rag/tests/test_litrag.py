"""Run: python tests/test_litrag.py   (builds two tiny PDFs with matplotlib; no network)"""
import json, os, subprocess, sys, tempfile
for _m in ("matplotlib", "pypdf", "rank_bm25"):
    try: __import__(_m)
    except ImportError: print(f"SKIP: {_m} is required (pip install matplotlib pypdf rank_bm25)"); sys.exit(0)
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts", "litrag.py")
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import litrag  # noqa: E402

ok = 0
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); assert cond, name; ok += 1

def make_pdf(path, title, pages):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    with PdfPages(path, metadata={"Title": title}) as pdf:
        for body in pages:
            fig = plt.figure(figsize=(8.5, 11)); fig.text(0.05, 0.95, body, va="top", wrap=True, fontsize=9)
            pdf.savefig(fig); plt.close(fig)

filler = " ".join(["Machine learning models are trained on large materials datasets."] * 25)
with tempfile.TemporaryDirectory() as d:
    a, b = os.path.join(d, "additive.pdf"), os.path.join(d, "catalyst.pdf")
    make_pdf(a, "Melt pool keyholing in laser powder bed fusion",
             [filler, "Keyholing appeared above 300 W at 400 mm/s in 316L stainless steel with a deep vapour depression.\\n" + filler,
              "References\\n[1] Someone, A paper, 2020."])
    make_pdf(b, "Adsorption of CO on platinum catalyst surfaces",
             [filler, "CO binds the atop site of Pt(111) with adsorption energy near minus 1.3 eV in RPBE.\\n" + filler])
    lib = os.path.join(d, "lib")
    out = json.loads(subprocess.check_output([sys.executable, S, "ingest", a, b, "--index", lib]))
    check("two documents ingested", out["documents"] == 2 and len(out["added"]) == 2)
    again = json.loads(subprocess.check_output([sys.executable, S, "ingest", a, "--index", lib]))
    check("re-ingest is deduplicated", again["skipped_duplicates"] == 1 and again["documents"] == 2)
    titles = [x["title"] for x in json.loads(subprocess.check_output([sys.executable, S, "list", "--index", lib]))]
    check("title from PDF metadata", any("Melt pool" in t for t in titles))
    idx = litrag.Index(lib)
    check("reference section dropped", not any("Someone, A paper" in c["text"] for c in idx.chunks))
    r = idx.search("keyholing laser power 316L", 3, "bm25")["results"]
    check("keyhole question -> additive-manufacturing paper page 2", r[0]["title"].startswith("Melt pool") and r[0]["page"] == 2)
    check("citation string has page", r[0]["cite"].endswith("p.2]"))
    r = idx.search("CO adsorption energy atop Pt(111)", 1, "bm25")["results"]
    check("adsorption question -> catalyst paper", "platinum" in r[0]["title"])
    r = idx.search("x", 3, "hybrid")
    check("hybrid falls back cleanly", r["backend"] in ("hybrid", "bm25 (dense unavailable)"))
    q = os.path.join(d, "q.json")
    json.dump([{"question": "keyholing 316L power", "file": "additive", "must_contain": "316L"},
               {"question": "CO adsorption energy Pt", "file": "catalyst", "must_contain": "adsorption"}], open(q, "w"))
    ev = litrag.evaluate(idx, q, 2, "bm25")
    check("eval hit rate 1.0", ev["hit_rate"] == 1.0)
rl = litrag.reading_list()
check("lab materials reading list loads", len(rl) >= 30)
check("every entry links to arXiv", all("arxiv.org/abs/" in x["doi"] for x in rl))
check("topic filter works", len(litrag.reading_list("Catalysis")) >= 4 and all("catal" in (x["topic"] + x["title"]).lower() for x in litrag.reading_list("Catalysis")))
check("additive manufacturing is the largest topic", len(litrag.reading_list("Additive manufacturing")) >= 8)
print(f"\n{ok} checks passed")
