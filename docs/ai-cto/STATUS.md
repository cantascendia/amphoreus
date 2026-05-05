# STATUS — Amphoreus AI 世界模拟器

最后更新：2026-05-06 — 首次接入 ai-playbook v3.6.2（非破坏性合并装）

## 一句话状态

**翁法罗斯 AI 世界模拟器** — 已存在的叙事/世界模拟项目。本次接入 ai-playbook 铁律 + commands + agents + codex-bridge，**所有现有定制（CLAUDE.md / AGENTS.md / 4 narrative rules / 5 simulator skills）完整保留**。从此刻起，`output/` 和 `eras/` 的每次 commit 会被 §48 跨模型 review 自动校核叙事一致性。

## 项目类型

✅ **narrative simulation**（叙事/worldbuilding，非 dev project）
- 输出形态：AI 自动生成的小说式编年史
- 主语言：中文
- 技术栈：Claude Code 主体 + SQLite + Python 套壳
- Era 机制：双层循环（Era + daily tick），三档记忆，黑潮倒计时

## 已部署（本次接入 ai-playbook v3.6.2）

### 保留（未触碰）
- ✅ `CLAUDE.md`（项目原版，5.2 KB）
- ✅ `AGENTS.md`（项目原版，5.2 KB）
- ✅ `.claude/rules/` × 4（agent-roleplay / intervention-protocol / narrator-style / sqlite-conventions）
- ✅ `.claude/skills/` × 5（era-end / era-status / intervene / narrate / tick — 模拟器 slash commands）
- ✅ `.agents/skills/` × 5（同上，跨平台镜像）
- ✅ `.claude/settings.local.json`（Python 权限，2 行 allow）
- ✅ 所有叙事产物：`characters/` `eras/` `eternal/` `lore/` `output/`
- ✅ Python 脚本：`scripts/init_db.py` `scripts/seed_phase1.py`

### 新增
- ✅ `.claude/commands/` × 20 cto-* 命令（除 cto-init，本项目已初始化）
- ✅ `.claude/agents/` × 4（harness-auditor / vibe-checker / eval-runner / reliability-auditor）
- ✅ `.claude/skills/codex-bridge`（叙事 §48 跨模型 review）
- ✅ `.agents/skills/codex-bridge`（同上镜像）
- ✅ `.claude/output-styles/cto.md`
- ✅ `.claude/statusline.sh`
- ✅ `.claude/agent-logs/.gitkeep`
- ✅ `.claude/settings.json`（hooks 全套 — SessionStart auto-recover / Stop 异步 codex-bridge）
- ✅ `scripts/business-paths.txt`（叙事产物路径：output/ eras/ characters/）
- ✅ `scripts/forbidden-paths.txt`（CANON 保护：lore/ design_v2.md init_db.py）
- ✅ `docs/ai-cto/CONSTITUTION.md`（叙事场景特殊规则 + ai-playbook 铁律映射）
- ✅ `docs/ai-cto/STATUS.md`（本文件）
- ✅ `.gitignore` 追加 ai-playbook 段

## 跨模型 review 工作流（叙事项目特殊版）

每次 commit 触及 `output/ eras/ characters/`：
1. Stop hook 异步调 `bash .agents/skills/codex-bridge/run.sh HEAD`
2. codex CLI 0.125 用 gpt-5.5 跑八维评审（重点：narrator 风格 / 角色一致性 / 时间线 / 黑潮机制）
3. 结果追加到 `docs/ai-cto/REVIEW-QUEUE.md`
4. 下次 SessionStart hook 自动加载给主 agent

**不需要 codex 时**：清空 `scripts/business-paths.txt` 即可，保留通用安全护栏（forbidden-paths）。

## 待办

### P0（接入后立刻做）
- [ ] 跑一次 `/tick` 验证 settings.json hooks 不冲突
- [ ] 跑 `/cto-harness-audit` 看叙事项目场景下 health score（基线）
- [ ] 决定 `business-paths.txt` 是否启用（每次 tick → codex 校核可能配额吃紧）

### P1（试跑一周后评估）
- [ ] 如 codex review 发现真实叙事不一致 → 文档化并改 `narrator-style.md`
- [ ] 如配额吃紧 → 改为周末批量 review 模式（注释掉 Stop hook codex 触发）
- [ ] 写 1-2 条 eval（叙事项目的 "golden trajectory"：例如某 Era 终末必须包含黑潮溢出描写）

### P2
- [ ] 探索 §44 trajectory replay 是否对 Era 推演有用（重放某 Era 的 tick 序列）
- [ ] 探索是否把 narrator/agent 角色档案做成 ai-playbook sub-agent 形式

## 假设清单（待验证）

- ⚠️ codex 对中文叙事的 review 质量未知（gpt-5.5 中文能力 vs Claude Opus 4.6 中文能力）
- ⚠️ `business-paths.txt` 包含 `output/` 可能导致每次 tick 都触发 review，烧 codex 配额
- ⚠️ 现有 `.claude/skills/` 5 个 narrative skills 与新增 `cto-*` commands 之间无冲突（待实测）

## 红线提示

参见 `docs/ai-cto/CONSTITUTION.md`：
- 不动 `lore/`（CANON）
- 不写 LLM 调用 Python 代码
- narrator/agent 不出戏
[2026-05-06T00:45:32+09:00] sub-agent finished
