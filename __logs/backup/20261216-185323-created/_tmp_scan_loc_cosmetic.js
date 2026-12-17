const fs = require('fs');
const path = require('path');

function walk(dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) {
      if (['__logs', 'node_modules', '.git'].includes(e.name)) continue;
      walk(p, out);
    } else out.push(p);
  }
  return out;
}

const tags = ['UKR','BLR','TSF','KAZ','UZB','TMS','TAJ','KYR'];
const reLoc = /(?:UKR|BLR|TSF|KAZ|UZB|TMS|TAJ|KYR)_(?:pick_|color_decisions)/;

for (const p of walk('localisation')) {
  if (!/\.yml$/i.test(p)) continue;
  const lines = fs.readFileSync(p, 'utf8').replace(/^\uFEFF/, '').split(/\r?\n/);
  const hits = [];
  for (let i = 0; i < lines.length; i++) {
    if (reLoc.test(lines[i])) hits.push((i + 1) + ': ' + lines[i].trim());
  }
  if (hits.length) {
    console.log('LOC', p);
    for (const h of hits) console.log('  ', h);
  }
}

console.log('--- cosmetic color blocks ---');
const cos = fs.readFileSync('common/countries/cosmetic.txt', 'utf8');
const reBlock = /(^|\n)\s*([A-Za-z0-9_]+)\s*=\s*\{[\s\S]*?\n\}/g;
let m;
while ((m = reBlock.exec(cos)) !== null) {
  const id = m[2];
  if (tags.some(t => id.startsWith(t + '_color_'))) {
    console.log('COS', id, m[0].replace(/\s+/g, ' ').slice(0, 120));
  }
}