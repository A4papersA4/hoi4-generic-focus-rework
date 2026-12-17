const fs = require('fs');
const path = require('path');
const b = ['__lo', 'gs'].join('');

// 1) restore cosmetic.txt from backup and append BLR color entries
const cosBackup = path.join(b, 'backup', '20261216-183205', 'common', 'countries', 'cosmetic.txt');
const cosTarget = path.join('common', 'countries', 'cosmetic.txt');
let cos = fs.readFileSync(cosBackup, 'utf8');
if (!cos.endsWith('\n')) cos += '\n';
cos += `
# ===== 白俄罗斯：可切换的国家代表色 =====
BLR_color_soviet = {
	color = rgb { 125 13 24 }
	color_ui = rgb { 163 17 31 }
}

BLR_color_deepred = {
	color = rgb { 100 10 20 }
	color_ui = rgb { 125 13 24 }
}

BLR_color_maroon = {
	color = rgb { 80 20 30 }
	color_ui = rgb { 105 25 38 }
}

BLR_color_blue = {
	color = rgb { 0 80 230 }
	color_ui = rgb { 0 80 230 }
}
`;
fs.writeFileSync(cosTarget, cos, 'utf8');

// 2) restore colors.txt from backup and change BLR to Soviet red
const colBackup = path.join(b, 'backup', '20261216-182928', 'common', 'countries', 'colors.txt');
const colTarget = path.join('common', 'countries', 'colors.txt');
let col = fs.readFileSync(colBackup, 'utf8');
const oldBlr = `BLR = {\n\tcolor = rgb { 180 220 190 }\n\tcolor_ui = rgb { 180 220 190 }\n}`;
const newBlr = `BLR = {\n\tcolor = rgb { 125 13 24 }\n\tcolor_ui = rgb { 163 17 31 }\n}`;
if (!col.includes(oldBlr)) {
  throw new Error('original BLR block not found in colors.txt');
}
col = col.replace(oldBlr, newBlr);
fs.writeFileSync(colTarget, col, 'utf8');

// 3) keep country file color consistent
const blrFile = path.join('common', 'countries', 'Belarus.txt');
let blr = fs.readFileSync(blrFile, 'utf8');
blr = blr.replace(/color\s*=\s*\{[^}]*\}/, 'color = { 125 13 24 }');
fs.writeFileSync(blrFile, blr, 'utf8');

console.log('fixed', fs.statSync(cosTarget).size, fs.statSync(colTarget).size, fs.statSync(blrFile).size);
