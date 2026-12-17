# TEST-MIO-02：UKR_mio_tractor_root 重复键核对、修正与复测

## 1. 静态核对

- `UKR_kharkiv_tractor_plant` 的根特质 `UKR_mio_tractor_root` 原先连续声明了两组 `limit_to_equipment_type` 和 `production_bonus`：摩托化产出 +5%、火炮产出 +3%。
- RHoiScribe/CWT 对原结构报 `CW242`：`limit_to_equipment_type` 与 `production_bonus` 均最多允许出现一次。
- 扫描游戏原版 `common/military_industrial_organization/organizations/*.txt` 的 632 个 `trait`/`initial_trait` 块：没有任何块重复声明这两个字段。原版做法是一个 `limit_to_equipment_type`（内部可列多个装备类型）配一个 `production_bonus`；例如 `00_generic_organization.txt` 的 `generic_mio_trait_all_wheel_drive`/相关生产特质，以及 `BEL_organization.txt:856` 的汽车工业特质（摩托化 +5% 产能）。
- 扫描本 Mod 全部 UKR MIO trait：只有 `UKR_mio_tractor_root` 存在重复键。

## 2. 采用的合并方式

将 `UKR_mio_tractor_root` 合并为单一合法结构：

```text
limit_to_equipment_type = { motorized_equipment artillery_equipment }
production_bonus = {
    production_capacity_factor = 0.05
}
```

- 保留 `organization_modifier` 的 +2% 研究加成、图标、位置和所有子树。
- 原设计分别为摩托化 +5%、火炮 +3%；由于一个合法特质只能有一组统一的装备筛选与生产加成，合并后两种装备统一为 +5%，**火炮较原设计提高 2 个百分点**。没有通过新增/重排特质节点来保留两个不同数值，以免改变解锁路径。
- RHoiScribe `validate_hoi4_file` 对该文件返回 `green`，无诊断；工程脚本检查仍仅 32 条 `__logs\backup` 归档错误，工作脚本无新增错误。

## 3. 实机复测 A：保留最终 AI 限制（回归）

- 状态：其他会话写回的最终 AI 限制保持不动——8 个自定义 UKR MIO 均含 `has_dlc = "Arms Against Tyranny"`、`allowed` 内 `is_ai = no`、`visible = { FROM = { is_ai = no } }`；仅 `UKR_mio_tractor_root` 做了上述合法合并。
- 配置：仅 AAT（dlc038）+ `common_country_change`，性能加速插件关闭；SOV 开局，无控制台指令。
- 时间：11:34:31 启动（PID 16960），11:34:43 开始加载；11:35:28 `game.log` 已推进到 **1936-02-17**；11:35:35 进程仍存活且响应正常。
- 崩溃目录：未新增，最新仍是 11:17:37 的 `hoi4_20261217_111736`。
- 结果：**通过**。合并后的文件在最终限制配置下可正常加载运行。该回归只证明合法结构不破坏现有规避方案，SOV AI 并未评估被限制的自定义 MIO。

## 4. 实机复测 B：仅对拖拉机厂解除 AI 限制（定向诊断）

- 临时改动：只移除 `UKR_kharkiv_tractor_plant` 的 `allowed.is_ai = no` 与整段 `visible = { FROM = { is_ai = no } }`，使修正后的拖拉机厂重新进入 AI 可见/可用范围；其他 7 个自定义 MIO 仍保持最终 AI 限制。`validate_hoi4_file` 仍为 `green`。
- 配置：同为仅 AAT + 本 Mod，性能加速插件关闭；SOV 开局。
- 时间：11:35:48 启动（PID 36196）；`game.log` 记录 11:36:33 进入单人游戏，11:36:35 `End RestoreDeviceObjects`；11:36:40 崩溃，进程退出。
- 新崩溃目录：`crashes\hoi4_20261217_113640\`（含 48,032,889 字节 minidump）。
- 签名：`Date/Time: 2026-12-17 11:36:40`，`Unhandled Exception C0000005 (EXCEPTION_ACCESS_VIOLATION) at address 0x00007FF7DDD2EDA7`，栈首 `PHYSFS_swapULE64 (+ 8975959)`，与未修改时的 AAT 单开崩溃同地址、同栈首。`meta.yml`：`Mods: common_country_change`，`DataChecksum: bb55f5b88766338c2bf2584f1fa76254`。
- 崩溃快照 `dlc_load.json`：仅 `common_country_change.mod`，`disabled_dlcs` 45 项且不含 AAT。
- 结果：**仍然崩溃**。

## 5. 结论

1. `UKR_mio_tractor_root` 的重复键是真实的数据结构问题，应保留本次合法合并；但**只合并重复键并不能消除 AI 路径的崩溃**。已修正且静态全绿、只对 `UKR_kharkiv_tractor_plant` 恢复 AI 可见可用，仍在进入游戏约 5 秒后同签名崩溃。
2. 因而重复键不是充分根因；`UKR_kharkiv_tractor_plant` 的其他数据或引擎处理该自定义 MIO/AI 的路径仍存在问题，其他 7 个组织是否各自也能触发尚未逐个测试。
3. 定向诊断改动已撤销：从测试前快照恢复最终版本，`UKR_kharkiv_tractor_plant` 的 `is_ai = no` 和 `visible` 限制已全部恢复；目标文件 SHA-256 为 `B178496C63555134EE2DF771E3335464379004401479575E17536A83ED58DCF8`。游戏已退出，最后状态为最终 AI 限制 + 合法合并结构。
