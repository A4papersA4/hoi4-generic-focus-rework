# PatchEngine 1.0 Preview

Windows WinForms 源码预览。GitHub Actions 编译，尚未完成 Windows 实测。先退出旧版托盘程序，再运行新版；不删除旧版。默认 MOD 路径可在界面修改。支持 V03 JSON、V06 ZIP、剪贴板、拖放、置顶、托盘、异步事务、备份和调用现有 tools/validate.ps1（遵守现有执行策略）。备份 index.json 含原始和新文件字节（Base64），保留供人工恢复。仅用于可信补丁，运行时不要同时编辑目标文件。尚未实现 V04 诊断、自动迁移清理、恢复界面、增量缓存、并行校验、紧凑模式、崩溃恢复和自动测试。不要将 tools/PatchEngine 或 .github 打入 Steam 发布目录。不要把预览版当作正式替代品。
