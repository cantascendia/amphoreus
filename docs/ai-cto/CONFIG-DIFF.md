# 配置文件 Diff — 现有 vs 手册推荐

> 创建：2026-05-06（/cto-start 第二次重跑 Step 5）
> 用途：让用户审视 [CLAUDE.md](../../CLAUDE.md) / [AGENTS.md](../../AGENTS.md) 与手册模板的差异，**决定是否手动 merge**。本文档不直接覆盖配置。

---

## 🔴 P0 — Critical 问题（必须立即修复）

### 1. AGENTS.md 路径引用全部指向不存在的 `.Codex/` 目录

**问题**：[AGENTS.md](../../AGENTS.md) 中 13 处路径引用使用 `.Codex/skills/` `.Codex/rules/` 前缀（首字母大写），但项目实际目录是：
- ✅ 存在：`.agents/skills/`（ai-playbook 标准）
- ✅ 存在：`.claude/rules/`（Claude Code 标准）
- ❌ 不存在：`.Codex/`（无大写也无小写 `.codex/`）

**位置**（行号）：

| 行 | 现有内容 | 应改为 |
|---|---|---|
| 16 | `@.Codex/rules/intervention-protocol.md` | `@.agents/rules/intervention-protocol.md`（如有） 或 `@.claude/rules/intervention-protocol.md` |
| 20 | `.Codex/skills/` | `.agents/skills/` |
| 37-38 | `.Codex/skills/` `.Codex/rules/` | `.agents/skills/` `.agents/rules/` |
| 60 | `@.Codex/rules/agent-roleplay.md` | 同上 |
| 66 | `@.Codex/rules/narrator-style.md` | 同上 |
| 85-88 | 4 处 `@.Codex/rules/...` | 同上 |

**影响**：Codex CLI 调用时所有 @-import 全部失败，AGENTS.md 上下文加载为空，Codex 完全脱离项目知识。

**修复建议**：

a) **快速方案**：把 `.Codex/` 全部 sed 替换为 `.agents/`（需先确认 `.agents/rules/` 是否存在；当前不存在，需 cp .claude/rules/* .agents/rules/）
b) **干净方案**：让 AGENTS.md 引用 `.claude/rules/`（Claude Code 标准），统一双 platform 共用规则源

🟠 **决策点**：用户选 a 还是 b。建议 **b** — rules 不需要双位置镜像（skills 才需要）。

---

## 🟠 P1 — Major（建议补充）

### 2. CLAUDE.md 缺少 LINK 区段（手册 §29.8 fallback 模式）

**现状**：[CLAUDE.md](../../CLAUDE.md) 直接内嵌项目规则，未链接 ai-playbook 主仓库。
**手册推荐**：跨机器迁移项目时，CLAUDE.md 应有 `## 📚 完整手册` 区段，含 LINK URL（如 `file:///c/projects/ai-playbook/playbook/handbook.md`）+ 关键章节速查表。
**修复**：跑 `/cto-link`（手册 §29.8）— 命令会自动探测路径并更新 CLAUDE.md。
**优先级**：P1（不阻塞功能，仅影响跨机器协作）。

### 3. AGENTS.md 与 CLAUDE.md 内容 95% 重复

**现状**：两文件 1-95 行几乎一样。
**手册推荐**（§6 配置文件职责边界）：
- CLAUDE.md = Claude Code 主体使用，含 CTO 角色 + 决策框架
- AGENTS.md = Codex CLI 使用，含项目规则 + 构建/测试 + 委派指令

**修复建议**：让 AGENTS.md 仅保留 Codex 特定的内容（"你被委派来做 X 任务"风格），去掉 CTO 角色定义。
**优先级**：P1（当前不阻塞，因为没有委派 Codex 的复杂场景）。

### 4. `.gitattributes` 缺失

**症状**：本次 `git add -A` 触发 38 个 CRLF 警告（详见 baseline commit 输出）。
**修复**：新建 `.gitattributes`：
```
* text=auto eol=lf
*.bat text eol=crlf
*.ps1 text eol=crlf
*.sh text eol=lf
```
**优先级**：P1（不阻塞但污染 git diff）。

---

## 🟡 P2 — Minor（可选补充）

### 5. CLAUDE.md 未明示 Output Style

**现状**：`.claude/output-styles/cto.md` 已存在，[settings.json](../../.claude/settings.json) 已设 `"outputStyle": "cto"`。CLAUDE.md 没单独说明。
**建议**：在 CLAUDE.md 顶部加一句"本项目默认输出风格 = cto（中文 + 简洁 + emoji 决策点）"。

### 6. CHANGELOG.md schema 变更追溯

**现状**：[docs/CHANGELOG.md](../../docs/CHANGELOG.md) 存在但未读全文。
**建议**：跑一次 `/cto-audit` 验证 init_db.py 历次改动是否同步到 CHANGELOG。

### 7. GEMINI.md 不存在

**手册推荐**（§10.8）：如委派 Antigravity / Gemini，需要 GEMINI.md。
**当前判断**：本项目无委派 Antigravity 计划，**不需要**。Phase 2-3 如引入 UI 设计或浏览器验证再补。

---

## 🟢 OK — 已对齐手册的部分

| 项 | 状态 |
|---|---|
| **CLAUDE.md 角色定义**（CTO + Tech Lead）| ✅ |
| **核心机制描述**（双层循环 / 三档记忆 / 黑潮 / 5 档介入）| ✅ |
| **铁律映射**（手册 14 条已映射到叙事场景，见 [CONSTITUTION.md](CONSTITUTION.md)）| ✅ |
| **路径守卫**（business-paths / forbidden-paths）| ✅ |
| **Hooks 全套**（SessionStart / UserPromptSubmit / PreToolUse / PostToolUse）| ✅ |
| **Slash commands**（6 narrative + 20 cto-*）| ✅ |
| **Sub-agents**（4 个 — harness-auditor / vibe-checker / eval-runner / reliability-auditor）| ✅ |
| **Output Style**（cto）| ✅ |
| **Statusline**（自定义脚本）| ✅ |
| **Constitution 协议**（手册 §37 — CLAUDE.md 与 CONSTITUTION.md 分离）| ✅ |

---

## 🎯 用户决策清单

按优先级，请用户审视并决定：

| # | 决策点 | 选项 | 推荐 |
|---|---|---|---|
| 1 | AGENTS.md 路径引用如何修复？ | a) `.Codex/` → `.agents/` 全替换 / b) 改用 `.claude/rules/` | **b** |
| 2 | 是否跑 `/cto-link`？ | 是 / 否 | 是（P1） |
| 3 | AGENTS.md 是否瘦身？ | 是 / 维持现状 | 否（当前没委派场景） |
| 4 | 是否加 .gitattributes？ | 是 / 否 | 是（P1） |
| 5 | 是否生成 GEMINI.md？ | 是 / 否 | 否（不需要） |

---

## 📝 不动清单（CONSTITUTION 红线保护）

以下文件本次重跑**已确认不修改**，与现有 [CONSTITUTION.md](CONSTITUTION.md) §红线一致：

- ❌ [lore/](../../lore/) — CANON 不动
- ❌ [docs/design_v2.md](../design_v2.md) — 世界设定圣经
- ❌ [scripts/init_db.py](../../scripts/init_db.py) — schema 唯一源
- ❌ [.claude/rules/agent-roleplay.md](../../.claude/rules/agent-roleplay.md) — 改动需 eval（铁律 #12）
- ❌ [.claude/rules/narrator-style.md](../../.claude/rules/narrator-style.md) — 同上
- ❌ [.claude/rules/intervention-protocol.md](../../.claude/rules/intervention-protocol.md) — 同上
- ❌ [.claude/rules/sqlite-conventions.md](../../.claude/rules/sqlite-conventions.md) — 同上

---

> *光历 4931 年自由之月第三日，神礼观众于元层留此 diff，待来日决断。*
