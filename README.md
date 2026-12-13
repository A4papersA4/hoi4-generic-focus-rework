# 通用国策树修改 · common_country_change

《钢铁雄心 IV》1.20.* 的国策树重制 mod：**通用国策树整树替换** + 乌克兰 / 外高加索两条专属国策树。

> English: A HOI4 1.20.* mod that replaces the generic focus tree and adds dedicated Ukrainian and Transcaucasian trees.

## 内容规模

| 模块 | 规模 |
|---|---|
| 通用国策树 `generic.txt` | 73 个 focus（整树替换原版） |
| 乌克兰 `ukr_focus.txt` | 141 个 focus |
| 外高加索 `tsf_focus.txt` | 125 个 focus |
| 动态修正链 | 3 条（计划生育 / 集体化 / 黑海渔业），变量驱动 |
| 蓝水海军 | 16 态 |
| 事件 / 决议 | 6 / 8 |
| 角色 | 67（含乌克兰开局领导人） |

## 安装

### 手动安装

1. 把本仓库克隆或解压到：
   `文档\Paradox Interactive\Hearts of Iron IV\mod\common_country_change\`
2. 在 **上一层目录** `mod\` 下放一份 `common_country_change.mod`：

   ```
   name="common_country_change"
   path="C:/Users/<你的用户名>/Documents/Paradox Interactive/Hearts of Iron IV/mod/common_country_change"
   supported_version="1.20.*"
   tags={ "Gameplay" "National Focuses" "Historical" }
   ```
3. 启动器里勾选本 mod，**完整重启游戏**（`common/` 改动不吃 `reload`）。

> 本仓库自带的 `descriptor.mod` 里 `path` 是作者本机路径，换机器后必须改成你自己的。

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

自检脚本（需要 Python 3）：

```bash
python _design/tools/check_script_syntax.py    # 花括号、注释、BOM、本地化键格式
python _design/tools/check_ideas_superset.py   # 48 组 swap_ideas 超集校验
```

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
