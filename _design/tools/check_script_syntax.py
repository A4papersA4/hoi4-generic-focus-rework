# -*- coding: utf-8 -*-
"""工程体检器 / whole-mod sanity checks.

覆盖四类「改了但没生效」的常见原因，全部是静态可判定的：
  1. Clausewitz 脚本结构：/* */ 块注释（引擎不支持）、花括号不平衡、引号未闭合。
  2. 编码：.txt/.gui/.gfx 必须是 UTF-8；.yml 必须是 UTF-8 with BOM。
  3. 本地化键：格式必须是 ` KEY:0 "文本"`；全工程同一个键只能出现一次。
  4. 加载目录卫生：common/ events/ history/ interface/ 下不允许出现
     .bak/.orig/.tmp/.log/.py 之类非脚本文件。

用法（在 mod 根目录）：
  py -3 _design\\tools\\check_script_syntax.py
  py -3 _design\\tools\\check_script_syntax.py --verbose
退出码：0 干净；1 有 error；2 只有 warning。
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    sys.stdout.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 不参与加载的目录 / 第三方工具工程
SKIP_DIRS = {'_design', '_disabled', '_archive', 'common_country_change',
             '.paradoxart', '.git', '__pycache__'}

LOADED = ('common', 'events', 'history', 'interface', 'localisation')
SCRIPT_EXT = ('.txt', '.gui', '.gfx', '.asset')
STRAY_EXT = ('.bak', '.orig', '.tmp', '.old', '.log', '.py', '.ps1', '.json',
             '.dds.bak', '.rej', '.swp')

KEY_RE = re.compile(r'^\s*([A-Za-z0-9_.\-]+):(\d*)\s+"')


def walk(base, pattern):
    for path in glob.glob(os.path.join(base, '**', pattern), recursive=True):
        rel = os.path.relpath(path, ROOT)
        top = rel.split(os.sep)[0]
        if top in SKIP_DIRS:
            continue
        yield path, rel


def strip_hash_comments(text):
    out = []
    for line in text.split('\n'):
        out.append(line.split('#', 1)[0])
    return '\n'.join(out)


def check_script(path, rel):
    problems = []
    raw = open(path, 'rb').read()
    try:
        text = raw.decode('utf-8')
    except UnicodeDecodeError as e:
        return [('error', rel, '0', '不是 UTF-8：%s' % e)]

    stripped = strip_hash_comments(text)
    if '/*' in stripped or '*/' in stripped:
        line_no = stripped[:stripped.index('/*')].count('\n') + 1 if '/*' in stripped else 0
        problems.append(('error', rel, str(line_no),
                         '出现 /* */ 块注释——Clausewitz 不支持，请改用 # 行注释'))

    depth, line = 0, 1
    first_underflow = None
    for ch in stripped:
        if ch == '\n':
            line += 1
        elif ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth < 0 and first_underflow is None:
                first_underflow = line
                depth = 0
    if first_underflow:
        problems.append(('error', rel, str(first_underflow), '多余的 }（先于 { 闭合）'))
    if depth != 0:
        problems.append(('error', rel, 'EOF', '有 %d 个 { 未闭合（文件结束时 depth=%d）' % (depth, depth)))

    # 逐行奇偶引号检查：奇数个 " 说明字符串没闭合（本地化文本里常见）
    for i, l in enumerate(stripped.split('\n'), 1):
        if l.count('"') % 2 == 1:
            problems.append(('warn', rel, str(i), '本行 " 数量为奇数，疑似字符串未闭合：%s' % l.strip()[:80]))
    return problems


def check_yml(path, rel, seen_by_lang):
    problems = []
    parts = rel.split(os.sep)
    lang = parts[1] if len(parts) > 2 else '_'
    seen = seen_by_lang.setdefault(lang, {})
    raw = open(path, 'rb').read()
    if not raw.startswith(b'\xef\xbb\xbf'):
        problems.append(('error', rel, '1', '缺少 UTF-8 BOM，中文会变方块/乱码'))
    try:
        text = raw.decode('utf-8-sig')
    except UnicodeDecodeError as e:
        return problems + [('error', rel, '0', '不是 UTF-8：%s' % e)]

    for i, l in enumerate(text.split('\n'), 1):
        s = l.strip()
        if not s or s.startswith('#'):
            continue
        if s.startswith('l_') and s.rstrip().endswith(':'):
            continue  # 语言头 l_simp_chinese:
        m = KEY_RE.match(l)
        if not m:
            problems.append(('error', rel, str(i), '键行格式不对，应为 ` KEY:0 "文本"`：%s' % s[:80]))
            continue
        key, ver = m.group(1), m.group(2)
        if ver not in ('', '0'):
            problems.append(('warn', rel, str(i), '版本号应为 0：%s' % key))
        if key in seen:
            problems.append(('error', rel, str(i), '重复本地化键 %s（首次出现在 %s）' % (key, seen[key])))
        else:
            seen[key] = rel
        # 字符串里不允许真实换行：本行引号必须成对
        if s.count('"') < 2 or s.count('"') % 2 == 1:
            problems.append(('error', rel, str(i), '引号不成对/文本被换行截断：%s' % s[:80]))
    return problems


def check_stray(base):
    problems = []
    for top in LOADED:
        d = os.path.join(ROOT, top)
        if not os.path.isdir(d):
            continue
        for path in glob.glob(os.path.join(d, '**', '*'), recursive=True):
            if not os.path.isfile(path):
                continue
            name = os.path.basename(path)
            low = name.lower()
            if any(low.endswith(ext) for ext in STRAY_EXT):
                problems.append(('error', os.path.relpath(path, ROOT), '-',
                                 '加载目录里出现非脚本文件，可能被引擎当脚本解析'))
    return problems


def main():
    verbose = '--verbose' in sys.argv
    problems = []

    scripts = list(walk(ROOT, '*.txt')) + list(walk(ROOT, '*.gui')) + list(walk(ROOT, '*.gfx'))
    ymls = list(walk(ROOT, '*.yml'))

    for path, rel in scripts:
        problems += check_script(path, rel)

    seen_keys = {}
    for path, rel in ymls:
        problems += check_yml(path, rel, seen_keys)

    problems += check_stray(ROOT)

    errors = [p for p in problems if p[0] == 'error']
    warns = [p for p in problems if p[0] == 'warn']

    print('ROOT     =', ROOT)
    print('scripts  = %d 个 .txt/.gui/.gfx' % len(scripts))
    print('yml      = %d 个' % len(ymls))
    print('loc keys = %s' % ', '.join('%s:%d' % (k, len(v)) for k, v in sorted(seen_keys.items())))
    print()

    for tag, rel, line, msg in errors + warns:
        if tag == 'warn' and not verbose and len(warns) > 20:
            continue
        print('[%s] %s:%s  %s' % (tag.upper(), rel, line, msg))

    print()
    print('ERROR = %d   WARN = %d' % (len(errors), len(warns)))
    if errors:
        return 1
    return 2 if warns else 0


if __name__ == '__main__':
    sys.exit(main())
