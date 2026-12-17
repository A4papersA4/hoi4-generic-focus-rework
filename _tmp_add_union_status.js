const fs = require('fs');
const path = require('path');

// 1) 公共 idea 定义
const ideaFile = 'common/ideas/soviet_republic_common.txt';
const ideaContent = `ideas = {
	country = {
		union_republic_status = {
			allowed = {
				OR = {
					tag = TSF
					tag = KAZ
					tag = UZB
					tag = TMS
					tag = TAJ
					tag = KYR
				}
			}
			removal_cost = -1
			picture = generic_political_support
			modifier = {
				communism_drift = 0.01
				political_power_factor = -0.05
			}
		}
	}
}
`;
fs.mkdirSync(path.dirname(ideaFile), { recursive: true });
fs.writeFileSync(ideaFile, ideaContent, 'utf8');

// 2) 本地化
const locEn = `\uFEFFl_english:
 union_republic_status:0 "Union Republic Status"
 union_republic_status_desc:0 "Union Republic Status: nominal sovereignty, real power held by Moscow. Political power -5%, communist drift +0.01/day."
`;
const locZh = `\uFEFFl_simp_chinese:
 union_republic_status:0 "加盟共和国地位"
 union_republic_status_desc:0 "加盟共和国地位：名义主权，实权受莫斯科节制。政治点 -5%，共产倾向 +0.01/日。"
`;
fs.writeFileSync('localisation/english/soviet_republic_common_l_english.yml', locEn, 'utf8');
fs.writeFileSync('localisation/simp_chinese/soviet_republic_common_l_simp_chinese.yml', locZh, 'utf8');

// 3) 给缺 buff 的 6 国加 add_ideas
const targets = [
  'history/countries/TSF - Transcaucasian_Soviet_Federative_Socialist_Republic_TSFSR.txt',
  'history/countries/KAZ - Kazakhstan.txt',
  'history/countries/UZB - Uzbekistan.txt',
  'history/countries/TMS - Turkmenistan.txt',
  'history/countries/TAJ - Tajikistan.txt',
  'history/countries/KYR - Kyrgyzstan.txt'
];

for (const p of targets) {
  let s = fs.readFileSync(p, 'utf8');
  if (/union_republic_status/.test(s)) continue;

  if (/add_ideas\s*=\s*\{/.test(s)) {
    // 在已有的 add_ideas 块里补一行
    s = s.replace(/(add_ideas\s*=\s*\{)/, `$1\n\tunion_republic_status`);
  } else {
    // 没有 add_ideas：插在 set_popularities 前；没有则追加到末尾
    if (/set_popularities\s*=/.test(s)) {
      s = s.replace(/(set_popularities\s*=)/, `add_ideas = { union_republic_status }\n\n$1`);
    } else {
      s += `\nadd_ideas = { union_republic_status }\n`;
    }
  }
  fs.writeFileSync(p, s, 'utf8');
}

console.log('done');