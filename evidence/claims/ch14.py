"""Chapter 14 — Coverage and gaps."""
import re

from ._common import (ACME, SUITE, V1, Claim, Step, all_of, by_tool, by_version, checks, commit, exit_code, file,
                      has, lacks, ok, src)

F = "docs/14-coverage-and-gaps.md"
PREV = "fc6de6da90d54a57bbbd2163ebc5b5dfe246ec40"
FILES = f"{V1} {ACME}/reference_vocab/org.ttl {ACME}/reference_vocab/foaf.rdf"


def _tally(seed, outcome, at_least, of):
    def check(r):
        m = re.search(rf"PYTHONHASHSEED={seed}: HermiT ran (\d+) of {of}, did not run (\d+) of {of}", r[0].stdout)
        if not m:
            return False, f"no tally for seed {seed}"
        ran, not_ran = int(m.group(1)), int(m.group(2))
        n = ran if outcome == "ran" else not_ran
        return ok(n >= at_least, f"seed {seed}: HermiT ran {ran} of {of}, did not run {not_ran}",
                  f"seed {seed}: {outcome} only {n} of {of}")
    return check


CLAIMS = [
    Claim("C14.01", "A scoped run could not see that the reasoner did not run (fixed in 0.24.0)", "14",
          (F, "### A scoped run could not see that the reasoner did not run (fixed in 0.24.0)"), "run",
          same_as="C09.09"),

    Claim("C14.02", "The shacl CLI reported conformance when it checked nothing, up to 0.3.3", "14",
          (F, "The one-shot Python and JavaScript calls have refused a shapes graph that declares"), "run",
          same_as="C11.07"),

    Claim("C14.03", "holos validate exited 0 on a non-conforming graph, up to 0.21.1", "14",
          (F, "Up to 0.21.1 both of its validators printed `conforms false` and returned exit"), "run", same_as="C11.29"),

    Claim("C14.43", "A mandatory OTTR parameter with no column stops the run, from tarka 0.3.1", "14",
          (F, "**The other way to lose every instance went in 0.3.1.**"), "run",
          data=["data/ottr/employees.stottr", "data/ottr/employees-renamed-id.csv"],
          steps=[Step("tarka run -l data/ottr/employees.stottr -T acme:Employee "
                      "-i data/ottr/employees-renamed-id.csv --ntriples -o {work}/renamed.nt"),
                 Step("python scripts/list_files.py {work}"),
                 Step("tarka --version")],
          check=by_tool(2, "tarka", (0, 3, 1),
                        checks(exit_code(0, 1),
                               has(0, "no column for the mandatory parameter id, so every instance would be left out",
                                   "(the columns: employee, name, mbox, employee_id, dept, role, skill)"),
                               lacks(1, "renamed.nt")),
                        checks(lacks(0, "no column for the mandatory parameter"))),
          checks="from 0.3.1: exit 1, the message names the parameter and lists the columns, and no output file "
                 "is written. Before 0.3.1 there is no such message",
          needs=["tarka-cli"],
          sources=[src("tarka CHANGELOG, 0.3.1", file("tarka", "CHANGELOG.md", "5-9"),
                       "Before, the run went")],
          notes="The CSV is the acme employees file with its `id` column renamed `employee_id`. The CHANGELOG adds "
                "that the message names the nearest column when there is one (`floor_area` for `?floorArea`); "
                "`employee_id` is not near enough to `id` for that, so the message lists them all."),

    Claim("C14.04", "tarka dropped instances it could not build, silently, up to 0.1.1", "14",
          (F, "Up to 0.1.1, an OTTR template whose `ottr:IRI` parameter received a cell tarka"), "run",
          same_as="C10.11",
          notes="The Python half is in C10.12: since 0.2.0 `Mapping.ottr(...).run_csv(...)` reads the mailboxes "
                "without the prefix, and raises a ValueError naming a row it leaves out."),

    Claim("C14.05", "Closed in suite 0.33.0: docgen's page order", "14",
          (F, "**`docgen`'s page order.** Up to suite 0.32, three identical runs gave three"), "run",
          same_as="C13.12"),

    Claim("C14.06", "With --reasoner hermit, the reasoner's outcome follows the hash seed", "14",
          (F, "It is not random, and it is not HermiT."), "run",
          scripts=["scripts/reasoner_seeds.py", "scripts/owlready2_probe.py"],
          steps=[Step("python scripts/reasoner_seeds.py {work} 10 0 5 --reasoner hermit", timeout=1200)],
          check=checks(_tally("5", "ran", 9, 10), _tally("0", "did not run", 7, 10),
                       has(0, "could not be run: cannot access local variable 'entity' where it is not associated with a value")),
          checks="ten runs per seed through the suite with --reasoner hermit (the default's first choice up to "
                 "0.34.x): seed 5 runs HermiT in at least 9, seed 0 fails in at least 7. "
                 "The thresholds sit below the recorded tallies on purpose: C14.08 shows the one thing the seed does "
                 "not control, and where the failure happens"),

    Claim("C14.46", "From 0.35.0 the default gives one answer under every seed, with no Java", "14",
          (F, "From suite 0.35.0 none of this reaches the default."), "run",
          scripts=["scripts/reasoner_seeds.py", "scripts/without_java.py"],
          steps=[Step("python scripts/without_java.py python scripts/reasoner_seeds.py {work} 5 0 5 --reasoner auto",
                      timeout=1200)],
          check=checks(has(0, "without_java: java on PATH now: none",
                           "PYTHONHASHSEED=0: REA-021 in 5 of 5, REA-022 in 5 of 5, REA-020 in 0 of 5",
                           "PYTHONHASHSEED=5: REA-021 in 5 of 5, REA-022 in 5 of 5, REA-020 in 0 of 5")),
          checks="five runs per seed through the suite with --reasoner auto and Java hidden: REA-021 and REA-022 "
                 "in every run under seeds 0 and 5, and REA-020 in none"),

    Claim("C14.07", "SHACL validates the union of the named graphs", "14",
          (F, "Quad syntaxes parse, and then every named graph and the default graph are merged"), "run",
          data=["data/shacl/graphs.trig", "data/shacl/graphs-flat.ttl"],
          steps=[Step("shacl -d data/shacl/graphs.trig -s data/shacl/shapes-violation.ttl"),
                 Step("shacl -d data/shacl/graphs-flat.ttl -s data/shacl/shapes-violation.ttl"),
                 Step("shacl --help")],
          check=checks(has(0, "focus <http://example.org/bob>", "focus <http://example.org/carol>",
                           "focus <http://example.org/dave>"),
                       lambda r: ok(r[0].stdout == r[1].stdout, "the TriG and the flattened file give identical reports",
                                    "the two reports differ"),
                       lacks(2, "--graph")),
          checks="three results, one per person, whichever graph each was in; the same report as the flattened "
                 "file; no graph-selection option in --help",
          needs=["shacl-cli"]),

    Claim("C14.08", "Almost: the seed decides most of owlready2's load, and not all of it", "14",
          (F, "*Almost*, because I had first written \"every time\", and the evidence for this"), "run",
          scripts=["scripts/load_repeat.py", "scripts/owlready2_probe.py"],
          steps=[Step("python scripts/load_repeat.py {work} 15", timeout=1800)],
          check=checks(lambda r: _load_tally(r, "2.", "failed", 9),
                       lambda r: _load_tally(r, "3.", "loaded", 13),
                       lambda r: ok(re.search(r"failures were while building: <http://xmlns.com/foaf/0.1/primaryTopic> "
                                              r"\(\d+\)$", r[0].stdout.strip(), re.M) is not None,
                                    "every failure was owlready2 building foaf:primaryTopic",
                                    "a failure on some other entity, or none at all")),
          checks="loading the merged ontology straight into owlready2, with the load path and blank-node labels fixed: "
                 "seed 0 fails in at least 9 of 15 and seed 5 loads in at least 13 of 15; every failure is while "
                 "building foaf:primaryTopic. The exact tallies, including any loads that go the other way, are "
                 "recorded rather than asserted",
          sources=[src("suite reasoning/backends/external_backend.py: a fresh TemporaryDirectory, loaded by path",
                       file("suite", "ontology_suite/reasoning/backends/external_backend.py", "140-155"),
                       "onto = world.get_ontology(str(owl_path)).load()")],
          notes="HermiT is never called here: the failure, when it comes, is in loading."),

    Claim("C14.09", "With --reasoner hermit and no Java, the message is the operating system's", "14",
          (F, "\"cannot find the file specified\", so a genuinely missing Java *is*"), "run",
          scripts=["scripts/without_java.py"],
          steps=[Step(f"python scripts/without_java.py {SUITE} ontology --ontology {V1} --import-dir {ACME} "
                      f"--reasoner hermit --out-dir {{work}}/out --reports minimal", env={"PYTHONHASHSEED": "5"}),
                 Step("python scripts/summarise_findings.py {work}/out/full_results.csv --by focus --check REA-022")],
          check=checks(has(0, "without_java: java on PATH now: none"),
                       lambda r: _rea022_message(r, "cannot find the file specified", "entity")),
          checks="with Java hidden and seed 5 (so owlready2 loads), REA-022's message names the missing file and "
                 "not 'entity'"),

    Claim("C14.39", "REA-020 said inconsistent when only a class was unsatisfiable; fixed in 0.23.0", "14",
          (F, "When HermiT does run on the fixture, suite 0.22.0 reports `REA-020`"), "run",
          data=["data/reasoner/clean.ttl"],
          scripts=["scripts/hermit_verdict.py"],
          steps=[Step(f"python scripts/hermit_verdict.py {FILES}", env={"PYTHONHASHSEED": "5"}),
                 Step(f"{SUITE} ontology --ontology {V1} --import-dir {ACME} --reasoner hermit --out-dir {{work}}/acme "
                      f"--reports minimal", env={"PYTHONHASHSEED": "5"}),
                 Step("python scripts/summarise_findings.py {work}/acme/full_results.csv"),
                 Step("python scripts/hermit_verdict.py data/reasoner/clean.ttl"),
                 Step(f"{SUITE} ontology --ontology data/reasoner/clean.ttl --reasoner hermit --out-dir {{work}}/clean "
                      f"--reports minimal"),
                 Step("python scripts/summarise_findings.py {work}/clean/full_results.csv")],
          check=checks(has(0, "HermiT: consistent", "owl:Nothing among them: True",
                           "https://acme.example.org/ns/Contractor"),
                       by_version((0, 23, 0), checks(has(2, "REA-021"), lacks(2, "REA-020")),
                                  has(2, "REA-020", "REA-021")),
                       has(3, "HermiT: consistent", "unsatisfiable classes: none"),
                       lacks(5, "REA-020", "REA-021", "REA-022")),
          checks="on the fixture HermiT finds the ontology consistent, with Contractor and owl:Nothing unsatisfiable; "
                 "suite 0.22.0 reports REA-020 as well as REA-021, and 0.23.0 REA-021 alone. On a clean ontology HermiT "
                 "finds nothing and the suite reports neither",
          sources=[src("suite external_backend.py at 0.22.0, the belt-and-braces rule",
                       file("suite", "ontology_suite/reasoning/backends/external_backend.py", "128-133", ref="749af3e1be749ace3aab3ea4b492d72b3b21dbde"),
                       "thing_or_nothing = {owlready2.Thing, owlready2.owl.Nothing}"),
                   src("testing repo detect.py, 03b-unsatisfiable-class, at 6d078a1", file("testing", "detect.py", "115-128", ref="6d078a118959760409e13076650c2d62a4f6dc90"),
                       'forbidden=("REA-001", "CNF-001", "CNF-002"),'),
                   src("suite commit d7d7a98, the fix", commit("suite", "d7d7a987cb754221b6c57a5997445628e219851b"),
                       "REA-020 said \"inconsistent\" for a merely unsatisfiable class"),
                   src("testing repo commit 6cdfb14: 03b now forbids REA-020",
                       commit("testing", "6cdfb14a3c2857b61dcb32f49f56a4829b0d0664"),
                       "Forbid REA-020 where the class is unsatisfiable but the ontology is not")],
          notes="Needs Java, and a hash seed under which owlready2 loads (5 here; see C14.06)."),

    Claim("C14.10", "A mistyped manifest role compared nothing, successfully (fixed in 0.24.0)", "14",
          (F, "`consistency-remote` accepted any string as a graph's `role` and ignored all but"), "run",
          same_as="C13.03"),

    # The "smaller ones" table: one claim per row, each pointing at its evidence.
    Claim("C14.11", "--help offers owlrl; asking for it gives a traceback", "14",
          (F, "| At 0.22.0, `--help` offers `--inference owlrl` and `both`, and asking for one gives a Python traceback"),
          "run", same_as="C07.26"),
    Claim("C14.12", "--inference is ignored under --engine sparql", "14",
          (F, "| At 0.22.0, `--inference` reaches the shapes only"), "run", same_as="C07.27"),
    Claim("C14.13", "The near-miss warning listed blank-node identifiers, until 0.24.0", "14",
          (F, "| Up to 0.23.0, the `--own-namespace` near-miss warning lists two blank-node identifiers"), "run",
          same_as="C09.07"),
    Claim("C14.14", "--registry replaces, so @builtin with a house registry is UNMAPPED", "14",
          (F, "| `--sparql` composes but `--registry` replaces"), "run", same_as="C08.24"),
    Claim("C14.15", "One contradiction, two LOG-001s, until 0.24.0", "14",
          (F, "| Up to 0.23.0, `data` and `run` report one contradiction as two `LOG-001`s"), "run",
          same_as="C09.14"),
    Claim("C14.16", "The DSL's TypeError and Quad type, up to 0.16.0", "14",
          (F, "| Up to 0.16.0, the DSL gives unchecked code an internal `TypeError`"), "run", same_as="C08.15"),
    Claim("C14.17", "triplify drove oxi-gen only, up to 0.28.0; tarka from 0.29.0", "14",
          (F, "| Up to 0.28.0, the suite's `triplify` and the extension's *Run Full Triplify* drive `oxi-gen` only"), "run",
          same_as="C10.17"),
    Claim("C14.18", "consistency and pattern-consistency are report-only by default", "14",
          (F, "| `consistency` and `pattern-consistency` exit 0 whatever they find"), "run", same_as="C12.14"),
    Claim("C14.19", "The holos CLI and holosdb defaulted to different validators, up to 0.21.1", "14",
          (F, "| Up to 0.21.1, the `holos validate` command defaults to the `native` engine and `holosdb`'s"),
          "run", same_as="C13.10"),
    Claim("C14.20", "sketch reads every file with the first file's prefixes", "14",
          (F, "| At 0.22.0, when two query files bind one prefix differently, `sketch` reads every file"), "run",
          same_as="C10.29"),

    Claim("C14.21", "Documentation drift, upstream", "14",
          (F, "None of these changes what a tool does. All of them change what a careful reader"), "run",
          steps=[Step(f"{SUITE} checks --help")],
          check=by_version((0, 23, 0), lacks(0, "runs pyshacl", "not a default dependency"),
                           has(0, "'both' runs pyshacl", "not a default dependency")),
          checks="at 0.22.0 the suite's --engine help still says 'both' runs pyshacl and 'native' is not a default "
                 "dependency; from 0.23.0 it says neither",
          sources=[src("suite docs/REPORTS.md says 0.15.0 (see C09.11 for 0.17.0)", file("suite", "docs/REPORTS.md", "18"),
                       "## What changed in 0.15.0"),
                   src("suite docs/REASONING.md", file("suite", "docs/REASONING.md", "134"),
                       "Uses `owlready2` (the `reasoner` extra: `uv sync --extra reasoner`)"),
                   src("suite pyproject.toml at its first commit: owlready2 a base dependency",
                       file("suite", "pyproject.toml", "14", ref="d0ba3679644360c31118295f9ba8738c85111e95"),
                       '"owlready2>=0.51",'),
                   src("extension README up to 0.17.4 names Oxigraph", file("webapp", "README.md", "86", ref="d6deaa6cba957f895563066dbc40709297a2cb5f"),
                       "Oxigraph, `shacl-wasm`, and `eyereasoner` are all"),
                   src("extension README from 0.17.5 to 0.18.0 names HOLOS",
                       file("webapp", "README.md", "86", ref="0c1be110af1175ddc98a354c2010814d39b57902"),
                       "HOLOS (`holos-wasm-node`), `shacl-wasm-node`, and `eyereasoner` are all"),
                   src("extension README from 0.19.0 names one module", file("webapp", "README.md", "86-87"),
                       "HOLOS, the SHACL engine and the OWL 2 RL closure all come from `semops-wasm-node`"),
                   src("testing repo README", file("testing", "README.md", "22"), "18 Turtle files in 10 folders"),
                   src("testing repo README at 7deaf86, before 79c53a2 corrected it",
                       file("testing", "README.md", "31", ref="7deaf86a523fb313ccf47572df4e7276c779e28e"),
                       "All 16 fixtures pass"),
                   src("suite commit 5d59713, 'Bump to 0.18.0': main's head until it was fast-forwarded to 0.23.0, as recorded while drafting",
                       commit("suite", "5d597132779a19dbfb7ccf8891723ca19d49ced3"), "Bump to 0.18.0")],
          notes="The testing repository's `ontologies/` holds 14 folders and 25 Turtle files at 6cdfb14; its "
                "detect.py declares 17 fixtures (C09.19); both counts are the same at 31bda0d. The suite retired "
                "`develop` on 23 October, and `main` is its default branch again."),

    Claim("C14.22", "The registry grew from 50 checks to 61", "14",
          (F, "registry grows, as it did from 50 checks to 61, and the scoped run is the one whose"), "source",
          sources=[src("suite registry.json at v0.8.0", file("suite", "ontology_suite/resources/registry.json", ref="v0.8.0")),
                   src("suite registry.json at v0.14.2", file("suite", "ontology_suite/resources/registry.json", ref="v0.14.2"))],
          notes="Counted from the tagged files: 50 entries at v0.5.0 and v0.8.0, 56 at v0.10.0, 61 from v0.14.2."),

    Claim("C14.23", "Closed: the engines are the toolchain's own", "14",
          (F, "**The engines are the toolchain's own.**"), "run", same_as="C07.22"),
    Claim("C14.24", "Closed: messages on blank nodes", "14",
          (F, "**Messages on blank nodes.**"), "run", same_as="C07.07"),
    Claim("C14.25", "Closed: findings say where they are", "14",
          (F, "**Findings say where they are.**"), "run", same_as="C08.17"),
    Claim("C14.26", "Closed: house rules compose with the built-ins", "14",
          (F, "**House rules compose with the built-ins.**"), "run", same_as="C08.25"),

    Claim("C14.27", "Five suite defects found by the testing repository", "14",
          (F, "**Five suite defects found by the testing repository**"), "source",
          sources=[src("suite commit cd72df1: language-tagged literals, and per-row entities",
                       commit("suite", "cd72df19132e76cb91d3f775943c054d3a1e617a"), "Both found by the sibling fixture repo"),
                   src("suite commit 9defc24: the namespace legend", commit("suite", "9defc24d331866420b6532f407612ed35089d834")),
                   src("testing repo CT-01 README: the legend's false finding, until suite 0.20.0",
                       file("testing", "experiments/SpecificTests/CT-01-iri-template-drift/README.md", "50-52"),
                       "It held one entry until suite 0.20.0."),
                   src("suite commit def9038: the default namespace", commit("suite", "def9038a8d43cfcf421c0c04b90ee0e400cd8df1"),
                       "Found while building an isolated fixture for CT-3"),
                   src("suite commit cae9ef2: --sparql replacing the built-ins",
                       commit("suite", "cae9ef21cf33ceb8eba33ef94da66b32bf810ded"),
                       "Found in exactly that state: the separate testing repo's CI gate config")]),

    Claim("C14.28", "Closed: sh:conforms follows the specification", "14",
          (F, "**`sh:conforms` means what the specification says**, from engine 0.3.0, and the"), "run",
          same_as="C11.04"),
    Claim("C14.29", "Closed: the repair engine keeps blank nodes and base directions", "14",
          (F, "**The repair engine** keeps blank nodes and base directions intact when it writes"), "source",
          same_as="C08.08"),
    Claim("C14.40", "Closed: HOLOS validation leaves the store as it found it, from 0.21.1", "14",
          (F, "**HOLOS validation leaves the store as it found it**, from 0.21.1."), "run", same_as="C13.10"),
    Claim("C14.41", "Closed: three suite defects this edition found, fixed in 0.23.0", "14",
          (F, "**Three suite defects this edition found are fixed in 0.23.0**"), "run", same_as="C07.27",
          notes="The other two are C14.39 (REA-020) and C10.29 and C10.30 (sketch)."),
    Claim("C14.42", "Closed: gates that could not fail, and the DSL's two rough edges", "14",
          (F, "**Gates that could not fail, now can**: the `shacl` CLI refuses to validate"), "run", same_as="C11.29",
          notes="The shacl CLI's refusal is C11.07; the DSL's two fixes are C08.15 and C08.16."),
    Claim("C14.44", "Closed, in part: reasoning without Java", "14",
          (F, "**Reasoning without Java, in part.**"), "run", same_as="C08.35",
          notes="C08.36 is the classification, C08.37 the bounds and C08.38 the profile report; C08.17 is the suite's "
                "default run on that reasoning from 0.35.0, C14.46 the same under two seeds, and C08.19 the suite's "
                "run with HermiT."),
    Claim("C14.45", "Documentation drift, corrected in 0.37.0: shacl --help on --inference owl-rl", "14",
          (F, "SemOps System's `shacl --help` says `--inference owl-rl`"), "run", same_as="C11.31"),
    Claim("C14.30", "Early, but real: policy, rules, a triplifier", "14",
          (F, "**Early, but real:** read access policy at the index scan, with classification,"), "run",
          same_as="C13.06"),

    Claim("C14.31", "Wrong: the migration annotation's direction", "14",
          (F, "**The migration annotation's direction.** Every earlier edition said rename"), "run", same_as="C12.05"),
    Claim("C14.32", "Wrong: REA-022 as the tell in a scoped run", "14",
          (F, "**`REA-022` as the reasoner's tell in a scoped run.**"), "run", same_as="C09.09"),
    Claim("C14.33", "Wrong: the reasoner as flaky", "14",
          (F, "**The reasoner as \"flaky\".**"), "run", same_as="C14.06"),
    Claim("C14.34", "Wrong: the reasoner as an optional extra", "14",
          (F, "**The reasoner as an \"optional extra\".**"), "run", same_as="C07.05"),
    Claim("C14.35", "Wrong: stale numbers", "14",
          (F, "**Stale numbers in my own pages.**"), "source",
          sources=[src("the previous edition's Chapter 8", file("manual", "docs/08-model-and-validate.md", "326", ref=PREV),
                       "close to 300 findings")],
          notes="Today's figures are reproduced in C09.02 (479), C09.04 (23) and C07.22 (22 or 23)."),
    Claim("C14.36", "Wrong: where a CONCAT-built IRI goes", "14",
          (F, "**Where a `CONCAT`-built IRI goes.**"), "run", same_as="C10.05"),
    Claim("C14.37", "Wrong: when rules arrived in the SHACL engine", "14",
          (F, "**When rules arrived in the SHACL engine.**"), "source", same_as="C11.03"),
    Claim("C14.38", "Wrong: the SHACL engine's pass rate", "14",
          (F, "**The pass rate of the SHACL engine**, which I would have written as 426 of 426."), "source",
          same_as="C11.08"),
]


def _load_tally(r, line, outcome, at_least):
    m = re.search(rf"^{re.escape(line)}.*?loaded (\d+) of \d+, failed (\d+) of \d+", r[0].stdout, re.M)
    if not m:
        return False, f"no tally on line {line}"
    n = int(m.group(1) if outcome == "loaded" else m.group(2))
    return ok(n >= at_least, f"line {line} {outcome} {n} times (at least {at_least})",
              f"line {line} {outcome} only {n} times")


def _rea022_message(r, want, unwanted):
    import csv
    path = r.file("out/full_results.csv")
    with open(path, encoding="utf-8", newline="") as f:
        msgs = [x["message"] for x in csv.DictReader(f) if x["check_id"] == "REA-022"]
    if not msgs:
        return False, "no REA-022 finding"
    return all_of(ok(want in msgs[0], f"REA-022 says '{want}'", f"REA-022 message: {msgs[0][:160]!r}"),
                  ok(unwanted not in msgs[0], f"and not '{unwanted}'", f"REA-022 mentions '{unwanted}'"))
