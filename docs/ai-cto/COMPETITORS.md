# 竞品分析 — 翁法罗斯 AI 世界模拟器

> 创建：2026-05-06（/cto-start 第二次重跑）
> 手册依据：§10.6 / §12（持续穿插，每轮搜索竞品对应模块）
> 范围：AI 驱动的叙事 / 世界模拟 / 长篇创作 / 涌现叙事工具

---

## 🎯 关键洞察先行

**本项目所处的 niche**：「**AI 自我撰写的、跨长尺度循环的、悲剧史诗式编年史模拟器**」 — 这个 niche 在 2026 年 5 月几乎没有直接竞品。最接近的 5 个对手在不同维度有局部交集，但**没有任何一个同时具备**：

1. ✅ 双层循环（Era × tick）
2. ✅ 三档记忆分流（full / seed / wiped）
3. ✅ 中立观察者 / 编年史官视角（用户=Theoros）
4. ✅ 跨模型一致性 review（codex-bridge）
5. ✅ AI 自主推进（无单步 prompt 干预）
6. ✅ 古希腊悲剧史诗调风格强约束

→ 这同时是**机会**（未被占领的设计空间）和**警告**（无成熟产品验证此 niche 是否有需求）。

---

## 📊 竞品对照表

| 竞品 | 类型 | 长循环 | 多角色 agent | 中立观察者 | 风格强约束 | 跨模型一致性 review |
|---|---|---|---|---|---|---|
| **AI Dungeon** | 商业交互式叙事 | ❌ 单线 | 🟡 单 narrator | ❌ 玩家=主角 | ❌ 自由 | ❌ |
| **NovelAI** | AI 写作平台 | ❌ | ❌ | ❌ | 🟡 lorebook | ❌ |
| **Sudowrite / Novelcrafter** | AI 小说协作 | ❌ | ❌ | ❌ | 🟡 风格预设 | ❌ |
| **WorldAnvil + Notebook LM** | 静态 worldbuilding + LLM 摘要 | ❌ 静态 | ❌ | ✅ 作者视角 | ❌ | ❌ |
| **Inform 7 / Twine + LLM** | 程序化叙事 | 🟡 状态机 | 🟡 NPC | ❌ | ❌ | ❌ |
| **本项目** | AI 世界模拟器 | ✅ Era×tick | ✅ 4-12 半神 | ✅ 来古士 | ✅ 古希腊悲剧 | ✅ codex-bridge |

---

## 🥊 五个最接近的对手

### 1. AI Dungeon / NovelAI — 商业交互式叙事

**核心**：用户输入 → LLM 续写 → 用户输入 → ...
**优势**：
- 用户群成熟（数百万）
- 工程成熟（lorebook / memory / world info 等概念已主流）
- 多模型支持

**与本项目的根本差异**：
- 它们是**交互式 chatbot 续写**，用户每一步都参与；本项目是**自主世界推演**，用户只在 5 档介入时介入
- 它们的"世界"是 1 局游戏；本项目的"世界"跨 Era 演化
- 它们没有"中立观察者"角色概念

**值得借鉴**：
- **Lorebook** 自动注入机制（关键词触发） — 本项目可在 tick 内对 active agent 自动注入相关 lore 片段，避免每次手动 @lore/...
- **Memory 压缩**机制（Sliding window summarization） — Phase 3 角色 memory 膨胀时直接借鉴

### 2. NovelAI Lorebook / Loremaster

**核心**：长篇小说写作时，定义"世界条目"（人物 / 地点 / 概念），按关键词触发自动注入 prompt。
**与本项目交集**：[lore/](../../lore/) 目录的角色档案 / 城邦地理 / 神火系统就是同类功能的离线版。

**值得借鉴**：
- Lorebook 的**优先级 + 触发词 + token budget** 三参数调度算法 — 适用于本项目 tick 时决定"今天读哪些 lore 文件"
- 跨段落**一致性追踪**（角色发色 / 武器名等不变量） — 本项目的 narrator 风格不变量也可借此机制

### 3. Sudowrite / Novelcrafter — AI 小说协作

**核心**：长篇小说作者用 AI 辅助 — 大纲生成 / 章节扩写 / 风格调整 / 一致性检查。
**优势**：
- "Write" "Rewrite" "Describe" "Brainstorm" "Canvas" 等模块化按钮
- Story Bible（lorebook 升级版）
- 风格匹配训练（提供作家样本，AI 模仿）

**与本项目的差异**：
- 它们是**人类主笔，AI 辅助**；本项目是**AI 主笔，人类介入**
- 它们的输出是**单一长篇**；本项目是**跨 Era 累积的多卷集**

**值得借鉴**：
- **Style Matching** — 本项目可借此方法验证 narrator 是否漂出古希腊悲剧调
- **Canvas（多线大纲）** — Phase 3-4 跨 Era 主题弧（theme_arc）可借鉴

### 4. WorldAnvil + Notebook LM — 静态 worldbuilding + LLM 摘要

**核心**：WorldAnvil 是 wiki 式世界设定平台；用户手写所有条目；Notebook LM 提供基于条目的 RAG 问答。
**优势**：
- 极致丰富的 worldbuilding 模板（家族树 / 历法 / 货币 / 语言 / 宗教）
- 社区共享（数十万设定库）
- 出版级渲染

**与本项目的差异**：
- 它是**静态文档 + 检索**，无演化；本项目是**动态推演**
- 它的"时间轴"是手写历史；本项目的"时间轴"是 AI 自我生成

**值得借鉴**：
- WorldAnvil 的**「Author's POV」vs「In-World POV」**双视角写作模式 — 本项目可在 chronicler_log（编年史）和 design_v2.md（元层）间明确区分
- 历法 / 月相 / 节气等**世界节奏元素**的结构化 — 翁法罗斯历法可加结构化字段

### 5. Inform 7 / Twine + LLM — 程序化叙事

**核心**：传统 IF（interactive fiction）引擎 + 现代 LLM 增强。
**优势**：
- 状态机 + 规则引擎成熟
- 玩家可以"重玩同一局"看不同分支
- 已有 LLM-as-NPC 实验（Façade / AI Dungeon 早期）

**与本项目的差异**：
- 它是**玩家驱动**，本项目是**AI 自主**
- 它的状态机是**显式规则**，本项目是**LLM 隐式判断**

**值得借鉴**：
- Inform 7 的**rule-based world model**思想 — 黑潮污染递增 / 缺陷诅咒触发等可显式建模为规则，避免每次都让 LLM 重判
- **Save / Replay** 机制 — 本项目的 SQLite .bak + jsonl append-only 已是同类设计，可补一个"replay tick N → tick M"工具

---

## 💡 创新方向

### 1. 「自动叙事 + 跨模型一致性 review」是真空地带

到 2026 年 5 月，没有产品同时具备：自主长尺度叙事推演 + 跨模型独立 reviewer。本项目通过 codex-bridge（gpt-5.5）做 narrator 风格的独立审视，是这个真空地带的早期探索。**保持这条差异化护城河**。

### 2. 「中立观察者」用户视角

AI Dungeon 用户=主角；Sudowrite 用户=作者；本项目用户=**Theoros（神礼观众）** — 既不是主角也不完全是作者，是**带有限介入权的元层见证者**。这个定位是项目最独特的产品决策，源自原作《崩铁》的来古士角色。

### 3. 「悲剧史诗调」的强风格约束

大多数 AI 写作工具追求"自由风格"。本项目反其道，把 narrator 锁死在古希腊悲剧调（anaphora / 呼语句 / 命运式必然句法 / 隐喻死亡）— 强约束是**风格识别度**的来源。

### 4. 「跨 Era 主题弧」尚未在任何竞品中出现

让 33,550,337 次循环成为**可演化的主题弧**而不仅是 lore 设定 — 这是 Phase 3-4 的创新方向（见 [TECH-VISION.md §创新机会 3](TECH-VISION.md)）。

---

## ⚠️ 来自竞品的警告

| 竞品教训 | 对本项目的启示 |
|---|---|
| **AI Dungeon 因风格漂移失去早期粉丝** | 本项目必须立刻建立 narrator 风格 eval（铁律 #12） |
| **NovelAI lorebook 优先级冲突时混乱** | Phase 3 多角色 + 多城邦时要明确 active context 的优先级算法 |
| **Sudowrite Story Bible 在长篇中失忆** | 本项目跨 Era 记忆分流要 100% 测试覆盖 |
| **WorldAnvil 静态条目无法捕捉演化** | 本项目优势就在动态，但要小心 lore 矛盾累积 |
| **Inform 7 学习曲线陡峭** | 本项目对用户（来古士扮演者）的"输入语法"要保持低门槛（自然语言 + slash command） |

---

## 🎯 行动项（融入第一轮任务）

| 来自竞品的灵感 | 本项目落地 | 优先级 |
|---|---|---|
| Lorebook 自动注入 | tick skill 内按角色 / 地点关键词自动注入 lore 片段，避免手动 @ | 🟠 P1 |
| Style Matching | 写一条 eval 验证 narrator 输出符合 [.claude/rules/narrator-style.md](../../.claude/rules/narrator-style.md) §十的 8 项 | 🔴 P0 |
| Memory 压缩 | 50 tick 后自动压缩 memory_<era>.jsonl 前段为残响 | 🟡 P2 |
| Canvas 多线大纲 | Phase 3 时为每位 soul 加 theme_arc 字段 | 🟡 P2 |
| WorldAnvil POV 双视角 | chronicler_log（in-world）vs design_v2.md（author）的明确分工已就位 | ✅ |

---

## 📚 参考链接

- AI Dungeon — https://aidungeon.com
- NovelAI — https://novelai.net
- Sudowrite — https://sudowrite.com
- Novelcrafter — https://novelcrafter.com
- WorldAnvil — https://worldanvil.com
- Inform 7 — https://ganelson.github.io/inform-website/
- Twine — https://twinery.org
- Notebook LM — https://notebooklm.google.com
