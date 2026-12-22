# 人才共同体：开发与维护

2026-12-20，V3.9 工作树候选。引擎测试和回收限制见 [UTC V3.9 修复报告](UTC_V39_REPAIR_REPORT.md)。

## 模块结构
- `utc_registry.txt`：原人物实时注册查询。
- `utc_core_triggers.txt`、`utc_v33_policy.txt`：资格与来源政策。
- `utc_core_allocate.txt`、`utc_indexed_permissions.txt`：分配与权限维护。
- `utc_v32_api_effects.txt`、`utc_v36_api.txt`：招募入口。
- `utc_core_decisions.txt`：玩家及 AI 决议。
- `union_talent_triggers.txt`、`union_talent_membership.txt`：成员资格。

## 验收
使用临时存档检查招募、独立任命、费用、保护、AI 授权、退出重入、读档及容量耗尽。当前无完整实机结果。

## V3.9 开发接口

仅限已注册的18名人物。调用作用域为申请国。

## 分类招募

`utc_api_recruit_economy = yes`，资格查询 `utc_api_can_economy = yes`。

合法分类：random, politics, economy, administration, agriculture, culture, finance, industry, military_industry, party, planning, security。价格沿用25/40/60政治点数。分类参数必须由开发者使用合法值。

## 指定人物

`utc_api_recruit_person_khrushchev = yes`，资格查询 `utc_api_can_person_khrushchev = yes`。

仅玩家，100政治点数，检查成员、容量、暂停和人物资格。合法人物：tsf_lavrentiy_beria, tsf_filipp_makharadze, tsf_mikhail_tskhakaya, tsf_abel_yenukidze, tsf_agasi_khanjian, tsf_yeghishe_charents, tsf_avetik_isahakyan, tsf_martiros_saryan, ukr_pavel_postyshev, ukr_demian_korotchenko, ukr_ivan_dubovyi, ukr_vasyl_poroiko, ukr_oleksandr_serdiuk, ukr_stepan_ivashchenko, ukr_ivan_kondratiev, khrushchev, mikoyan, eliava。

## 权重

综合随机同大类每人乘0.95；综合及大类随机同小类每人乘0.8；保留旧同特质惩罚和小国经济权重。专精模式绕过多样性惩罚。尚非完整Buff签名索引。

## 限制

144槽，不回收；审批、关系与品质权重未完成。游戏内未验证。禁止直接调用底层分配器绕过资格和价格检查。

## 2026-12-21 候选接口

- 新招募界面使用 `utc_c_pick_<人物_职业>` 提交候选，在申请国作用域设置原价格。选择、审批与结算分别检查权限与余额。候选成功确认原生顾问职业后才调用既有名额与费用接口。
- 旧 `utc_api_*` 入口保留供已有脚本使用。旧入口可直接向 AI 来源或明确设置自动放行的来源申请，人类逐次审批走新界面。
- 国家及职业数据来自本机自动索引。适用范围、实验记录、生成器位置与剩余限制见 [UTC 完整开发报告](UTC_COMPLETE_IMPLEMENTATION_REPORT.md)。


## UTC V4.0 候选接口

`utc_c_pick_*` 在检查请求状态后写入当前候选及实际来源；四入口以 `utc_c_dispatch` 派发最终登记。Complete 调用 `utc_c_refresh_all` 时读取已有的 144 组槽位变量，仅对槽位保存的 Complete 人才 ID 派发维护。旧 1–18 ID 继续通过旧 V3.8 钩子。离线生成器以 `627e47d` 的已发布静态索引为输入，复现步骤及实机边界见 [交付报告](UTC_V4_FINAL_REPORT.md)。
