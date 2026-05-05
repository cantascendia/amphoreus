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

## 禁止项

- 不写 `import anthropic`、`from anthropic import Client` 或任何外部 LLM 客户端。
- 不写解包、批量导出、反编译、抓取游戏资源的脚本。
- 不把任务对白、读物、角色故事全文复制进仓库。
- 不把泄露站或未发布内容作为正典资料。

## 建议下一步

1. 先修复 `docs/design_v2.md` 和 `.gitignore` 的编码/乱码显示问题。
2. 再把 `lore/十二泰坦.md` 与 `lore/神火系统.md` 对齐 `amphoreus_canon_brief.md` 的十二火种表。
3. 最后修四个当前 active agent persona，保证 `/tick` 的行动决策来自稳定正典锚点。
