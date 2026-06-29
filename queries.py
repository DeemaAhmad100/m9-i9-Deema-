"""Eight SPARQL queries against the publications ontology + Tier 1 challenge.

Each function returns a SPARQL query string. See learner_notes.md for the
intent and result snapshot per query.
"""

PREFIX = """
PREFIX :     <http://aispire.example.org/publications/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
"""


def q1():
    """Q1 — List all authors who have published at venue :NeurIPS."""
    return PREFIX + """
SELECT DISTINCT ?author
WHERE {
  ?paper :authoredBy ?author ;
         :publishedIn :NeurIPS .
}
"""


def q2():
    """Q2 — For each topic, count the number of papers on that topic."""
    return PREFIX + """
SELECT ?topic (COUNT(?paper) AS ?n)
WHERE {
  ?paper :topic ?topic .
}
GROUP BY ?topic
ORDER BY DESC(?n)
"""


def q3():
    """Q3 — All author-coauthor pairs in canonical form."""
    return PREFIX + """
SELECT DISTINCT ?a ?b
WHERE {
  ?paper :authoredBy ?a ;
         :authoredBy ?b .
  FILTER (str(?a) < str(?b))
}
"""


def q4():
    """Q4 — Every paper and its DOI, DOI OPTIONAL."""
    return PREFIX + """
SELECT ?paper ?doi
WHERE {
  ?paper a :Paper .
  OPTIONAL { ?paper :doi ?doi }
}
"""


def q5():
    """Q5 — ASK whether any author has more than 10 papers."""
    return PREFIX + """
ASK {
  SELECT ?author (COUNT(?paper) AS ?n)
  WHERE {
    ?paper :authoredBy ?author .
  }
  GROUP BY ?author
  HAVING (COUNT(?paper) > 10)
}
"""


def q6():
    """Q6 — CONSTRUCT a graph of 2023 papers and their authors."""
    return PREFIX + """
CONSTRUCT {
  ?paper :authoredBy ?author .
}
WHERE {
  ?paper a :Paper ;
         :year 2023 ;
         :authoredBy ?author .
}
"""


def q7():
    """Q7 — Top 5 most-cited papers by literal :citationCount, DESC."""
    return PREFIX + """
SELECT ?paper ?cc
WHERE {
  ?paper :citationCount ?cc .
}
ORDER BY DESC(?cc)
LIMIT 5
"""


def q8():
    """Q8 — Authors whose name matches "Hinton" via skos:prefLabel OR skos:altLabel."""
    return PREFIX + """
SELECT DISTINCT ?author ?label
WHERE {
  ?author a :Author .
  { ?author skos:prefLabel ?label . FILTER (str(?label) = "Hinton") }
  UNION
  { ?author skos:altLabel  ?label . FILTER (str(?label) = "Hinton") }
}
"""


# ── Challenge Tier 1 — Set Difference ────────────────────────────────────────

def q9():
    """Q9 — Authors who have NEVER published at NeurIPS. Uses FILTER NOT EXISTS.

    FILTER NOT EXISTS vs MINUS — the key difference:

    FILTER NOT EXISTS evaluates a graph pattern for each candidate binding
    and keeps the row only if the pattern produces NO solutions. It is safe
    even when the inner pattern introduces variables that are not bound in
    the outer query (?paper here), because it only checks existence.

    MINUS subtracts solution mappings. If a variable in the MINUS block
    (?paper) is not present in the outer SELECT variables, the two solution
    mappings are "incompatible" and MINUS does nothing — the row is NOT
    removed. This means:

        SELECT ?author WHERE {
          ?author a :Author .
          MINUS { ?paper :authoredBy ?author ; :publishedIn :NeurIPS . }
        }

    ...would return ALL authors, because ?paper is unbound in the outer
    mapping and makes every MINUS row incompatible. FILTER NOT EXISTS
    handles this correctly and is the right choice here.
    """
    return PREFIX + """
SELECT DISTINCT ?author
WHERE {
  ?author a :Author .
  FILTER NOT EXISTS {
    ?paper :authoredBy ?author ;
           :publishedIn :NeurIPS .
  }
}
"""


def q10():
    """Q10 — Papers that have no topic assignment. Uses MINUS.

    Here MINUS works correctly because ?paper IS bound in both the outer
    WHERE and the MINUS block — the solution mappings are compatible and
    subtraction fires as expected. This is the safe pattern for MINUS:
    use it only when all MINUS variables are also in the outer query.
    """
    return PREFIX + """
SELECT ?paper
WHERE {
  ?paper a :Paper .
  MINUS {
    ?paper :topic ?topic .
  }
}
"""