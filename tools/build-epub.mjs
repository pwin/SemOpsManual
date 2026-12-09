/**
 * Build the EPUB edition of the SemOps Manual, for e-readers.
 *
 *   node tools/build-epub.mjs [--skip-render]
 *
 * The same book the A4 edition prints (build-pdf.mjs's assemble() and index), with
 * three differences an e-reader needs: diagrams reflow with the text instead of
 * being sized in millimetres, the page breaks typst understands are left out, and
 * the book is split into one file per chapter. pandoc renders it to EPUB 3.
 * Needs pandoc ($PANDOC); --skip-render reuses build/diagrams/ from an earlier run.
 */
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { BUILD, REPO, assemble, buildIndex, renderDiagrams } from './build-pdf.mjs';

const PANDOC = process.env.PANDOC || 'C:/Program Files/Pandoc/pandoc.exe';
if (!fs.existsSync(PANDOC)) {
  console.error(`missing pandoc: ${PANDOC}\nSet the PANDOC environment variable to its path.`);
  process.exit(1);
}

fs.mkdirSync(BUILD, { recursive: true });
if (!process.argv.includes('--skip-render')) renderDiagrams();

console.log('[2/3] assembling the book');
const chapters = assemble().map((c) => ({
  ...c,
  // A diagram on a small screen is as wide as the text and no wider, which the
  // stylesheet does; a width in millimetres would fight it.
  md: c.md.replace(/(!\[[^\]]*\]\([^)]+\))\{width=\d+mm\}/g, '$1'),
}));
const indexMd = buildIndex(chapters);

const date = new Date().toISOString().slice(0, 10);
const meta = `---
title:
- type: main
  text: "The SemOps Manual"
- type: subtitle
  text: "Running a semantic practice the way you run software"
creator:
- role: author
  text: "Peter Winstanley"
publisher: "Semantechs"
rights: "© 2026 Peter Winstanley; see LICENSE"
lang: en-GB
date: "${date}"
---

`;
const mdPath = path.join(BUILD, 'semops-manual-epub.md');
fs.writeFileSync(mdPath, meta + chapters.map((c) => c.md).join('\n\n') + '\n\n' + indexMd, 'utf8');

console.log('[3/3] rendering the EPUB through pandoc');
const epub = path.join(BUILD, 'SemOps-Manual.epub');
execFileSync(PANDOC, [
  'semops-manual-epub.md',
  // As for the PDF: pandoc's own markdown, and -smart so "--flag" stays literal.
  '--from', 'markdown-smart',
  '--to', 'epub3',
  '--toc', '--toc-depth=2',
  '--split-level=1',
  '--epub-cover-image', path.join(REPO, 'assets', 'semantechs-logo-320.png'),
  '--css', path.join(REPO, 'tools', 'epub.css'),
  '--syntax-highlighting=none',
  '-o', epub,
], { cwd: BUILD, stdio: 'inherit' });
console.log(`\nwrote ${path.relative(REPO, epub)} (${(fs.statSync(epub).size / 1024 / 1024).toFixed(2)} MB)`);
