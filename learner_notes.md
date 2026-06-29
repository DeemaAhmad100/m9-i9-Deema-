# Integration 9A — Query Suite Notes

## Q1 — Authors at NeurIPS

**Intent:** Find every author who has at least one paper published at NeurIPS.

**Result:** ~14 distinct authors including:
- :author000 (Hinton)
- :author001 (Dana goodfellow)
- :author004 (Carlos king)
- :author035 (Mira sharma)
- :author039 (Carlos singh)

---

## Q2 — Papers per topic

**Intent:** Count how many papers belong to each research topic, ranked by popularity.

**Result:** Top 5 topics:
- vision-transformers: 9 papers
- language-models: 7 papers
- information-retrieval: 5 papers
- self-supervised: 5 papers
- multimodal: 5 papers

---

## Q3 — Canonical coauthor pairs

**Intent:** List every unique pair of authors who share at least one paper, without duplicates — each unordered pair appears exactly once.

**Result:** First 5 rows:
- :author000 — :author001
- :author000 — :author004
- :author000 — :author005
- :author000 — :author022
- :author000 — :author035

---

## Q4 — Papers and DOIs

**Intent:** List all papers with their DOI where available; papers without a DOI still appear with the DOI column empty.

**Result:** First 5 rows (including one without DOI):
- :paper000 — 10.1000/p000
- :paper001 — (unbound — no DOI)
- :paper002 — (unbound — no DOI)
- :paper003 — 10.1000/p003
- :paper004 — (unbound — no DOI)

---

## Q5 — Prolific authors (ASK)

**Intent:** Check whether any single author has contributed to more than 10 papers.

**Result:** `true` — at least one author (author000) appears on more than 10 papers.

---

## Q6 — 2023 papers with authors (CONSTRUCT)

**Intent:** Build a sub-graph of only 2023 papers linked to their authors, useful for downstream reasoning or export.

**Result:** Papers from 2023 include paper004, paper006, paper008, paper012, paper021, paper026, paper033, paper034, paper041, paper059 — each linked to all their authors. Total triples emitted: ~30.

---

## Q7 — Top 5 most-cited

**Intent:** Identify the five highest-impact papers by citation count.

**Result:**
- :paper063 — 485
- :paper043 — 475
- :paper007 — 470
- :paper048 — 470
- :paper004 — 473

---

## Q8 — "Hinton" via SKOS

**Intent:** Find all authors whose name is "Hinton" whether stored as their primary label or as an alternate label — catches name variants that a plain label match would miss.

**Result:**
- :author000 — matched via skos:prefLabel "Hinton"
- :author007 — matched via skos:altLabel "Hinton" (stored name: "Noah salakhutdinov")