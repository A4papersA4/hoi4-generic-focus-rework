# UTC V4.0 回滚

基线 `627e47db50655998cbada63a1e054fad428e4942` 位于原 `main`。候选在独立分支 `utc-v4-final`，以未暂存文件交付，遵循仓库由用户提交的约定。

| 检查点 | 位置 |
| --- | --- |
| 01 基线 | `__logs/utc-v4-checkpoints/01-baseline.zip` |
| 02 国家范围 | `__logs/utc-v4-checkpoints/02-scope` 的基线累积补丁和阶段脚本 |
| 03 活动槽位维护 | `__logs/utc-v4-checkpoints/03-lifecycle` 的基线累积补丁和阶段脚本 |
| 04–06 共享逻辑、事务和界面 | `__logs/utc-v4-checkpoints/04-06-candidate`。首轮实验快照，保留用于定位引擎拒绝的参数语法 |
| 07–09 显式脚本、兼容检查与交付 | `__logs/utc-v4-checkpoints/final` 的最终补丁、增量文件、统计及 SHA256 清单 |

最安全的回退方式是在临时目录解包基线归档，以新启动进程和临时存档验证旧版。保留任务书和候选工作树。若需回退当前工作树，先备份之后手工修改，核对 `final/changed-files.txt`，再用 `git apply --reverse --check <tracked.patch>` 预检相反补丁。检查通过后才用 `git apply --reverse <tracked.patch>` 撤销已跟踪文件中的候选差异。新增文件由文件清单与 SHA256 识别，可迁入备份目录。暂存、提交或继续修改过的文件应先在副本预演，原任务书始终单独保留。

在旧档完成实机迁移验收前，保留原存档副本。回退代码时同时切回修改前存档，避免把候选观察结果误解为回退引擎状态。
