const fs = require('fs');
const path = require('path');

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) {
      if (e.name === '__logs' || e.name === 'node_modules' || e.name === '.git') continue;
      walk(p, out);
    } else out.push(p);
  }
  return out;
}

// colors.txt entries for Soviet republics
const colors = fs.readFileSync('common/countries/colors.txt', 'utf8');
for (const tag of ['SOV','BLR','UKR','TSF','KAZ','UZB','TMS','TAJ','KYR']) {
  const re = new RegExp('(^|\\n)' + tag + '\\s*=\\s*\\{[\\s\\S]*?\\}', 'm');
  const m = colors.match(re);
  console.log('COLOR', tag, m ? m[0].replace(/\s+/g, ' ') : 'NOT FOUND');
}

// cosmetic tags existing
const cos = fs.readFileSync('common/countries/cosmetic.txt', 'utf8');
const cosTags = [...cos.matchAll(/^\s*([A-Za-z0-9_]+)\s*=\s*\{/gm)].map(m => m[1]).filter(x => /color|soviet|SOV/i.test(x));
console.log('COSMETIC_MATCH', cosTags.join(', '));

// search set_cosmetic_tag across common + events + history
for (const p of walk('common').concat(walk('events'), walk('history'))) {
  if (!/\.(txt|gui|gfx)$/i.test(p)) continue;
  const s = fs.readFileSync(p, 'utf8');
  if (/set_cosmetic_tag|cosmetic_tag/i.test(s)) {
    console.log('COSMETIC_USE', p);
    for (const line of s.split(/\r?\n/)) {
      if (/set_cosmetic_tag|cosmetic_tag/i.test(line)) console.log('   ', line.trim());
    }
  }
}

// search decisions mentioning subject/puppet/annex and SOV
for (const p of walk('common/decisions')) {
  if (!/\.txt$/i.test(p)) continue;
  const s = fs.readFileSync(p, 'utf8');
  if (/annex|puppet|subject|overlord|faction|加盟|附庸/i.test(s)) {
    console.log('DECISION_REL', p);
  }
}

// check BLR tag registration in mod
for (const p of walk('common/country_tags')) {
  const s = fs.readFileSync(p, 'utf8');
  if (/\bBLR\b/.test(s)) console.log('TAG_HAS_BLR', p);
}
console.log('country_tags files:', walk('common/country_tags').join(', '));

// print BLR country file
console.log('--- Belarus.txt ---');
console.log(fs.readFileSync('common/countries/Belarus.txt', 'utf8'));

// print BLR ideas
console.log('--- ideas/BLR.txt ---');
console.log(fs.readFileSync('common/ideas/BLR.txt', 'utf8'));
