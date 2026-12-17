#!/usr/bin/env python3
"""切换 DLC 隔离测试：同步 Paradox 启动器活动 playset 与 dlc_load.json。

用法（先关闭启动器和游戏）：
    python dlc_isolation_control.py --enable dlc036_by_blood_alone dlc023_man_the_guns dlc038_arms_against_tyranny --apply

只操作启动器数据库的活动 playset、dlc_load.json 和 mod 开关，不修改游戏本体或 mod 脚本。
不带 --apply 时仅打印计划，不写文件。
"""
import argparse
import json
import os
import shutil
import sqlite3
import sys
import time
from pathlib import Path

DOC = Path(os.environ["USERPROFILE"]) / "Documents" / "Paradox Interactive" / "Hearts of Iron IV"
GAME = Path(r"E:\SteamLibrary\steamapps\common\Hearts of Iron IV")
DB = DOC / "launcher-v2.sqlite"
LOAD = DOC / "dlc_load.json"
MOD_NAME = "common_country_change"
PERF_STEAM_ID = "3851878014"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--enable", nargs="+", required=True, help="启用 DLC 的目录名，其他全部关闭")
    ap.add_argument("--apply", action="store_true", help="实际写入；缺省只预览")
    args = ap.parse_args()
    wanted = set(args.enable)

    installed = {
        p.parent.name: p.relative_to(GAME).as_posix()
        for p in (GAME / "dlc").glob("*/*.dlc")
    }
    unknown = sorted(wanted - installed.keys())
    if unknown:
        raise SystemExit(f"不存在的 DLC 目录: {unknown}")

    con = sqlite3.connect(DB)
    cur = con.cursor()
    playset_id, playset_name = cur.execute(
        "SELECT id, name FROM playsets WHERE isActive=1"
    ).fetchone()
    rows = cur.execute(
        "SELECT dlcId, enabled FROM playsets_dlcs WHERE playsetId=? ORDER BY dlcId", (playset_id,)
    ).fetchall()
    db_dirs = {name.removeprefix("hoi4_") for name, _ in rows}
    missing_in_db = sorted(wanted - db_dirs)
    if missing_in_db:
        con.close()
        raise SystemExit(f"活动 playset 数据库中没有这些 DLC: {missing_in_db}")

    mods = cur.execute(
        "SELECT m.id, m.displayName, m.steamId, pm.enabled FROM playsets_mods pm "
        "JOIN mods m ON m.id=pm.modId WHERE pm.playsetId=? ORDER BY pm.position", (playset_id,)
    ).fetchall()
    target_mods = [m for m in mods if m[1] == MOD_NAME]
    if len(target_mods) != 1:
        con.close()
        raise SystemExit(f"活动 playset 中找不到唯一的 {MOD_NAME}")

    print(f"活动 playset: {playset_name} ({playset_id})")
    print("计划启用 DLC:")
    for d in sorted(wanted):
        print(f"  + {d} -> {installed[d]}")
    print(f"其余 {len(installed) - len(wanted)} 个已安装 DLC 全部写入 disabled_dlcs")
    print("计划启用 Mod:")
    for _, display, _, _ in target_mods:
        print(f"  + {display}")
    perf = [m for m in mods if m[2] == PERF_STEAM_ID or "性能加速" in m[1]]
    print("性能加速插件:", "关闭" if not any(m[3] for m in perf) else "当前开启 -> 将关闭")
    disabled_mods = [m[1] for m in mods if m[1] != MOD_NAME and m[3]]
    if disabled_mods:
        print("将关闭的 Mod:", ", ".join(disabled_mods))
    if not args.apply:
        print("预览完成，未写文件。")
        con.close()
        return

    stamp = time.strftime("%Y%m%d_%H%M%S")
    backup = Path(os.environ.get("TEMP", ".")) / f"hoi4_dlc_isolation_backup_{stamp}"
    backup.mkdir(parents=True, exist_ok=False)
    con.close()
    shutil.copy2(DB, backup / "launcher-v2.sqlite")
    shutil.copy2(LOAD, backup / "dlc_load.json")

    con = sqlite3.connect(DB)
    cur = con.cursor()
    with con:
        for name, _ in rows:
            cur.execute(
                "UPDATE playsets_dlcs SET enabled=? WHERE playsetId=? AND dlcId=?",
                (1 if name.removeprefix("hoi4_") in wanted else 0, playset_id, name),
            )
        for mod_id, display, _, _ in mods:
            cur.execute(
                "UPDATE playsets_mods SET enabled=? WHERE playsetId=? AND modId=?",
                (1 if display == MOD_NAME else 0, playset_id, mod_id),
            )
        cur.execute("UPDATE playsets SET updatedOn=? WHERE id=?", (int(time.time() * 1000), playset_id))
    con.commit()

    enabled_rows = dict(cur.execute(
        "SELECT dlcId, enabled FROM playsets_dlcs WHERE playsetId=?", (playset_id,)
    ).fetchall())
    enabled_rows = {k.removeprefix("hoi4_"): v for k, v in enabled_rows.items()}
    enabled_mods = [m[0] for m in cur.execute(
        "SELECT m.displayName FROM playsets_mods pm JOIN mods m ON m.id=pm.modId "
        "WHERE pm.playsetId=? AND pm.enabled=1", (playset_id,)
    ).fetchall()]
    con.close()
    if {k for k, v in enabled_rows.items() if v} != wanted or enabled_mods != [MOD_NAME]:
        raise SystemExit("回读校验失败")

    payload = {
        "enabled_mods": [f"mod/{MOD_NAME}.mod"],
        "disabled_dlcs": sorted(path for d, path in installed.items() if d not in wanted),
    }
    LOAD.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    check = json.loads(LOAD.read_text(encoding="utf-8"))
    assert check == payload
    print(f"已写入。备份: {backup}")
    print("回读 DLC enabled:", ", ".join(sorted(k for k, v in enabled_rows.items() if v)))
    print("回读 Mod enabled:", ", ".join(enabled_mods))
    print("dlc_load.json disabled_dlcs 数量:", len(payload["disabled_dlcs"]))


if __name__ == "__main__":
    main()
