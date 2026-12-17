const fs = require('fs');
const tags = ['SOV','BLR','UKR','TSF','KAZ','UZB','TMS','TAJ','KYR'];
const colors = fs.readFileSync('common/countries/colors.txt', 'utf8');
for (const tag of tags) {
  const re = new RegExp('(^|\\n)\\s*' + tag + '\\s*=\\s*\\{[\\s\\S]*?\\n\\}', 'm');
  const m = colors.match(re);
  console.log(tag, m ? m[0].replace(/\s+/g, ' ') : 'NOT FOUND');
}
console.log('--- country files ---');
for (const f of ['Belarus.txt','Ukraine.txt','Transcaucasian_Soviet_Federative_Socialist_Republic_TSFSR.txt','Kazakhstan.txt','Uzbekistan.txt','Turkmenistan.txt','Tajikistan.txt','Kyrgyzstan.txt']) {
  const p = 'common/countries/' + f;
  if (!fs.existsSync(p)) { console.log(f, 'MISSING'); continue; }
  const c = fs.readFileSync(p, 'utf8');
  const m = c.match(/color\s*=\s*(?:rgb\s*)?\{[^}]*\}/);
  console.log(f, m ? m[0].replace(/\s+/g, ' ') : 'NO COLOR');
}
console.log('--- BLR history head ---');
console.log(fs.readFileSync('history/countries/BLR - Belarus.txt','utf8').split(/\r?\n/).slice(0,15).join('\n'));
console.log('--- soviet_annex allowed ---');
console.log(fs.readFileSync('common/decisions/soviet_annex_puppets.txt','utf8'));