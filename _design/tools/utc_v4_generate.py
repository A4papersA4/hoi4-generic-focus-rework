"""Regenerate UTC V4 bindings offline from the released UTC Complete index.

The input commit preserves the exact names, numeric IDs, portrait/trait payloads,
random weights, and decision IDs used by existing game saves.
"""
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "627e47db50655998cbada63a1e054fad428e4942"
EFFECTS = "common/scripted_effects/utc_complete_index.txt"
TRIGGERS = "common/scripted_triggers/utc_complete_index.txt"
DECISIONS = "common/decisions/utc_complete_index.txt"
LEGACY = "common/scripted_effects/utc_v38_lifecycle.txt"
SLOTS = "common/scripted_effects/utc_core_allocate.txt"


def baseline(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT).decode("utf-8")


def replace(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected one occurrence of {old[:120]!r}")
    return source.replace(old, new, 1)


def definitions(source):
    chunks = re.split(r"(?m)^(utc_(?:c|v4)_\w+) = \{\n", source)
    return chunks[0], dict(zip(chunks[1::2], chunks[2::2]))


def render(header, blocks):
    return header + "".join(f"{name} = {{\n{body}" for name, body in blocks.items())


def holder_search(original, direct, nested, destination, indent, branch="if"):
    """Emit explicit country scopes; PREV.PREV is the applicant in subject scope."""
    lines = [
        f"{branch} = {{ limit = {{ {original} = {{ {direct} }} }} set_variable = {{ {destination} = {original} }} }}"
    ]
    if original != "SOV":
        lines.append(f"else_if = {{ limit = {{ SOV = {{ {direct} }} }} set_variable = {{ {destination} = SOV }} }}")
    lines.extend([
        "else = { SOV = { random_subject_country = {",
        f"    limit = {{ NOT = {{ tag = {original} }} {nested} }}",
        f"    PREV.PREV = {{ set_variable = {{ {destination} = PREV }} }}",
        "} } }",
    ])
    return "".join(indent + line + "\n" for line in lines)


def dispatch(entries, variable, action, failed=None, depth=1):
    """Generate a binary decision tree with small groups of exact ID checks."""
    indent = "\t" * depth
    if len(entries) <= 16:
        lines = []
        for i, (number, key) in enumerate(entries):
            branch = "else_if" if i else "if"
            lines.append(f"{indent}{branch} = {{ limit = {{ check_variable = {{ {variable} = {number} }} }} {action}{key} = yes }}\n")
        if failed:
            lines.append(f"{indent}else = {{ {failed} = yes }}\n")
        return "".join(lines)
    middle = len(entries) // 2
    pivot = entries[middle][0]
    inside = dispatch(entries[:middle], variable, action, failed, depth + 1)
    other = dispatch(entries[middle:], variable, action, failed, depth + 1)
    return (
        f"{indent}if = {{\n{indent}\tlimit = {{ check_variable = {{ {variable} < {pivot} }} }}\n"
        f"{inside}{indent}}}\n{indent}else = {{\n{other}{indent}}}\n"
    )


def generate(stage):
    eh, effects = definitions(baseline(EFFECTS))
    th, triggers = definitions(baseline(TRIGGERS))
    decisions = baseline(DECISIONS)
    legacy = baseline(LEGACY)
    entries = []
    source_tags = []

    for name, pick in list(effects.items()):
        if not name.startswith("utc_c_pick_"):
            continue
        key = name[len("utc_c_pick_"):]
        live = f"utc_c_live_{key}"
        can = f"utc_c_can_{key}"
        identity = f"utc_c_unowned_{key}"
        grant = f"utc_c_grant_{key}"
        refresh = f"utc_c_refresh_{key}"
        number = int(re.search(r"utc_c_id = (\d+)", pick)[1])
        old_lookup = re.search(r"(?m)^            ([A-Z0-9]{3}) = \{ (utc_c_source = yes .+?) \}$", triggers[can])
        original, requirement = old_lookup.groups()
        guard = re.search(r"(?m)^    (NOT = .*?)$", triggers[can])[1]
        disabled = "    always = no # Original effects cannot be shared safely.\n" if "    always = no" in triggers[can] else ""
        protection = requirement.split(" NOR = ", 1)[1]

        direct = f"utc_c_source = yes NOR = {protection} {live} = yes"
        nested = f"utc_v4_subject_export_source = yes NOR = {protection} {live} = yes"
        triggers[identity] = f"{disabled}    {guard}\n}}\n\n"
        selected = f"utc_c_selected_{key}"
        triggers[selected] = (
            f"    {identity} = yes\n"
            "    OR = {\n"
            "        AND = { check_variable = { utc_c_menu_source = SOV } OR = {\n"
            f"            SOV = {{ {direct} }}\n"
            f"            SOV = {{ any_subject_country = {{ {nested} }} }}\n"
            "        } }\n"
            "        AND = { NOT = { check_variable = { utc_c_menu_source = SOV } } "
            f"var:utc_c_menu_source = {{ {direct} }} }}\n"
            "    }\n"
            "}\n\n"
        )
        triggers[can] = (
            f"    {identity} = yes\n"
            "    OR = {\n"
            f"        AND = {{ has_country_flag = utc_c_targeted {selected} = yes }}\n"
            "        AND = { NOT = { has_country_flag = utc_c_targeted } OR = {\n"
            f"            {original} = {{ {direct} }}\n"
            + (f"            SOV = {{ {direct} }}\n" if original != "SOV" else "")
            + f"            SOV = {{ any_subject_country = {{ NOT = {{ tag = {original} }} {nested} }} }}\n"
            "        } }\n"
            "    }\n"
            "}\n\n"
        )
        effects[name] = (
            f"    if = {{ limit = {{ utc_c_transaction_allowed = yes {identity} = yes }}\n"
            f"        set_variable = {{ utc_c_id = {number} }}\n"
            "        clear_variable = utc_c_origin\n"
            "        if = { limit = { has_country_flag = utc_c_targeted }\n"
            "            if = { limit = { check_variable = { utc_c_menu_source = SOV } }\n"
            f"                if = {{ limit = {{ SOV = {{ {direct} }} }} set_variable = {{ utc_c_origin = SOV }} }}\n"
            "                else = { SOV = { random_subject_country = {\n"
            f"                    limit = {{ {nested} }}\n"
            "                    PREV.PREV = { set_variable = { utc_c_origin = PREV } }\n"
            "                } } }\n"
            "            }\n"
            f"            else_if = {{ limit = {{ var:utc_c_menu_source = {{ {direct} }} }} set_variable = {{ utc_c_origin = var:utc_c_menu_source }} }}\n"
            "        }\n"
            "        else = {\n"
            + holder_search(original, direct, nested, "utc_c_origin", "            ")
            + "        }\n"
            "        if = { limit = { has_variable = utc_c_origin } utc_c_submit = yes }\n"
            "    }\n}\n\n"
        )
        effects[grant] = replace(
            effects[grant], f"{guard} var:utc_c_origin = {{ {requirement} }}",
            f"{identity} = yes var:utc_c_origin = {{ {direct} }}",
        )
        entries.append((number, key))
        if stage == "scope":
            continue

        holder = f"utc_c_holder_{key}"
        job = f"utc_c_job_{key}"
        active = f"utc_c_active_{key}"
        static = f"utc_c_static_{key}"
        pending = "utc_v4_valid_holder"
        role = re.search(r"has_advisor_role = (\w+)", triggers[live])[1]
        trait_payload = re.search(r"add_advisor_role = \{ advisor = \{ ([^{}]*traits = \{ [^{}]+ \}) \}", effects[refresh])[1]
        static_token = re.search(r"tag = KAZ has_character = (KAZ_utc_\w+)", effects[grant])
        static_token = static_token[1] if static_token else None
        old = re.search(r"set_country_flag = utc_received_(\w+)", effects[grant])
        old = old[1] if old else None

        lifecycle_direct = f"utc_v4_lifecycle_source = yes {live} = yes"
        lifecycle_nested = f"utc_v4_subject_lifecycle_source = yes {live} = yes"
        registered = f"any_character = {{ has_character_flag = utc_c_clone_{key} has_advisor_role = {role} }}"
        tick = (
            f"    if = {{ limit = {{ has_country_flag = {job} }}\n"
            f"        clear_variable = {pending}\n"
            "        if = { limit = { union_talent_is_member = yes }\n"
            f"            if = {{ limit = {{ has_variable = {holder} var:{holder} = {{ {lifecycle_direct} }} }}\n"
            f"                set_variable = {{ {pending} = var:{holder} }}\n"
            "            }\n"
            + holder_search(original, lifecycle_direct, lifecycle_nested, pending, "            ", branch="else_if")
            + "        }\n"
            f"        if = {{ limit = {{ has_variable = {pending} }}\n"
            f"            set_variable = {{ {holder} = var:{pending} }}\n"
            f"            if = {{ limit = {{ NOT = {{ has_country_flag = {active} }} }}\n"
        )
        if static_token:
            valid_static = (
                f"tag = KAZ has_country_flag = {static} has_character = {static_token} "
                f"any_character = {{ is_character = {static_token} has_advisor_role = {role} }}"
            )
            tick += f"                if = {{ limit = {{ {valid_static} }} set_country_flag = {active} set_country_flag = utc_c_resumed }}\n"
            tick += f"                else_if = {{ limit = {{ NOT = {{ has_country_flag = {static} }} }}\n"
        pad = "                    " if static_token else "                "
        tick += (
            f"{pad}every_character = {{\n"
            f"{pad}    limit = {{ has_character_flag = utc_c_clone_{key} NOT = {{ has_advisor_role = {role} }} }}\n"
            f"{pad}    add_advisor_role = {{ advisor = {{ {trait_payload}\n"
            f"{pad}        visible = {{ has_country_flag = {job} }}\n"
            f"{pad}        available = {{ has_country_flag = {active} }}\n"
            f"{pad}        ai_will_do = {{ factor = 1 modifier = {{ factor = 0 has_political_power < 250 }} modifier = {{ factor = 0 NOT = {{ has_global_flag = utc_ai_recruit_enabled }} }} }}\n"
            f"{pad}    }} activate = no }}\n"
            f"{pad}}}\n"
            f"{pad}if = {{ limit = {{ {registered} }} set_country_flag = {active} set_country_flag = utc_c_resumed }}\n"
            + ("                }\n" if static_token else "")
            + "            }\n"
            "        }\n"
            f"        else_if = {{ limit = {{ has_country_flag = {active} }}\n"
            f"            clr_country_flag = {active}\n"
        )
        suspend = (
            f"every_character = {{ limit = {{ has_character_flag = utc_c_clone_{key} has_advisor_role = {role} }} "
            f"remove_advisor_role = {{ slot = {role} }} }}"
        )
        if static_token:
            if not old:
                tick += (
                    f"            if = {{ limit = {{ tag = KAZ has_country_flag = {static} has_character = {static_token} }}\n"
                    f"                if = {{ limit = {{ has_idea = {static_token} }} deactivate_advisor = {static_token} }}\n"
                    "            }\n"
                )
            branch = "if" if old else "else_if"
            tick += f"            {branch} = {{ limit = {{ NOT = {{ has_country_flag = {static} }} }} {suspend} }}\n"
        else:
            tick += f"            {suspend}\n"
        tick += "            set_country_flag = utc_c_suspended\n        }\n"
        if old:
            tick += (
                f"        if = {{ limit = {{ tag = KAZ has_country_flag = {static} }}\n"
                f"            if = {{ limit = {{ has_variable = {pending} }} clr_country_flag = utc_v4_legacy_paused_{old} }}\n"
                f"            else = {{ set_country_flag = utc_v4_legacy_paused_{old} }}\n"
                "        }\n"
            )
            legacy = replace(
                legacy,
                f"limit = {{ has_country_flag = utc_received_{old} union_talent_is_member = yes utc_registered_{old} = yes }}",
                f"limit = {{ has_country_flag = utc_received_{old} union_talent_is_member = yes NOT = {{ has_country_flag = utc_v4_legacy_paused_{old} }} utc_registered_{old} = yes }}",
            )
        effects[refresh] = tick + f"        clear_variable = {pending}\n    }}\n}}\n\n"

        if stage == "complete":
            body = effects[grant]
            own = re.search(r"set_country_flag = (utc_c_has_\w+) set_country_flag = " + job, body)[1]
            create = re.search(r"(?ms)^        every_character = \{ set_character_flag = utc_c_before \}\n(.*?)^        every_character = \{\n", body)
            role_definition = create[1]
            named = re.search(r'set_character_name = \{ name = "([^"]+)" \}', body)[1]
            start = create.start()
            finish = body.index("\n", body.index("set_country_flag = utc_c_verified }", create.end())) + 1
            body = body[:start] + (
                "        if = {\n"
                f"            limit = {{ NOT = {{ {registered} }} }}\n"
                "            utc_v4_mark_existing_characters = yes\n"
                + "\n".join("    " + line.rstrip() for line in role_definition.rstrip().splitlines()) + "\n"
                "            every_character = {\n"
                "                limit = { NOT = { has_character_flag = utc_c_before } }\n"
                f"                if = {{ limit = {{ has_advisor_role = {role} }}\n"
                f"                    set_character_flag = utc_c_clone_{key}\n"
                f'                    set_character_name = {{ name = "{named}" }}\n'
                "                }\n"
                "                else = { retire = yes }\n"
                "            }\n"
                "            utc_v4_clear_character_marks = yes\n"
                "        }\n"
                f"        if = {{ limit = {{ {registered} }} set_country_flag = utc_c_verified }}\n"
                + body[finish:]
            )
            first = body.index("            set_temp_variable = { utc_v39_person_index")
            last = body.index("            log = \"UTC COMPLETE COMMIT", first)
            previous = body[first:last]
            # Preserve legacy KAZ role markers and each talent's trait diversity flags.
            specific = "".join(line + "\n" for line in previous.splitlines() if (
                "set_country_flag = utc_received_" in line or "set_country_flag = utc_c_trait_" in line
            ))
            body = body[:first] + (
                f"            set_temp_variable = {{ utc_v39_person_index = {number} }}\n"
                f"            set_country_flag = {own} set_country_flag = {job} set_country_flag = {active}\n"
                f"            set_variable = {{ {holder} = var:utc_c_origin }}\n"
                f"            set_country_flag = utc_c_role_seen_{role}\n"
                + specific
                + "            utc_v4_commit_grant = yes\n"
                + body[last:]
            )
            effects[grant] = body
            person = (
                f"var:utc_c_menu_source = {{ {requirement} }} {can} = yes"
            )
            decisions = replace(
                decisions, person,
                f"{identity} = yes {selected} = yes",
            )

    if len(entries) != 2155 or len({number for number, _ in entries}) != len(entries):
        raise ValueError("Unexpected baseline talent index or duplicate numeric ID")

    outputs = {}
    if stage != "scope":
        slots = re.findall(
            r"set_country_flag = utc_v39_owns_(utc_slot_\d+)\s+set_variable = \{ (utc_v39_person_utc_slot_\d+) = utc_v39_person_index \}",
            baseline(SLOTS),
        )
        if len(slots) != 144:
            raise ValueError("Expected 144 persisted slot records")
        effects["utc_c_refresh_all"] = "".join(
            f"    if = {{ limit = {{ has_country_flag = utc_v39_owns_{slot} has_variable = {var} "
            f"check_variable = {{ {var} > 18 }} }}\n"
            f"        set_temp_variable = {{ utc_v4_slot_person = {var} }}\n"
            "        utc_v4_refresh_slot_person = yes\n    }\n"
            for slot, var in slots
        ) + "}\n\n"
        effects["utc_v4_refresh_slot_person"] = dispatch(
            sorted(entries), "utc_v4_slot_person", "utc_c_refresh_"
        ) + "}\n\n"
        outputs[LEGACY] = legacy

    if stage == "complete":
        effects["utc_c_dispatch"] = dispatch(
            sorted(entries), "utc_c_id", "utc_c_grant_", "utc_c_fail_request"
        ) + "}\n\n"

        def source_header(match):
            original = match["tag"]
            source_tags.append(original)
            return (
                f"{match['name']} = {{ cost = 0 fire_only_once = no "
                f"visible = {{ utc_v4_choose_source_page = yes {original} = {{ utc_c_source = yes }} }} "
                f"available = {{ always = yes }} complete_effect = {{ set_variable = {{ utc_c_menu_source = {original} }} }} "
                "ai_will_do = { factor = 0 } }"
            )

        decisions, count = re.subn(
            r"(?m)^(?P<name>utc_c_source_\w+) = \{.*?set_variable = \{ utc_c_menu_source = (?P<tag>[A-Z0-9]{3}) \}.*$",
            source_header, decisions,
        )
        if count != 75:
            raise ValueError("Unexpected number of legacy country headers")
        triggers["utc_v4_has_legacy_source_page"] = (
            "    OR = {\n" + "".join(f"        tag = {tag}\n" for tag in source_tags) + "    }\n}\n"
        )

    outputs.update({EFFECTS: render(eh, effects), TRIGGERS: render(th, triggers), DECISIONS: decisions})
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare outputs without writing")
    parser.add_argument("--stage", choices=("scope", "lifecycle", "complete"), default="complete")
    options = parser.parse_args()
    files = generate(options.stage)
    for path, contents in files.items():
        contents = contents.rstrip() + "\n"
        target = ROOT / path
        if options.check:
            if target.read_text(encoding="utf-8-sig") != contents:
                parser.error(f"outdated generated file: {path}")
        else:
            target.write_bytes(contents.encode("utf-8"))
        print(path)


if __name__ == "__main__":
    main()
