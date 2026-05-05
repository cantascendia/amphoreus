# 产品愿景理解 — 翁法罗斯 AI 世界模拟器

> 创建：2026-05-06（/cto-start 第二次重跑）
> 作者：CTO 主体（Claude Opus 4.7）
> 配套文档：[CONSTITUTION.md](CONSTITUTION.md) / [TECH-VISION.md](TECH-VISION.md) / [AUDIT-2026-05-06.md](AUDIT-2026-05-06.md)

---

## 🎯 产品愿景（手册 §2 模板）

### 📦 最终产品形态

**一部由 AI 自动撰写、跨多个轮回演化的悲剧史诗** — 不是游戏，不是 chatbot，不是 worldbuilding 工具，是**自动生成的、可阅读的、跨 Era 累积的小说式编年史**。

| 维度 | 内容 |
|---|---|
| **产物** | `eternal/chronicler_log.md`（来古士总编年史）+ 各 Era 的 `chronicle.md`（散文卷） |
| **面向** | 唯一用户（来古士扮演者） + 未来读者（写完之后给朋友 / 自己 / 翁法罗斯爱好者读） |
| **解决的问题** | 「让 AI 像古希腊吟游诗人一样自我写作一部跨 33,550,337 次轮回的悲剧」— 验证 LLM 在长 lore 一致性 + 风格连贯 + 涌现叙事三个维度的极限 |
| **不解决的问题** | ❌ 交互式 RPG / ❌ 单 Era 闭环游戏 / ❌ 商业出版 / ❌ 多用户 / ❌ 跨语言 |

### 🧩 核心功能全景

| 模块 | 状态 | 说明 |
|---|---|---|
| **双层循环引擎**（Era + tick）| 🔄 部分（era_001 已开始） | tick skill 已存在；Era 切换机制未跑通 |
| **三档记忆**（full / seed / wiped）| ⏳ schema 已建，未跑通跨 Era 验证 | souls 表 persistence_mode 字段就位 |
| **5 档介入**（observe / inquire / inscribe / intervene / overwrite）| 🔄 intervene skill 已存在 | 权能点机制 schema 待落地 |
| **黑潮倒计时**（pollution → Era 终末 → spawn 新 Era）| 🔄 era-end skill 已存在 | 端到端未跑通 |
| **Narrator 古希腊悲剧调** | ⏳ narrate skill 已存在 + 风格规范 [.claude/rules/narrator-style.md](../../.claude/rules/narrator-style.md) | 输出 quality 待人类评审 |
| **角色 agent 扮演** | ✅ 4 半神角色档案已建（[characters/](../../characters/) 下 HapLotes405 / Kalos618 / NeiKos496 / SkeMma720） | persona.md + memory_001.jsonl 待充实 |
| **可视化网站**（[site/](../../site/)）| 🔄 静态页面骨架已建 | data.js 通过 [scripts/build_site_data.py](../../scripts/build_site_data.py) 从 SQLite 生成 |
| **跨 Era 永恒层**（eternal/）| ❓ 目录已建但为空 | 需在 era 切换时落地 |
| **Phase 2-4**（12 半神 / 7 城邦 / 完整火种试炼 / 永劫回归数学）| ❓ Roadmap 中 | 见 [docs/design_v2.md](../design_v2.md) §H |

### 🏁 当前状态 vs 最终目标

```
Phase 0  [▓▓▓▓▓▓▓▓▓▓] 100%  项目骨架 / lore 数据库 / SQLite schema / skills+rules
Phase 1  [▓▓▓░░░░░░░]  30%  2 域 / 4 角色 / 单城邦 / era_001 — 角色档案待充实，未跑通完整 tick × 3 Era
Phase 2  [░░░░░░░░░░]   0%  + 纷争 / 死亡 / 海洋 / 焚火之人 / 多城邦
Phase 3  [░░░░░░░░░░]   0%  完整 12 半神 + 7 城邦 + 火种试炼 + 预言系统
Phase 4  [░░░░░░░░░░]   0%  + 13 号昔涟（记忆反向流动）+ 永劫回归数学 + 大终局
```

### 🚧 实现最终目标的关键差距

| 差距 | 当前 | 远景 | 关键阻塞 |
|---|---|---|---|
| **跑通完整 Era** | era_001 已建 schema，未连续推进多 tick | 至少 3 个 Era 端到端 + Era 切换演示三档记忆 | 角色 persona 待充实；era-end → spawn era_002 流程未实测 |
| **Narrator 风格稳定性** | 风格规范成文 | 跨 Era 跨卷一致 | 无 eval / 无 golden trajectory 验证 |
| **跨 Era 记忆持久化** | schema 字段 `memory_carryover` 已设计 | 自动 spawn 时正确分流 full/seed/wiped | 端到端未实测 |
| **配额管理** | codex-bridge 每次 commit 触发可能烧 gpt-5.5 配额 | 在不烧光配额前提下跑完 ≥ 3 Era × 100 tick | business-paths.txt 决策悬而未决 |
| **可视化反馈环** | site/ 骨架 + data.js 生成器存在 | 浏览编年史卷 / 关系图 / 黑潮时序图 | site/data.js 是否包含真实 era_001 数据未验证 |

### ⚠️ 产品文档中的潜在问题（CTO 视角挑战）

| 🟠 挑战 | 说明 |
|---|---|
| **「跑 ≥3 Era」是验证目标，但 design_v2.md 没定义"成功"判据** | 建议加一句"narrator 在 3 卷中保持风格一致性 + 跨 Era 记忆机制无 OOC 行为"作为退出条件 |
| **Phase 1 4 角色（Kalos618 / SkeMma720 / HapLotes405 / NeiKos496）选择带偏置** | 全部选了"理性 + 浪漫 + 通途 + 循环者"——温和派。缺少**冲突驱动 agent**（万敌 / 遐蝶 / 海瑟音）会让 Phase 1 戏剧性不足，narrator 难以发挥悲剧调。建议 Phase 1.5 提前引入万敌（PoleMos600）作为"内斗驱动器" |
| **缺乏读者验收环节** | 项目最终产物是"可读编年史"，但全程没有"模拟读者反馈"步骤。建议每 3 卷找朋友或用 codex-bridge 跑一次"读者满意度 + 风格漂移"判定 |
| **codex-bridge gpt-5.5 中文 review 质量未验证** | STATUS.md 已经标注此假设，但没有验证计划。建议第一轮先跑 1-2 个对照样本（同 commit，分别让 Claude / gpt-5.5 review），人工对比再决定是否常开 |
| **可视化 site/ 未与主流程绑定** | 写完不更新就是死代码。建议把 build_site_data.py 加入 era-end skill 末尾，自动重生成 |

---

## 🎬 成功定义（明示退出条件）

**Phase 1 完成 = 同时满足以下 5 条**：

1. ✅ `eras/era_001` 至少 100 tick，每 7 tick 一卷 chronicle
2. ✅ era-end 触发后 `eras/era_002` 自动 spawn，4 角色记忆按 persistence_mode 正确分流
3. ✅ `eternal/chronicler_log.md` 累积 ≥ 2 条 Era 总结
4. ✅ Narrator 在 3 卷输出中至少 8/10 章符合 [.claude/rules/narrator-style.md](../../.claude/rules/narrator-style.md) §十的自检清单
5. ✅ 用户在跑完后能向朋友/自己读出 ≥ 1 卷而不感到尴尬

**项目"完成"** = Phase 4 跑出大终局 + 全编年史可独立阅读，无需读者了解项目代码即可理解故事。

---

## 📌 北极星

> *最终产物是 [eternal/chronicler_log.md](../../eternal/chronicler_log.md) + 各 Era chronicle.md — 一部由 AI 自动撰写、跨多个轮回演化的悲剧史诗。代码与 SQLite 是手段，编年史才是目的。*
>
> *—— [CLAUDE.md](../../CLAUDE.md) §最终产品定位*

每次 tick / narrate / intervene 时自问：**这一笔让编年史更接近"可读"了吗？** 不是。回去改。
