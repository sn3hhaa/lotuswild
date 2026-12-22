// Exact, must-match-once source edits: node tools/dev/rep.mjs edits.mjs (default export: [[file, old, new], ...])
import fs from 'fs'; import { pathToFileURL } from 'url'; const E = (await import(pathToFileURL(process.argv[2]))).default, F = {}; let bad = 0;
E.forEach(([f, a, b], i) => { const s = F[f] ??= fs.readFileSync(f, 'utf8'), n = s.split(a).length - 1; if (n !== 1) { console.log(`edit ${i} in ${f}: ${n} matches: ${a.slice(0, 70)}`); bad++; return; } F[f] = s.replace(a, () => b); });
if (!bad) for (const f in F) fs.writeFileSync(f, F[f]); console.log(bad ? 'nothing written' : `ok ${E.length} edits`);
