const fs = require('fs');
function show(p, re) {
  const lines = fs.readFileSync(p, 'utf8').split(/\r?\n/);
  console.log('===== ' + p + ' =====');
  for (let i = 0; i < lines.length; i++) {
    if (re.test(lines[i])) {
      for (let j = Math.max(0, i - 2); j <= Math.min(lines.length - 1, i + 14); j++) {
        console.log((j + 1) + ': ' + lines[j]);
      }
      console.log('---');
      i += 12;
    }
  }
}
show('common/ideas/UKR.txt', /UKR_union_republic_status\s*=/);
show('common/ideas/BLR.txt', /BLR_union_republic_status\s*=/);
show('localisation/simp_chinese/UKR_ideas_l_simp_chinese.yml', /UKR_union_republic_status/);
show('localisation/english/UKR_ideas_l_english.yml', /UKR_union_republic_status/);
show('localisation/simp_chinese/BLR_l_simp_chinese.yml', /BLR_union_republic_status/);
show('localisation/english/BLR_l_english.yml', /BLR_union_republic_status/);

for (const f of [
  'history/countries/UKR - Ukraine.txt',
  'history/countries/BLR - Belarus.txt',
  'history/countries/TSF - Transcaucasian_Soviet_Federative_Socialist_Republic_TSFSR.txt',
  'history/countries/KAZ - Kazakhstan.txt',
  'history/countries/UZB - Uzbekistan.txt',
  'history/countries/TMS - Turkmenistan.txt',
  'history/countries/TAJ - Tajikistan.txt',
  'history/countries/KYR - Kyrgyzstan.txt'
]) {
  const s = fs.readFileSync(f, 'utf8');
  const m = s.match(/add_ideas\s*=\s*\{[\s\S]*?\}/);
  console.log('===== ' + f + ' =====');
  console.log(m ? m[0] : '(no add_ideas)');
  const idx = s.indexOf('set_stability');
  console.log('--- around stability ---');
  console.log(s.slice(Math.max(0, idx - 200), idx + 200));
}