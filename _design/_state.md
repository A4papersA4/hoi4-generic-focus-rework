# 交接卡（每轮打卡 · 冷启动只读这一张）

> **真工程路径**：`...\mod\common_country_change`
> （`mod\通用国策树修改` 是 2026-12-04 的残留空壳，只有 5 个文件、没有 `descriptor.mod`、启动器不加载；
> 不要往那里写任何东西）
> **读法**：本文件 + [`项目结构.md`](项目结构.md) +（写效果时）[`开发纲领.md`](开发纲领.md)。不要扫全工程。

**最近打卡**：2026-12-13 13:40

---

## 1. 当前状态

- **主线**：乌克兰 141 国策 + 3 条动态修正链 + 蓝水海军 16 态；外高加索 125 国策；通用树 73 国策。
- **已裁决**：不动作者国策 x/y/prerequisite/mutually_exclusive；大饥荒链保持逐级治愈；饥荒 tooltip 标题固定为
  「大饥荒的余波追加效果：」。
- **外高加索**：125 个国策奖励按用户决定**暂空置**（设计表未写）。这是已知未完成，不要当 bug 补。
- **白俄罗斯（BLR）**：2026-12-13 接入为**苏联自治共和国**（`autonomy_union_republic`，`freedom_level 0.35`）。
  5 个东部州 owner 由 SOV 改为 BLR（194 平斯克 / 204 布列斯特 / 206 明斯克 / 207 维捷布斯克 / 241 波切普，
  均为原版文件的整份复制、只改 owner 一行）；补写了原版缺失的 `history/units/BLR_1936.txt`（原版
  `history/countries/BLR - Belarus.txt` 引用了 `BLR_1936` 却没有任何文件定义它）；
  `TSF_on_actions.txt` 的 `on_startup` 里由 SOV `set_autonomy` 挂宗主。
  **专属国策树尚未编写**，暂用本 mod 重做的 `generic_focus`；史料见
  [`史料_白俄罗斯_1936-1965.md`](史料_白俄罗斯_1936-1965.md)。
- **本轮（2026-12-13）整理 + 清掉 error.log 里属于本 mod 的错误，没动国策布局/数值**：
  - 把 `common/national_focus/ukr_focus.txt.bak_pre20261212`（70 919 B）移出加载目录到 `_design/_archive/`
    —— `.bak` 放在 `common/` 下会被引擎当脚本读，是重复定义的隐患。
  - `_design/` 从 170 个散文件收敛到 11 个文件 + 2 个目录：151 个一次性脚本/临时输出打包进
    `_archive/scratch_20261213.zip`（178 KB），清单见 `_archive/扫除清单_20261213.md`；
    4 个旧版设计表 xlsx 移入 `_archive/`。
  - 新增 `tools/`：`check_script_syntax.py`、`check_ideas_superset.py`（`capture_hoi4.ps1` 也移进来）。
  - 重写 `项目结构.md`（按磁盘核对）、新增 `README.md`（索引）。
  - 修掉 2026-12-13 12:59 那次启动 `error.log` 里 3 个属于本 mod 的错误：
    ① `mod/common_country_change.mod` 的 `"dependencies"={` 去掉引号；
    ② `ukr_focus.txt:874` 裸 `date = 1938.1.1` → `date > 1938.1.1`（原来整行不生效）；
    ③ 三个自治等级缺本地化，已在 `UKR_misc_l_{english,simp_chinese}.yml` 各补 3 键。
    详见 [`审计报告_20261213.md`](审计报告_20261213.md)。
  - **续（13:20 那轮）**：游戏从 12:59 一直开着，13:08 用户在场内 reload 过 `common/national_focus`，
    日志因此给出了运行时证据：`ukr_focus.txt:874` 的 `Not a valid compare token` **已消失**，
    reload 段只剩 4 条 `recruit_character` 警告 → ② 确认在运行时生效。
    13:08:40 出现一条 `Invalid key name ... UKR_misc_l_simp_chinese.yml`，是补 BOM 时短暂的双 BOM
    （文件 13:09:20 已修成单 BOM），不是新缺陷；下次 reload 本地化应消失。
  - **本轮新修 2 项**（都不在上一张卡的待办里，是 12:59 那次启动日志里剩下的 mod 错误）：
    - `history/states/229-baku.txt`：`fuel_silo 2 → 1`。`large_town` 只有 5 个共享槽位，
      原写 `industrial_complex 3 + arms_factory 1 + fuel_silo 2 = 6` → 触发
      `229 - 阿塞拜疆 has too many buildings : -1`。现 5/5 正好占满。
    - 新增 `common/names/ccr_names.txt`：给 TSF 补随机角色名字池。原版 `common/names/00_names.txt`
      只有已有 tag，TSF 是新增 tag → 开局刷 `Failed to generate a name for a character of origins ...`。
      名字取自原版 GEO/ARM/AZR 三块里的**纯 ASCII** 拼写（原文件是 UTF-8，控制台按 GBK 读会出
      `Mirm枚vs眉m` 这种乱码，不能照抄），结构对齐 GEO/ARM。
  - 顺带核实：`history/states` 25 个州里 **只有 229 在 1936 超槽**；202 的 `1939.1.1` 块与原版逐字一致
    （作者只改了 `owner`），"1939 年 7 槽 / 上限 6"是原版自带行为，不是本 mod 缺陷，**不要动**。
  - **更正上一张卡的一处误判**：11 行 `Adding a duplicate ORDERED division name` 不是
    「`UKR_1936_names.txt` 与原版名库撞序号」。报错路径是**原版**的
    `common/units/names_divisions/UKR_names_divisions.txt`（mod 没有这个文件，不构成遮蔽），
    而本 mod 的 `UKR_1936_names.txt` 用的是另一套乌克兰转写名（`Kyivska Terytorialna Dyviziia` 等），
    两者没有同名条目。同一条日志里 `:53 Infantry Divisions id:1` 与 `:263 Garrison Divisions id:1`
    都是 `%dya Ukrainska Strelkovaya Div.` —— 撞的是原版文件内部跨兵种复用同一字符串。属原版噪声，不用改。

## 2. 待办（按优先级，2026-12-13 13:40 重排）

### P0 · 发版前必须过

- [ ] **重启游戏** → 读新 `error.log`，确认这四条消失：`Unexpected token: dependencies`、
      `no localization for the autonomous state name`、`229 - 阿塞拜疆 has too many buildings`、
      `Failed to generate a name for a character of origins`。
      （`Not a valid compare token ... line : 874` 已由 13:08 场内 reload 证明修好；
      `common/names` 与 `history/states` **不吃 reload**，必须完整重启。）
- [ ] 游戏内验证：科西奥尔头像与开局领袖、饥荒链四种状态 tooltip、黑海动态修正、231 州建筑。
- [ ] **外高加索 125 个国策奖励全空**（用户已确认暂缓，等设计表）。发版前至少要补占位 tooltip。

### P1 · 需要作者裁决（我不擅自改）

- [ ] `recruit_character` 用在国策/事件里的 5 处（`generic.txt:788/806/824/842`、
      `events/UKR_congress.txt:48`）：接受警告，还是改成 history 预置 + 国策只 promote。
- [ ] `UKR_heroic_propaganda_idea_1`：注释写「升级」但 `ukr_focus.txt:625` 用 `add_ideas`（叠加不替换）
      → 实际是多一个精神。要真升级改 `swap_ideas`，就是要叠加就把注释里的「升级」去掉。
      同类还有 `UKR_census_idea_2`、`UKR_chemical_industry_idea_2`、`UKR_stalin_adherents_idea_2`
      （`check_ideas_superset.py` 会列出来）。
- [ ] `logs/text.log` 的跨 mod 键冲突是否处理（见审计报告第三节③）。

### P2 · 整理（可逆，先抽查再动）

- [ ] **死本地化键**：粗扫描 2517 个键里约 **1033** 个找不到活引用
      （`UKR3_` 615、`UKR_` 343、`SOVREP_` 56、`gft_` 11、`TSF_` 8）。
      `SOVREP_*` 与 `UKR3_*` 基本可确认是 `_disabled/` 内容的残留描述。
      处置方式：**先抽样 20 个人工确认**，再把确认的死键整段移到
      `_disabled/localisation/`（不要直接删，作者可能要恢复那些事件/精神）。
- [ ] 恢复 2026-12-12 误删的 11 个 `_backup_*` 目录（回收站 / 文件历史 / 外部备份）。
- [ ] `_disabled/` 里的 17 个文件按用途在文件头补一行「为何停用」，避免下一轮再猜。

### P3 · 审计（不急）

- [ ] 全量国策前置/互斥/效果审计；事件/决议场景测试；AI 权重扫一遍。
- [ ] 整份复制原版的 4 份文件（`00_ideologies.txt`、`colors.txt`、`cosmetic.txt`、`generic.txt`）
      在升 1.21 前重新逐行对照。

## 3. 证据

- `py -3 _design\tools\check_script_syntax.py` → `ERROR = 0  WARN = 0`
  （85 个 .txt/.gui/.gfx、18 个 yml、每语言 2517 个唯一键）
- `py -3 _design\tools\check_ideas_superset.py` → `swap pairs checked = 48`，`BREAKS = 0`
- 国策块实测：`ukr_focus.txt` 141、`tsf_focus.txt` 125、`generic.txt` 73（合计 339，与 mod 索引一致）
- 与游戏本体逐文件对比：`00_ideologies.txt` 274/271 行、`colors.txt` 1268/1265、`cosmetic.txt` 1993/1950
  —— 三份都是「整份复制原版 + 少量改动」，1.21 升级前必须重新对照。
- 通用树 `generic.txt` 1606 行 / 原版 2575 行：**原版 56 个通用国策里 55 个被整树替换掉**，
  只留 `liberty_ethos` 与树 id `generic_focus`。缺失的 55 个 id 已列在 `项目结构.md`。
- 旧日志（2026-12-12 之前）曾含 `UKR_debug_hooks` 语法错误、231 州建筑错误、缺 BOM；已修，**未跑运行时**。
- 2026-12-13 12:59 的 `error.log`（99 行）里已**没有** `UKR_debug_hooks` 语法错误、没有 231 州建筑错误
  —— 说明 2026-12-12 那批修复在运行时生效了。同一次启动里本 mod 只剩 8 处，其中 3 处本轮已修。
- **文件卫生（2026-12-13 13:35 全量扫描）**：加载目录内 `.bak/.py/.log/.zip/.xlsx` 杂物 **0**、
  空目录 **0**；`interface/*.gfx` 里 11 个 `texturefile` **全部命中磁盘**；`gfx/**/*.dds` 2 个**全部被引用**，
  没有孤儿贴图。
- **引用完整性（剥掉 `#` 注释后重扫）**：活代码里事件引用 10 处、**未定义 0**；
  idea 定义 172 个、**被引用但未定义 0**。
- ⚠ **自我纠错**：本轮第一次扫描把 `ukr_on_actions.txt` 里 `# [已停用事件] country_event = { id = UKR_pressure.1 }`
  这类**注释**当成了活引用，一度误判「12 个事件断链」。实际是作者已干净停用，`_disabled/` 与活代码是一致的。
  教训：扫引用前必须剥注释，否则 `_disabled` 交叉扫描会全盘假阳性。

## 4. 事故记录

- 2026-12-12：误删 11 个 `_backup_*` 目录，详见 [`审计报告_20261212.md`](审计报告_20261212.md)。
  没有得到用户许可前，不要把任何备份目录当垃圾清。
- 2026-12-13：本轮删除/移动的每一批文件都先打包并写了清单，未再发生不可恢复的删除。

## 5. 已知矛盾（2026-12-13 13:50 对账）

以磁盘实测为准，逐条改正或登记。**以后引用这些数字前先回查本节。**

| # | 矛盾 | 实测 | 处置 |
|---|---|---|---|
| 1 | 三处文档写「原版 56 个通用国策消失」 | vanilla 56 个 id，mod 保留 `liberty_ethos`，**消失 55 个** | 已改正 `_state.md`、`项目结构.md`、`审计报告_20261213.md` |
| 2 | `审计报告_全工程_20261212.md` 记「idea 定义约 153」 | 严格按 `ideas > <cat> > TAG > KEY` 深度解析 = **152** | 152 为准；153 来自已删除的旧脚本 `_check_superset.py`，口径不同 |
| 3 | `审计报告_20261212.md` 与 `审计报告_全工程_20261212.md` 结论大量重叠 | 两份都源自 12-12，后者 37 KB 已覆盖前者 | 保留两份作快照；新结论只写进本卡与 `审计报告_<日期>.md` |
| 4 | `_state.md` 曾称 `ideas/UKR3.txt` 在 `common/` | 实际在 `_disabled/ideas/` | 已在 `项目结构.md` 改正 |

### 已排除的「疑似矛盾」

- **`supported_version = "1.20.*"` vs 游戏版本**：游戏是 `Operation Postern v1.20.2.0`，匹配，无问题。
- **本地化每语言 9 个文件**：实测 english 9 / simp_chinese 9，一致。
- **`UKR_crimea.2` / `.3` 重复 id**：是 option 里的 `FROM = { country_event = { id = ... } }` **调用**，
  定义各一份，事件 id 唯一（同类假阳性见 `LR-0083`）。
- **重复 id 总检**：focus 0 重复、scripted_effect 0 重复、idea 键 0 重复、
  本地化同语言跨文件 0 重复键。

## 2026-12-20 状态迁移
本卡上方为历史记录。当前开发源及任务以 [PROJECT_STATE.md](../docs/PROJECT_STATE.md) 和 [DEVELOPMENT_STATUS.md](../docs/DEVELOPMENT_STATUS.md) 为准；不再使用旧 MOD 目录作为写入目标。
