"""Compare two RDF files as sets of triples (any syntax HOLOS reads, by file extension).

    python scripts/compare_ntriples.py A.ttl B.nt

Isomorphic means the two have the same RDFC-1.0 canonical hash: the same triples, with
blank nodes matched up whatever their labels.
"""
import sys

from semops_system import holos

sys.stdout.reconfigure(encoding="utf-8")
a, b = holos.Store(), holos.Store()
a.load(sys.argv[1])
b.load(sys.argv[2])
print(f"{sys.argv[1]}: {len(a)} triples")
print(f"{sys.argv[2]}: {len(b)} triples")
print("isomorphic:", a.canonical_hash() == b.canonical_hash())
