"""Verify UTC V4's generated bindings and compatibility against the base commit."""
import re
import subprocess
from collections import Counter

from utc_v4_generate import BASE, ROOT, EFFECTS, TRIGGERS, DECISIONS, SLOTS, baseline, definitions

RUNTIME = ("common", "events", "history", "localisation", "interface")
TOKEN = re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|[{}=<>]|[^\s{}=<>#"]+')


def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


def parse(source):
    """Read block structure and permit bare items in lists and comparison operators."""
    tokens = [m[0] for m in TOKEN.finditer(source) if not m[0].startswith("#")]

    def block(start, nested):
        entries = []
        i = start
        while i < len(tokens):
            key = tokens[i]
            i += 1
            if key == "}":
                assert nested, "unexpected closing brace"
                return entries, i
            assert key != "{", f"unnamed block at {i}"
            if i == len(tokens) or tokens[i] not in "=<>":
                entries.append((None, key))
                continue
            operator = tokens[i]
            i += 1
            if tokens[i] == "{":
                value, i = block(i + 1, True)
            else:
                value = tokens[i]
                i += 1
            entries.append((key if operator == "=" else f"{key} {operator}", value))
        assert not nested, "missing closing brace"
        return entries, i

    return block(0, False)[0]


def effect_calls(body, variable, number):
    """Evaluate the generated dispatcher subset with a supplied slot/request ID."""
    active = False
    for key, value in body:
        if key in ("if", "else_if"):
            if key == "if":
                active = False
            if active:
                continue
            assert len(value[0][1]) == 1 and value[0][1][0][0] == "check_variable"
            word, operand = value[0][1][0][1][0]
            assert word in (variable, f"{variable} <")
            passed = number < int(operand) if word.endswith(" <") else number == int(operand)
            if passed:
                active = True
                yield from effect_calls(value[1:], variable, number)
        elif key == "else":
            if not active:
                yield from effect_calls(value, variable, number)
        else:
            assert value == "yes"
            yield key


def verify_dispatch(current, previous):
    entries = {
        int(m[1]): m[2]
        for m in re.finditer(r"check_variable = \{ utc_c_id = (\d+) \} \} set_country_flag = utc_c_dispatch_matched (utc_c_grant_\w+) = yes", previous)
    }
    assert len(entries) == 2155
    _, blocks = definitions(current)
    for label, variable, prefix, rejected in (
        ("utc_c_dispatch", "utc_c_id", "grant", ["utc_c_fail_request"]),
        ("utc_v4_refresh_slot_person", "utc_v4_slot_person", "refresh", []),
    ):
        raw = blocks[label]
        tree = parse(raw[:raw.rfind("}")])
        for number, call in entries.items():
            target = call.replace("utc_c_grant_", f"utc_c_{prefix}_")
            assert list(effect_calls(tree, variable, number)) == [target], (label, number)
        invalid = {0, 18, 19, max(entries) + 1}
        invalid.update(n + 1 for n in entries if n + 1 not in entries)
        for number in invalid:
            assert list(effect_calls(tree, variable, number)) == rejected, (label, number)
        print(f"PASS {label}: {len(entries)} persisted IDs, {len(invalid)} unmapped IDs")
    slots = re.findall(r"has_country_flag = utc_v39_owns_(utc_slot_\d+) has_variable = (utc_v39_person_utc_slot_\d+)", blocks["utc_c_refresh_all"])
    assert len(slots) == len(set(slots)) == 144
    assert all(f"utc_v39_person_{slot}" == variable for slot, variable in slots)
    assert "utc_c_refresh_" not in blocks["utc_c_refresh_all"]
    assert read(SLOTS) == baseline(SLOTS).replace("\r\n", "\n")
    print("PASS 144 persisted slot/owner pairs and unchanged allocator")


def flat_ids(source, pattern):
    return set(re.findall(pattern, source, re.M))


def verify_compatibility():
    old_effects = baseline(EFFECTS)
    new_effects = read(EFFECTS)
    old_triggers = baseline(TRIGGERS)
    new_triggers = read(TRIGGERS)
    old_decisions = baseline(DECISIONS)
    new_decisions = read(DECISIONS)
    for relative in (EFFECTS, TRIGGERS, DECISIONS):
        parse(read(relative))
    old = definitions(old_effects)[1]
    new = definitions(new_effects)[1]
    assert all(new[key] == value for key, value in old.items() if key.startswith("utc_c_draw_"))
    assert all(new[key].rstrip() == value.rstrip() for key, value in old.items() if key.startswith("utc_c_clear_"))
    assert set(old).issubset(new)
    assert flat_ids(old_decisions, r"^(utc_c_\w+) =") == flat_ids(new_decisions, r"^(utc_c_\w+) =")
    prices = r"utc_v39_price = (\d+)"
    assert Counter(re.findall(prices, old_decisions)) == Counter(re.findall(prices, new_decisions))
    assert set(re.findall(prices, new_decisions)) == {"40", "60", "100"}
    assert flat_ids(old_triggers, r"^(utc_c_\w+) =").issubset(flat_ids(new_triggers, r"^(utc_c_\w+) ="))
    assert new_triggers.count("always = no # Original effects cannot be shared safely.") == len(
        re.findall(r"(?m)^    always = no\s*$", old_triggers)
    )
    assert not re.search(r"\b(?:any|random|every)_country\s*=", new_effects + new_triggers)
    assert not re.search(r"utc_c_can_\w+", "\n".join(line for line in new_decisions.splitlines() if line.startswith(("utc_c_person_", "utc_c_source_"))))
    for lang in ("english", "simp_chinese"):
        file = f"localisation/{lang}/utc_complete_controls_l_{lang}.yml"
        assert (ROOT / file).read_bytes().startswith(b"\xef\xbb\xbf")
        assert 'utc_v4_subject_source:0 "[FROM.GetFlag] [FROM.GetName]"' in read(file)
    for profile, body in new.items():
        if profile.startswith("utc_c_pick_"):
            assert body.index("utc_c_transaction_allowed = yes") < body.index("set_variable")
        if profile.startswith("utc_c_grant_"):
            assert body.index("utc_c_verified") < body.index("utc_v4_commit_grant")
    policy = read("common/scripted_effects/utc_complete_policy.txt")
    assert "utc_v4_current_approval = yes" in policy
    assert policy.count("utc_c_refresh_all = yes") == 1
    print("PASS binding structure, preserved IDs/prices/draw weights, guards and bounded query paths")
    verify_dispatch(new_effects, old_effects)


def paths_at_base():
    return subprocess.check_output(["git", "ls-tree", "-r", "--name-only", "-z", BASE, "--", *RUNTIME], cwd=ROOT).decode().split("\0")


def statistics(blobs):
    totals = Counter()
    for path, data in blobs:
        source = data.decode("utf-8-sig")
        totals.update(files=1, chars=len(data.decode("utf-8")), bytes=len(data))
        if "/decisions/" in path and "/categories/" not in path:
            totals["decisions"] += sum(
                sum(isinstance(value, list) for _, value in block)
                for _, block in parse(source) if isinstance(block, list)
            )
        if "/scripted_effects/" in path:
            totals["effects"] += len(parse(source))
        if "/scripted_triggers/" in path:
            totals["triggers"] += len(parse(source))
        for key in ("utc_c_refresh_all", "every_character", "any_character", "any_country", "random_country"):
            totals[key] += len(re.findall(rf"\b{key}\s*=\s*{'yes' if key == 'utc_c_refresh_all' else r'[{]'}", source))
    return totals


def utc_file(path):
    name = path.rsplit("/", 1)[-1]
    return name.startswith(("utc_", "union_talent_"))


def main():
    verify_compatibility()
    paths = [path for path in paths_at_base() if path and utc_file(path)]
    old = [(path, baseline(path).encode("utf-8")) for path in paths]
    paths.extend(["common/scripted_effects/utc_v4_shared.txt", "common/scripted_triggers/utc_v4_shared.txt"])
    new = [(path, (ROOT / path).read_bytes()) for path in paths]
    print("BASE UTC/union_talent files:", dict(statistics(old)))
    print("WORK UTC/union_talent files:", dict(statistics(new)))


if __name__ == "__main__":
    main()
