"""Challenge Tier 3 — Intent-to-query CLI.

Usage:
    python query.py "list authors at NeurIPS"
    python query.py "papers per topic"
    python query.py "top cited papers"
    python query.py "hinton papers"
    python query.py "coauthor pairs"
    python query.py "papers without topic"
    python query.py "authors not at NeurIPS"
    python query.py "2023 papers"

The dispatcher maps a natural-language intent to one of the SPARQL queries
in queries.py and runs it against the live Fuseki endpoint.
See CHALLENGE_TIER3.md for the full intent-mapping table.
"""

from __future__ import annotations

import sys
import requests

FUSEKI_URL = "http://localhost:3030/publications/sparql"
FUSEKI_AUTH = ("admin", "admin")

PREFIX = """
PREFIX :     <http://aispire.example.org/publications/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
"""

# ── Intent mapping ────────────────────────────────────────────────────────────
# Each entry: (keywords_that_must_match, query_function_name, label)
# Keywords are checked with simple substring matching on the lowercased input.

INTENT_MAP = [
    (["neurips", "author"],         "q1",  "Authors at NeurIPS"),
    (["topic", "count"],            "q2",  "Papers per topic"),
    (["topic", "paper"],            "q2",  "Papers per topic"),
    (["coauthor", "pair"],          "q3",  "Canonical coauthor pairs"),
    (["doi"],                       "q4",  "Papers and DOIs"),
    (["prolific", "ask"],           "q5",  "Prolific authors (ASK)"),
    (["2023"],                      "q6",  "2023 papers with authors (CONSTRUCT)"),
    (["top", "cited"],              "q7",  "Top 5 most-cited papers"),
    (["hinton"],                    "q8",  "Hinton authors via SKOS"),
    (["not", "neurips"],            "q9",  "Authors never at NeurIPS"),
    (["authors not"],               "q9",  "Authors never at NeurIPS"),
    (["without topic", "no topic"], "q10", "Papers without a topic"),
    (["without topic"],             "q10", "Papers without a topic"),
    (["papers without"],            "q10", "Papers without a topic"),
]


def match_intent(user_input: str) -> tuple[str, str] | None:
    """Return (query_name, label) for the best matching intent, or None."""
    lowered = user_input.lower()
    for keywords, qname, label in INTENT_MAP:
        # All keywords in the group must appear in the input
        if all(kw in lowered for kw in keywords):
            return qname, label
    # Fallback: single-keyword partial match
    for keywords, qname, label in INTENT_MAP:
        if any(kw in lowered for kw in keywords):
            return qname, label
    return None


def run_select(query: str) -> None:
    """Execute a SELECT query and print results."""
    resp = requests.get(
        FUSEKI_URL,
        params={"query": query},
        headers={"Accept": "application/sparql-results+json"},
        auth=FUSEKI_AUTH,
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    vars_ = data["results"]["vars"]
    bindings = data["results"]["bindings"]
    print(f"{'  '.join(vars_)}")
    print("-" * 60)
    for row in bindings[:20]:  # show max 20 rows
        vals = [row.get(v, {}).get("value", "(unbound)") for v in vars_]
        print("  ".join(vals))
    if len(bindings) > 20:
        print(f"... ({len(bindings)} total rows)")


def run_ask(query: str) -> None:
    """Execute an ASK query and print the boolean result."""
    resp = requests.get(
        FUSEKI_URL,
        params={"query": query},
        headers={"Accept": "application/sparql-results+json"},
        auth=FUSEKI_AUTH,
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    print(f"Result: {data['boolean']}")


def run_construct(query: str) -> None:
    """Execute a CONSTRUCT query and print triple count."""
    resp = requests.get(
        FUSEKI_URL,
        params={"query": query},
        headers={"Accept": "text/turtle"},
        auth=FUSEKI_AUTH,
        timeout=10,
    )
    resp.raise_for_status()
    lines = [l for l in resp.text.splitlines() if l.strip() and not l.startswith("@")]
    print(f"CONSTRUCT returned ~{len(lines)} triples.")
    for line in lines[:10]:
        print(" ", line)
    if len(lines) > 10:
        print(f"  ... ({len(lines)} total lines)")


def dispatch(qname: str) -> str:
    """Import and call the query function from queries.py."""
    import queries
    fn = getattr(queries, qname, None)
    if fn is None:
        raise ValueError(f"No function '{qname}' in queries.py")
    return fn()


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python query.py \"<natural language intent>\"")
        print("Example: python query.py \"list authors at NeurIPS\"")
        sys.exit(1)

    user_input = " ".join(sys.argv[1:])
    match = match_intent(user_input)

    if match is None:
        print(f"No matching query found for: '{user_input}'")
        print("Try: 'list authors at NeurIPS', 'papers per topic', 'top cited papers'")
        sys.exit(1)

    qname, label = match
    print(f"Matched intent: {label!r} → {qname}()")
    print("=" * 60)

    query = dispatch(qname)

    # Detect query type
    q_upper = query.strip().upper()
    if "ASK" in q_upper[:50]:
        run_ask(query)
    elif "CONSTRUCT" in q_upper[:50]:
        run_construct(query)
    else:
        run_select(query)


if __name__ == "__main__":
    main()