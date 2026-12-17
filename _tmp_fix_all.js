const fs = require('fs');
const SOV = '125 13 24';
const SOV_UI = '163 17 31';
const log = [];

function read(p) { return fs.readFileSync(p, 'utf8'); }
function write(p, c) { fs.writeFileSync(p, c, 'utf8'); }

// 1) BLR history: remove inline set_autonomy block (handled by TSF_on_actions on_startup)
let p = 'history/countries/BLR - Belarus.txt';
let s = read(p);
const b1 = s;
s = s.replace(/# 加盟共和国地位[\s\S]*?set_research_slots = 3/, 'set_research_slots = 3');
if (s !== b1) { write(p, s); log.push('BLR history: removed inline set_autonomy block'); }

// 2) soviet_annex: remove unsupported is_ai = no
p = 'common/decisions/soviet_annex_puppets.txt';
s = read(p);
const b2 = s;
s = s.replace(/^\s*is_ai\s*=\s*no\s*$/m, '');
if (s !== b2) { write(p, s); log.push('soviet_annex: removed is_ai = no'); }

// 3) country files color
const files = {
  'common/countries/Belarus.txt': 'BLR',
  'common/countries/Ukraine.txt': 'UKR',
  'common/countries/Transcaucasian_Soviet_Federative_Socialist_Republic_TSFSR.txt': 'TSF',
  'common/countries/Kazakhstan.txt': 'KAZ',
  'common/countries/Uzbekistan.txt': 'UZB',
  'common/countries/Turkmenistan.txt': 'TMS',
  'common/countries/Tajikistan.txt': 'TAJ'
};
for (const [file, tag] of Object.entries(files)) {
  if (!fs.existsSync(file)) { log.push('missing country file: ' + file); continue; }
  let c = read(file);
  c = c.replace(/color\s*=\s*(?:rgb\s*)?\{[^}]*\}/, `color = { ${SOV} }`);
  if (!/color\s*=/.test(c)) c += `\ncolor = { ${SOV} }\n`;
  write(file, c);
  log.push(`country color ${tag}: ${file}`);
}

// KYR country file may not exist in mod; create a minimal override
const kyrFile = 'common/countries/Kyrgyzstan.txt';
if (!fs.existsSync(kyrFile)) {
  write(kyrFile, `graphical_culture = asian_gfx\ngraphical_culture_2d = asian_2d\n\ncolor = { ${SOV} }\n`);
  log.push('created ' + kyrFile);
} else {
  let c = read(kyrFile);
  c = c.replace(/color\s*=\s*(?:rgb\s*)?\{[^}]*\}/, `color = { ${SOV} }`);
  write(kyrFile, c);
  log.push('updated ' + kyrFile);
}

// 4) colors.txt: set all Soviet republic tags to SOV color; add missing tags
p = 'common/countries/colors.txt';
s = read(p);
const b3 = s;
const tags = ['SOV', 'BLR', 'UKR', 'TSF', 'KAZ', 'UZB', 'TMS', 'TAJ', 'KYR'];
for (const tag of tags) {
  const re = new RegExp('(^|\\n)\\s*' + tag + '\\s*=\\s*\\{[\\s\\S]*?\\n\\}', 'm');
  const block = `${tag} = {\n\tcolor = rgb { ${SOV} }\n\tcolor_ui = rgb { ${SOV_UI} }\n}`;
  if (re.test(s)) {
    s = s.replace(re, (m) => (m.startsWith('\n') ? '\n' : '') + block);
  } else {
    s += `\n${block}\n`;
    log.push('colors.txt: added ' + tag);
  }
}
if (s !== b3) { write(p, s); log.push('colors.txt: updated Soviet republic colors'); }

// 5) cosmetic 'soviet' variants
p = 'common/countries/cosmetic.txt';
s = read(p);
const b4 = s;
function setCosmeticColor(content, id) {
  const re = new RegExp('(^|\\n)\\s*' + id + '\\s*=\\s*\\{[\\s\\S]*?\\n\\}', 'm');
  const block = `${id} = {\n\tcolor = rgb { ${SOV} }\n\tcolor_ui = rgb { ${SOV_UI} }\n}`;
  if (re.test(content)) return content.replace(re, (m) => (m.startsWith('\n') ? '\n' : '') + block);
  log.push('cosmetic not found: ' + id);
  return content;
}
s = setCosmeticColor(s, 'UKR_color_soviet');
s = setCosmeticColor(s, 'TSF_color_crimson');
s = setCosmeticColor(s, 'BLR_color_soviet');
if (s !== b4) { write(p, s); log.push('cosmetic.txt: updated soviet color variants'); }

console.log(log.join('\n'));
console.log('done');
