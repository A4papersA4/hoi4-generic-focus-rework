const fs = require('fs');
const path = require('path');

function walk(dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) {
      if (['__logs','node_modules','.git'].includes(e.name)) continue;
      walk(p, out);
    } else out.push(p);
  }
  return out;
}

console.log('=== history/countries add_ideas ===');
for (const p of walk('history/countries')) {
  if (!/\.txt$/i.test(p)) continue;
  const s = fs.readFileSync(p, 'utf8');
  console.log('FILE', p);
  const m = s.match(/add_ideas\s*=\s*\{[\s\S]*?\}/);
  console.log(m ? m[0] : '(no add_ideas)');
  // also check recruit_character / politics presence
}

console.log('\n=== common/ideas files ===');
for (const p of walk('common/ideas')) {
  if (!/\.txt$/i.test(p)) continue;
  const s = fs.readFileSync(p, 'utf8');
  const ids = [...s.matchAll(/^\s*([A-Za-z0-9_]+)\s*=\s*\{/gm)].map(m => m[1]);
  console.log('FILE', p, 'ids:', ids.slice(0, 30).join(', '));
  if (/union_republic_status/i.test(s)) {
    console.log('  HAS union_republic_status');
  }
}

console.log('\n=== localisation union_republic_status ===');
for (const p of walk('localisation')) {
  if (!/\.yml$/i.test(p)) continue;
  const lines = fs.readFileSync(p, 'utf8').split(/\r?\n/);
  for (let i = 0; i < lines.length; i++) {
    if (/union_republic_status/i.test(lines[i])) {
      console.log(p, i+1, lines[i].trim());
    }
  }
}