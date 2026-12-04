---
name: materials-literature-rag
description: Answer materials-science questions from the user's own library of papers with page-cited evidence. Ingest PDFs, chunk and index them (BM25 or all-mpnet-base-v2, fused), and write answers grounded in the retrieved passages that say when the library does not cover the question. Includes the Barati Farimani Lab's materials reading list (MOFs, catalysis, additive manufacturing, alloys, crystals, interatomic potentials, membranes, polymers) with arXiv links. Use for literature questions on process windows, adsorption energies, MOF or alloy properties, or to build a lab knowledge base.
---

# Materials literature RAG

The lab's AMGPT paper showed that a model reading a curated library of additive-manufacturing papers answers specific questions better than a general chatbot. This skill reuses that recipe for materials
science. **You** are the generator and `scripts/litrag.py` is the retriever; every passage it returns carries a `[short title, p.N]` citation.

## Workflow
1. **Build the library.**
   ```bash
   python scripts/litrag.py ingest ~/papers/*.pdf --index lib/      # incremental; dedups by file hash
   python scripts/litrag.py list --index lib/
   ```
   Text comes from `pdftotext` when installed, otherwise `pypdf`. Chunks are about 220 words with 40 words of overlap and never cross a page, so page citations are exact. Reference lists are dropped. OCR scanned PDFs first.
   No papers yet? `python scripts/litrag.py reading-list --topic "Additive manufacturing"` prints the lab's materials papers with arXiv links (topics: MOFs, Catalysis, Additive manufacturing, Alloys,
   Crystals and property prediction, Interatomic potentials, Membranes and nanopores, Polymers, 2D materials and thermal transport, Porous and sorbent materials, Microstructure and phase-field, Electronic structure, Literature and agents). The user downloads what they want.
2. **Retrieve, then answer.**
   ```bash
   python scripts/litrag.py query "what laser power gives keyholing in 316L?" --index lib/ --k 5 [--per-doc 2]
   ```
   Write the answer **only from the passages**: cite each claim with its `cite` string; if the passages do not answer it, say "the library doesn't cover this" and then answer from general knowledge, labelled as such.
   Quote numbers with their units and conditions (alloy, atmosphere, functional, temperature): a process window or an adsorption energy without them is not transferable.
3. **Tune.** Start at `--k 5`; raise it only for survey questions, with `--per-doc 2`. `python scripts/litrag.py eval questions.json --index lib/` measures hit-rate@k on your own question set.

## Retrievers
`--backend hybrid` (default) fuses BM25 and dense retrieval and falls back to BM25 when `sentence-transformers` or the model is unavailable, saying so. `--backend dense` uses all-mpnet-base-v2, cached in `lib/dense.npy`.
`--backend bm25` needs no model.

## Checks and limits
- Retrieval finds passages; it does not check them. A number in a paper is the paper's claim under its conditions.
- Tables and equations in PDFs extract poorly; open the page when the answer is a number in a table.
- The reading list holds only papers whose titles and authors were checked against the arXiv listing; it is a starting point, not the field.

## Output
JSON with ranked passages (`cite`, `title`, `page`, `text`, `score`) and the backend used; the written answer cites those strings.
