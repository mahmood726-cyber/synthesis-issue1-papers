// Read-only check that manuscript.md converts to the journal's full-text model without errors (JATS input).
// It writes nothing. The JATS itself is built by the issue preview pipeline (preview/scripts/build.mjs), which rewrites
// shared folders and is not run from this paper folder.
//   node code/jats_readiness.mjs
import path from 'node:path';
import {pathToFileURL, fileURLToPath} from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const paper = path.resolve(here, '..');
const issue = path.resolve(paper, '..', '..');
const {convert} = await import(pathToFileURL(path.join(issue, 'preview', 'scripts', 'convert.mjs')).href);
const REPO = process.env.PLAINJOURNAL || 'C:/Projects/plainjournal';
const {validateFullText} = await import(pathToFileURL(path.join(REPO, 'app/fulltext/model.js')).href);
const r = convert(path.basename(paper), paper);
const bad = validateFullText(r.fullText);
console.log(JSON.stringify({sections: r.fullText.sections.length, references: r.fullText.references.length, authors: r.authors.map((a) => a.name), conversionNotes: r.notes, modelProblems: bad}, null, 1));
process.exit(bad.length ? 1 : 0);
