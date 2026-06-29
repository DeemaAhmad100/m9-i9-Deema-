# challenge_tier2.py — Property path queries

PREFIX = """
PREFIX :     <http://aispire.example.org/publications/>
PREFIX rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX xsd:  <http://www.w3.org/2001/XMLSchema#>
"""


def q11_construct_coauthor():
    """Step 1 — CONSTRUCT the :coauthor derived relation.

    For any two authors sharing a paper, emit a :coauthor triple in both
    directions. Load the result back into Fuseki before running q12.
    """
    return PREFIX + """
CONSTRUCT {
  ?a :coauthor ?b .
  ?b :coauthor ?a .
}
WHERE {
  ?paper :authoredBy ?a ;
         :authoredBy ?b .
  FILTER (?a != ?b)
}
"""


def q12_transitive_coauthors():
    """Step 2 — Find transitive coauthors using the + property path.

    ?a :coauthor+ ?b means: ?a is connected to ?b by one or more
    :coauthor hops. This finds not just direct coauthors but coauthors
    of coauthors (and so on), which is the Kleene-plus traversal.

    Property paths are the right tool when:
    - The relation is derived or transitive (not stored directly)
    - You want reachability across an arbitrary number of hops
    - You need rdfs:subClassOf* or similar graph traversal

    They are NOT the right tool when you need to count hops or expose
    intermediate nodes — for that, use recursive CTEs or a loop.
    """
    return PREFIX + """
SELECT DISTINCT ?a ?b
WHERE {
  ?a :coauthor+ ?b .
  FILTER (str(?a) < str(?b))
}
"""