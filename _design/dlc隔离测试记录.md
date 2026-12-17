# DLC 隔离测试记录

## 2026-12-17 DLC-GROUP-02

- **配置**：仅启用 By Blood Alone（dlc036）、Man the Guns（dlc023）、Arms Against Tyranny（dlc038）；No Step Back（dlc034）及其他 42 个已安装 DLC 全部关闭。
- **Mod**：仅 `common_country_change` 开启；HOI4 性能加速插件不在活动 playset 的启用列表内（关闭）。
- **落盘位置**：活动 playset `TEST`（`launcher-v2.sqlite`）与 `dlc_load.json` 已同步；`dlc_load.json` 的 `disabled_dlcs` 共 43 项，未包含上述三项。
- **运行**：2026-12-17 11:14:20 启动 `hoi4.exe`（v1.20.2.1.0f3f），未传命令行参数；11:14:44 `game.log` 记录 `Launching SINGLEPLAYER-game`，11:14:47 `End RestoreDeviceObjects`。
- **结果**：**崩溃**。进程在稳定进入游戏前退出；新建崩溃目录 `crashes\hoi4_20261217_111452\`（含 48,027,903 字节 `minidump.dmp`）。
- **签名**：`Unhandled Exception C0000005 (EXCEPTION_ACCESS_VIOLATION) at address 0x00007FF7DDD2EDA7`，栈首 `PHYSFS_swapULE64 (+ 8975959)`；`meta.yml` 记录 `Mods: common_country_change`、`DataChecksum: 972988a405af5cc65cc678b4e0600b4b`。
- **崩溃快照**：`crashes\hoi4_20261217_111452\dlc_load.json` 中 `enabled_mods` 仅 `mod/common_country_change.mod`，`disabled_dlcs` 43 项，包含 `dlc/dlc034_no_step_back/dlc034.dlc`。
- **注意**：本次 `system.log` 的 `Active DLC` 清单仍列出全部 45 个已安装/授权 DLC（包括 No Step Back），该清单不能用于判断 playset 的实际启用集合；实际开关以 `dlc_load.json` 和启动器数据库为准。
- **结论**：在“仅 BBA + MTG + AAT”的隔离组下，崩溃仍复现，且与 11:03:10 的崩溃同地址、同栈首。至少一个组内 DLC 参与触发，下一步需在 BBA、MTG、AAT 之间继续二分。

测试开关工具：`_design/tools/dlc_isolation_control.py`（默认仅预览，加 `--apply` 才备份并写入）。
