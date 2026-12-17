const fs = require('fs');
const path = require('path');

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) {
      if (e.name === '__logs' || e.name === 'node_modules' || e.name === '.git') continue;
      walk(p, out);
    } else {
      out.push(p);
    }
  }
  return out;
}

// 1) brace balance for common/ + history/ + events/
let bad = 0;
for (const p of walk('common').concat(walk('history')).concat(walk('events'))) {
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

// 2) localisation check
for (const p of walk('localisation')) {
  if (!/\.yml$/i.test(p)) continue;
  const lines = fs.readFileSync(p, 'utf8').replace(/^\uFEFF/, '').split(/\r?\n/);
  let n = 0;
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (!line.trim() || /^\s*l_\w+_chinese\s*:/.test(line) || /^\s*l_english\s*:/.test(line)) continue;
    const m = line.match(/^\s*([A-Za-z0-9_]+)\s*:\d*\s*"(.*)"\s*$/);
    if (!m) { console.log('BADLINE', p, i + 1, JSON.stringify(line)); n++; }
  }
  if (n) bad += n;
}
console.log('total_bad =', bad);

// 3) 搜索所有 decisions 里与附庸/颜色/苏联相关的关键字
for (const p of walk('common/decisions')) {
  if (!/\.txt$/i.test(p)) continue;
  const s = fs.readFileSync(p, 'utf8');
  if (/cosmetic|color|puppet|subject|overlord|SOV|BLR/i.test(s)) {
    console.log('DECISION_FILE', p);
  }
}
