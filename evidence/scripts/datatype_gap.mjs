// Chapter 7 §7.1: the editor and CI on one sh:datatype constraint.
//
//   node scripts/datatype_gap.mjs data/datatypes
//
// Up to SHACL engine 0.3.8 the lexical form of seven datatypes went unchecked, so
// "not-a-year"^^xsd:gYear satisfied sh:datatype xsd:gYear; 0.3.9 checks them. The
// extension bundled 0.3.8 while CI resolved 0.3.9, so the two disagreed. Since the
// extension's 0.19.0 both sides run one SemOps System release. This validates the
// same data through semops-wasm-node, the module the extension bundles, and through
// shacl-wasm-node built from the same commit, and names the focus node of each result.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

const require = createRequire(import.meta.url);
const dir = process.argv[2];
const shapes = readFileSync(join(dir, 'shapes.ttl'), 'utf8');
const data = readFileSync(join(dir, 'data.ttl'), 'utf8');

for (const name of ['semops-wasm-node', 'shacl-wasm-node']) {
  const { Validator } = require(name);
  const { version } = require(`${name}/package.json`);
  const report = Validator.fromTurtle(shapes).validateTurtle(data, null, 'none');
  const focus = report.results.map((r) => String(r.focusNode ?? r.focus ?? '?').replace('https://example.org/', 'ex:'));
  console.log(`${name} ${version}  conforms=${report.conforms}  results=${report.results.length}  focus=${focus.join(',') || '-'}`);
}
