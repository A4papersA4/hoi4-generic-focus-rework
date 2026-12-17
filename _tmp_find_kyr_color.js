const fs = require('fs');
const path = require('path');
function walk(d, o=[]) {
  for (const e of fs.readdirSync(d, {withFileTypes:true})) {
    const p = path.join(d, e.name);
    if (e.isDirectory()) {
      if (['__logs','node_modules','.git'].includes(e.name)) continue;
      walk(p, o);
    } else o.push(p);
  }
  return o;
}
for (const p of walk('.')) {
  if (!/\.(txt|md|yml|json)$/i.test(p)) continue;
  const s = fs.readFileSync(p, 'utf8');
  if (/KYR/i.test(s) && /(color|rgb)/i.test(s)) {
    console.log('FILE', p);
    const lines = s.split(/\r?\n/);
    for (let i=0;i<lines.length;i++) {
      if (/KYR/i.test(lines[i]) || (/rgb/i.test(lines[i]) && i>0 && /KYR/i.test(lines[i-1]))) {
        console.log(' ', i+1, lines[i].trim());
      }
    }
  }
}
// also print any 'KYR = {' block in colors files
for (const p of walk('common')) {
  if (!/colors\.txt$/i.test(p)) continue;
  const s = fs.readFileSync(p,'utf8');
  const m = s.match(/KYR\s*=\s*\{[\s\S]*?\n\}/);
  console.log('COLORS_FILE', p, m ? m[0].replace(/\s+/g,' ') : 'no KYR block');
}