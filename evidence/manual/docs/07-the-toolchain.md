<p align="center">
  <img src="../../../assets/semantechs-logo-320.png" alt="Semantechs" width="120">
</p>

# 7. The toolchain

> **Annotated edition.** After each claim that has been checked, an *Evidence* line links to the commands, data and output behind it in [EVIDENCE.md](../../EVIDENCE.md#chapter-07), which links back here. The plain edition of this page is [here](../../../docs/07-the-toolchain.md).

> *Part II — The SemOps frame*

When I wrote the first edition of this manual there were two tools: one for the
author's desk and one for the build. There are six now. The count is the least
interesting thing about it, though. What changed is who wrote the engines.

Why would anyone write their own SPARQL engine in 2026? Not for speed. Fast
ones exist, and racing them is a race already lost. The reason is the one this
chapter keeps coming back to. **A lenient engine let a check pass in the
suite's own tests and fail in the field**, and the only way to stop that
happening again was to evaluate the rules on engines that do what the
specification says, and that someone in the room can fix.

<a id="ev-c07-32"></a>*Evidence:* [C07.32 — A lenient engine let a check pass in tests and fail in the field](../../EVIDENCE.md#c07-32) (reproduced: PASS)

| | Role | What it is | Where |
|---|---|---|---|
| **Ontology Development Suite** | The desk | VS Code extension: live diagnostics, outline, graph view, query workbench, and a TypeScript DSL for writing ontologies as code | [`.vsix` from the release](https://github.com/pwin/consolidated-ontology-quality-suite-webapp/releases/tag/v0.19.5) · DSL on npm as [`ontology-suite`](https://www.npmjs.com/package/ontology-suite) · [GitHub](https://github.com/pwin/consolidated-ontology-quality-suite-webapp) |
| **Ontology Quality Suite** | The gate | Python CLI and library: the 61-check registry, OWL2 reasoning, version diffing, change impact and repair, live-store checks, reference docs | PyPI [`ontology-quality-suite`](https://pypi.org/project/ontology-quality-suite/) · [GitHub](https://github.com/pwin/consolidated-ontology-quality-suite-python) |
| **SHACL Engine** | The validator | SHACL in Rust: Python bindings, WebAssembly and a CLI; SHACL-AF rules; 425 of the 426 W3C tests, the exception named | PyPI [`shacl`](https://pypi.org/project/shacl/) · npm [`shacl-wasm`](https://www.npmjs.com/package/shacl-wasm), [`shacl-wasm-node`](https://www.npmjs.com/package/shacl-wasm-node) · CLI from the [releases](https://github.com/pwin/SemopsSystem/releases) |
| **HOLOS** | The store | An RDF 1.2 store with SPARQL 1.2 and access policy enforced at the index scan, and OWL 2 reasoning of its own: profiles, EL classification and DL bounds | PyPI [`holosdb`](https://pypi.org/project/holosdb/) · npm [`holos-wasm`](https://www.npmjs.com/package/holos-wasm), [`holos-wasm-node`](https://www.npmjs.com/package/holos-wasm-node) · CLI from the [releases](https://github.com/pwin/SemopsSystem/releases) |
| **tarka** | The triplifier | CSV, Parquet and Polars data frames to RDF, through TARQL queries or OTTR templates | PyPI [`tarka-rdf`](https://pypi.org/project/tarka-rdf/) · CLI from the [releases](https://github.com/pwin/SemopsSystem/releases) |
| **The testing repository** | The evidence | Deliberately broken ontologies, and a 38-question competency board, asserting what the suite must and must not report | [GitHub](https://github.com/pwin/consolidated-ontology-quality-suite-python-testing) |

The engine, the store and the triplifier are built and released together, as
[SemOps System](https://github.com/pwin/SemopsSystem): one repository, one
version and one CI for all three. Each is still published on its own, under
the names in the table, and `semops-system` on PyPI and `semops-wasm` on npm
carry them in one package, which is how the suite and the extension now take
them. The engines' old repositories no longer release.

Two of these you install on every machine (the extension and the suite). Two
you mostly meet *inside* the others, because the suite and the extension
evaluate on them (the SHACL engine and HOLOS). One replaces a step you already
have (tarka, for triplification). And one you never install at all, but should
read, because it is how the rest are kept honest.

> **Versions this edition was measured against.** Every number in Part III
> comes from running these, between 13 October and 29 December 2026:
>
> | | Version | From |
> |---|---|---|
> | Ontology Quality Suite | **0.35.4** | PyPI `ontology-quality-suite`. Five releases were cut while this edition was being checked, for thirteen defects the checking found: 0.23.0 for three (§7.4, and [Chapter 14](14-coverage-and-gaps.md) §14.4), 0.24.0 for six more, every one of them a case where a run looked cleaner than it was ([Chapter 14](14-coverage-and-gaps.md) §14.6), 0.24.1 for one that 0.24.0 itself introduced ([Chapter 13](13-operate-and-consume.md) §13.1), 0.35.1 for one that 0.34.0 introduced ([Chapter 8](08-model-and-validate.md) §8.4), and 0.35.2, with SemOps System 0.39.1, for two more ([Chapter 8](08-model-and-validate.md) §8.4, [Chapter 10](10-ingest-and-transform.md) §10.4). 0.24.2 and 0.24.3 change no code: they publish the suite's floor on holosdb, `>=0.24` from 0.24.3. 0.25.0 adds `--severity-policy` and `--stringency`, how strict each check is at each stage of a project, applied to finished findings; it moves no figure here. 0.26.0 says when `--shapes` has replaced the suite's shapes; 0.27.0 takes the shapes off pyshacl and refuses a shapes directory the engine will not compile; 0.28.0 stops reporting a domain or range declared as an `owl:unionOf` as a violation on every use, and has `LOG-002` compare values rather than lexical forms. None of the three moves a figure here either. 0.29.0 takes both engines from one package, `semops-system`, and has `triplify` run tarka where it used to need an `oxi-gen` build ([Chapter 10](10-ingest-and-transform.md) §10.3); 0.30.0 computes the OWL 2 RL closure on HOLOS rather than with `owlrl`; 0.31.0 takes SemOps System 0.34.1; 0.32.0 reports `REA-005` and `REA-006` from the contradictions that closure finds and no query sees (§7.1); 0.32.1 and 0.32.2 take SemOps System 0.34.2 and 0.35.0, and move no finding; and 0.32.3 takes 0.36.0, whose OWL 2 RL closure also reports two values of a functional data property and an ill-typed literal. `LOG-002` and `DAT-001` already report those, so the suite leaves them to those checks, and moves no finding either. 0.33.0 takes 0.37.1 or later, and has `docgen` read the ontology in document order, so the page is the same on every run; `docgen --diagrams graphviz` draws its diagrams so that a large hierarchy stays legible ([Chapter 13](13-operate-and-consume.md) §13.3). It moves no finding. 0.33.1 takes 0.38.0, whose `STRDT` keeps the lexical form it is given, so `triplify` writes a cell a TARQL query types with `STRDT` as the CSV has it (`"5000.00"`, not `"5000"`); it moves no finding either. 0.34.0 hands its checks to SemOps System, one `semops check` run in place of its own SHACL and SPARQL arms, and moves no finding on the suite's examples; but a project's own registry stopped the built-in queries running at all, and said nothing, until 0.35.1 ([Chapter 8](08-model-and-validate.md) §8.4). 0.35.0 reasons with SemOps System too: `--reasoner auto` gives `REA-020` to `REA-022` from its OWL 2 reasoning, with no Java and the same answer on every run, where it had tried HermiT first, and `--profile` takes its profile checker ([Chapter 8](08-model-and-validate.md) §8.3). That moves the reasoning findings. 0.35.1 runs a project's queries whether or not its registry has an entry for them, as 0.33 did; 0.35.2 takes 0.39.1, keeps two of those queries' findings on one triple apart, and words REA-020 to REA-022 for both kinds of reasoning; 0.35.3 takes 0.39.2, whose CONSTRUCT writes each triple once, and moves no finding; and 0.35.4 takes 0.39.3, and keeps each OWL 2 profile violation SemOps System reports as its own row, where two on one property had merged into one. Where a fix changed a figure, the manual gives both |
> | Ontology Development Suite | **0.20.4** | `ontology-dev-suite-0.20.4.vsix` from the v0.20.4 release; DSL as npm `ontology-suite` 0.20.0, published with the 0.20.0 extension and unchanged since: it declares its own RDF types, member for member as `@rdfjs/types` has them, where 0.17.3 to 0.19.1 shipped a copy of n3's. 0.16.1 fixes two DSL defects this edition found ([Chapter 8](08-model-and-validate.md) §8.2); 0.17.0 reads the same severity policies as the suite; 0.17.3 says when `checksRegistryPath` replaces the bundled checks; 0.18.0 has the same two fixes as suite 0.28.0. 0.18.1 takes HOLOS and the SHACL engine from one module, `semops-wasm-node`, the WebAssembly build of SemOps System; 0.19.0 runs the reasoning checks and the graph view's inferred overlay on HOLOS's OWL 2 RL closure in place of the EYE reasoner, which had returned no findings at all for an ontology that gave a range to a property used with a literal; 0.19.1 reads RDF/XML with the engine too; 0.19.2 takes SemOps System 0.35.0, by way of 0.34.2, whose tolerant parse no longer loses the rest of a document to a string left open; 0.19.3 takes 0.36.0, and leaves its two new data contradictions to `LOG-002` and `DAT-001` as the suite does; 0.19.4 and 0.19.5 take 0.37.0 and 0.37.2, which change nothing it runs, and 0.19.5 adds a setting for `docgen`'s Graphviz diagrams; 0.20.0 reads and writes RDF with the engine alone, where n3 had parsed first, and takes 0.38.0; 0.20.1 takes 0.39.0, which changes nothing it runs, 0.20.2 takes 0.39.1 and its wording for REA-020 to REA-022; 0.20.3 takes 0.39.2, and its own `VOC-001` counts RDF's and OWL 2's built-in datatypes as declared, as SemOps System's does from 0.39.2; and 0.20.4 takes 0.39.3, which changes nothing it runs. It bundles semops-wasm-node 0.39.3, the same release as the engines below (§7.1) |
> | SHACL Engine | **0.39.3** | PyPI `shacl`; npm `shacl-wasm`, `shacl-wasm-node`; the `shacl` command from the SemOps System v0.39.3 release. 0.3.3 handed the RDFS closure out, which the suite needed for a fix (§7.4); 0.3.4 makes the command line refuse to validate against no shapes ([Chapter 11](11-rules-and-inference.md) §11.1); 0.3.5 puts the severity and every `sh:message` in the readable report; 0.3.6 to 0.3.8 round decimal arithmetic rather than leaving it unbound, and compare and add dates, times and durations by value; 0.3.9 checks the lexical form of seven datatypes `sh:datatype` had let through, `xsd:gYear` among them (§7.1). From 0.31.0 it is released from SemOps System, at that project's version, so the number goes from 0.3.9 to 0.31.0 with nothing between. 0.31.0 also makes it the only SHACL engine HOLOS has; 0.31.1 treats a `$this` inside an RDF 1.2 triple term as the focus node, where it had matched other nodes' statements; 0.34.0 can validate against the OWL 2 RL closure, `inference="owl-rl"`, which the suite does not use (§7.4); and from 0.37.0 the release builds the `shacl` command on its own, so it takes `--inference none` or `rdfs`, as its help says, and leaves `owl-rl` to `semops validate` ([Chapter 11](11-rules-and-inference.md) §11.7); 0.38.0 keeps the lexical form and datatype `STRDT` is given in an `sh:sparql` constraint, as SPARQL has it; 0.39.0 and 0.39.1 change nothing in the engine, 0.39.2's fix to CONSTRUCT, in HOLOS below, reaches an `sh:SPARQLRule`, which is one, and 0.39.3 changes nothing in it |
> | HOLOS | **0.39.3** | PyPI `holosdb`; npm `holos-wasm`, `holos-wasm-node`; the `holos` command from the SemOps System v0.39.3 release. Two releases were cut while this edition was being checked, for defects the checking found: 0.21.1 stopped validation writing into the store ([Chapter 13](13-operate-and-consume.md) §13.2), and 0.22.0 made `holos validate` a gate ([Chapter 11](11-rules-and-inference.md) §11.8). Three followed: 0.23.0 and 0.24.0 send every way of asking a query, from Python, the command line, the server and the browser, through one query pipeline, and 0.24.0 fixes a wrong answer it gave for a zero-length path; 0.25.0 brings five SHACL-SPARQL fixes into its validator; 0.26.0 lets an in-memory store back up to a file, and needs Python 3.11 or later; 0.26.1 to 0.26.4 fix arithmetic and comparison on decimals, dates, times and durations, and let a `COUNT` over one triple pattern stream again; and 0.27.0 has both its validators check the lexical forms `sh:datatype` had let through, so a graph that validated before can fail now. It is released from SemOps System from 0.31.0, as the engine is. 0.31.0 validates with that one SHACL engine, so its `native` validator runs the `sh:sparql` shapes it used to refuse ([Chapter 13](13-operate-and-consume.md) §13.2); 0.32.0 adds OWL 2 RL entailment, `Store.entail(profile="owl-rl")`, which also reports every rule that concludes `false`; 0.34.0 adds 18 GeoSPARQL functions; 0.34.1 stops reading RDF/XML at its first mistake, where it used to read on and misplace what followed; 0.34.2 names the two terms of an OWL 2 RL clash in value order rather than the order they were loaded; 0.35.0 adds `geof:asDGGS`, the last of GeoSPARQL 1.1's 74 functions; and 0.36.0 adds OWL 2 reasoning of its own: `profile` says which OWL 2 profiles a file is in and why not, `classify` classifies OWL 2 EL, and `bounds` bounds what OWL 2 DL entails about individuals. `semops check` runs the reasoning checks from them, without HermiT ([Chapter 8](08-model-and-validate.md) §8.3), and its OWL 2 RL closure reports three kinds of data contradiction it had missed. 0.37.0 adds `parse`, a document's triples in the order it writes them, and a query's algebra; 0.37.1 fixes a wrong answer, an aggregate or `DISTINCT ?p` under `FROM` that read the default graph; 0.37.2 stops `REA-022` calling a class undecided because of a data range no class restricts; and 0.38.0 keeps the lexical form and datatype `STRDT` is given, lays Turtle out for reading on request, removes a graph of any size in batches, and reports its commit limit as a limit rather than as a corrupt store. 0.39.0 changes nothing in HOLOS: it lets `semops check` run only the checks it is given by id, from a project's own registry, shapes and queries, which is how the suite's 0.34.0 hands its checks over; and 0.39.1 keeps two such checks' findings apart in `semops check` when the registry names neither, and words REA-020 to REA-022 for its own reasoning as well as a DL reasoner's ([Chapter 10](10-ingest-and-transform.md) §10.4); 0.39.2 has CONSTRUCT write each triple once, where it had written a triple with a triple term in it once per solution, and could repeat one past a million triples; and 0.39.3 has `semops check` give one REA-010 to REA-012 finding for each OWL 2 profile violation, where a property's domain and range outside a profile as the same construct had merged into one, with one of the two messages at random |
> | tarka | **0.39.3** | PyPI `tarka-rdf`; the `tarka` command from the SemOps System v0.39.3 release. 0.2.0 stopped `run` dropping instances it could not build without saying so ([Chapter 10](10-ingest-and-transform.md) §10.3); 0.3.0 runs TARQL queries that use Jena's property functions, such as `apf:strSplit`, which matched nothing before, and is built on HOLOS's engine; 0.3.1 stops a run whose mandatory OTTR parameter has no column ([Chapter 14](14-coverage-and-gaps.md) §14.4), and adds `--lang` for language-tagged parameters. From 0.31.0 it too is released from SemOps System, and from the suite's 0.29.0 the suite's `triplify` runs it ([Chapter 10](10-ingest-and-transform.md) §10.3). From 0.38.0 a cell a mapping types with `STRDT` keeps the form the CSV gives it |
> | Testing repository | `94d6dea` | `main`, 2 January 2027, which locks suite 0.35.4 and semops-system 0.39.3. Its own runs in [Chapter 9](09-continuous-integration.md) §9.8 were repeated on it |
>
> These move quickly. The suite went from 0.14.2 to 0.35.4 between this
> edition and the last, and the engine underneath every check changed. Yet
> every figure in [Chapter 9](09-continuous-integration.md) came out the
> same, with two exceptions, both the useful kind. 0.24.0 stopped
> reporting one contradiction as two findings, so a few counts came *down*
> by one without any check getting weaker; and 0.35.0's default reasoning
> says, as an Info, what it leaves undecided, so the `run` count went *up*
> by one without any check getting looser. That is no accident, and §7.1 says
> why. Pin your own versions anyway, for the reasons in
> [Chapter 9](09-continuous-integration.md) §9.2.

<a id="ev-c07-01"></a><a id="ev-c07-02"></a>*Evidence:* [C07.01 — The versions every Part III number was measured against](../../EVIDENCE.md#c07-01) (reproduced: PASS) · [C07.02 — The engine changed and Chapter 9's figures did not](../../EVIDENCE.md#c07-02) (cited)

---

## 7.1 The idea: one registry, two runtimes, one set of engines

The suite's quality rules are not code. They are **data**: a `registry.json`
plus a directory of SPARQL `.rq` files and SHACL `.ttl` shape files. The Python
CLI reads that data. The VS Code extension reads *the same data*, copied into
its own `resources/checks-registry/`. Since the end of September both of them
have evaluated it on the same two engines, and since the end of November on one
build of them.

<a id="ev-c07-03"></a>*Evidence:* [C07.03 — One registry: 61 checks in ten categories, 44 SPARQL files and 6 shape files](../../EVIDENCE.md#c07-03) (reproduced: PASS)

```mermaid
%%{init: {'theme':'base','themeVariables':{
  'fontSize':'15px','fontFamily':'Segoe UI, Helvetica, Arial, sans-serif',
  'lineColor':'#14243A','primaryTextColor':'#14243A',
  'edgeLabelBackground':'#FFFFFF'}}}%%
flowchart TD
    REG[("<b>Check registry</b><br/>registry.json<br/>sparql/*.rq · shapes/*.ttl<br/><i>engine-agnostic data</i>")]

    REG --> EXT["<b>VS Code extension</b><br/>semops-wasm-node<br/>HOLOS · SHACL · OWL 2 RL"]
    REG --> CLI["<b>Python CLI</b><br/>semops-system<br/>HOLOS · SHACL · OWL 2 RL<br/>OWL 2 EL · HermiT on request"]

    EXT --> DESK["The desk<br/><i>live diagnostics</i>"]
    CLI --> GATE["The gate<br/><i>exit code</i>"]

    classDef govern fill:#FFF0D6,stroke:#FE8902,stroke-width:2px,color:#14243A;
    classDef human fill:#FFE6DA,stroke:#FD5B1C,stroke-width:2px,color:#14243A;
    classDef ci fill:#D9F4FA,stroke:#02B7D4,stroke-width:2px,color:#14243A;
    class REG govern; class EXT,DESK human; class CLI,GATE ci;
```

The consequence is still the thing to hold on to:

> **The rule that fails your build is the same rule that underlined the problem
> in your editor twenty minutes earlier.**

In the first edition, that sentence meant "the same *data*". By the last
edition the SHACL half also ran on one engine, the Rust validator, compiled
natively for the CLI and to WebAssembly for the editor. Now the SPARQL half
does too: the 44 portable checks run on **holosdb** in Python and on
**semops-wasm-node** in the editor, and so does the OWL 2 RL closure the
reasoning checks read. The rule and the engine are the same on both sides, and
now so is the version: the 0.20.4 extension bundles semops-wasm-node 0.39.3,
and the suite's 0.35.4 release locks semops-system 0.39.3, the WebAssembly and
the native build of one SemOps System release.
Since HOLOS 0.24.0 every way into it, Python's and the editor's included, runs one
query pipeline, so a check is planned the same way on both sides as well as
written the same way.

<a id="ev-c07-04"></a>*Evidence:* [C07.04 — The editor runs the same engines at the same versions](../../EVIDENCE.md#c07-04) (cited)

Until the end of November the versions were only near enough, and the SHACL side
showed what that costs. The 0.18.0 extension bundled shacl-wasm-node 0.3.8, while
a fresh install of the suite resolved `shacl` 0.3.9, which checks the lexical
form of seven datatypes that 0.3.8 accepted whatever they held. So
`"not-a-year"^^xsd:gYear` satisfied `sh:datatype xsd:gYear` in the editor and
failed it in CI. The suite's own shapes use none of the seven, so only your own
shapes could meet the difference. It closed when the extension's 0.18.1 and the
suite's 0.29.0 both took the engines from one SemOps System release, and the
value now fails on both sides. The habit outlives the gap. Whenever one side is
upgraded before the other the versions drift apart again, so when the editor
and CI disagree, compare the engine versions on each side before you go looking
for a bug.

<a id="ev-c07-33"></a>*Evidence:* [C07.33 — sh:datatype xsd:gYear: the editor and CI give one answer since extension 0.18.1](../../EVIDENCE.md#c07-33) (reproduced: PASS)

Why does that matter so much? Because a team whose local linting disagrees with
its CI learns to distrust both. Green locally, red in CI, and the gate becomes
something to work around rather than something that helps. Sharing the rules
as data is what stops the disagreement starting. Sharing the engines is what
stops it creeping back in.

### Why own the engines

Here is the story that decided it, because it is the clearest case I know of a
dependency being *too kind*.

`STY-003` reports a label with no language tag. Its message was built with
`STR(?e)`. SPARQL 1.1 (§17.4.2.5) defines `STR()` for literals and IRIs only,
so `STR()` of a blank node is a type error. And on a real ontology most
labelled things *are* blank nodes: anonymous restrictions and axioms carrying
an `rdfs:label`.

What happened next depended on the engine:

<a id="ev-c07-07"></a>*Evidence:* [C07.07 — STR() of a blank node: lenient, conformant, and the guard](../../EVIDENCE.md#c07-07) (reproduced: PASS)

- **rdflib**, which the suite used, does not raise. It returns the blank
  node's internal identifier, so the message was present and named something
  meaningless that changed on every run.
- **Oxigraph**, which the extension used, raises as the specification says.
  The `CONCAT` errors, the `BIND` leaves the variable unbound, and the message
  vanishes. On the suite's stress fixture, 60 of 65 findings had no message at
  all.

<a id="ev-c07-06"></a>*Evidence:* [C07.06 — STY-003's message vanished on 60 of 65 findings](../../EVIDENCE.md#c07-06) (cited)

Every test in the suite passed throughout. The check fired at the right count,
the right severity and the right focus node. It shipped like that in the
extension. What found it was a new test that ran every check under *two* SPARQL
engines and failed on any disagreement.

The lesson the suite drew is worth borrowing whole. Its own engines now do the
evaluating, and the third-party engines it used to depend on stay in the
development group, as dissenting witnesses:

| Engine that does the work | Checked against | Why keep the witness |
|---|---|---|
| holosdb (SPARQL) | rdflib, pyoxigraph | pyoxigraph is what the extension used to ship, so it speaks for those users |
| `shacl` (SHACL) | pyshacl | pyshacl caught a real regression in the native engine, `isIRI($this)` on blank nodes, in 0.1.5 |
| HOLOS (OWL 2 RL closure) | owlrl | owlrl computed the suite's closure until 0.30.0, and giving the same findings as it is what allowed the switch |

<a id="ev-c07-08"></a>*Evidence:* [C07.08 — pyshacl stays as a witness because it caught a real regression](../../EVIDENCE.md#c07-08) (cited)

> **A dependency's leniency is a defect waiting for a stricter reader.** If
> your checks will ever run somewhere else (a partner's validator, a browser, a
> store), test them under a conformant engine too, and keep the lenient one as
> a witness rather than a judge.

The move had costs, and the suite is candid about them. Blank-node labels are
document-scoped, and different engines rename them, so two arms of one check
stopped agreeing about which anonymous node they meant. The dedup now pairs
anonymous findings by position within *(check, path, value)* instead. A message
must never be built out of a label, so both repositories now render an
anonymous focus node as the literal text `[a blank node]`, identically, so the
two arms still merge. And `--inference owlrl` left the checks path, because
pyshacl was what served it (§7.4).

<a id="ev-c07-09"></a>*Evidence:* [C07.09 — Positional dedup, '[a blank node]' in both repositories, owlrl leaves the checks path](../../EVIDENCE.md#c07-09) (cited)

### Shared does not mean identical

The extension carries an exact copy of the 61-check registry, with the same
ids and the same ten categories. Then it adds six of its own with no CLI
equivalent: `MDL-001`/`002`/`003`, modelling-guidance checks informed by gist,
and since 0.16.0 `MAL-001`/`002`/`003`, which find malformed OWL that earlier
versions of the extension itself wrote. So the editor can flag something CI
never will. That is the right way round.
Advice belongs where the author is, and a build gate should not fail on a
matter of modelling taste. Still, it's worth knowing before someone asks why a
warning they saw while typing never appears in the pipeline.

<a id="ev-c07-10"></a>*Evidence:* [C07.10 — The extension adds six checks of its own: three MDL, three MAL](../../EVIDENCE.md#c07-10) (cited)

### Being in the registry is not the same as being runnable

I got this wrong in an earlier edition, so let me be exact about it. `VOC-001`,
the closed-world vocabulary check in [Chapter 8](08-model-and-validate.md),
moved out of the extension's private extras *into the shared registry*, and I
reported that as "so CI runs it too". It does not. Nothing in the Python
package implements it; only `registry.json` mentions the id.

<a id="ev-c07-11"></a>*Evidence:* [C07.11 — VOC-001 is declared, not runnable, by the CLI](../../EVIDENCE.md#c07-11) (cited)

What the registry is, really, is a **shared vocabulary of findings**: id,
title, severity, category, remediation. Being declared makes a finding
*nameable by both sides*. Being implemented makes it *producible by one*. The
suite's own docs now put it in five words: **the registry declares; the
directories decide.** A query with no registry entry still runs and reports as
`UNMAPPED`. An entry with no file never fires.

<a id="ev-c07-13"></a>*Evidence:* [C07.13 — The registry declares; the directories decide](../../EVIDENCE.md#c07-13) (cited)

Neither side runs all sixty-one. One is the extension's alone, `VOC-001`, on top
of the six `MDL` and `MAL` checks outside the registry. `REA-005` and `REA-006`
were too, until the suite's 0.32.0 took them from the same OWL 2 RL closure.
Eleven are the CLI's alone: `REA-020`/`021`/`022` need a full DL reasoner;
`REA-010`/`011`/`012` are OWL2 profile membership, which the extension computes
but does not report as findings; `CNF-001`/`002`/`005` need a two-graph split
the editor does not have; and `TQL-004`/`005` read a graph only the CLI builds.

<a id="ev-c07-14"></a>*Evidence:* [C07.14 — Eleven CLI-only checks, three extension-only](../../EVIDENCE.md#c07-14) (cited)

A third runtime now runs all sixty-one: SemOps System's own `semops check`,
from 0.36.0, given what each check reads. On the fixture alone it runs 51, and
names the ten that did not run and what they need: five a data graph or TARQL
queries, and five TARQL queries. Its reasoning checks come from HOLOS's own
reasoning, not from HermiT ([Chapter 8](08-model-and-validate.md) §8.3), and from
suite 0.35.0 so do the suite's.

<a id="ev-c07-34"></a>*Evidence:* [C07.34 — semops check runs all sixty-one, given what each reads](../../EVIDENCE.md#c07-34) (reproduced: PASS)

**Both repositories pin their own exception list, and each names the
other's.** That is the part to copy. A shared registry with no such list is a
promise the UI does not keep, because a check that cannot fire is
indistinguishable from a check that found nothing. Publishing the rules is the
easy half. Publishing **what your implementation actually does with them** is
the half that makes the rules trustworthy across an organisational boundary
([Chapter 3](03-across-the-boundary.md)).

### Shared data is not shared behaviour

The registry travels as data, so a test can compare the two copies character
for character, and one does. But a handful of algorithms are written twice,
once in Python and once in TypeScript, and a test that compares files cannot
see them.

The one that proved it decides which text a tool may rewrite: `strip_comments`
in the CLI, behind `--apply-repairs`, and `stripComments` in the extension,
behind rename and find-references. Both shipped the same defect for the same
reason. A scan skipped a line *beginning* with `#` but read a trailing comment
in full, so this line

```turtle
ex:Dog a owl:Class .  # was ex:Dgo, renamed 2026-09-04
```

recorded an occurrence of `ex:Dgo` **inside the remark**. Rename it and the note
explaining the rename was rewritten too, turning a true comment into a false
one. Both sides were fixed in the same week, independently, in two languages,
and nothing noticed they had been wrong together.

The fix is a fixture of sixteen cases that **both repositories carry**, written
by hand from the intent rather than generated from either implementation. That
detail is what makes it work. **A fixture derived from the code only restates
what the code already does, and would have agreed with both ports on the day
they were both wrong.** You will meet the same principle again in
[Chapter 10](10-ingest-and-transform.md), where a tool generates SHACL shapes
from a mapping: useful, and for exactly the same reason unable to tell you the
mapping is wrong.

<a id="ev-c07-15"></a>*Evidence:* [C07.15 — A sixteen-case comment fixture both repositories carry](../../EVIDENCE.md#c07-15) (cited)

The same discipline now runs in the other direction too. The blank-node
message fix and the positional dedup landed in both repositories within hours
of each other, each written against its own stack and each tested end to end
through both real engines. Neither was copied across on trust.

> **Wherever one rule has two runtimes, sort what you share into data and
> behaviour.** Publish the data and compare copies. Guard the behaviour with a
> fixture written from the intent. A conformance suite a vendor generates from
> their own product tells you nothing about whether they agree with anyone
> else.

---

## 7.2 Installing them

### The Python suite

[PyPI](https://pypi.org/project/ontology-quality-suite/) ·
[source](https://github.com/pwin/consolidated-ontology-quality-suite-python) ·
requires Python 3.11+

```bash
pip install ontology-quality-suite
```

or, working from a checkout:

```bash
uv sync
```

That one line now brings both engines, in one package: `semops-system`, which
holds HOLOS and the SHACL engine, is a runtime dependency, not an option.
(`uv sync --extra native-shacl` still parses but installs nothing; plain
`uv sync` used to *uninstall* the native engine and quietly move the default
back to pyshacl, which is why it was promoted.) It also brings `owlready2`, the
bridge to HermiT, which from suite 0.35.0 runs only when asked for, with
`--reasoner hermit`. What is genuinely optional is a **Java runtime** for HermiT
to run in. The default needs neither: the OWL 2 RL closure, the pattern checks
and SemOps System's own OWL 2 reasoning all run on HOLOS, catch the fixture's
deliberate contradiction twice over, and say in a `REA-022` what they leave
undecided. Ask for HermiT without Java and `REA-022` says instead that the DL
reasoner did not run ([Chapter 4](04-from-research-to-industry.md)).

<a id="ev-c07-05"></a><a id="ev-c07-16"></a>*Evidence:* [C07.05 — Both engines are runtime dependencies; owlready2 too; the engine wheels are libraries](../../EVIDENCE.md#c07-05) (reproduced: PASS) · [C07.16 — --extra native-shacl parses but installs nothing](../../EVIDENCE.md#c07-16) (cited)

> **Upgrading a checkout.** `uv pip install --upgrade` does not move a locked
> dependency, because `uv run` re-syncs from `uv.lock`. `uv lock
> --upgrade-package semops-system` is the step. The suite learned this the hard way.
> Its own lock went stale at 0.14.3 for a while without anyone noticing, and
> the 0.22.0 release locked holosdb at 0.15.0 while a fresh install resolved
> 0.16.0, so its tests ran against a version no new user would get.

<a id="ev-c07-17"></a>*Evidence:* [C07.17 — A locked dependency does not move with pip --upgrade](../../EVIDENCE.md#c07-17) (cited)

Two invocation styles appear in this manual:

```bash
ontology-quality-suite <command> ...        # installed entry point
python -m ontology_suite <command> ...      # module form, from a checkout
```

They are equivalent. The module form is used in Part III because that is how
the commands were actually run while writing it.

### The VS Code extension

[Source](https://github.com/pwin/consolidated-ontology-quality-suite-webapp) ·
[latest release](https://github.com/pwin/consolidated-ontology-quality-suite-webapp/releases/latest)

It is not on the Marketplace, so download the `.vsix` from the release and
install it with *Extensions: Install from VSIX…*, or:

```bash
code --install-extension ontology-dev-suite-<version>.vsix
```

Core functionality has **no external runtime dependency at all**: HOLOS, the
SHACL engine and the OWL 2 RL closure are one WebAssembly module,
`semops-wasm-node`. Oxigraph went in 0.13.11, and the `.vsix` dropped from
20.2 MB to 17.5 MB with it. The EYE reasoner went in 0.19.0, and the `.vsix`
went from 17.1 MB to 11.3 MB.

<a id="ev-c07-18"></a>*Evidence:* [C07.18 — Oxigraph went in 0.13.11; the .vsix shrank from 20.2 to 17.5 MB](../../EVIDENCE.md#c07-18) (cited)

> One small packaging lesson rode along. `vsce package --no-dependencies`
> produces an archive that packages and installs without error and **contains
> none of the engines**, because they are loaded from `node_modules` at run
> time. The extension then quietly offers fewer checks. The build now reads its
> own archive back and fails if an engine is missing. The size was the only
> clue the first time.

<a id="ev-c07-19"></a>*Evidence:* [C07.19 — vsce --no-dependencies packages an extension with no engines](../../EVIDENCE.md#c07-19) (cited)

The Python CLI is detected via `ontologySuite.pythonCliPath` or on `PATH`, and
is used only for the commands that genuinely need it: *Run Deep Validation*
(full OWL2 DL reasoning), *Run Full Triplify* (the suite's `triplify`, which
runs tarka from the suite's 0.29.0, though the command's title still names
`oxi-gen`) and *Generate Documentation*. All three degrade gracefully when it is absent.

### The DSL, outside the editor

```bash
npm install --save-dev ontology-suite
```

That makes `import … from 'ontology-suite/dsl'` resolve in CI, in another
editor, or under Node, where `build()` returns the ontology as RDF/JS quads.
Keep it at the same version as the extension. [Chapter 8](08-model-and-validate.md)
§8.2 shows what it is for.

### The engine, the store and the triplifier

All three come from SemOps System, and each comes two ways: as a library from
PyPI (and, for two of them, npm), and as a command from the GitHub release.

```bash
pip install semops-system  # all three in one wheel, and the `semops` command

pip install shacl          # or one at a time: the SHACL engine, as a Python library
pip install holosdb        # HOLOS, as a Python library
pip install tarka-rdf      # tarka, as a Python library (imported as tarka_rdf)

npm install semops-wasm    # HOLOS and the SHACL engine in one module; semops-wasm-node for require()
npm install shacl-wasm     # or shacl-wasm-node, for require()
npm install holos-wasm     # or holos-wasm-node, for require()
```

**The engine wheels are libraries only.** Of the five PyPI packages in this
manual, two install a command: `ontology-quality-suite`, and `semops-system`,
which installs `semops` with every subcommand. `shacl`, `holosdb` and
`tarka-rdf` install none. The `shacl`, `holos` and `tarka` commands used in
Part III come from the [SemOps System releases](https://github.com/pwin/SemopsSystem/releases) on GitHub, built
for Linux, macOS and Windows, each release with a `SHA256SUMS` file. Check it. An earlier edition
said `pip install shacl` brought the command line too; it does not.

<a id="ev-c07-20"></a><a id="ev-c07-21"></a>*Evidence:* [C07.20 — Two packages install a command: the suite and semops-system](../../EVIDENCE.md#c07-20) (reproduced: PASS) · [C07.21 — Each release carries SHA256SUMS](../../EVIDENCE.md#c07-21) (cited)

Watch the names. `shacl` on crates.io is a different project, and so is `tarka`
on PyPI and npm, which is why the Python package is `tarka-rdf`.

That zero-dependency property of the extension is still a governance fact, not
just a convenience. As [Chapter 3](03-across-the-boundary.md) argues, a
validation step that requires a JVM excludes a class of supply-chain partners
from self-service compliance. The same goes for the single-binary engine and
triplifier: a partner can run them without procuring anything.

---

## 7.3 Decision table: question → command

| You want to… | Run | Chapter |
|---|---|---|
| Know if the ontology itself is sound — no data | `ontology` | [8](08-model-and-validate.md) |
| Know which OWL 2 profiles it is in, and why not | `semops profile` | [8](08-model-and-validate.md) |
| Find unsatisfiable classes without Java | `semops classify` | [8](08-model-and-validate.md) |
| Know whether it is consistent, and what certainly follows about its individuals | `semops bounds` | [8](08-model-and-validate.md) |
| Run the full registry against ontology and/or data | `checks` | [8](08-model-and-validate.md), [9](09-continuous-integration.md) |
| Run every check, the reasoning ones included, without Java | `semops check` | [7](07-the-toolchain.md), [8](08-model-and-validate.md) |
| See only findings in terms **you** own | `checks --own-namespace <IRI prefix>` | [9](09-continuous-integration.md) |
| Group findings under questions in your own words | `--themes <file>` | [9](09-continuous-integration.md) |
| Write only the two reports a person and a script read | `--reports minimal` | [9](09-continuous-integration.md) |
| Run your house rules *alongside* the built-in ones | `--sparql my-checks/ --sparql @builtin` | [8](08-model-and-validate.md) |
| Check CSV→RDF queries against the ontology, no CSV needed | `sketch` | [10](10-ingest-and-transform.md) |
| Actually produce RDF from CSV or Parquet | `tarka run` (or `triplify`, which runs tarka for you) | [10](10-ingest-and-transform.md) |
| Load the output straight into a store | `tarka run … --post <GSP endpoint>` | [10](10-ingest-and-transform.md) |
| Assess real triplified data | `data` | [10](10-ingest-and-transform.md) |
| Derive triples with SHACL-AF rules | `shacl … --advanced` | [11](11-rules-and-inference.md) |
| Compare two versions, get MAJOR/MINOR/PATCH | `version-diff` | [12](12-release-and-change.md) |
| Find and auto-repair ontology↔query drift | `consistency` | [12](12-release-and-change.md) |
| Check a controlled-vocabulary layer too | `pattern-consistency` | [12](12-release-and-change.md) |
| Run the checks against a **live** store | `consistency-remote` | [13](13-operate-and-consume.md) |
| Answer a query as a particular person | `holosdb`: `Store.query(…, principal=, policy=)` | [13](13-operate-and-consume.md) |
| Produce something a stakeholder can read | `docgen` | [13](13-operate-and-consume.md) |
| Run everything applicable, one report | `run` | [9](09-continuous-integration.md) |

And the editor-side equivalents, by VS Code command:

| You want to… | Command |
|---|---|
| Start a new ontology with imports wired up | *New Ontology* |
| Add a class in the right place in the hierarchy | *Add Class or Category* / *Add Subclass* / *Add Sibling Class* |
| Write the ontology as a TypeScript script | *Run Ontology Script (.ontology.ts)* |
| Run the registry locally, in-process | *Run Local Checks* |
| See the model as a picture | *Visualize Subject Graph* |
| Draft an ontology and query from a raw CSV | *Infer Ontology + Query from CSV* |
| Preview a transformation against sample rows | *Open Query Workbench* |
| See DL expressivity and OWL2 profile membership | *Show Metrics & DL Expressivity* |
| Escalate to full OWL2 DL reasoning | *Run Deep Validation* |

---

## 7.4 Two flags worth knowing before you start

### `--engine`

`checks`, `data` and `run` accept `--engine`. Since 0.22.0 the choice is
simpler than it was, because there are no longer two SHACL engines to choose
between: `shacl` and `native` are the same thing now, and so are `both` and
`native+sparql`. Both spellings survive because scripts pass them.

All modes, against this manual's fixture with `--own-namespace`, same ontology,
same registry:

<a id="ev-c07-22"></a>*Evidence:* [C07.22 — --engine: native misses QUA-004; sparql and both give 23](../../EVIDENCE.md#c07-22) (reproduced: PASS)

| `--engine` | Findings | Severity split | What it runs |
|---|---|---|---|
| `native` / `shacl` | **22** | 1 V / 21 W | The SHACL shapes only. **Misses `QUA-004`**, which exists only as a SPARQL check |
| `sparql` | **23** | 1 V / 22 W | The `.rq` checks only, on holosdb. The numbers used throughout this manual |
| `native+sparql` / `both` | **23** | 1 V / 22 W | Both, deduplicated. The default |

**Neither formulation is complete alone.** The registry is implemented as 44
SPARQL `.rq` files and 6 SHACL shape files, and they do not cover the same
checks. If you want a single-formulation mode, `sparql` is the one with the
broader registry behind it.

On the unscoped run the three take about 1.7 s (`native`), 2.0 s (`sparql`) and
2.2 s (`native+sparql`), whole process, on the laptop this edition was measured
on. So the choice is not about speed at this size.

<a id="ev-c07-23"></a>*Evidence:* [C07.23 — The engine choice is not about speed at this size](../../EVIDENCE.md#c07-23) (reproduced: PASS)

**The severity lesson is about shape authoring, not engines.** Until 0.6.0
`--engine both` reported 5 Violations where `native+sparql` reported 2 on
identical findings. The shapes declared `sh:severity` *inside* each nested
`sh:sparql [ … ]` block, where SHACL defines it as a property of the
**enclosing shape**. The native engine read it there anyway; pyshacl fell back
to the spec default of `sh:Violation`. With `--fail-on Violation`, a class named
`person_record` failed CI exactly as hard as a logical contradiction. Moving
the declaration onto the shape fixed it.

<a id="ev-c07-24"></a>*Evidence:* [C07.24 — Until 0.6.0 the shapes put sh:severity in the wrong place](../../EVIDENCE.md#c07-24) (cited)

I tripped over the same thing myself while testing the engine for this
edition, one level over. I put `sh:severity sh:Warning` on a node shape, and the
result came from its nested property shape, which still defaulted to
Violation. **Severity belongs to the shape that produces the result.** If your
gate is failing on something you declared `Warning`, look at where the
declaration sits before you blame the engine.

<a id="ev-c07-12"></a><a id="ev-c07-25"></a>*Evidence:* [C07.12 — Severity belongs to the shape that produces the result](../../EVIDENCE.md#c07-12) (reproduced: PASS) · [C07.25 — My own node-shape severity mistake](../../EVIDENCE.md#c07-25) (reproduced: PASS)

> **`--inference owlrl` and `both` are gone from the checks path.** pyshacl
> served them, and the native engine then had no OWL 2 RL reasoner. Downgrading
> silently to RDFS would have dropped findings that depend on OWL 2 RL rules, so
> the suite refuses and points you at the reasoning stage, which builds the
> OWL 2 RL closure, on HOLOS since 0.30.0. At 0.22.0 the refusal came as a
> Python traceback while `--help` still offered both choices. From 0.23.0 they
> are not offered, and asking for one is a one-line usage error. The engine has
> been able to validate against an OWL 2 RL closure since its 0.34.0, but the
> suite does not offer that here either: from 0.31.0 its runners refuse the
> mode, so nothing can reach it by accident.
>
> **And `--inference rdfs` reached only half the suite until 0.23.0.** It was a
> parameter of the SHACL arm alone. Under `--engine sparql` the flag was
> accepted and ignored, so a pipeline asking for it passed having inferred
> nothing. Under the default engine the two arms checked different graphs, and
> their findings were then merged as though they were one run. On the fixture:
>
> | `--engine` | no inference | `rdfs` at 0.22.0 | `rdfs` from 0.23.0 |
> |---|---|---|---|
> | `sparql` | 479 | 479 | 489 |
> | `both` | 479 | 497 | 489 |
>
> I first read the 497 as eighteen extra findings. It was not: closing the graph
> properly gains 21 findings (`STY-003`, `STR-007` and `STR-009` on entailed
> types) and loses 11, because an entailed type also *resolves* a check about an
> untyped resource. 497 described a graph that never existed. From 0.23.0 the
> closure is made once, by the SHACL engine itself (`shacl.rdfs_closure`, new in
> engine 0.3.3, so it cannot disagree with the closure the shapes would have
> made), and every engine reads the result. Expect findings to move in both
> directions when you turn it on; that is the closure working.

<a id="ev-c07-26"></a><a id="ev-c07-27"></a>*Evidence:* [C07.26 — --inference owlrl is refused: a traceback at 0.22.0, a usage error from 0.23.0](../../EVIDENCE.md#c07-26) (reproduced: PASS) · [C07.27 — --inference rdfs: half the suite at 0.22.0, every engine from 0.23.0](../../EVIDENCE.md#c07-27) (reproduced: PASS)

### `--verbose`

Every subcommand takes `-v`/`--verbose`, which prints what each input option
actually resolved to *before* running: which files matched a glob, which
`owl:imports` resolved and from where, which engine ran.

<a id="ev-c07-28"></a>*Evidence:* [C07.28 — --verbose shows what each input resolved to](../../EVIDENCE.md#c07-28) (reproduced: PASS)

Reach for it whenever a result looks surprising, before assuming a bug. Most
"the tool is wrong" reports turn out to be an `owl:imports` that quietly did
not resolve, and `--verbose` shows that in one line. There is a worked instance
of exactly this kind of mistake in [Chapter 9](09-continuous-integration.md),
where an IRI prefix off by one character produced a confidently empty report.

---

## 7.5 The fixture used throughout Part III

Every command in Part III runs against
[`examples/acme_robotics/`](https://github.com/pwin/consolidated-ontology-quality-suite-python/tree/main/examples/acme_robotics)
in the Python suite: a small org chart built on two real, standards-track
vocabularies rather than an invented domain.

| Vocabulary | Used for |
|---|---|
| W3C Organization Ontology (`org:`) | `org:OrganizationalUnit` as the base class for departments |
| FOAF (`foaf:`) | `foaf:Person` as the base for employees; `foaf:name`, `foaf:mbox` |

The fixture is **deliberately imperfect**, with each flaw commented with the
check it demonstrates:

| Term | Flaw | Check it triggers |
|---|---|---|
| `acme:Contractor` | `rdfs:subClassOf acme:Employee` **and** `owl:disjointWith acme:Employee` | `LOG-001`, logically unsatisfiable |
| `acme:hasSkill` | no `rdfs:label`, and no `skos:prefLabel` either | `QUA-001`, `QUA-004` |
| `acme:reports_to` | local name is not lowerCamelCase; no domain or range | `STY-002`, `STR-003` |

Each deliberate flaw produces **exactly one finding**, which is what makes the
fixture usable for teaching: every finding traces to a line someone wrote on
purpose.

<a id="ev-c07-29"></a>*Evidence:* [C07.29 — Each deliberate flaw produces exactly one finding](../../EVIDENCE.md#c07-29) (reproduced: PASS)

The scoped run in [Chapter 9](09-continuous-integration.md) reports **23**, and
the gap is instructive rather than a discrepancy. Eighteen of those 23 are
`QUA-009` and `QUA-010`, nine each: a documentation policy the registry asks
for (a `skos:prefLabel` per language, a `skos:definition`) that this fixture
does not follow. **That is one decision you have not taken, reported nine
times, not nine mistakes.** Telling those two apart is the subject of
[Chapter 9](09-continuous-integration.md) §9.4.

`acme-org-v2.ttl` is a plausible next release. It renames `acme:Engineer` to
`acme:SoftwareEngineer` (a breaking change, *with* a migration annotation) and
adds one genuinely additive class and property. It deliberately leaves the
flaws above untouched, because real releases do not fix everything at once.

<a id="ev-c07-30"></a>*Evidence:* [C07.30 — v2 renames Engineer, with a migration annotation, and adds a class and a property](../../EVIDENCE.md#c07-30) (reproduced: PASS)

Using real external vocabularies rather than toy ones is what makes Chapters 9
and 10 possible. The most valuable lessons in this manual come from the
collision between a general-purpose checker and the conventions real
vocabularies actually use.

---

## 7.6 Where the deeper documentation lives

This manual is the SemOps layer. For tool-level depth:

| Document | Covers |
|---|---|
| Suite [`PRIMER.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/PRIMER.md) | Task-oriented guide, worked examples, CI wiring |
| Suite [`CHECKS.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/CHECKS.md) | All 61 checks, by category |
| Suite [`ARCHITECTURE.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/ARCHITECTURE.md) | Which engine does the work, and why; file loading; benchmarks |
| Suite [`REPORTS.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/REPORTS.md) | What each report is for, where finding positions come from, `--themes` |
| Suite [`EXTENDING.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/EXTENDING.md) | Authoring your own checks; "the registry declares, the directories decide" |
| Suite [`REASONING.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/REASONING.md) | Reasoner backends and their real limitations |
| Suite [`CONSISTENCY_AND_REPAIR.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/CONSISTENCY_AND_REPAIR.md) | Finding-kind → fix-kind → confidence table |
| Suite [`FUSEKI.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/FUSEKI.md) | Live-store manifest spec and Python API (any SPARQL endpoint) |
| Suite [`VERSIONING.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/VERSIONING.md) · [`UPDATING.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python/blob/main/docs/UPDATING.md) | Semver for ontologies; sequencing and rollback |
| Extension [`README.md`](https://github.com/pwin/consolidated-ontology-quality-suite-webapp/blob/main/README.md) · [`TUTORIAL.md`](https://github.com/pwin/consolidated-ontology-quality-suite-webapp/blob/main/TUTORIAL.md) | The extension; Part 11 is the DSL |
| HOLOS [`ACCESS-CONTROL.md`](https://github.com/pwin/SemopsSystem/blob/main/holos/ACCESS-CONTROL.md) · [`holosdb` README](https://github.com/pwin/SemopsSystem/blob/main/holos/crates/holos-python/README.md) | Policy at the scan: the guarantee, and the Python API |
| tarka [`README.md`](https://github.com/pwin/SemopsSystem/blob/main/tarka/README.md) | TARQL, OTTR, data frames, shapes from mappings |
| SHACL Engine [`README.md`](https://github.com/pwin/SemopsSystem/blob/main/shacl/README.md) | Conformance, the `sh:conforms` default, rules, performance |
| SemOps System [`README.md`](https://github.com/pwin/SemopsSystem/blob/main/README.md) · [`versions.toml`](https://github.com/pwin/SemopsSystem/blob/main/versions.toml) | The three engines as one release, and the version every consumer pins |

The testing repository deserves a sentence of its own, because you never install
it and it is the most useful of the lot to *read*.
[`consolidated-ontology-quality-suite-python-testing`](https://github.com/pwin/consolidated-ontology-quality-suite-python-testing)
holds seventeen deliberately broken ontologies, a 38-question competency board
with one folder per question, and a harness asserting which checks each one
must and must not trigger. Its
[`COMMANDS.md`](https://github.com/pwin/consolidated-ontology-quality-suite-python-testing/blob/main/COMMANDS.md)
gives every fixture as both a harness invocation and the equivalent bare CLI
command. [Chapter 9](09-continuous-integration.md) §9.8 is about the practice
it demonstrates.

<a id="ev-c07-31"></a>*Evidence:* [C07.31 — The testing repository: seventeen fixtures, a 38-question board](../../EVIDENCE.md#c07-31) (cited)

---

| ← [6. Stages and stories](06-stages-and-stories.md) | [8. Model and validate →](08-model-and-validate.md) |
|---|---|
