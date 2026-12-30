"""Run a SPARQL SELECT over local RDF files and print the rows (HOLOS).

    python scripts/query_file.py fixtures/acme_robotics/reference_vocab/foaf.rdf \
        "SELECT ?d WHERE { <http://xmlns.com/foaf/0.1/name> <http://www.w3.org/2000/01/rdf-schema#domain> ?d }"

Any number of files may come before the query, which is the last argument.
Write @path to read the query from a file.

A header line of the variables, then one line per row, comma-separated. Each value is
the term's own text: an IRI, a literal's lexical form as written, a blank node's label.
An unbound value is empty.
"""
import re
import sys

from semops_system import holos

sys.stdout.reconfigure(encoding="utf-8")
*files, query = sys.argv[1:]
if query.startswith("@"):
    query = open(query[1:], encoding="utf-8").read()
store = holos.Store()
for f in files:
    store.load(f)
rows = store.query(query)
if rows:
    variables = rows[0].variables
else:
    # No row to ask: the projection, from the query's algebra, `(project (?a ?b) ...)`.
    projected = re.search(r"\(project \(([^)]*)\)", holos.sparql_algebra(query))
    variables = [v.lstrip("?") for v in projected.group(1).split()] if projected else []
print(",".join(variables))
for row in rows:
    print(",".join("" if row.node(v) is None else str(row.node(v)) for v in variables))
