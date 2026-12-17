# TUR 决策无效 `has_idea` 日志修复

## 现象

仅启用 Arms Against Tyranny（dlc038）与 `common_country_change` 时，进入游戏后 `error.log` 每个游戏日重复：

```text
common/decisions/TUR.txt:1447: has_idea: TUR_nuri_demirag is not A valid Idea
```

示例运行中从 1936-02-17 起至 1936-04-17 共记录 58 条（`logs\error.log`，11:52:46 统计）。

## 归因

- 这是原版 TUR 内容在“启用 AAT、关闭 Battle for the Bosporus”组合下的跨 DLC 依赖问题，不是 UKR MIO 或本次 MIO 改动引起。
- 原版 `common/decisions/TUR.txt:1447` 在 `TUR_sponsor_the_nuri_demirag_besiktas_aircraft_factory` 的 `available` 中无条件写 `has_idea = TUR_nuri_demirag`。
- 原版 `common/characters/TUR.txt:2314-2332` 中 `TUR_nuri_demirag` 是顾问角色，`idea_token = TUR_nuri_demirag`，其 `allowed` 要求 `original_tag = TUR` 且 `has_dlc = "Battle for the Bosporus"`。关闭该 DLC 时顾问 idea 未注册，决策每日评估 `available` 时触发该错误。
- Mod 原先没有任何 `common/decisions/TUR.txt` 或 TUR 内容覆盖。

## 修复

新增 Mod 覆盖文件 `common/decisions/TUR.txt`：以游戏原版同版本文件为基线（原版 SHA-256 `F68811FDA5EB6C08DAF1CC1B06E18DD68D8D2EAB6A9E4E1F8AF4858044055170`），只把该行替换为 DLC 守卫：

```text
if = {
	limit = {
		has_dlc = "Battle for the Bosporus"
	}
	has_idea = TUR_nuri_demirag
}
else = {
	always = no
}
```

- 启用 Bosporus 时保留原始行为：检查顾问 idea 是否已获得。
- 关闭 Bosporus 时不求值无效引用，且该决策保持不可用（与原版该顾问无法获得的事实一致）。
- 原版 `TUR.txt` 其余内容逐字节不变，仅替换这一条判定。属整文件覆盖，游戏更新 TUR.txt 后需重新合并本补丁。

## 验证状态

- 新增触发片段经 Python 版 `validate_syntax`：`is_valid=true`，0 error / 0 warning。
- 工程 `check_script_syntax.py`：`ERROR = 32 / WARN = 0`，全部来自 `__logs\backup`；工作区脚本无新增语法错误。
- RHoiScribe 单独校验整份原版规模 `TUR.txt` 会因不加载原版 scripted effects 上下文，把文件内既有的 TUR_*_effect 引用报为红色（原版文件自身如此）；这些不是本次新增片段引入，需以游戏运行日志为准。
- **未经独立运行时验证**：打补丁时已有两个 11:49 启动的 `hoi4.exe -debug` 进程在运行，且桌面检测到用户仍有键盘活动；新实例启动被环境以 `USER_ACTIVE` 阻止，未干扰正在运行的游戏。需要重开一局，在 AAT-only 配置下确认日志不再出现 `TUR_nuri_demirag is not A valid Idea`，并确认其他原版 DLC 关闭噪音是否仍在。

## 关联但不同的问题

同一份 AAT-only 日志还包含原版/其他模块的独立错误，例如关闭其他 DLC 后原版历史 OOB 引用未注册的 `mio:POL_*` / `POR_*` / `CHL_*`、`IRQ_kamil_shabib`、`AUS_AI_BEHAVIOR` 等。这些不在本补丁范围，也不会被本补丁消除；本补丁只针对用户贴出的 TUR 每日刷屏。
