# TEST-MIO-01：临时禁用 UKR 自定义 MIO

> 状态：**已完成的历史诊断实验**。测试期间（约 11:22–11:25）曾把 8 个组织设为 `allowed = { always = no }`；11:26:28 四个文件已被其他会话更新为“仅限制 AI”的最终修复方案，本实验改动不再存在于工作区，也未由本记录回滚或覆盖。

## 实验配置

- DLC：仅 Arms Against Tyranny（`dlc038`）开启，其余 45 个已安装 DLC 关闭。
- Mod：仅 `common_country_change` 开启；HOI4 性能加速插件关闭。
- 国家与操作：SOV 开局，未发送控制台指令；此前的 DLC 依赖清理与其他隔离改动保持原样。
- 目的：保留 8 个自定义 UKR MIO 的定义及国策/本地化引用，仅把每个组织的 `allowed` 改为 `always = no`，观察 AI 是否仍能触发崩溃。

## 改动（共 4 个文件、8 个 allowed 块）

实验开始时工作区文件已不含 `has_dlc` 行；每个块当时实际内容是 `original_tag = UKR`，曾替换为 `always = no`（共 8 处，已用 grep 回读确认）。

| 文件 | 组织 |
| --- | --- |
| `common/military_industrial_organization/organizations/UKR_organization.txt` | `UKR_malyshev_plant`、`UKR_kharkiv_design_bureau`、`UKR_kyiv_arsenal`、`UKR_kharkiv_tractor_plant` |
| `common/military_industrial_organization/organizations/UKR_air_organization.txt` | `UKR_kharkiv_aviation_plant` |
| `common/military_industrial_organization/organizations/UKR_navy_organization.txt` | `UKR_black_sea_shipyard`、`UKR_naval_aviation_bureau` |
| `common/military_industrial_organization/organizations/UKR_rocket_organization.txt` | `UKR_southern_machine_building` |

这些组织的定义、国策奖励引用和本地化在诊断期间均保留。当前工作区的最终方案为每个组织写回 `original_tag = UKR`、`has_dlc = "Arms Against Tyranny"`、`is_ai = no`，并增加 `visible = { FROM = { is_ai = no } }`；这不是本记录实验阶段的临时改动。

## 结果：通过

- 2026-12-17 11:23:04 启动游戏；11:23:28 日志进入单人游戏；11:23:29 `End RestoreDeviceObjects`。
- 本轮未发送控制台指令；游戏正常运行并推进超过目标日期 1936-02-01。
- 11:24:12 实机画面仍为苏联正常游玩状态；11:24:20 `game.log`/`error.log` 记录的游戏时间已到 **1936-04-27**，进程 `hoi4`（PID 41756）仍存活且响应正常。
- 最新崩溃目录仍为修改前的 `crashes\hoi4_20261217_111736`（AAT 单开、未禁用 MIO 时的崩溃），本轮没有新增崩溃目录。
- `error.log` 中没有指向这 4 个 MIO 文件或其组织 ID 的解析/触发错误；仍有其他无关噪音（工坊 `.mod` 描述文件、`IRQ_kamil_shabib`、`GFT_armor_chief`、`TUR_nuri_demirag` 等）。

## 静态校验

- RHoiScribe `validate_hoi4_file`：`UKR_air_organization.txt`、`UKR_navy_organization.txt`、`UKR_rocket_organization.txt` 为绿色；`UKR_organization.txt` 为黄色，仅两条既有结构警告（第 740/741 行 `UKR_mio_tractor_root` 特质内重复出现 `limit_to_equipment_type`、`production_bonus`），不在本次 8 行改动范围内。
- 上述两条警告后来已在 `TEST-MIO-02记录.md` 中处理：重复键已合并为合法结构，但定向实机表明仅修重复键不足以恢复 AI 使用。
- `_design/tools/check_script_syntax.py`：`ERROR = 32 / WARN = 0`，32 条均来自 `__logs\backup`，与本次修改无关。
- RHoiScribe `repair_hoi4_project(dry_run=true)`：扫描 177 个文件，仅报告既有格式/BOM 类警告，未写入任何文件。

## 结论与边界

- AAT 单开时，禁用 8 个自定义 UKR MIO 的可用性后，SOV 开局可稳定越过 2 月 1 日；与未禁用前的快速崩溃形成明确对照。证据支持故障位于 **AAT + UKR 自定义 MIO + AI 处理**这条链路。
- `allowed = { always = no }` 是**诊断性规避方案**：它使这些 MIO 对玩家与 AI 都不可用，并非“只限制 AI 使用”。若要保留玩家可用，需要另行设计仅针对 AI 的限制并重新做实机验证。
- 目前尚未区分是 8 个组织中的哪一个、哪条特质/装备类型字段或哪段引擎评估逻辑触发空指针；也未验证 UKR 实际完成奖励这些 MIO 的国策后的表现。
- 本记录未替最终 AI 限制版本做静态或运行时验证；11:32:07 观察到另一个以 `-debug` 启动的 `hoi4.exe`（PID 22372），不是本轮测试的 PID 41756，本记录未操作或终止该进程。
