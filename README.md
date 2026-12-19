# 通用国策树修改 · common_country_change

《钢铁雄心 IV》1.20.* 的国策树重制 mod。原版 **364 个国家 tag 里有 133 个自带专属国策树，其余约 231 个**
（绝大多数小国、苏联加盟共和国与傀儡）开局共用同一棵 `generic_focus`——替换这棵树，等于**一次性重做这 231 个国家的国策体验**。
乌克兰与外高加索另有独立国策树。

> English: Reworks the generic focus tree that ~231 minor nations, Soviet republics and puppets all share —
> one overhaul for every country without a dedicated tree. Plus full Ukrainian and Transcaucasian trees.

> 🤖 **本项目含 AI 协作内容**，具体范围见下方「AI 协作说明」。

## 内容规模

| 模块 | 规模 |
|---|---|
| 通用国策树 `generic.txt` | 73 个 focus（整树替换原版） |
| 乌克兰 `ukr_focus.txt` | 141 个 focus |
| 外高加索 `tsf_focus.txt` | 125 个 focus（**奖励暂空**，见"已知问题"） |
| 动态修正链 | 3 条（计划生育 / 集体化 / 黑海渔业），变量驱动 |
| 蓝水海军 | 16 态 |
| 事件 / 决议 | 6 / 8 |
| 角色 | 67（含乌克兰开局领导人） |

**覆盖面**：上面的 133 / 231 是按「专属树文件里出现的 `tag = XXX`」统计的近似值，**不含 DLC 校验条件**。
未开启相应 DLC 时那些专属树不生效，回落到通用树的国家还会更多。所以"231"是保守估计。

## 安装

### 手动安装

1. 克隆仓库或解压 ZIP 到选定目录。以下命令以游戏 MOD 文件夹作为安装位置。

   ```
   cd "文档\Paradox Interactive\Hearts of Iron IV\mod"
   git clone https://github.com/A4papersA4/hoi4-generic-focus-rework.git common_country_change
   ```

   也可以在 GitHub 工作目录开发，并把下方描述符的绝对路径指向该目录。
2. 在 **上一层目录** `mod\` 下放一份 `common_country_change.mod`：

   ```
   name="common_country_change"
   path="C:/Users/<你的用户名>/Documents/Paradox Interactive/Hearts of Iron IV/mod/common_country_change"
   supported_version="1.20.*"
   tags={ "Gameplay" "National Focuses" "Historical" }
   ```
3. 启动器里勾选本 mod，**完整重启游戏**（`common/` 改动不吃 `reload`）。

外部描述符中的 path 决定内容目录。仓库内的 descriptor.mod 保留 Steam 发布元数据。

### Steam 发布暂存

运行 `tools/sync.ps1 -SteamStage -WhatIf` 查看预演。确认后再次运行并确认，内容会写入 HOI4 用户数据目录下的 `ccc-steam-staging/common_country_change`。用该目录作为 Steam Workshop 上传内容，保留 `descriptor.mod` 中的既有 Workshop ID。日常开发的启用描述符继续使用工作树。

完整静态诊断有错误时会停止。已审核这些错误并需要准备暂存时，可以显式加 `-AllowValidationErrors`。日志仍保留完整诊断，暂存工具不会上传 Workshop。

## 兼容性

- `supported_version = "1.20.*"`，对应游戏 `Operation Postern v1.20.2.0`。
- 没有使用 `replace_path`，覆盖完全靠**同相对路径文件遮蔽原版**。
- ⚠ **与原版通用国策 id 冲突**：原版 56 个通用国策 id 中有 **55 个不再存在**
  （仅保留隐藏国策 `liberty_ethos`）。任何 mod 引用 `army_effort` / `industrial_effort` /
  `collectivist_ethos` / `technology_sharing` 等都会报 `invalid focus`。与本 mod 同时启用前请先排查。
- 下列文件是**整份复制原版再改几行**，游戏小版本升级后本 mod 会把新版内容整体盖回去，
  升级前必须重新对照：

  | 文件 | 行数（本 mod / 原版） |
  |---|---|
  | `common/ideologies/00_ideologies.txt` | 274 / 271 |
  | `common/countries/colors.txt` | 1268 / 1265 |
  | `common/countries/cosmetic.txt` | 1993 / 1950 |
  | `common/national_focus/generic.txt` | 1606 / 2575 |
  | `common/continuous_focus/generic.txt` | 828 / 527 |

## 已知问题

- **外高加索 125 个国策的奖励暂为空**（`completion_reward = { }`）。可以点，但不会产生效果，等设计表补完。
- `recruit_character` 被用在 5 处国策/事件里，引擎会打印
  `recruit_character should only happen in game/history files` 警告。角色仍会正常招入，属已知噪声。

## 开发

工程结构、覆盖语义、ID 前缀、校验脚本都在 [`_design/`](_design/README.md)：

- [`_design/项目结构.md`](_design/项目结构.md) —— 目录职责与文件清单
- [`_design/开发纲领.md`](_design/开发纲领.md) —— 脚本范式与约定
- [`_design/_state.md`](_design/_state.md) —— 当前进度 / 待办 / 已知矛盾
- [`_design/加盟国框架.md`](_design/加盟国框架.md) —— 8 个苏联加盟共和国的开局数值、州归属与 `set_autonomy` 傀儡关系

自检脚本（需要 Python 3）：

```bash
python _design/tools/check_script_syntax.py    # 花括号、注释、BOM、本地化键格式
python _design/tools/check_ideas_superset.py   # 48 组 swap_ideas 超集校验
```
## AI 协作说明

本项目的**部分代码与文档由 AI 编程助手（DeepSeek Harness）协助完成**，特此声明。

| 范围 | 主体 |
|---|---|
| 国策树结构、坐标、前置/互斥关系、平衡数值、历史设定 | 作者 |
| 全部国策 / 事件 / 精神 / 本地化的文本内容 | 作者 |
| 设计表、最终审核、游戏内验证 | 作者 |
| 脚本调试（州建筑超槽位、无效比较符、本地化 BOM、缺键、新增 TAG 名字池） | AI 协助 |
| 语法 / 引用 / 重复 ID 校验，错误日志归因，文档整理，仓库初始化 | AI 协助 |

几点说明：

- AI 协助的改动走的是「语法校验 → 引用核对 → 游戏内验证」流程，但**不保证逐行人工复核**。
  发现可疑处请直接开 issue，不要假定 AI 改过的地方一定对。
- 仓库提交可能带 `Assisted-by: DeepSeek Harness` trailer，标明该次提交有 AI 参与。
- 若你在衍生作品里复用本项目的脚本，**无需保留本声明**，但请保留 [`LICENSE`](LICENSE)
  与其中的第三方版权说明。

> English: Parts of this project were produced with AI assistance (DeepSeek Harness). Game design,
> all written text, and final review remain the author's own work; see the table above for the exact split.

## 第三方素材与版权

- 本 mod 是《钢铁雄心 IV》的**非官方同人作品**，与 Paradox Interactive 无隶属关系。
- `common/ideologies/00_ideologies.txt`、`common/countries/colors.txt`、`common/countries/cosmetic.txt`、
  `common/national_focus/generic.txt`、`common/continuous_focus/generic.txt`、`history/states/` 下的多数文件，
  均为**原版文件的复制与修改**，其版权归 **Paradox Interactive** 所有，**不在下方 MIT 许可的授权范围内**。
  分发与修改请遵守 [Paradox 的 mod 政策](https://www.paradoxinteractive.com/games/hearts-of-iron-iv/modding)，
  仅供非商业用途。
- 作者原创的国策脚本、事件、本地化文本、自制贴图采用 MIT 许可，见 [`LICENSE`](LICENSE)。

## 许可证

MIT —— 详见 [`LICENSE`](LICENSE)。若你希望改用 GPL-3.0 / CC BY-SA 4.0，替换 `LICENSE` 文件即可。
