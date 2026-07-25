# 翁法罗斯 AI 世界模拟器（Amphoreus Simulator）

## 项目本质

这是一个基于《崩坏：星穹铁道》翁法罗斯篇章设定的 AI 驱动世界模拟器。输出形态为自动生成的、可阅读的小说式编年史。

**关键架构原则：所有 agent 决策、narrator 写作、世界推演都由 Claude Code 主体（你）实时完成。绝对不写任何调用 Anthropic API 的 Python 代码（如 `import anthropic`、`from anthropic import Client`）**。Python 仅用于 SQLite 套壳和文件批量操作等无智能杂活。

用户扮演 **来古士（Lycurgus / Theoros / 神礼观众）**，是世界的中立观察者+编年史官，拥有元层访问权限（参考 @docs/design_v2.md 第一部分 §3.3 来古士档案）。

## 核心机制（不可变）

1. **双层循环**：外层 Era（轮回）+ 内层 daily tick（天）
2. **三档记忆**：完整保留（白厄类循环者）/ 种子残响（其他角色 1-2 句话过渡）/ 完全清零
3. **黑潮倒计时**：每 tick 污染递增，触达阈值即 Era 终末→自动 spawn 新 Era
4. **5 档介入**：观察 / 询问 / 记录 / 干涉 / 覆写（详见 @.claude/rules/intervention-protocol.md）

## 工作流

用户通过 slash commands（`.claude/skills/`）驱动模拟：

| 命令 | 作用 |
|---|---|
| `/tick` | 推进一天 |
| `/intervene` | 来古士执行 5 档介入 |
| `/narrate` | 把最近一周的日志写成编年史散文 |
| `/era-status` | 查询当前 Era 状态 |
| `/era-end` | 检查并触发再创世（黑潮满或 12 火种集齐）|

## 文件分工

- `docs/` — 参考资料（含 design_v2.md，世界设定圣经）
- `lore/` — 不变的世界设定快查（写完基本不动）
- `characters/<信号ID>/` — 角色当下状态（persona + memory）
- `eras/era_NNN/` — 每个 Era 的 SQLite 状态、日志、编年史卷
- `eternal/` — 跨 Era 永久层（来古士总编年史 + 循环者记忆）
- `.claude/skills/` — Slash commands（工作流入口）
- `.claude/rules/` — 模块化规则（agent 扮演、narrator 风格、SQL 规范）
- `scripts/` — Python 辅助工具（SQLite 套壳、批量操作）

## 命名规范（重要）

- **路径用英文/拼音**：避免 shell、git、Python 路径的中文转义问题
- **数据用中文**：SQLite 字段值、persona 内容、agent 对话、编年史正文
- **角色文件夹用电信号 ID**：`characters/Kalos618/` 而不是 `characters/阿格莱雅/`
- **Era 文件夹用补零编号**：`era_001/` 而不是 `era_1/`

## Tick 时的行为约束

每次 `/tick` 必须严格按以下顺序：

1. 读 `eras/<当前era>/state.db` 当前状态（`bash` 调 `sqlite3` CLI）
2. 读相关 `lore/` 文件让自己沉浸到翁法罗斯氛围（特别是 `lore/美学风格指南.md`）
3. 读每个出场 agent 的 `characters/<id>/persona.md` + `memory_<era>.jsonl`
4. **逐个扮演 agent 做决策**——禁止批量生成。每个 agent 必须独立思考一次，输出形如"那刻夏今天会去图书馆继续他对'神性容器'的研究"的具体动作
5. 写 `eras/<当前era>/daily_log/tick_NNN.md`（结构化 JSON-in-markdown）
6. 更新 SQLite（黑潮污染、关系强度、记忆 append 等）
7. 给用户一段 **≤ 8 行的日报式 summary**（详细叙事留给 `/narrate`）

详细 agent 扮演规则见 @.claude/rules/agent-roleplay.md

## Narrate 时的风格

古希腊悲剧史诗调（anaphora、呼语句、命运式必然句法、隐喻死亡描写）。每章末固定加"如此事写就于光历 X 年 Y 月，由神礼观众见证"。

详细见 @.claude/rules/narrator-style.md

## 必须遵守的规则

- ❌ 禁止 `import anthropic` 或任何 Anthropic API 客户端调用——所有 AI 决策由你实时完成
- ❌ 禁止绕过 `/tick` 直接修改 SQLite——所有状态改变必须通过 skill 触发
- ❌ 禁止在 narrator 输出中使用现代俚语、技术术语
- ✅ SQL schema 变更必须同步到 `docs/CHANGELOG.md`
- ✅ 每次完成 tick / intervene 后 `git commit`，commit message 用翁法罗斯历法格式：`光历4931年自由之月第87日 - tick` 或 `Era 001 末 - 黑潮覆顶`
- ✅ 遇到 lore 不确定的情况，**先查 @docs/design_v2.md，再做决策**——不要凭模糊印象推断

## 引用入口

- **详细设计**：@docs/design_v2.md
- **世界基底**：@lore/世界基底.md
- **十二泰坦**：@lore/十二泰坦.md
- **角色档案目录**：@lore/黄金裔档案/
- **双层循环机制**：@lore/双层循环机制.md
- **美学风格指南**：@lore/美学风格指南.md（narrator 必读）
- **agent 扮演规则**：@.claude/rules/agent-roleplay.md
- **narrator 风格**：@.claude/rules/narrator-style.md
- **介入协议**：@.claude/rules/intervention-protocol.md
- **SQL 规范**：@.claude/rules/sqlite-conventions.md
- **当前 Era 编年史**：@eternal/chronicler_log.md（运行后才生成）

## 项目目标提醒

最终产物是 `eternal/chronicler_log.md` + 各 Era 的 `chronicle.md`——一部由 AI 自动撰写、跨多个轮回演化的悲剧史诗。代码与 SQLite 是手段，编年史才是目的。

> *光历 4931 年，神礼观众接续了它的笔。*

---

## 📚 ai-playbook 集成（v3.6.2，2026-05-06 接入）

本项目接入了 ai-playbook 框架，**未覆盖任何现有定制**。新增内容：

- **20 个 `/cto-*` 命令**（`.claude/commands/`）— 项目卫生 / Spec-Driven / 跨模型 review 等元工具
- **4 个 sub-agents**（`.claude/agents/`）— harness-auditor / vibe-checker / eval-runner / reliability-auditor
- **codex-bridge skill** — 用 gpt-5.5 跨模型审视叙事一致性（每次 commit `output/ eras/ characters/` 自动触发）
- **`docs/ai-cto/`** 项目记忆系统（CONSTITUTION 叙事映射 + STATUS）
- **`scripts/{business,forbidden}-paths.txt`** — 路径守卫 SSOT

### 与原模拟器工作流的关系

- 5 个 narrative skills（`/tick` `/narrate` `/intervene` `/era-status` `/era-end`）**保持不变** — 它们是模拟器的核心 slash commands
- 4 个 narrative rules（`agent-roleplay` `intervention-protocol` `narrator-style` `sqlite-conventions`）**保持不变**
- 来古士工作流不受影响 — `/cto-*` 命令是元层工具，需要时才调用

### 关闭跨模型 review

如不希望每次 tick 触发 codex review（节省配额），编辑 `scripts/business-paths.txt`，注释掉所有路径即可。

详见 `docs/ai-cto/CONSTITUTION.md`（叙事场景特殊规则）和 `docs/ai-cto/STATUS.md`。

---

<!-- AI-PLAYBOOK-LINK:START — 由 /cto-link 自动维护，勿手改 -->
<!-- 本机已发现路径：C:/projects/ai-playbook/playbook/handbook.md -->
<!-- 检测时间：2026-05-11 22:20 | 平台：Windows | 主机：DESKTOP-Q7F0RIN -->
<!-- AI-PLAYBOOK-LINK:END -->

## 📖 完整手册（fallback 模式）

本项目使用 ai-playbook 仓库作为完整手册源，未在本仓库内复制全文。

| 资源 | 路径 |
|---|---|
| **handbook** | `C:/projects/ai-playbook/playbook/handbook.md`（§1-§48 全部 ~3986 行） |
| **模板** | `C:/projects/ai-playbook/templates/CLAUDE.md` |
| **签名校验** | handbook.md 首行须含 `# CTO-PLAYBOOK` ✅ |

### 关键章节速查

| § | 主题 | 项目映射 |
|---|---|---|
| §1.2 / §5 / §14 | 模型路由（Opus/Sonnet/Haiku）| narrator→Opus / agent decision→Sonnet / DB ops→Haiku |
| §2 / §8 / §10 | 第零轮启动 | docs/ai-cto/VISION.md / TECH-VISION.md / AUDIT |
| §17 | 仓库内记忆持久化 | docs/ai-cto/ |
| §29.8 | 跨机器路径自适应 | 本 LINK 区段 + .claude/settings.local.json |
| §33 | Vibe Coding 红线 | scripts/forbidden-paths.txt + UserPromptSubmit hook |
| §34 | Harness 八条原则 | .claude/agents/harness-auditor.md |
| §35 | EDD（铁律 #12 无 eval 不进 main）| evals/golden-trajectories/ |
| §43 | ARE 可靠性 | TECH-VISION.md §SLO 草案 |
| §48 | 跨模型 review | .claude/skills/codex-bridge + Stop hook |

### 跨机器协作

换机器 / 路径变化时，运行 `/cto-link` 自动重新探测。
路径缓存写在 `.claude/settings.local.json`（gitignored，每台机器独立）。
