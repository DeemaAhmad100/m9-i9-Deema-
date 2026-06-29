# Challenge Tier 3 — Intent-to-Query CLI

## How It Works

`query.py` takes a natural-language string from the command line, matches it
against a keyword table, and dispatches to the right SPARQL query function
in `queries.py`. Results are printed to stdout.

```bash
python query.py "list authors at NeurIPS"
python query.py "papers per topic"
python query.py "top cited papers"
python query.py "hinton"
python query.py "authors not at NeurIPS"
python query.py "papers without topic"
python query.py "2023 papers"
python query.py "coauthor pairs"
```

## Intent-Mapping Table

| Natural-language intent | Keywords matched | Query | Type |
|---|---|---|---|
| "list authors at NeurIPS" | `neurips` + `author` | q1 | SELECT |
| "papers per topic" | `topic` + `count` OR `topic` + `paper` | q2 | SELECT |
| "coauthor pairs" | `coauthor` + `pair` | q3 | SELECT |
| "papers and DOIs" | `doi` | q4 | SELECT |
| "prolific authors" | `prolific` + `ask` | q5 | ASK |
| "2023 papers" | `2023` | q6 | CONSTRUCT |
| "top cited papers" | `top` + `cited` | q7 | SELECT |
| "hinton" | `hinton` | q8 | SELECT |
| "authors not at NeurIPS" | `not` + `neurips` OR `authors not` | q9 | SELECT |
| "papers without topic" | `without topic` OR `papers without` | q10 | SELECT |

## Matching Strategy

1. **Multi-keyword AND match** — all keywords in a group must appear in the
   lowercased input. This avoids false positives (e.g. "topic" alone should
   not match "coauthor pairs").
2. **Fallback single-keyword match** — if no group fully matches, the first
   group with any keyword match wins. This handles partial inputs like "NeurIPS".
3. **Order matters** — more specific groups (multi-keyword) appear first in
   the table so they win over broader single-keyword fallbacks.

## This as NL→Formal-Query Reduction

This dispatcher is a minimal version of what a full NL→SPARQL system does:
- **Full NL system**: uses an LLM or semantic parser to map free-form text
  to SPARQL by understanding intent, entities, and relations.
- **This dispatcher**: uses a hand-written keyword table — fast, deterministic,
  zero inference cost, but only handles pre-defined intents.

The Week B pipeline replaces the keyword table with an LLM that generates
SPARQL from free-form input, making the mapping open-ended rather than fixed.
The architecture (intent → query → Fuseki → results) stays identical.