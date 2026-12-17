const fs = require('fs');
const path = require('path');

const tags = [
  { tag: 'UKR', zh: '乌克兰', en: 'Ukraine', color: '158 26 36', ui: '178 32 44' },
  { tag: 'BLR', zh: '白俄罗斯', en: 'Byelorussia', color: '180 220 190', ui: '180 220 190' },
  { tag: 'TSF', zh: '外高加索', en: 'Transcaucasia', color: '100 18 30', ui: '130 24 38' },
  { tag: 'KAZ', zh: '哈萨克', en: 'Kazakhstan', color: '158 26 36', ui: '158 26 36' },
  { tag: 'UZB', zh: '乌兹别克', en: 'Uzbekistan', color: '145 18 43', ui: '145 18 43' },
  { tag: 'TMS', zh: '土库曼', en: 'Turkmenistan', color: '204 51 51', ui: '204 51 51' },
  { tag: 'TAJ', zh: '塔吉克', en: 'Tajikistan', color: '213 16 46', ui: '213 16 46' },
  { tag: 'KYR', zh: '吉尔吉斯', en: 'Kyrgyzstan', color: '153 76 0', ui: '153 76 0' }
];

const variants = ['soviet', 'original', 'deepred', 'maroon', 'crimson'];
const variantMeta = {
  soviet:   { zh: '苏联红', en: 'Soviet Red',   color: '125 13 24', ui: '163 17 31' },
  deepred:  { zh: '深红',   en: 'Deep Red',     color: '100 10 20', ui: '125 13 24' },
  maroon:   { zh: '栗色',   en: 'Maroon',       color: '80 20 30',  ui: '105 25 38' },
  crimson:  { zh: '绯红',   en: 'Crimson',      color: '145 18 30', ui: '170 24 38' }
};

function write(p, c) { fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, c, 'utf8'); }

// ---------- 1. 统一决议文件 ----------
let dec = 'soviet_republic_color_decisions = {\n\n';
for (const t of tags) {
  dec += `\t# ===== ${t.tag} ${t.zh} =====\n`;
  for (const v of variants) {
    const others = variants.filter(x => x !== v);
    dec += `\t${t.tag}_pick_${v} = {\n`;
    dec += `\t\ticon = GFX_decision_generic_political_address\n`;
    dec += `\t\tcost = 0\n`;
    dec += `\t\tfire_only_once = no\n`;
    dec += `\t\tallowed = { original_tag = ${t.tag} }\n`;
    dec += `\t\tavailable = {\n`;
    dec += `\t\t\tNOT = { has_country_flag = ${t.tag}_pick_${v} }\n`;
    dec += `\t\t}\n`;
    dec += `\t\tcomplete_effect = {\n`;
    dec += `\t\t\tset_cosmetic_tag = ${t.tag}_color_${v}\n`;
    dec += `\t\t\tset_country_flag = ${t.tag}_pick_${v}\n`;
    for (const o of others) dec += `\t\t\tclr_country_flag = ${t.tag}_pick_${o}\n`;
    dec += `\t\t}\n`;
    dec += `\t\tai_will_do = { factor = 0 }\n`;
    dec += `\t}\n\n`;
  }
}
dec += '}\n';
write('common/decisions/soviet_republic_color_decisions.txt', dec);

// 旧决议文件置空（注释），避免重复 ID / 旧分类
for (const p of [
  'common/decisions/UKR_color_decisions.txt',
  'common/decisions/BLR_color_decisions.txt',
  'common/decisions/TSF_decisions.txt'
]) {
  write(p, '# 已合并到 common/decisions/soviet_republic_color_decisions.txt\n');
}

// ---------- 2. 共享分类 ----------
let cat = 'soviet_republic_color_decisions = {\n';
cat += '\ticon = GFX_decision_category_generic_political_actions\n';
cat += '\tpriority = 95\n';
cat += '\tvisible_when_empty = no\n';
cat += '\tallowed = {\n\t\tOR = {\n';
for (const t of tags) cat += `\t\t\toriginal_tag = ${t.tag}\n`;
cat += '\t\t}\n\t}\n';
cat += '\tvisible = { always = yes }\n';
cat += '}\n';
write('common/decisions/categories/soviet_republic_color_categories.txt', cat);

for (const p of [
  'common/decisions/categories/UKR_color_categories.txt',
  'common/decisions/categories/TSF_decision_categories.txt',
  'common/decisions/categories/BLR_color_categories.txt'
]) {
  write(p, '# 已合并到 common/decisions/categories/soviet_republic_color_categories.txt\n');
}

// ---------- 3. cosmetic.txt ----------
let cos = fs.readFileSync('common/countries/cosmetic.txt', 'utf8');
function ensureCosmetic(id, color, ui) {
  const block = `${id} = {\n\tcolor = rgb { ${color} }\n\tcolor_ui = rgb { ${ui} }\n}`;
  const re = new RegExp('(^|\\n)\\s*' + id + '\\s*=\\s*\\{[\\s\\S]*?\\n\\}', 'm');
  if (re.test(cos)) {
    cos = cos.replace(re, (m) => (m.startsWith('\n') ? '\n' : '') + block);
  } else {
    cos += `\n${block}\n`;
  }
}

for (const t of tags) {
  ensureCosmetic(`${t.tag}_color_soviet`, variantMeta.soviet.color, variantMeta.soviet.ui);
  ensureCosmetic(`${t.tag}_color_original`, t.color, t.ui);
  ensureCosmetic(`${t.tag}_color_deepred`, variantMeta.deepred.color, variantMeta.deepred.ui);
  ensureCosmetic(`${t.tag}_color_maroon`, variantMeta.maroon.color, variantMeta.maroon.ui);
  ensureCosmetic(`${t.tag}_color_crimson`, variantMeta.crimson.color, variantMeta.crimson.ui);
}
// 恢复 TSF 旧 crimson 语义（之前误改成苏联色）
ensureCosmetic('TSF_color_crimson', variantMeta.crimson.color, variantMeta.crimson.ui);
write('common/countries/cosmetic.txt', cos);

// ---------- 4. 本地化 ----------
// 清理旧键
const oldLocFiles = [
  'localisation/english/BLR_l_english.yml',
  'localisation/simp_chinese/BLR_l_simp_chinese.yml',
  'localisation/english/TSF_l_english.yml',
  'localisation/simp_chinese/TSF_l_simp_chinese.yml',
  'localisation/english/UKR_country_l_english.yml',
  'localisation/simp_chinese/UKR_country_l_simp_chinese.yml'
];
const oldKeyRe = /^\s*(UKR|BLR|TSF)_(pick_|color_decisions)/i;
for (const p of oldLocFiles) {
  if (!fs.existsSync(p)) continue;
  const lines = fs.readFileSync(p, 'utf8').replace(/^\uFEFF/, '').split(/\r?\n/);
  const kept = lines.filter(l => !oldKeyRe.test(l));
  write(p, '\uFEFF' + kept.join('\n'));
}

let locEn = '\uFEFFl_english:\n';
locEn += ' soviet_republic_color_decisions:0 "Union Republic Colors"\n';
locEn += ' soviet_republic_color_decisions_desc:0 "Change the map color of this Soviet republic."\n';
for (const t of tags) {
  for (const v of variants) {
    const meta = v === 'original' ? { en: 'Original Color' } : variantMeta[v];
    locEn += ` ${t.tag}_pick_${v}:0 "${meta.en}"\n`;
    locEn += ` ${t.tag}_pick_${v}_desc:0 "Change ${t.en}'s map color to ${meta.en}."\n`;
  }
}
write('localisation/english/soviet_republic_colors_l_english.yml', locEn);

let locZh = '\uFEFFl_simp_chinese:\n';
locZh += ' soviet_republic_color_decisions:0 "加盟共和国代表色"\n';
locZh += ' soviet_republic_color_decisions_desc:0 "切换该苏联加盟共和国在地图上的代表色。"\n';
for (const t of tags) {
  for (const v of variants) {
    const meta = v === 'original' ? { zh: '原本颜色' } : variantMeta[v];
    locZh += ` ${t.tag}_pick_${v}:0 "${meta.zh}"\n`;
    locZh += ` ${t.tag}_pick_${v}_desc:0 "将${t.zh}的代表色切换为${meta.zh}。"\n`;
  }
}
write('localisation/simp_chinese/soviet_republic_colors_l_simp_chinese.yml', locZh);

// ---------- 5. on_actions 初始 flag ----------
const onPath = 'common/on_actions/TSF_on_actions.txt';
let on = fs.readFileSync(onPath, 'utf8');
const flags = tags.map(t => `\t\t\t${t.tag} = { set_country_flag = ${t.tag}_pick_soviet }`).join('\n');
if (!on.includes('set_country_flag = UKR_pick_soviet')) {
  on = on.replace(/\t\t\t\}\n\t\t\}/, `\t\t\t}\n\n${flags}\n\t\t}`);
}
write(onPath, on);

console.log('done: decisions, category, cosmetic, localisation, on_actions');