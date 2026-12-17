const fs = require('fs');
const path = require('path');
function walk(dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) {
      if (e.name === '__logs' || e.name === 'node_modules' || e.name === '.git') continue;
      walk(p, out);
    } else out.push(p);
  }
  return out;
}
const roots = ['common', 'events', 'history', 'localisation', '_design'];
const files = roots.flatMap(r => walk(r));
const kws = ['门国', '加盟', 'member', 'puppet', 'set_autonomy', 'annex', '颜色', 'color', 'cosmetic', 'subject', 'overlord'];
for (const p of files) {
  if (!/\.(txt|yml|md|gui|gfx)$/i.test(p)) continue;
  const s = fs.readFileSync(p, 'utf8');
  const hit = kws.some(k => s.includes(k));
  if (!hit) continue;
  // print only decisions/events/scripted/design files that mention strong keywords
  if (/common[\\/]decisions|common[\\/]events|events[\\/]|scripted|_design[\\/]/.test(p)) {
    console.log('FILE', p);
  }
}
