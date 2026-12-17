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

// 1) brace balance on common/history/events
let bad = 0;
for (const p of walk('common').concat(walk('history'), walk('events'))) {
  if (!/\.(txt|gui|gfx)$/i.test(p)) continue;
  const s = fs.readFileSync(p, 'utf8');
  let d = 0, inStr = false, esc = false, inComment = false;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (inComment) { if (c === '\n') inComment = false; continue; }
    if (inStr) {
      if (esc) { esc = false; continue; }
      if (c === '\\') { esc = true; continue; }
      if (c === '"') inStr = false;
      continue;
    }
    if (c === '#') { inComment = true; continue; }
    if (c === '"') { inStr = true; continue; }
    if (c === '{') d++;
    if (c === '}') { d--; if (d < 0) { console.log('NEG', p, i); bad++; break; } }
  }
  if (d !== 0) { console.log('UNBALANCED', p, 'depth', d); bad++; }
}
console.log('brace_bad =', bad);

// 2) decisions count & sample
const dec = fs.readFileSync('common/decisions/soviet_republic_color_decisions.txt', 'utf8');
const picks = [...dec.matchAll(/\b([A-Z]{3})_pick_(soviet|original|deepred|maroon|crimson)\s*=\s*\{/g)].map(m => m[0]);
console.log('decision pick blocks =', picks.length, '(expect 40)');

// 3) on_actions content
console.log('--- on_actions ---');
console.log(fs.readFileSync('common/on_actions/TSF_on_actions.txt', 'utf8'));

// 4) loc keys duplicate check
const keys = new Map();
let dup = 0;
for (const p of walk('localisation')) {
  if (!/\.yml$/i.test(p)) continue;
  const lines = fs.readFileSync(p, 'utf8').replace(/^\uFEFF/, '').split(/\r?\n/);
  for (let i = 0; i < lines.length; i++) {
    const m = lines[i].match(/^\s*([A-Za-z0-9_.]+)\s*:\d*\s*"/);
    if (!m) continue;
    const k = m[1];
    if (keys.has(k)) { console.log('DUP', k, p, i + 1, 'first', keys.get(k)); dup++; }
    else keys.set(k, p + ':' + (i + 1));
  }
}
console.log('loc_dup =', dup);

// 5) cosmetic blocks for 8 tags * 5 variants
const cos = fs.readFileSync('common/countries/cosmetic.txt', 'utf8');
const tags = ['UKR','BLR','TSF','KAZ','UZB','TMS','TAJ','KYR'];
const vars = ['soviet','original','deepred','maroon','crimson'];
let missing = 0;
for (const t of tags) for (const v of vars) {
  const id = `${t}_color_${v}`;
  const re = new RegExp('(^|\\n)\\s*' + id + '\\s*=\\s*\\{');
  if (!re.test(cos)) { console.log('MISSING cosmetic', id); missing++; }
}
console.log('cosmetic_missing =', missing);

// 6) old decision files check
for (const p of ['common/decisions/UKR_color_decisions.txt','common/decisions/BLR_color_decisions.txt','common/decisions/TSF_decisions.txt']) {
  console.log('OLD', p, JSON.stringify(fs.readFileSync(p,'utf8').slice(0,60)));
}
// 7) category
console.log('--- category ---');
console.log(fs.readFileSync('common/decisions/categories/soviet_republic_color_categories.txt','utf8'));