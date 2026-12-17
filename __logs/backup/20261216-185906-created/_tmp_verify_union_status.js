const fs = require('fs');
const files = [
  ['UKR', 'history/countries/UKR - Ukraine.txt'],
  ['BLR', 'history/countries/BLR - Belarus.txt'],
  ['TSF', 'history/countries/TSF - Transcaucasian_Soviet_Federative_Socialist_Republic_TSFSR.txt'],
  ['KAZ', 'history/countries/KAZ - Kazakhstan.txt'],
  ['UZB', 'history/countries/UZB - Uzbekistan.txt'],
  ['TMS', 'history/countries/TMS - Turkmenistan.txt'],
  ['TAJ', 'history/countries/TAJ - Tajikistan.txt'],
  ['KYR', 'history/countries/KYR - Kyrgyzstan.txt']
];
for (const [tag, p] of files) {
  const s = fs.readFileSync(p, 'utf8');
  const has = /add_ideas\s*=\s*\{[\s\S]*?(union_republic_status)[\s\S]*?\}/.test(s);
  console.log(tag, has ? 'HAS union_republic_status' : 'MISSING');
}
console.log('--- common idea file ---');
console.log(fs.readFileSync('common/ideas/soviet_republic_common.txt', 'utf8'));
console.log('--- loc ---');
console.log(fs.readFileSync('localisation/simp_chinese/soviet_republic_common_l_simp_chinese.yml', 'utf8'));
console.log(fs.readFileSync('localisation/english/soviet_republic_common_l_english.yml', 'utf8'));