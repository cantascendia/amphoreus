# 翁法罗斯项目核对修正清单

> 目标：用公开正典资料修正本项目 lore、角色 persona、SQLite seed 与叙事规则。  
> 状态约定：`TODO` 未处理，`CHECK` 需要人工核对，`DONE` 已完成。

## 高优先级

| 状态 | 项目位置 | 问题 | 建议动作 |
|---|---|---|---|
| TODO | `docs/design_v2.md` | 文件在当前 PowerShell 输出中呈现乱码，需要确认是终端编码问题还是文件本身已损坏 | 用 UTF-8 工具重新打开并修复；若文件实际乱码，按 `docs/research/amphoreus_canon_brief.md` 重建关键章节 |
| TODO | `docs/design_v2.md` | 设计文档示例里出现旧式 `claude_api` / agent API 伪代码倾向，与 AGENTS.md “AI 决策由 Codex 主体实时完成”原则冲突 | 将伪代码改为“Codex 主体逐个扮演 agent”，避免任何外部 LLM API 暗示 |
| TODO | `AGENTS.md`、`.agents/`、`.claude/` | 项目说明同时出现 `.Codex`、`.agents`、`.claude` 三套入口名 | 统一当前实际入口；建议保留 `.agents/skills/`，把旧 `.Codex` 描述改为兼容注释 |
| TODO | `lore/十二泰坦.md`、`lore/神火系统.md` | 需要明确区分 33,550,336 与 33,550,337 永劫回归中的火种持有者差异 | 增加“轮回差异表”，避免把开拓者、长夜月、丹恒等后期承接关系混入初始 Era |
| TODO | `characters/NeiKos496/persona.md` | 白厄是项目循环核心，需要正典化“完整保留记忆”的限制与代价 | 加入“完整记忆不等于全知”，限制他只能以人格化残片理解循环 |

## 中优先级

| 状态 | 项目位置 | 问题 | 建议动作 |
|---|---|---|---|
| TODO | `lore/黄金裔档案/阿格莱雅.md`、`characters/Kalos618/persona.md` | 阿格莱雅需稳定锚定为浪漫火种、黄金织者、奥赫玛组织者 | 核对失明/黄金丝线/领导逐火之旅，不要写成普通贵族领袖 |
| TODO | `characters/SkeMma720/persona.md` | 那刻夏应承担“求解真相导致自毁倾向”的行为逻辑 | tick 决策中提高研究、质询、拆解神权叙事的权重 |
| TODO | `characters/HapLotes405/persona.md` | 缇宝/Tribios 的三重生命、门径、信使与祭司身份需要更细 | persona 中增加三重视角，但 tick 日报仍要保持可读 |
| TODO | `lore/双层循环机制.md` | 项目双层循环需要对齐正典的再创世、永劫回归、实验迭代三层关系 | 增加术语图：Era 循环是项目机制，永劫回归是白厄线，实验迭代是 δ-me13 底层 |
| TODO | `lore/城邦地理.md` | 地点需按 Dawn / Evernight / Outworld 等状态区分 | 增加奥赫玛、悬锋、雅努萨波利斯、神悟树庭、斯缇科西亚、昏光庭院等核对表 |

## 低优先级

| 状态 | 项目位置 | 问题 | 建议动作 |
|---|---|---|---|
| CHECK | `docs/CHANGELOG.md` | 后续若改 SQLite schema，需同步 changelog | 只有 schema 变更时执行 |
| CHECK | `scripts/seed_phase1.py` | seed 是否与 `docs/research/amphoreus_canon_brief.md` 的四名初始 agent 映射一致 | 后续做一次只读核对，不直接改 DB |
| CHECK | `.gitignore` | 当前 PowerShell 输出显示注释乱码 | 若文件实际编码损坏，修复注释；规则本身暂不影响功能 |
| CHECK | `lore/美学风格指南.md` | narrator 风格需避免直接复刻官方句子 | 增加“只取风格，不取原句”的说明 |


## 建议下一步

1. 先修复 `docs/design_v2.md` 和 `.gitignore` 的编码/乱码显示问题。
2. 再把 `lore/十二泰坦.md` 与 `lore/神火系统.md` 对齐 `amphoreus_canon_brief.md` 的十二火种表。
3. 最后修四个当前 active agent persona，保证 `/tick` 的行动决策来自稳定正典锚点。

---

## 2026-05-06 验证更新

经 4 wave 外部交叉验证（BWIKI / Fandom / 萌娘百科 / 百度百科），结果落入：

- 📋 **完整报告**：[docs/ai-cto/LORE-COVERAGE-REPORT.md](../ai-cto/LORE-COVERAGE-REPORT.md)
- 📋 **修正提案**：[docs/ai-cto/CORRECTIONS-PROPOSAL.md](../ai-cto/CORRECTIONS-PROPOSAL.md)
- 📋 **已验证档案**：[docs/research/lore_audit_done.md](lore_audit_done.md)

**总体结论**：
- 🟢 一致度 97.5%（4 agent 加权）
- 🟢 P0 错误 = 0（无原则性 canonical 冲突）
- 🟠 22 项 P1 / P2 缺漏（多为记录补充，不阻塞 T3）

**本文件高优 5 项 / 中优 5 项的状态变更**：

| 状态变更 | 项目 |
|---|---|
| TODO → **VERIFIED**（仍待修复） | 高优 1 design_v2.md 编码 — 方案见 CORRECTIONS-PROPOSAL §A-1，走 /cto-spec specify |
| TODO → **VERIFIED**（仍待修复） | 高优 2 design_v2.md 伪代码 — 方案见 §A-2，走 /cto-spec specify |
| TODO → **VERIFIED**（仍待修复） | 高优 3 入口名统一 — 已在 [CONFIG-DIFF.md](../ai-cto/CONFIG-DIFF.md) 列 P0 |
| TODO → **VERIFIED**（仍待修复） | 高优 4 轮回差异表 — 方案见 §B-3 / §E-2，走 /cto-spec specify |
| TODO → **VERIFIED**（仍待修复） | 高优 5 白厄"完整记忆≠全知" — 方案见 §C-1，T4 直接修 characters/ |
| TODO → **VERIFIED**（小修） | 中优 1 阿格莱雅锚定 — persona 已 ⭐⭐⭐⭐⭐ 满，仅微调（§C-4） |
| TODO → **VERIFIED**（仍待修复） | 中优 2 那刻夏行动逻辑 — 方案见 §C-2 |
| TODO → **VERIFIED**（仍待修复） | 中优 3 缇宝三重表达 — 方案见 §C-3 |
| TODO → **VERIFIED**（仍待修复） | 中优 4 双层循环术语图 — 方案见 §B-3，走 /cto-spec specify |
| TODO → **VERIFIED**（仍待修复） | 中优 5 城邦状态分类表 — 方案见 §B-4，走 /cto-spec specify |
| CHECK → **DONE**（确认无需改）| 低优 2 seed_phase1.py 与 canon_brief 一致 — 4 名初始 agent 全部映射准确 |
| CHECK → **VERIFIED**（仍待审）| 低优 1 / 3 / 4 — 视后续需要再处理 |

**新发现项**（不在原 todo 中，已记入 CORRECTIONS-PROPOSAL §B / §E / §F）：
- 瑟希斯英文罗马化 Cerces vs Xesir
- 死龙拉丁化 Polykos vs Polykas
- 万敌五分裂另外四份名字（勇气/荣耀/坚韧/牺牲）
- 卡吕普索（瑟希斯前世名）
- 忆灵（Artifices）分类小节
- 安提基色拉人项目演绎标注
- 焚火之人外观待官方 3.7 CG/PV
- 9 分身留 Phase 4 谜题
- 创意区块标注规则（CREATIVE-BLOCKS-CONVENTION）
