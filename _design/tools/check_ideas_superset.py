# -*- coding: utf-8 -*-
"""国策奖励精神「加法链」检查器 / idea swap-chain superset checker.

规则来源：_design/开发纲领.md §1.2.3「每一级必须是上一级的严格超集」。

检查思路（按真实机制，不靠命名后缀猜）：
  1. 解析 common/ideas/*.txt 里每个 idea 的 modifier / equipment_bonus / research_bonus。
  2. 扫描 common/ + events/ 下所有 .txt 里的 swap_ideas 块，取出 (remove_idea, add_idea) 对。
  3. 对每个对断言 add_idea 的修正项是 remove_idea 的严格超集：
     不能丢项，不能把正向值改小、把负向值改大（成本类修正符越小越好）。
     例外：① 设计表明确要求「一项换一项」的对（TRADEOFF）；② 最后一级把 debuff 归零。
  4. 额外列出「同名前缀但用的是 add_ideas」的组合，它们不是升级链，只做提示。

用法（在 mod 根目录）：
  py -3 _design\\tools\\check_ideas_superset.py
退出码：BREAKS == 0 返回 0，否则 1。
"""
import glob
import os
import re
import sys

try:  # Windows 控制台默认不是 UTF-8，中文提示会变乱码
    sys.stdout.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IDEA_FILES = sorted(glob.glob(os.path.join(ROOT, 'common', 'ideas', '*.txt')))
SCRIPT_FILES = sorted(
    glob.glob(os.path.join(ROOT, 'common', '**', '*.txt'), recursive=True)
    + glob.glob(os.path.join(ROOT, 'events', '*.txt'))
)

# 设计表明确要求「以一项换另一项」的对，允许非严格超集：(移除, 新增)
TRADEOFF = {
    # 设计表 83/84/87 行：币制改革 消费品 -10% -> 配给结束 +5% -> 集体农庄合并 +10%
    ('UKR_currency_reform_idea', 'UKR_currency_reform_idea_2'): {'consumer_goods_factor'},
    ('UKR_currency_reform_idea', 'UKR_currency_reform_idea_3'): {'consumer_goods_factor'},
    ('UKR_currency_reform_idea_2', 'UKR_currency_reform_idea_3'): {'consumer_goods_factor'},
}

# 数值越小越好的修正符（成本、惩罚、消费品）。
NEG_GOOD = (
    'consumer_goods_factor', 'research_time_factor', 'production_cost',
    '_cost_', '_cost_factor', 'unrest', '_penalty', 'attrition',
    'fuel_consumption', 'supply_consumption', 'training_time',
)

TOK = re.compile(r'"[^"]*"|[{}]|[^\s{}=]+|=')


def strip_comments(s):
    return '\n'.join(line.split('#', 1)[0] for line in s.split('\n'))


def parse(s):
    toks = TOK.findall(s)
    pos = [0]

    def block():
        d = {}
        while pos[0] < len(toks):
            t = toks[pos[0]]
            if t == '}':
                pos[0] += 1
                return d
            if t == '{':
                pos[0] += 1
                continue
            if pos[0] + 1 < len(toks) and toks[pos[0] + 1] == '=':
                pos[0] += 2
                if pos[0] < len(toks) and toks[pos[0]] == '{':
                    pos[0] += 1
                    d[t] = block()
                else:
                    d[t] = toks[pos[0]] if pos[0] < len(toks) else ''
                    pos[0] += 1
            else:
                pos[0] += 1
        return d

    return block()


def flatten(d, prefix=''):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(flatten(v, prefix + k + '.'))
        else:
            try:
                out[prefix + k] = float(v)
            except ValueError:
                out[prefix + k] = v
    return out


def idea_modifiers(node):
    mods = {}
    for key, tag in (('modifier', ''), ('equipment_bonus', 'equip.'), ('research_bonus', 'res.')):
        sub = node.get(key)
        if isinstance(sub, dict):
            mods.update(flatten(sub, tag))
    return mods


def collect_ideas():
    ideas = {}
    for path in IDEA_FILES:
        tree = parse(strip_comments(open(path, encoding='utf-8', errors='ignore').read()))
        stack = [tree]
        while stack:
            node = stack.pop()
            for k, v in node.items():
                if not isinstance(v, dict):
                    continue
                if any(key in v for key in ('modifier', 'equipment_bonus', 'research_bonus')):
                    ideas[k] = idea_modifiers(v)
                stack.append(v)
    return ideas


def find_swap_pairs():
    """返回 [(src_file, remove, add)]"""
    pairs = []
    pat = re.compile(r'swap_ideas\s*=\s*\{')
    for path in SCRIPT_FILES:
        try:
            text = strip_comments(open(path, encoding='utf-8', errors='ignore').read())
        except OSError:
            continue
        for m in pat.finditer(text):
            depth, i = 0, m.end() - 1
            while i < len(text):
                if text[i] == '{':
                    depth += 1
                elif text[i] == '}':
                    depth -= 1
                    if depth == 0:
                        break
                i += 1
            body = text[m.end():i]
            rm = re.search(r'remove_idea\s*=\s*([A-Za-z0-9_]+)', body)
            ad = re.search(r'add_idea\s*=\s*([A-Za-z0-9_]+)', body)
            if rm and ad:
                pairs.append((os.path.relpath(path, ROOT), rm.group(1), ad.group(1)))
    return pairs


def find_add_only_variants(swap_ids):
    """同名前缀、只用 add_ideas 叠加、从不参与 swap 的精神（不是升级链），仅提示。"""
    hits = {}
    pat = re.compile(r'add_ideas\s*=\s*([A-Za-z0-9_]+)')
    for path in SCRIPT_FILES:
        try:
            text = strip_comments(open(path, encoding='utf-8', errors='ignore').read())
        except OSError:
            continue
        for m in pat.finditer(text):
            iid = m.group(1)
            if re.match(r'^.*_\d+$', iid) and iid not in swap_ids:
                hits.setdefault(iid, []).append(os.path.relpath(path, ROOT))
    return hits


def main():
    if not IDEA_FILES:
        print('!! 没找到 common/ideas/*.txt，ROOT 解析错误：', ROOT)
        return 2

    print('ROOT       =', ROOT)
    print('idea files =', len(IDEA_FILES))
    ideas = collect_ideas()
    print('ideas      =', len(ideas))

    pairs = find_swap_pairs()
    print('swap pairs =', len(pairs))

    bad = 0
    missing = 0
    for src, a, b in sorted(pairs):
        if a not in ideas or b not in ideas:
            print('\n!! %s -> %s   定义缺失 (%s)' % (a, b, src))
            missing += 1
            bad += 1
            continue
        ma, mb = ideas[a], ideas[b]
        lost = sorted(k for k in ma if k not in mb)
        # 把负向 debuff 归零 == 治愈，不算回退
        healed = [k for k in lost if isinstance(ma[k], float) and ma[k] < 0]
        lost = [k for k in lost if k not in healed]
        allow = TRADEOFF.get((a, b), set())
        worse = []
        for k, va in ma.items():
            vb = mb.get(k)
            if not isinstance(va, float) or not isinstance(vb, float):
                continue
            neg_good = any(t in k for t in NEG_GOOD)
            is_worse = (vb > va + 1e-9) if neg_good else (vb < va - 1e-9)
            if is_worse and k not in allow:
                worse.append('%s %g->%g' % (k, va, vb))
        if lost or worse:
            bad += 1
            print('\nBREAK  %s -> %s   (%s)' % (a, b, src))
            if lost:
                print('   LOST     :', ', '.join(lost))
            if worse:
                print('   REGRESSED:', ', '.join(worse))

    swap_ids = {x for _, a, b in pairs for x in (a, b)}
    variants = find_add_only_variants(swap_ids)
    if variants:
        print('\n提示：以下「_数字」精神只用 add_ideas 叠加、从不参与 swap，'
              '不属于升级链，未参与超集判定：')
        for iid in sorted(variants):
            print('  %-40s %s' % (iid, ', '.join(sorted(set(variants[iid])))))

    print('\nswap pairs checked =', len(pairs))
    print('BREAKS =', bad)
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
