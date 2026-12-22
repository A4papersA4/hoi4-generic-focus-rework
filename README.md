# 通用国策重制与苏联加盟共和国扩展

# Generic Focus Tree Rework & Soviet Republics Expansion

![Version](https://img.shields.io/badge/Version-V0.1.4.0.A-blue)
![Status](https://img.shields.io/badge/Status-Development-orange)
![Development](https://img.shields.io/badge/Development-On%20Hiatus-yellow)

[English Version](#english-version) | [版本下载 / Releases](https://github.com/A4papersA4/hoi4-generic-focus-rework/releases) | [问题反馈 / Issues](https://github.com/A4papersA4/hoi4-generic-focus-rework/issues)

---

## 关于暂停更新的公告

**2026年12月22日**

由于近期学业、个人生活及身体状况等多方面因素的共同影响，我已经很难继续投入足够的时间和精力进行模组开发。因此，本模组将阶段性暂停常规更新。

如果条件允许，我可能会在2027年寒假期间进行部分更新，但除此之外，预计在暑假之前基本不会有新的内容更新。

**最迟于2027年暑假恢复更新，暑假一定会更新，请大家耐心等待。**

这并不意味着本项目已经停止开发，更不意味着我放弃了这个项目。

此外，近期投入了大量时间开发的 UTC（联盟人才共享系统）目前仍处于一个比较尴尬的状态。由于早期代码架构设计不够合理、逻辑链过于复杂，以及大量重复代码的积累，后续维护和优化变得极其困难。

通俗一点来说，就是屎山代码有点多了。

尽管进行了多轮开发、测试、修复及架构调整，但实际取得的成果与投入的时间和精力并不成正比。继续在现有架构下进行大规模开发，暂时难以取得令人满意的成果。

未来恢复开发后，我仍会继续完善这一系统，并逐步整理现有代码架构。

感谢大家的理解，也希望大家能够再等等我。

---

## 一、模组简介

本模组是基于《钢铁雄心 IV》（Hearts of Iron IV）开发的非官方内容扩展模组，主要围绕通用国策重制、苏联加盟共和国特色内容、地区经济建设及相关游戏机制展开。

项目希望在保留原版游戏基本风格的同时，为缺少专属内容的国家提供更加丰富的发展路线，并结合苏联各加盟共和国的历史背景、地理条件、经济结构及政治环境，构建具有地区特色的游戏体验。

**当前版本：V0.1.4.0.A**

**开发状态：DEV（开发中，阶段性暂停更新）**

本模组尚未达到正式完成版本的标准。

---

## 二、主要内容

### 1. 通用国策重制

重新设计原版通用国策树，为缺少专属国策的国家提供更加丰富的发展选择。

主要涉及：

- 工业建设与经济发展
- 经济体制改革
- 农业建设与现代化
- 基础设施建设
- 科学研究与技术发展
- 陆军、海军及空军改革
- 先进武器与军事工业建设
- 国家政治及长期发展路线

### 2. 苏联加盟共和国扩展

逐步完善苏联各加盟共和国的专属国策、民族精神、特色决议、历史事件及政治机制。

| 国家或地区 | 当前开发状态 |
| --- | --- |
| 通用国策国家 | 已完成阶段性重制 |
| 乌克兰 | 已拥有较大规模的专属内容 |
| 哈萨克斯坦 | 已拥有专属国策及特色地区开发机制 |
| 外高加索 | 已开展部分内容建设，尚未完善 |
| 白俄罗斯 | 目前主要为占位内容 |
| 其他加盟共和国 | 等待后续开发 |

目前推荐体验乌克兰、哈萨克斯坦以及使用通用国策树的国家。

### 3. 地区开发与经济建设

通过国策、决议、事件及动态修正机制，丰富地区经济建设过程。

主要涉及农业发展、工业建设、资源勘探、基础设施建设及人口迁移等内容。

哈萨克斯坦拥有独立的北部垦荒系统，玩家可以选择大规模开发或可持续开发路线，分阶段推进不同地区的建设。

### 4. 动态自治度平衡

为苏联加盟共和国提供动态自治度平衡及保护机制，改善原版自治度变化对加盟共和国游戏体验的影响。

该系统默认启用，玩家可以通过相关决议自主关闭或重新启用。

### 5. 外交与政治机制

逐步完善加盟共和国之间的外交关系、领土问题及相关政治互动，丰富苏联体系内部的游戏体验。

### 6. UTC 联盟人才共享系统

Union Talent Sharing System，简称 UTC。

该系统旨在实现苏联及其加盟共和国之间的人才共享，使符合条件的国家能够共享不同来源国的人才，同时保留来源国对原有人才的使用权。

计划覆盖以下人才类型：

- 政治顾问
- 陆军部长
- 海军部长
- 空军部长
- 军事最高指挥部
- 理论家

目前 UTC V4 已进行了多轮开发与架构调整，但仍属于实验性功能。

现阶段可能存在顾问列表为空、招募异常、部分功能无法正常运行及性能问题。

暂不建议将 UTC 作为主要游玩机制。

---

## 三、V0.1.4.0.A 版本说明

本版本主要为阶段性开发整理及修复版本。

- 调整 UTC V4 相关代码及部分功能逻辑。
- 拆分体积过大的脚本文件，改善代码维护条件。
- 完善部分开发文档、测试记录及回滚说明。
- 清理部分遗留测试文件。
- 将独立开发工具与模组仓库分离。
- 移除不再使用的自动构建配置。
- 整理 GitHub 仓库及开发分支。

本版本并不代表 UTC 系统已经开发完成，也不代表所有已知问题均已解决。

详细开发记录可参阅 [docs](docs/) 目录。

---

## 四、安装方法

### Steam 创意工坊

通过 Steam 创意工坊订阅本模组，并在《钢铁雄心 IV》启动器中启用。

### GitHub 手动安装

1. 前往本项目的 [Releases](https://github.com/A4papersA4/hoi4-generic-focus-rework/releases) 页面。
2. 下载对应版本的模组压缩包。
3. 将模组文件解压至 HOI4 用户数据目录下的 mod 文件夹。
4. 根据本地模组安装方式配置对应的 .mod 描述符，使其 path 指向实际模组内容目录。
5. 在游戏启动器中启用模组。
6. 完整重启游戏。

推荐使用 Releases 中发布的版本，不建议普通玩家直接下载开发分支或未经测试的源码快照。

本模组的正常安装及游戏运行不需要额外的独立补丁工具。

---

## 五、游玩须知与已知问题

- 推荐使用新存档体验，暂不保证跨版本存档兼容性。
- 目前主要推荐乌克兰、哈萨克斯坦及通用国策国家。
- 如果选择苏联进行游玩，由于加盟共和国的工厂上缴机制，苏联可能获得大量工业产能。目前白俄罗斯主要为占位内容，不属于这一情况。
- UTC 联盟人才共享系统尚未完善，部分功能可能出现异常。
- 部分国策、民族精神及国家增益可能较强，目前并非最终平衡方案。
- 部分国家尚未完成开发，内容丰富程度可能存在较大差异。
- AI 的国策选择、经济发展及长期游戏表现仍有待优化。
- 本模组替换了部分原版通用国策 ID，其他引用这些 ID 的模组可能出现兼容性问题。
- 与修改通用国策、苏联加盟共和国、自治机制及相关游戏文件的模组可能存在冲突。
- 不同 DLC 组合及其他大型模组的兼容性尚未经过完整测试。
- 中英文文本仍有待完善，部分内容可能存在翻译缺失或显示异常。

当然，也可以看海（现在应该比以前好看一点）。

---

## 六、未来开发计划

以下内容为长期开发方向，不代表具体的版本发布时间或开发顺序。

- [ ] 完善乌克兰专属国策及相关机制
- [ ] 完善哈萨克斯坦专属内容
- [ ] 完善外高加索专属国策
- [ ] 开展白俄罗斯专属内容建设
- [ ] 扩展其他苏联加盟共和国
- [ ] 完善 UTC 联盟人才共享系统
- [ ] 整理现有代码架构
- [ ] 减少重复代码及不必要的性能开销
- [ ] 完善地区开发及经济建设机制
- [ ] 优化 AI 行为
- [ ] 完善游戏数值平衡
- [ ] 完善中英文文本
- [ ] 改善模组兼容性

---

## 七、问题反馈

欢迎通过 Steam 创意工坊评论区或 [GitHub Issues](https://github.com/A4papersA4/hoi4-generic-focus-rework/issues) 反馈以下问题：

- 游戏崩溃或异常退出
- 国策、决议及事件无法正常触发
- 民族精神或其他奖励效果异常
- UTC 系统功能异常
- 文本缺失、翻译错误及显示问题
- 游戏平衡及 AI 行为问题
- 历史、地理及其他内容错误
- 新内容建议

反馈时建议提供游戏版本、启用的 DLC、其他模组、问题截图及相关 error.log，以便后续定位问题。

暂停更新期间仍然欢迎大家提出建议及反馈问题，但受个人时间限制，可能无法及时回复或修复。

---

## 八、AI 协作说明

本项目的部分代码、文档、调试及开发工作由 AI 编程助手协助完成。

AI 主要参与以下工作：

- 游戏脚本编写与调试
- 重复性代码生成
- 语法、引用及重复 ID 检查
- 游戏错误日志分析
- 开发辅助脚本编写
- 代码结构整理
- 开发文档及测试记录整理
- 部分文本及翻译辅助

项目的总体设计方向、历史设定、核心玩法、数值决策及最终审核由作者负责。

由于项目规模较大，AI 参与的内容不保证经过逐行人工复核。如果发现任何错误，欢迎通过 Issues 反馈。

---

## 九、第三方素材与版权

本模组是《钢铁雄心 IV》的非官方同人作品，与 Paradox Interactive 无隶属关系。

《钢铁雄心 IV》及其相关原版游戏内容、素材、商标和知识产权归相应权利人所有。

本仓库中部分内容基于原版游戏文件进行修改，包括但不限于：

- 国家颜色及相关定义
- 意识形态定义
- 国策及持续国策
- 州历史文件
- 原版游戏脚本及相关素材

这些第三方内容不属于本项目原创内容的 MIT 许可授权范围。

相关内容的使用、修改及分发应遵守 Paradox Interactive 的相关模组政策及适用条款。

作者原创内容的具体许可范围以仓库中的 [LICENSE](LICENSE) 文件为准。

---

## 十、最后

本模组是一个持续开发中的个人项目。

从最初的通用国策重制，到后来逐渐加入加盟共和国专属国策、地区开发、经济建设及各种特色机制，这个项目的规模已经远远超过了我最初的设想。

虽然目前的开发遇到了不少困难，也有许多原本计划完成的内容未能如期实现，但我依然希望能够在未来将这个模组逐步完善下去。

这次暂停只是暂时的，并不是项目的终点。

感谢所有参与测试、反馈问题、提供建议及支持模组开发的玩家。

也特别感谢第一位订阅这个模组的玩家。

**最迟2027年暑假，我们再见。**

gugugaga.

**本文ChatGPT十级语言拥有者才能读懂！！！**

---

# English Version

## Development Hiatus Announcement

**December 22, 2026**

Due to a combination of academic commitments, personal circumstances, and health issues, I am currently unable to dedicate sufficient time and energy to the development of this mod.

Regular development and updates will therefore be temporarily suspended.

If circumstances permit, I may release an update during the winter break of 2027. Otherwise, little to no new content should be expected before the summer holidays.

**Updates will resume no later than the summer of 2027. There will definitely be an update during the summer.**

This does not mean that the project has been abandoned.

The UTC (Union Talent Sharing System), which has received a considerable amount of development effort recently, remains in an unfortunate and unfinished state.

Its early architectural limitations, overly complicated logic, and accumulation of redundant code have made further maintenance and optimization extremely difficult.

To put it simply, there is way too much spaghetti code.

Despite multiple rounds of development, testing, bug fixes, and architectural adjustments, the results have not been proportional to the time and effort invested.

I intend to continue improving this system and reorganizing its codebase once development resumes.

Thank you for your understanding and patience.

---

## 1. About the Mod

Generic Focus Tree Rework & Soviet Republics Expansion is an unofficial modification for Hearts of Iron IV.

The project aims to enrich the gameplay experience of countries without dedicated national focus trees while introducing historically and geographically distinctive content for the Soviet republics.

The mod focuses on national development, economic construction, military modernization, regional development, and political interactions.

**Current Version: V0.1.4.0.A**

**Development Status: DEV — Temporarily on Hiatus**

This is not a finished release.

---

## 2. Main Features

### Generic Focus Tree Rework

A redesigned generic national focus tree offering expanded development opportunities for countries without dedicated content.

Features include:

- Industrial and economic development
- Economic reforms
- Agricultural modernization
- Infrastructure construction
- Scientific and technological development
- Army, navy, and air force modernization
- Advanced weapons and military industries
- Political and long-term national development

### Soviet Republics Expansion

Dedicated national focuses, national spirits, decisions, historical events, and political mechanics are gradually being developed for the Soviet republics.

| Country or Region | Development Status |
| --- | --- |
| Generic Focus Countries | Initial overhaul completed |
| Ukraine | Extensive dedicated content |
| Kazakhstan | Dedicated focuses and regional development mechanics |
| Transcaucasia | Partially developed |
| Belarus | Placeholder content |
| Other Soviet Republics | Planned |

Ukraine, Kazakhstan, and countries using the generic focus tree are currently recommended for gameplay.

### Regional Development

Regional economic development is expanded through national focuses, decisions, events, and dynamic modifiers.

Kazakhstan features a dedicated northern land development system, allowing players to choose between large-scale development and sustainable development.

### Dynamic Autonomy Balancing

A dynamic autonomy balancing and protection system is provided for Soviet republics.

The system is enabled by default and can be disabled or re-enabled through decisions.

### Diplomacy and Political Mechanics

Additional political and diplomatic interactions between Soviet republics are gradually being introduced.

### Union Talent Sharing System — UTC

UTC is an experimental system designed to allow eligible countries within the Soviet political structure to share historical advisors and military personnel while preserving their availability in their original countries.

The intended categories include:

- Political Advisors
- Chiefs of Army
- Chiefs of Navy
- Chiefs of Air Force
- Military High Command
- Theorists

UTC V4 remains experimental and unfinished.

Advisor recruitment, character lists, and other functions may not operate as intended. It is currently not recommended as a primary gameplay mechanic.

---

## 3. V0.1.4.0.A Release Notes

This release primarily focuses on development maintenance and structural improvements.

- Adjusted UTC V4 scripts and selected gameplay logic.
- Split oversized script files to improve maintainability.
- Expanded development documentation, test records, and rollback instructions.
- Removed obsolete testing files.
- Separated standalone development tools from the mod repository.
- Removed obsolete automated build configurations.
- Organized the GitHub repository and development branches.

This release does not represent the completion of UTC or the resolution of all known issues.

Additional development information is available in the [docs](docs/) directory.

---

## 4. Installation

### Steam Workshop

Subscribe to the mod through the Steam Workshop and enable it in the Hearts of Iron IV launcher.

### Manual Installation

1. Visit the [Releases](https://github.com/A4papersA4/hoi4-generic-focus-rework/releases) page.
2. Download the published mod archive.
3. Extract the mod into the HOI4 user data mod directory.
4. Configure the external .mod descriptor to point to the extracted mod directory.
5. Enable the mod in the game launcher.
6. Restart the game completely.

Players are advised to use published releases rather than untested development snapshots.

No additional standalone patching software is required to install or play this mod.

---

## 5. Known Issues and Compatibility

- Starting a new game is recommended.
- Compatibility with older save files is not guaranteed.
- Ukraine, Kazakhstan, and generic focus countries currently provide the most developed gameplay experiences.
- The Soviet Union may receive substantial industrial capacity through factory contributions from its republics. Belarus currently remains a placeholder.
- UTC remains experimental and may contain functional issues.
- Some national focuses and modifiers may be stronger than intended.
- AI behavior and long-term economic performance require further optimization.
- Several countries remain unfinished.
- Some vanilla focus IDs have been replaced, potentially causing compatibility issues with other mods.
- Compatibility with all DLC combinations and major overhaul mods has not been fully tested.
- English and Chinese localization may contain missing or unfinished entries.

Of course, you can also sit back and watch the world unfold. It should be slightly more entertaining than before.

---

## 6. Development Roadmap

The following items represent long-term development goals rather than guaranteed release schedules.

- [ ] Expand Ukrainian content
- [ ] Expand Kazakh content
- [ ] Complete Transcaucasian content
- [ ] Develop Belarusian content
- [ ] Expand other Soviet republics
- [ ] Complete the UTC system
- [ ] Reorganize the existing codebase
- [ ] Reduce redundant code and performance overhead
- [ ] Expand regional development mechanics
- [ ] Improve AI behavior
- [ ] Improve gameplay balance
- [ ] Improve English and Chinese localization
- [ ] Improve compatibility

---

## 7. Bug Reports and Feedback

Feedback is welcome through Steam Workshop comments or [GitHub Issues](https://github.com/A4papersA4/hoi4-generic-focus-rework/issues).

When reporting an issue, please include the game version, enabled DLCs, other active mods, relevant screenshots, and error.log where possible.

Feedback remains welcome during the development hiatus, although responses and fixes may be delayed.

---

## 8. AI Assistance Disclosure

Parts of this project have been developed with the assistance of AI programming tools.

AI assistance includes scripting, debugging, repetitive code generation, syntax validation, error log analysis, documentation, development utilities, and translation assistance.

The overall design direction, historical settings, core gameplay decisions, balancing decisions, and final review remain the responsibility of the author.

Not every AI-assisted change has been manually reviewed line by line. Reports of potential errors are welcome.

---

## 9. Copyright and Licensing

This mod is an unofficial fan project and is not affiliated with Paradox Interactive.

Hearts of Iron IV and its original game content, assets, trademarks, and intellectual property belong to their respective rights holders.

Certain files in this repository are modified versions of original game content. Such third-party content is excluded from the MIT license grant covering the author's original contributions.

The use, modification, and distribution of third-party content remain subject to the applicable policies and terms of their respective rights holders.

For the licensing scope of original contributions, please refer to the [LICENSE](LICENSE) file.

---

## 10. Final Words

This mod is an ongoing personal project.

What originally began as a simple generic focus tree overhaul has gradually grown into a much larger project involving Soviet republics, regional development, economic systems, and experimental gameplay mechanics.

Although development has encountered numerous difficulties, I still hope to gradually improve this project in the future.

This hiatus is temporary. It is not the end of the project.

Thank you to everyone who has subscribed, tested the mod, reported issues, provided suggestions, or supported its development.

And a special thank you to the very first subscriber.

**See you in the summer of 2027, at the latest.**

gugugaga.

**ONLY THOSE WITH LEVEL 10 CHATGPT LANGUAGE PROFICIENCY CAN COMPREHEND THIS TEXT!!!**
