// Writes a layout from the camp editor into the game (entries are [dx, dy] or [dx, dy, turn degrees, x stretch, y stretch]):   node tools/set-camp-layout.js layout.json
// (or pipe it in:   pbpaste | node tools/set-camp-layout.js -). Then commit index.html; once it reaches main it is live.
const fs = require('fs'), path = require('path');
const src = process.argv[2] && process.argv[2] !== '-' ? fs.readFileSync(process.argv[2], 'utf8') : fs.readFileSync(0, 'utf8');
const lay = JSON.parse(src), file = path.join(__dirname, '..', 'index.html'), html = fs.readFileSync(file, 'utf8');
for (const [k, v] of Object.entries(lay)) if (!/^[a-z]+\d*$/.test(k) || !Array.isArray(v) || v.length < 2 || v.length > 5 || !v.every(Number.isFinite) || (v.length > 3 && (v[3] <= 0 || v[4] <= 0))) throw new Error('bad entry ' + k);
const re = /const CAMP_LAYOUT = .*?;   \/\/ CAMP_LAYOUT_JSON/;
if (!re.test(html)) throw new Error('CAMP_LAYOUT line not found in index.html');
fs.writeFileSync(file, html.replace(re, `const CAMP_LAYOUT = ${JSON.stringify(lay)};   // CAMP_LAYOUT_JSON`));
console.log(`index.html: CAMP_LAYOUT set, ${Object.keys(lay).length} groups moved`);
