"""Which OWL 2 profiles the fixture is in, alone and with its two imports, and where the
OWL 2 DL violations are.

    python scripts/owl_profile_breakdown.py fixtures/acme_robotics

Calls semops-system's `owl_profile`, the function behind `semops profile`, once on the
fixture's own file and once on it with the copies of org and FOAF it imports. For each
it prints the four verdicts, the OWL 2 DL violations counted by the rule they break, and
how many of those name a term in the fixture's own namespace.
"""
import collections
import sys
from pathlib import Path

from semops_system import holos

acme = Path(sys.argv[1])
own = "https://acme.example.org/ns/"
runs = {
    "the fixture alone": [acme / "acme-org-v1.ttl"],
    "with its imports": [acme / "acme-org-v1.ttl", acme / "reference_vocab" / "org.ttl",
                         acme / "reference_vocab" / "foaf.rdf"],
}
for label, files in runs.items():
    report = holos.owl_profile([str(f) for f in files])
    print(f"{label} ({', '.join(f.name for f in files)}):")
    for name in ("DL", "EL", "QL", "RL"):
        profile = report["profiles"][name]
        verdict = "in" if profile["inProfile"] else "not in"
        n = len(profile["violations"])
        print(f"  OWL 2 {name}: {verdict}, {n} violation{'' if n == 1 else 's'} of its own")
    dl = report["profiles"]["DL"]["violations"]
    rules = collections.Counter(v["rule"] for v in dl)
    print("  OWL 2 DL violations by rule: " + ", ".join(f"{rule} {n}" for rule, n in sorted(rules.items())))
    mine = [v for v in dl if own in v["message"] or own in v.get("axiom", "")]
    print(f"  OWL 2 DL violations naming a term in {own}: {len(mine)}")
