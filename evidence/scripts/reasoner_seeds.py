"""Chapter 14 §14.4: whether HermiT runs is decided, almost entirely, by PYTHONHASHSEED.

    python scripts/reasoner_seeds.py work/C14_06 10 0 5 --reasoner hermit
    python scripts/reasoner_seeds.py work/C14_46 5 0 5 --reasoner auto

Runs the suite's `ontology` command on the acme fixture N times for each seed
given, each run in a fresh process with that PYTHONHASHSEED and the reasoner
given (`--reasoner`, passed on to the suite; without it the suite's default).

With `--reasoner hermit` it counts what HermiT did: REA-021 when HermiT ran,
REA-022 when it did not. "Almost": under a fixed seed the odd run still goes the
other way, and fixing the load path and rdflib's blank-node labels does not stop
it. load_repeat.py measures that.

With any other reasoner it counts the runs that reported each of REA-020,
REA-021 and REA-022. From suite 0.35.0 `auto` is SemOps System's own OWL 2
reasoning, which no seed reaches.
"""
import collections
import csv
import os
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
args = sys.argv[1:]
reasoner = None
if "--reasoner" in args:
    i = args.index("--reasoner")
    reasoner = args[i + 1]
    del args[i:i + 2]
work, n, seeds = Path(args[0]), int(args[1]), args[2:]
messages = collections.Counter()
for seed in seeds:
    tally = collections.Counter()
    for i in range(1, n + 1):
        out = work / f"seed{seed}-run{i}"
        env = dict(os.environ, PYTHONHASHSEED=seed)
        subprocess.run([sys.executable, "-m", "ontology_suite", "ontology",
                        "--ontology", "fixtures/acme_robotics/acme-org-v1.ttl",
                        "--import-dir", "fixtures/acme_robotics",
                        *(["--reasoner", reasoner] if reasoner else []),
                        "--out-dir", str(out), "--reports", "minimal"],
                       env=env, capture_output=True, text=True)
        with open(out / "full_results.csv", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        ids = {r["check_id"] for r in rows}
        for r in rows:
            if r["check_id"] == "REA-022":
                messages[r["message"].split(". Only the always-on")[0]] += 1
        if reasoner == "hermit":
            tally["ran" if "REA-021" in ids else "did not run" if "REA-022" in ids else "neither"] += 1
        else:
            tally.update(c for c in ("REA-020", "REA-021", "REA-022") if c in ids)
    if reasoner == "hermit":
        print(f"PYTHONHASHSEED={seed}: HermiT ran {tally['ran']} of {n}, did not run {tally['did not run']} of {n}"
              + (f", neither {tally['neither']}" if tally["neither"] else ""))
    else:
        print(f"PYTHONHASHSEED={seed}: " + ", ".join(f"{c} in {tally[c]} of {n}" for c in ("REA-021", "REA-022", "REA-020")))
print("REA-022 messages seen:")
for m, k in messages.most_common():
    print(f"  {k} x  {m}")
