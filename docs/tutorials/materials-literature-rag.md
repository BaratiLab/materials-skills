# Tutorial: AMGPT and the Material Database Agent (page-cited answers from your papers)

**Skill:** [`materials-literature-rag`](https://github.com/BaratiLab/materials-skills/tree/main/skills/materials-literature-rag) · **Papers:**
- Achuth Chandrasekhar, Jonathan Chan, Francis Ogoke, Olabode Ajenifujah, Amir Barati Farimani, *AMGPT: a Large Language Model for Contextual Querying in Additive Manufacturing*, arXiv 2024, [arXiv:2406.00031](https://arxiv.org/abs/2406.00031)
- Achuth Chandrasekhar, Omid Barati Farimani, Radheesh Sharma Meda, Amir Barati Farimani, *Material Database Agent: A Multimodal Agentic Framework for Scientific Literature Mining*, arXiv 2026, [arXiv:2605.04278](https://arxiv.org/abs/2605.04278)

AMGPT answers questions about additive manufacturing from a retrieval index, and the Material Database Agent mines the literature for data. This skill is the retrieval layer: ingest your own PDFs, search them with BM25 (and dense retrieval if sentence-transformers is installed) and return page-cited passages, so the agent quotes sources and not memory.

## Use cases
- **Page-cited answers** from a local PDF library.
- **A starting reading list** when you have no papers yet: 33 laboratory papers with arXiv links.
- **Measuring retrieval** with hit-rate@k on your own questions.

## Setup
```bash
git clone https://github.com/BaratiLab/materials-skills.git
cd materials-skills && cp -r skills/materials-literature-rag ~/.claude/skills/   # or: npx skills add ./ --skill materials-literature-rag
pip install pypdf rank_bm25          # optional: sentence-transformers
cd skills/materials-literature-rag
```

## 1. No papers yet? Start from the lab's reading list
Topics: MOFs, Catalysis, Additive manufacturing, Alloys, Crystals and property prediction, Interatomic potentials, Membranes and nanopores, Polymers, Literature and agents, 2D materials and thermal transport.

```bash
python scripts/litrag.py reading-list --topic 'Additive manufacturing'
```
```
[
 {
  "title": "Agentic Additive Manufacturing Alloy Evaluation",
  "doi": "https://arxiv.org/abs/2510.02567",
  "topic": "Additive manufacturing",
  "source": "arXiv 2025"
 },
 {
  "title": "AI Agentic Selective Laser Sintering Process Optimization",
  "doi": "https://arxiv.org/abs/2608.25928",
  "topic": "Additive manufacturing",
  "source": "arXiv 2026"
 },
 {
  "title": "AMGPT: a Large Language Model for Contextual Querying in Additive Manufacturing",
  "doi": "https://arxiv.org/abs/2406.00031",
  "topic": "Additive manufacturing",
  "source": "arXiv 2024"
 },
 {
  "title": "MeltpoolNet: Melt pool Characteristic Prediction in Metal Additive Manufacturing Using Machine Learning",
  "doi": "https://arxiv.org/abs/2201.11662",
  ...
```

## 2. Ingest and query your own PDFs
```bash
python scripts/litrag.py ingest ~/papers/*.pdf --index lib/
python scripts/litrag.py query "what laser power gives keyholing in 316L?" --index lib/ --k 5 --per-doc 2
python scripts/litrag.py eval questions.json --index lib/
```
Ingestion is incremental and de-duplicates by file hash. Each hit carries the file, page and score. These commands need PDFs; none ship with the repository, so no output is shown here.

## What this does not show
- Retrieval quality depends on your library; measure it with `eval` before relying on it.
- Only papers whose titles and authors were checked against the arXiv listing are in the reading list.

Run the skill's tests with `python skills/materials-literature-rag/tests/*.py`. [← Back to the skills](../index.md)
