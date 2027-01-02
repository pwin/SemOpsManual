"""Chapter 8 — Model and validate."""
import re

from ._common import (ACME, OWN, SUITE, TSC, TSX, V1, Claim, Step, all_of, by_check, by_npm, by_version, checks, commit, counts,
                      exit_code, file, has, lacks, nonzero, ok, rows, src, totals)

F = "docs/08-model-and-validate.md"
CUSTOM = f"--registry {ACME}/custom_checks/registry.json --sparql {ACME}/custom_checks/sparql"
# semops follows no owl:imports: the fixture and the local copies of the two vocabularies it imports,
# the ones the suite's --import-dir resolves to, given as files.
CLOSURE = f"--data {V1} --data {ACME}/reference_vocab/org.ttl --data {ACME}/reference_vocab/foaf.rdf"
TRIPLIFY = f"tarka run -q {ACME}/employees.rq -i {ACME}/employees.csv -o {{work}}/employees.ttl"


def _log001_message(csv_rel):
    def check(r):
        row = next((x for x in rows(r.file(csv_rel)) if x["check_id"] == "LOG-001"), None)
        if row is None:
            return False, "no LOG-001 row"
        want_msg = ("is asserted disjoint with its own (transitive) superclass https://acme.example.org/ns/Employee, "
                    "which makes https://acme.example.org/ns/Contractor logically unsatisfiable")
        want_rem = "Remove either the subclass axiom or the disjointness axiom; the two together are contradictory."
        return all_of(ok(want_msg in row["message"], "LOG-001's message reads as quoted",
                         f"LOG-001 message: {row['message']!r}"),
                      ok(row["remediation"].strip() == want_rem, "and its remediation too",
                         f"LOG-001 remediation: {row['remediation']!r}"))
    return check


def _semops_reasoning(csv_rel):
    """semops check's reasoning findings on the fixture: the Violations HermiT gives, and no REA-020 or
    REA-022: on the fixture alone semops's own reasoning leaves nothing undecided (from 0.37.2)."""
    def check(r):
        rs = rows(r.file(csv_rel))
        violations = sorted(x["check_id"] for x in rs if x["severity"] == "Violation")
        rea021 = [x for x in rs if x["check_id"] == "REA-021"]
        rea022 = [x for x in rs if x["check_id"] == "REA-022"]
        return all_of(
            ok(violations == ["LOG-001", "REA-021"], "the Violations are LOG-001 and REA-021",
               f"Violations: {violations}"),
            ok(len(rea021) == 1 and rea021[0]["focus_node"] == f"{OWN}Contractor"
               and "Found by OWL 2 EL classification" in rea021[0]["message"],
               "REA-021 is on acme:Contractor, found by OWL 2 EL classification",
               f"REA-021 rows: {[(x['focus_node'], x['message'][:100]) for x in rea021]}"),
            ok(not rea022, "no REA-022: nothing is left undecided",
               f"REA-022 rows: {[x['message'][:120] for x in rea022]}"),
            ok(not any(x["check_id"] == "REA-020" for x in rs), "no REA-020", "REA-020 is reported"))
    return check


def _findings_txt(rel, *texts):
    def check(r):
        body = r.file(rel).read_text(encoding="utf-8")
        missing = [t for t in texts if t not in body]
        return ok(not missing, f"{rel} contains {', '.join(repr(t) for t in texts)}", f"{rel} lacks {missing}")
    return check


def _unmapped(csv_rel, n):
    def check(r):
        rs = rows(r.file(csv_rel))
        unm = [x for x in rs if x["check_id"] == "UNMAPPED"]
        return all_of(
            ok(len(unm) == len(rs) == n, f"all {n} findings have check id UNMAPPED",
               f"{len(unm)} of {len(rs)} UNMAPPED, expected all {n}"),
            ok(all(x["severity"] for x in unm), "each keeps its severity", "some lost their severity"),
            ok(sum(1 for x in unm if x["message"].strip()) >= n - 2, "nearly all keep their message",
               "messages lost"),
            ok(not any(x["title"] or x["remediation"] for x in unm), "none has a title or a remediation",
               "some have a title or remediation"))
    return check


def _acm001_fault_and_control(csv_rel):
    def check(r):
        rs = rows(r.file(csv_rel))
        acm = [x for x in rs if x["check_id"] == "ACM-001"]
        foci = [x["focus_node"] for x in acm]
        return all_of(
            ok(foci == ["https://acme.example.org/data/employee/E101"],
               "ACM-001 fires on E101 (no ID) and not on E100 (the control)", f"ACM-001 foci: {foci}"),
            ok(bool(acm) and acm[0]["title"] == "Employee missing an employee ID" and
               acm[0]["remediation"].startswith('Add acme:hasEmployeeId "ACM-NNNN"'),
               "with its title and remediation from the merged registry", "title/remediation missing"),
            ok(not any(x["check_id"] == "UNMAPPED" for x in rs), "and no finding is UNMAPPED",
               "UNMAPPED findings present"))
    return check


def _builtin_advice(r):
    """From 0.24.0 the warning names `@builtin`, not the installed tree's path.

    It recommended the absolute site path up to 0.23.0 -- in the releases after
    `@builtin` existed precisely because a committed path is wrong on every
    other machine and wrong again after an upgrade. Checked as "names @builtin
    and no path" rather than by equality, so a reworded warning still passes.
    """
    hit = re.search(r"Pass --sparql (\S+) as well to run both", r[1].stderr)
    named = hit.group(1) if hit else ""
    return ok(named == "@builtin",
              f"the warning recommends {named}",
              f"the warning recommends {named or 'nothing'}, not @builtin")


CLAIMS = [
    Claim("C08.01", "Outline prompts resolve restriction names since 0.14.0", "08",
          (F, "Since 0.14.0 a restriction typed into those prompts resolves its names"), "source",
          sources=[src("extension CHANGELOG, 0.16.0: MAL-003, and Local Checks no longer fails on one",
                       file("webapp", "CHANGELOG.md", "769-770"), "The statements that use a relative IRI are now reported"),
                   src("extension CHANGELOG, 0.14.0", file("webapp", "CHANGELOG.md", "907"),
                       "search it for the regular expression `<[^:>]+>`"),
                   src("extension commit d480ace (first released in v0.14.0)",
                       commit("webapp", "d480ace5adc99616ca36ca563af8feb3cb2fb99d"))]),

    Claim("C08.02", "Run Local Checks reads 44 SPARQL and 6 SHACL files from the 61-check registry", "08",
          (F, "*Run Local Checks* evaluates the 44 SPARQL and 6 SHACL check files"), "run", same_as="C07.03",
          notes="The editor and the CLI read the same registry; C07.03 counts it in the installed suite package."),

    Claim("C08.03", "Six checks only the editor has: three MDL, and since 0.16.0 three MAL", "08",
          (F, "It also runs **six checks the CLI does not have**."), "source",
          sources=[src("extension src/checks/modellingGuidance.test.ts", file("webapp", "src/checks/modellingGuidance.test.ts", "20-24"),
                       "MDL-002: ex:Veterinarian owl:equivalentClass ex:AnimalDoctor"),
                   src("extension src/checks/malformed.ts (0.16.0)", file("webapp", "src/checks/malformed.ts", "10-15"),
                       "MAL-001: a qualified cardinality written with owl:cardinality (or min/max) beside owl:onClass."),
                   src("extension CHANGELOG, 0.16.0", file("webapp", "CHANGELOG.md", "776"),
                       "this extension's own rather than the registry's")],
          notes="Neither family is in the shared registry.json, which is why the CLI cannot produce them."),

    Claim("C08.04", "VOC-001 is declared in the registry but only the extension runs it", "08",
          (F, "It is in the registry; the CLI still cannot produce it."), "source",
          sources=[src("suite tests/test_check_coverage.py, EXTENSION_ONLY_IDS",
                       file("suite", "tests/test_check_coverage.py", "98-101"),
                       "checks/vocabularyChecks.ts -- a closed-world scan of the axiom positions"),
                   src("the same list: REA-005 and REA-006 left it at suite 0.32.0",
                       file("suite", "tests/test_check_coverage.py", "104-106"),
                       "REA-005 and REA-006 were here until this repo's reasoning tier moved to")],
          notes="C08.06 shows the consequence: the CLI reports the typo as STR-001, never as VOC-001."),

    Claim("C08.05", "Eleven checks the editor cannot produce, two held back explicitly", "08",
          (F, "**Eleven go the other way.**"), "source",
          sources=[src("extension registryCoverage.test.ts, CLI_ONLY", file("webapp", "src/checks/registryCoverage.test.ts", "33-65"),
                       "'TQL-004', 'TQL-005',"),
                   src("the same test: a query it cannot run is not counted",
                       file("webapp", "src/checks/registryCoverage.test.ts", "101-109"),
                       "make the CLI_ONLY list above assert something false while still passing")],
          notes="CLI_ONLY lists REA-020, REA-021, REA-022, REA-010, REA-011, REA-012, CNF-001, CNF-002, CNF-005, "
                "TQL-004 and TQL-005: eleven."),

    Claim("C08.06", "The CLI catches the typo as STR-001, not VOC-001", "08",
          (F, "Run against that file, the CLI reports `STR-001`; `VOC-001` is not among its findings."), "run",
          data=["data/typo/typo-data.ttl"],
          steps=[Step(f"{SUITE} checks --data data/typo/typo-data.ttl --engine sparql --out-dir {{work}}/typo "
                      f"--fail-on never --reports minimal"),
                 Step("python scripts/summarise_findings.py {work}/typo/full_results.csv --by focus --check STR-001")],
          check=checks(counts("typo/full_results.csv", {"STR-001": 1}, exact=False),
                       has(1, "value=https://acme.example.org/ns/Empolyee"),
                       lambda r: ok("VOC-001" not in by_check(r.file("typo/full_results.csv")),
                                    "no VOC-001 finding", "VOC-001 present")),
          checks="STR-001 fires once, on acme:Empolyee; VOC-001 does not appear"),

    Claim("C08.07", "Sixteen checks offer a Quick Fix", "08",
          (F, "Sixteen checks offer a one-click lightbulb repair"), "source",
          sources=[src("extension resources/checks-registry/repairs/manifest.json",
                       file("webapp", "resources/checks-registry/repairs/manifest.json"), "PRJ-REQUIRED")],
          notes="The manifest's `checks` object has 16 keys: LOG-003, MDL-001, MDL-002, MDL-003, PRJ-REQUIRED, "
                "QUA-001, QUA-002, QUA-004, QUA-005, QUA-007, STR-001, STR-002, STR-005, STR-007, STR-008, STY-003."),

    Claim("C08.08", "Blank nodes cross the repair boundary as skolem IRIs", "08",
          (F, "**It nearly renamed every blank node in the file.**"), "source",
          sources=[src("extension CHANGELOG, 0.13.11", file("webapp", "CHANGELOG.md", "1035"),
                       "Blank nodes now cross the boundary as IRIs and come back as blank nodes"),
                   src("extension commit e4583b9", commit("webapp", "e4583b9a9d47f678bba2e5efaba7b7d0b21ca504"))]),

    Claim("C08.09", "A literal's base direction survives a repair since 0.13.12", "08",
          (F, "**It dropped a literal's base direction.**"), "source",
          sources=[src("extension CHANGELOG, 0.13.12", file("webapp", "CHANGELOG.md", "991"),
                       "datatype from `rdf:dirLangString` to `rdf:langString` in the user's own file"),
                   src("extension commit e3364fc (first released in v0.13.12)",
                       commit("webapp", "e3364fc5bf6b7a7c5028d5e868b5b3c12164ae2c"))]),

    Claim("C08.10", "Refactoring masks comments since 0.13.5", "08",
          (F, "All three depend on one decision, *which text counts as code*"), "source",
          sources=[src("extension commit 71981b4 (first released in v0.13.5)",
                       commit("webapp", "71981b41283528abbd6fa509a2ffa8c3bd231270"),
                       "Stop reading CURIEs out of comments"),
                   src("extension CHANGELOG, 0.13.5", file("webapp", "CHANGELOG.md", "1160"), "a line whose *first* non-space character was `#`")]),

    Claim("C08.11", "The unresolved-import warning names where it looked", "08",
          (F, "It now names the directory it searched and how"), "source",
          sources=[src("extension CHANGELOG, 0.13.5", file("webapp", "CHANGELOG.md", "1210"),
                       "It now names the directory it searched and how many ontology files it found")]),

    Claim("C08.12", "The DSL script type-checks and builds against the npm package", "08",
          (F, "Verified against the published 0.20.0 package."), "run",
          scripts=["scripts/dsl/acme.ontology.ts"],
          steps=[Step("node -p \"require('./node_modules/ontology-suite/package.json').version\""),
                 Step(f"{TSC} scripts/dsl/acme.ontology.ts"),
                 Step(f"{TSX} scripts/dsl/acme.ontology.ts {{work}}/acme.ttl"),
                 Step('python scripts/query_file.py {work}/acme.ttl "SELECT (COUNT(*) AS ?triples) WHERE { ?s ?p ?o }"')],
          check=checks(has(0, "0.20.0"), exit_code(1, 0), exit_code(2, 0), exit_code(3, 0)),
          checks="the installed package is 0.20.0; tsc reports no errors; the script runs and writes Turtle",
          needs=["node"],
          notes="The script is the manual's listing plus the lines that write the Turtle to a file, with SemOps "
                "System's engine: semops-wasm-node's serialize takes build().quads as they are, with no cast. "
                "C08.16 checks the same for n3's Writer."),

    Claim("C08.13", "tsc refuses a bare string as a datatype range (TS2322)", "08",
          (F, "**The type checker catches a mistake of kind.**"), "run",
          scripts=["scripts/dsl/bad-range.ontology.ts"],
          steps=[Step(f"{TSC} scripts/dsl/bad-range.ontology.ts")],
          check=checks(nonzero(0), has(0, "error TS2322: Type 'string' is not assignable to type 'DatatypeRef'.")),
          checks="tsc exits non-zero with TS2322, 'string' not assignable to 'DatatypeRef'",
          needs=["node"],
          notes="The manual quotes the error at line 16 of its first draft; this file is shorter, so the line "
                "and column differ."),

    Claim("C08.14", "The gate catches the contradiction in the script's output", "08",
          (F, "**The gate catches a mistake of logic.**"), "run",
          steps=[Step(f"{TSX} scripts/dsl/acme.ontology.ts {{work}}/acme.ttl"),
                 Step(f"{SUITE} ontology --ontology {{work}}/acme.ttl --out-dir {{work}}/gate --fail-on Violation "
                      f"--reports minimal", env={"PYTHONHASHSEED": "0"})],
          check=checks(exit_code(1, 1), counts("gate/full_results.csv", {"LOG-001": 1}, exact=False),
                       _findings_txt("gate/findings.txt", "LOG-001   Violation Class https://acme.example.org/ns/Contractor")),
          checks="the ontology stage exits 1, with LOG-001 on acme:Contractor in findings.txt",
          needs=["node"]),

    Claim("C08.15", "Unchecked code: an internal TypeError up to 0.16.0, an error naming the mistake from 0.16.1", "08",
          (F, "**Code the checker did not see still gets an error, and since 0.16.1 a useful"), "run",
          steps=[Step(f"{TSX} scripts/dsl/bad-range.ontology.ts")],
          check=checks(nonzero(0), by_npm(
              "ontology-suite", (0, 16, 1),
              has(0, "defdatatypeproperty('hasEmployeeId'): range takes a datatype, made with datatype('xsd:string') "
                     "say, and was given the string"),
              has(0, "TypeError: Cannot convert undefined or null to object"))),
          checks="tsx exits non-zero. Up to 0.16.0 with 'TypeError: Cannot convert undefined or null to object'; from "
                 "0.16.1 with an error naming the function, the argument and what it was given",
          needs=["node"],
          sources=[src("extension commit 2f1a6ce (0.16.1)", commit("webapp", "2f1a6ce960f60b1d77bd16f5655cabcc43f78d42"),
                       "Check the DSL's arguments, so unchecked code gets an error that names its mistake")]),

    Claim("C08.16", "build().quads and n3's Writer: TS2345 up to 0.16.0, no cast needed from 0.16.1", "08",
          (F, "**`build().quads` goes straight to n3's `Writer` from 0.16.1**"), "run",
          scripts=["scripts/dsl/writer-types.ts"],
          steps=[Step(f"{TSC} scripts/dsl/writer-types.ts")],
          check=by_npm("ontology-suite", (0, 16, 1), exit_code(0, 0),
                       checks(nonzero(0), has(0, "error TS2345"), has(0, "termType"))),
          checks="the README's usage, without a cast, under strict TypeScript with @types/n3. Up to 0.16.0, tsc exits "
                 "non-zero with TS2345, naming the missing termType; from 0.16.1 it compiles",
          needs=["node"],
          sources=[src("extension commit dbb0cdf (0.16.1)", commit("webapp", "dbb0cdf74ed2180c58c05b8068311be2bc3e07c7"),
                       "Give the DSL's Quad the RDF/JS shape, so build().quads goes to n3's Writer uncast")]),

    Claim("C08.17", "ontology reports 3 findings, the same on every run, and findings.txt quotes the lines", "08",
          (F, "That first report is new since the last edition"), "run",
          claim="From 0.35.0, with no Java and under seed 0, `ontology` reports LOG-001 and REA-021 on acme:Contractor "
                "and REA-022 on the ontology. findings.txt quotes line 47 for the first two and line 20, the "
                "ontology's header, for REA-022. Up to 0.34.x, when HermiT did not run, it reported LOG-001 and "
                "REA-022, the second under 'not located'.",
          scripts=["scripts/without_java.py"],
          steps=[Step(f"python scripts/without_java.py {SUITE} ontology --ontology {V1} --import-dir {ACME} "
                      f"--out-dir {{work}}/ontology", env={"PYTHONHASHSEED": "0"})],
          check=checks(has(0, "findings.txt (start here -- what, where, and the source line)"),
                       by_version((0, 35, 0),
                                  checks(totals(0, 3, 2, 0, 1),
                                         _findings_txt("ontology/findings.txt", "3 finding(s): 2 Violation, 1 Info",
                                                       "-- located: 3 finding(s) at 2 place(s)",
                                                       "> 47 | acme:Contractor a owl:Class ;",
                                                       "48 |     rdfs:subClassOf acme:Employee ;",
                                                       "> 20 | <https://acme.example.org/ns/1.0.0>",
                                                       "REA-021   Violation <https://acme.example.org/ns/Contractor> is "
                                                       "unsatisfiable: no individual can be an instance of it. Found by "
                                                       "OWL 2 EL classification.",
                                                       "REA-022   Info      semops has no full OWL 2 DL reasoner, and its "
                                                       "own reasoning left undecided whether any other class is "
                                                       "unsatisfiable")),
                                  checks(totals(0, 2, 1, 0, 1),
                                         _findings_txt("ontology/findings.txt", "2 finding(s): 1 Violation, 1 Info",
                                                       "> 47 | acme:Contractor a owl:Class ;",
                                                       "48 |     rdfs:subClassOf acme:Employee ;",
                                                       "-- not located: 1 finding(s)",
                                                       "REA-022  Info  External DL reasoner unavailable"))),
                       _log001_message("ontology/full_results.csv")),
          checks="from 0.35.0, 3 findings (2 V, 1 I): LOG-001 and REA-021 at line 47, REA-022 at line 20, with "
                 "REA-021 found by OWL 2 EL classification and REA-022 naming what that leaves undecided; up to "
                 "0.34.x, 2 findings (1 V, 1 I), REA-022 not located. LOG-001's message and remediation read as "
                 "the manual quotes them",
          notes="Java is hidden and the seed is 0, the conditions that stopped HermiT up to 0.34.x (C14.06, C14.08). "
                "From 0.35.0 neither matters to the default, which reasons with SemOps System's own OWL 2 "
                "reasoning: C14.46 runs it under seeds 0 and 5."),

    Claim("C08.18", "LOG-001's message is a model of what a message should be", "08",
          (F, "No description-logic background is needed to act on that."), "run", same_as="C08.17"),

    Claim("C08.19", "With --reasoner hermit and HermiT running: REA-021, and up to 0.22.0 a false REA-020", "08",
          (F, "**You may see a different second finding.**"), "run",
          steps=[Step(f"{SUITE} ontology --ontology {V1} --import-dir {ACME} --reasoner hermit "
                      f"--out-dir {{work}}/seed5 --reports minimal", env={"PYTHONHASHSEED": "5"}),
                 Step("python scripts/summarise_findings.py {work}/seed5/full_results.csv")],
          check=by_version((0, 23, 0),
                           checks(totals(0, 2, 2, 0, 0),
                                  counts("seed5/full_results.csv", {"LOG-001": 1, "REA-021": 1})),
                           checks(totals(0, 3, 3, 0, 0),
                                  counts("seed5/full_results.csv", {"LOG-001": 1, "REA-020": 1, "REA-021": 1}))),
          checks="with HermiT running, at 0.22.0: 3 Violations, LOG-001, REA-020 and REA-021; from 0.23.0: 2, LOG-001 "
                 "and REA-021. No REA-022 either way",
          notes="`--reasoner hermit` asks for HermiT, which `auto` tried first up to 0.34.x. C14.06 shows how the "
                "hash seed decides whether it runs; C14.39 why REA-020 was wrong."),

    Claim("C08.20", "--profile is off by default and repeatable", "08",
          (F, "**Want a specific OWL2 profile checked?**"), "run",
          steps=[Step(f"{SUITE} ontology --help")],
          check=has(0, "--profile"), checks="`ontology --help` lists --profile"),

    Claim("C08.35", "semops check, under seed 0 and with no Java: LOG-001 and REA-021, as HermiT gives", "08",
          (F, "**Or reason without Java.**"), "run",
          claim="From SemOps System 0.36.0, `semops check` reports the two Violations the suite gives with HermiT "
                "running, LOG-001 and REA-021 on acme:Contractor, under the hash seed that stops HermiT and with no "
                "Java at all. From 0.37.2 its own reasoning leaves nothing undecided on the fixture alone, so there "
                "is no REA-022.",
          scripts=["scripts/without_java.py"],
          steps=[Step(f"python scripts/without_java.py semops check {V1} --format csv --fail-on never "
                      f"--out {{work}}/semops.csv", env={"PYTHONHASHSEED": "0"}),
                 Step("python scripts/summarise_findings.py {work}/semops.csv")],
          check=checks(has(0, "java on PATH now: none"), _semops_reasoning("semops.csv")),
          checks="with Java hidden, the Violations are LOG-001 and REA-021, REA-021 on acme:Contractor and found by "
                 "OWL 2 EL classification; there is no REA-020, and no REA-022",
          notes="semops is a Rust binary, so PYTHONHASHSEED cannot reach it. Seed 0 is set to match C08.17, the "
                "suite's run without HermiT; C08.19 is the suite's run with it, which gives the same two Violations. "
                "0.36.0 also reported REA-022 here, for the fixture's data ranges, which no class restricts and which "
                "cannot hide an unsatisfiable class (SemopsSystem#159). With the two imported vocabularies, 43 "
                "axioms are outside OWL 2 EL (C08.36), and semops check reports REA-022 for them."),

    Claim("C08.36", "semops classify: acme:Contractor unsatisfiable, the ontology consistent, and possibly incomplete", "08",
          (F, "`REA-021` comes from OWL 2 EL classification"), "run",
          steps=[Step(f"semops classify {CLOSURE}"),
                 Step(f"semops classify {CLOSURE} --fail-on-unsatisfiable")],
          check=checks(exit_code(0, 0),
                       has(0, "OWL 2 EL classification: consistent, 37 classes, possibly incomplete",
                           "possibly incomplete: 43 axioms outside OWL 2 EL were left out",
                           "unsatisfiable: <https://acme.example.org/ns/Contractor>"),
                       exit_code(1, 1)),
          checks="over the fixture and its two imports: consistent, acme:Contractor unsatisfiable, 43 axioms outside "
                 "OWL 2 EL left out and said to be; exit 0, and 1 with --fail-on-unsatisfiable",
          notes="semops follows no owl:imports, so the two vocabularies the fixture imports are given as files: the "
                "local copies the suite's --import-dir resolves to."),

    Claim("C08.37", "semops bounds: the ontology is consistent, and nothing is undecided", "08",
          (F, "`semops bounds` answers the other question"), "run",
          steps=[Step(f"semops bounds {CLOSURE}")],
          check=checks(exit_code(0, 0),
                       has(0, "OWL 2 bounds: consistent: the upper bound built a model", "undecided: none")),
          checks="the upper bound builds a model, so the fixture with its imports is consistent; nothing is undecided",
          notes="C14.39 has HermiT, asked directly through owlready2, finding the same ontology consistent."),

    Claim("C08.38", "semops profile: two OWL 2 DL violations in the fixture, 93 with its imports, none naming its terms", "08",
          (F, "`semops profile` gives all four verdicts at once"), "run",
          scripts=["scripts/owl_profile_breakdown.py"],
          steps=[Step(f"semops profile --data {V1}"),
                 Step(f"semops profile --data {V1} --require DL"),
                 Step(f"python scripts/owl_profile_breakdown.py {ACME}")],
          check=checks(exit_code(0, 0),
                       has(0, "OWL 2 DL: not in profile: 2 violations",
                           "<http://www.w3.org/ns/org#OrganizationalUnit> is used as a class but not declared as one",
                           "<http://xmlns.com/foaf/0.1/Person> is used as a class but not declared as one"),
                       exit_code(1, 1),
                       has(2, "OWL 2 DL: not in, 93 violations of its own",
                           "OWL 2 DL violations by rule: datatype 11, reserved 2, undeclared 61, unparsed 19",
                           "OWL 2 DL violations naming a term in https://acme.example.org/ns/: 0")),
          checks="alone, two violations, the imported classes undeclared; exit 1 with --require DL; with the imports, "
                 "93 violations (61 undeclared, 19 unparsed, 11 datatype, 2 reserved), none naming a fixture term",
          notes="The script calls owl_profile, the function behind `semops profile`, from semops-system's Python "
                "package, to count the violations by rule rather than by reading 93 lines."),

    Claim("C08.21", "checks reports 479 findings against the fixture", "08",
          (F, "this reports **479 findings** (55 Violations, 340 Warnings, 84 Infos),"), "run", same_as="C09.02"),

    Claim("C08.22", "A project tree alone now warns that 42 built-in checks did not run", "08",
          (F, "Point the CLI at that directory on its own and listen to what it says:"), "run",
          steps=[Step(TRIPLIFY),
                 Step(f"{SUITE} checks --ontology {V1} --data {{work}}/employees.ttl {CUSTOM} --engine sparql "
                      f"--out-dir {{work}}/acm001 --reports minimal")],
          check=checks(totals(1, 0, 0, 0, 0),
                       has(1, "WARNING: --sparql replaced the suite's own query tree: 1 project check(s) ran "
                              "and 42 built-in check(s) did not."),
                       _builtin_advice, lacks(1, "site-packages")),
          checks="0 findings, and the warning names 1 project check and 42 built-in ones; from 0.24.0 it "
                 "recommends @builtin and names no filesystem path, where up to 0.23.0 it recommended the "
                 "installed tree's absolute site path",
          needs=["tarka-cli"]),

    Claim("C08.23", "Until 0.18.0 that run was silent; the testing repo's gate was in that state", "08",
          (F, "Until 0.18.0 that run was silent."), "source",
          sources=[src("suite commit cae9ef2 (first released in v0.18.0)",
                       commit("suite", "cae9ef21cf33ceb8eba33ef94da66b32bf810ded"),
                       "the separate testing repo's CI gate config named eight CMP-* queries, its merged registry "
                       "declared 61 checks, and the gate reported a clean run")]),

    Claim("C08.24", "With @builtin and a one-entry registry, every built-in finding is UNMAPPED: 512 from 0.35.2", "08",
          (F, "**But the registry still replaces rather than composes.**"), "run",
          steps=[Step(TRIPLIFY),
                 Step(f"{SUITE} checks --ontology {V1} --data {{work}}/employees.ttl {CUSTOM} --sparql @builtin "
                      f"--engine sparql --out-dir {{work}}/out --reports minimal --fail-on never")],
          check=by_version((0, 35, 2), checks(totals(1, 512, 65, 363, 84), _unmapped("out/full_results.csv", 512)),
                           by_version((0, 35, 1), checks(totals(1, 491), _unmapped("out/full_results.csv", 491)),
                                      by_version((0, 34, 0), checks(totals(1, 0, 0, 0, 0), lacks(1, "UNMAPPED")),
                                                 checks(totals(1, 491), _unmapped("out/full_results.csv", 491))))),
          checks="from 0.35.2, 512 findings (65 V, 363 W, 84 I), every one with check id UNMAPPED; each keeps its "
                 "severity and (all but two) its message; none has a title or remediation. 491 up to 0.33.x and "
                 "at 0.35.1; at 0.34.0 and 0.35.0, no findings at all, and nothing on the console said why",
          notes="0.34.0 handed the checks to one so.check_text call, with checks= set to the registry's ids, "
                "here ACM-001 alone, and SemOps System keeps only the checks named. Found while measuring this "
                "edition and fixed in 0.35.1 (suite #18): when a query folder holds a query the registry has no "
                "entry for, the suite names no checks, so every query runs, as `semops check` runs them. 0.35.2, on "
                "SemOps System 0.39.1, keeps two unlisted checks' findings on one triple apart (SemOps #187), where "
                "their one id had merged them: 512, the count and severities the embedded registry gives on the same "
                "files, and the same findings but for rdflib's blank-node labels.",
          needs=["tarka-cli"]),

    Claim("C08.25", "A merged registry names every finding, and ACM-001 fires on its fault only", "08",
          (F, "(the built-in entries plus your own) as a generated file, pass that to"), "run",
          data=["data/house-rule/missing-id.ttl"],
          scripts=["scripts/merge_registry.py"],
          steps=[Step(f"python scripts/merge_registry.py {ACME}/custom_checks/registry.json {{work}}/merged-registry.json"),
                 Step(f"{SUITE} checks --ontology {V1} --data data/house-rule/missing-id.ttl "
                      f"--registry {{work}}/merged-registry.json --sparql {ACME}/custom_checks/sparql --sparql @builtin "
                      f"--engine sparql --out-dir {{work}}/out --reports minimal --fail-on never"),
                 Step("python scripts/summarise_findings.py {work}/out/full_results.csv --by focus --check ACM-001")],
          check=checks(has(0, "61 built-in + 1 project = 62 entries"), _acm001_fault_and_control("out/full_results.csv")),
          checks="the merged registry has 62 entries; ACM-001 fires on E101 and not on its control E100, with its "
                 "own title and remediation; nothing is UNMAPPED"),

    Claim("C08.26", "The warning named the site path @builtin was made to avoid, until 0.24.0", "08",
          (F, "Up to 0.23.0 the warning above recommended passing the"), "run", same_as="C08.22"),

    Claim("C08.27", "Checks are discovered by walking the directory", "08",
          (F, "**Checks are discovered by walking the directory**"), "source",
          sources=[src("suite commit cae9ef2", commit("suite", "cae9ef21cf33ceb8eba33ef94da66b32bf810ded"),
                       "Discovery is filesystem-based and consults the registry only afterwards, so a query with no "
                       "entry still runs and reports UNMAPPED, and an entry with no file never fires at all.")],
          notes="C08.24 shows the first half: queries with no registry entry still ran, and reported UNMAPPED."),

    Claim("C08.28", "Every full run writes cucumber.json", "08",
          (F, "**Fill in the cucumber fields.**"), "run", same_as="C09.10"),

    Claim("C08.29", "Guard a label with isBlank; COALESCE is the weaker fix", "08",
          (F, "**Never build a message out of a label.**"), "run", same_as="C07.07"),

    Claim("C08.30", "CT-39 asserts that a finding names something findable", "08",
          (F, "board row, CT-39, whose whole assertion is that a finding names something a"), "source",
          sources=[src("testing repo CT-39 README",
                       file("testing", "experiments/SpecificTests/CT-39-finding-names-something-findable/README.md", "1"),
                       "CT-39 — A finding names something a reader can find")]),

    Claim("C08.31", "sh:severity on a node shape does not reach its property shapes", "08",
          (F, "**Put `sh:severity` on the shape that produces the result.**"), "run", same_as="C07.12"),

    Claim("C08.32", "Four checks shipped that matched nothing", "08",
          (F, "The suite has shipped four checks"), "source",
          sources=[src("suite commit 2f4950c", commit("suite", "2f4950c4436868fb6ea203c0ce271727b256cfef"),
                       "matched nothing (REA-001's symmetry assumption, DAT-001's UNION of FILTER-only branches, "
                       "EFF-002's unjoined $this, and DAT-001's boolean branch above)")]),

    Claim("C08.34", "inverse(p): the inline inverse, new in the DSL at 0.16.0", "08",
          (F, "restriction builder also takes `inverse(p)`, the inline inverse that `MDL-001`"), "run",
          scripts=["scripts/dsl/inverse.ontology.ts"],
          steps=[Step(f"{TSC} scripts/dsl/inverse.ontology.ts"),
                 Step(f"{TSX} scripts/dsl/inverse.ontology.ts {{work}}/inverse.ttl"),
                 Step("python scripts/query_file.py {work}/inverse.ttl \"PREFIX owl: <http://www.w3.org/2002/07/owl#> "
                      "PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> SELECT ?inverseOf ?filler WHERE { "
                      "<https://example.org/cars/CarPart> rdfs:subClassOf ?r . ?r owl:onProperty ?p ; owl:someValuesFrom "
                      "?filler . ?p owl:inverseOf ?inverseOf }\"")],
          check=checks(exit_code(0, 0), exit_code(1, 0),
                       has(2, "https://example.org/cars/hasPart", "https://example.org/cars/Car")),
          checks="the script type-checks and builds; CarPart's restriction is on an anonymous [ owl:inverseOf "
                 "car:hasPart ], with Car as the filler, and no named inverse property is minted",
          needs=["node"],
          sources=[src("extension CHANGELOG, 0.16.0", file("webapp", "CHANGELOG.md", "790"),
                       "Manchester's `inverse p some C`, written as OWL 2 does with `[ owl:inverseOf p ]`")]),

    Claim("C08.33", "How the editor behaviour was established", "08",
          (F, "**How the editor behaviour in this chapter was established.**"), "argument",
          notes="A statement of method. The extension's unit tests were run on a Windows checkout of "
                f"[534ce51]({commit('webapp', '534ce517f9aabc0c27d33f1af5eb85f88296a16f')}) (the 0.16.1 release), "
                "with core.autocrlf on: 56 files, 509 tests, all passing, which matches the release's own count "
                f"([CHANGELOG]({file('webapp', 'CHANGELOG.md', '92')})). At 0.16.0 "
                f"([02ffaf6]({commit('webapp', '02ffaf6c35dae3e2b47fff9f723e501d24dc26cf')})) the same run gave 55 "
                "files and 466 tests, all passing. The DSL claims (C08.12–C08.16, C08.34) are "
                "reproduced here from the npm package."),
]
