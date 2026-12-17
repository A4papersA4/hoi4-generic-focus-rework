const fs = require('fs');
const p = 'common/on_actions/TSF_on_actions.txt';
let s = fs.readFileSync(p, 'utf8');

if (!s.includes('set_country_flag = UKR_pick_soviet')) {
  const tags = ['UKR','BLR','TSF','KAZ','UZB','TMS','TAJ','KYR'];
  const lines = tags.map(t => `\t\t\t${t} = { set_country_flag = ${t}_pick_soviet }`).join('\n');
  // 在 SOV = { ... } 块结束后插入
  s = s.replace(/(\t\t\tSOV = \{[\s\S]*?\n\t\t\t\})/, `$1\n\n${lines}`);
  fs.writeFileSync(p, s, 'utf8');
  console.log('inserted initial flags');
} else {
  console.log('initial flags already present');
}