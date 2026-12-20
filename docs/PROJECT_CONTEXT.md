# 项目背景

更新：2026-12-18（依据当前对话，未重新核验远端 HEAD）

- 项目：common_country_change；仓库：A4papersA4/hoi4-generic-focus-rework。
- 环境：Windows PowerShell 5.1，HOI4 1.20 系列（具体版本待核验）。
- 工作树：`C:\Users\Administrator\Documents\GitHub\hoi4-generic-focus-rework`。
- 游戏安装目录：`E:\SteamLibrary\steamapps\common\Hearts of Iron IV`。
- 本机外部 mod 描述符指向 GitHub 工作树，运行日志已识别工作树独有的本地化标记。旧 MOD 目录及 Junction 恢复备份保留。参见 PROJECT_STATE.md 的开发源记录。
- 加盟自治等级：`autonomy_union_direct`、`autonomy_union_republic`、`autonomy_union_league`。初始成员：SOV、UKR、BLR、TSF、KAZ、TMS、UZB、TAJ、KYR。

阅读顺序：本文件 → DESIGN_DECISIONS → DEVELOPMENT_STATUS → TEST_RESULTS → KNOWN_ISSUES；协作规则见根目录 AGENTS.md。

## 最新交接入口（2026-12-20）
先读根目录 AGENTS.md 和 PROJECT_STATE.md，再读 DEVELOPMENT_STATUS.md、相关模块文档、TEST_RESULTS.md 与 KNOWN_ISSUES.md。_design 内旧路径及旧任务记录不得覆盖当前工作树信息。
