# STATUS — Amphoreus AI 世界模拟器

最后更新：2026-05-06 — /cto-start 第二次重跑（增量产出 4 件套 + 第一轮任务清单）
首次更新：2026-05-06 — 接入 ai-playbook v3.6.2（非破坏性合并装）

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

## 第零轮重跑产物（2026-05-06 第二次）

| 文件 | 用途 | 行数 |
|---|---|---|
| [VISION.md](VISION.md) | 产品愿景理解 + 成功定义（手册 §2） | ~115 |
| [TECH-VISION.md](TECH-VISION.md) | 技术愿景 + 架构演进路线图（手册 §8 §14 §43） | ~165 |
| [AUDIT-2026-05-06.md](AUDIT-2026-05-06.md) | 八维深度审核报告 + Health Score 6.0/10（手册 §10.5 §33 §34） | ~230 |
| [COMPETITORS.md](COMPETITORS.md) | 5 个竞品对照 + 5 个借鉴 + 5 个警告（手册 §10.6 §12） | ~125 |
| [CONFIG-DIFF.md](CONFIG-DIFF.md) | 现有 CLAUDE.md / AGENTS.md vs 手册模板 diff（用户审视后手动 merge） | ~110 |

**Health Score 基线**：6.0 / 10（参见 [AUDIT-2026-05-06.md §总评](AUDIT-2026-05-06.md)）。
**Harness 健康度**：7/8 = 87.5%（仅 Eval 维度未达标）。
**最大短板**：⑤ 测试维度 3/10（零 eval / 零 golden trajectory）— 触发铁律 #12 红线。

### 1:1 复刻验证（2026-05-06 第三波）

| 文件 | 用途 | 行数 |
|---|---|---|
| [LORE-COVERAGE-REPORT.md](LORE-COVERAGE-REPORT.md) | 4 wave 外部交叉验证（BWIKI/Fandom/萌娘/百度）+ 覆盖矩阵 + 9 段 canonical 原文 | ~510 |
| [CORRECTIONS-PROPOSAL.md](CORRECTIONS-PROPOSAL.md) | 22 项 P1/P2 修正提案（按"修哪文件 / 走哪流程"分组）| ~310 |

**lore 一致度**：🟢 **97.5%**（4 agent 加权：泰坦 99.2% / 黄金裔 95.2% / 城邦机制 98% / 时间线章节 97%）
**P0 错误**：🟢 **0**（无原则性 canonical 冲突）
**P1 缺漏**：🟠 **22 条**（多为"前世名 / 罗马化标准 / 状态分类表"等记录补充，不阻塞 narrator 当下扮演）
**关键数学验证**：✅ 33,550,336 = 2¹² × (2¹³-1) 第 5 完美数 / 历法 336 日/年 / 1061 年/轮回
**3.4 章节**：🟢 项目无（**官方真无 3.4**，正确判断非漏列）
**新发现**：souls 表已加 PhiLia093（seed 档昔涟 / 德谬歌）— 三档分布完整 1/1/3

---

## 第一轮任务清单（按优先级）

### 🔴 P0 — 本周内（产品愿景核心机制）

- [ ] **T1: Era 切换端到端跑通**
  - 验收：era_001 → era_002 spawn 成功，4 角色 memory_carryover 按 persistence_mode 正确分流
  - 涉及文件：[.claude/skills/era-end/SKILL.md](../../.claude/skills/era-end/SKILL.md) / [scripts/init_db.py](../../scripts/init_db.py) / [eternal/](../../eternal/)
  - 估时：2-3 tick + 1 次端到端测试
  - 模型：Sonnet（实现） + Opus（架构 review）

- [ ] **T2: 写 2 条 eval（解锁铁律 #12）**
  - eval-1：narrator 风格 — era_001 跑 7 tick 后 chronicle.md 必含 anaphora ≥ 1 / 呼语句 ≥ 1 / 命运式句法 ≥ 1
  - eval-2：跨 Era 记忆分流 — era_002 spawn 后 NeiKos496.persistence_mode='full'，Kalos618='wiped' 或 'seed'
  - 验收：`/cto-eval run` 通过；CI gate 加入
  - 涉及：`evals/golden-trajectories/` 新建目录 + 2 个 yaml
  - 估时：1 个 tick
  - 模型：Sonnet

- [ ] **T3: era_001 连续推进至 ≥ 50 tick**
  - 验收：跑出至少 7 卷 chronicle.md（每 7 tick 一卷）
  - 涉及：`/tick` × 50
  - 估时：50 tick × 1-2 min/tick ≈ 1-2 hr
  - 模型：tick → Sonnet；narrate → Opus

### 🟠 P1 — 两周内（产品差异化护城河）

- [ ] **T4: 充实 4 角色 persona + memory**
  - 验收：HapLotes405 / SkeMma720 / NeiKos496 三人达到 [Kalos618](../../characters/Kalos618/persona.md) 的丰满度（性格底色 ≥ 5 句 + 关系网刻画完整）
  - 模型：Sonnet
  - 估时：1 tick

- [ ] **T5: business-paths.txt 决策（codex vs Claude 中文 review 对照）**
  - 实验：选定 1 卷 chronicle.md，分别让 Claude 和 codex (gpt-5.5) 按 narrator-style §十打分
  - 决策：如 codex 中文质量 ≥ Claude → 维持 business-paths 启用 / 否则 → 收窄到 `output/编年史卷/*.md` 触发
  - 涉及：[scripts/business-paths.txt](../../scripts/business-paths.txt) + 1 次手动 codex 调用
  - 估时：30 min
  - 模型：Claude Opus + codex gpt-5.5

- [ ] **T6: site/ 自动化更新**
  - 验收：era-end skill 末尾自动 `python scripts/build_site_data.py`
  - 涉及：[.claude/skills/era-end/SKILL.md](../../.claude/skills/era-end/SKILL.md) / [scripts/build_site_data.py](../../scripts/build_site_data.py)
  - 估时：1 个 tick
  - 模型：Haiku（脚本调度）

- [ ] **T7: intervene 越权运行时检查**
  - 验收：实现 [.claude/rules/intervention-protocol.md](../../.claude/rules/intervention-protocol.md) §默认拒绝清单 中 4 条 — 在 intervene skill 内嵌 check
  - 模型：Sonnet
  - 估时：1 tick

### 🟡 P2 — 本月内（工程基础）

- [ ] **T8: 运行 `/cto-link` 关联 ai-playbook 仓库**
  - CLAUDE.md 加 LINK 区段，便于离线 / 跨机器场景
- [ ] **T9: prophecies 表数据录入** — 4 角色各 1 条神谕
- [ ] **T10: 加 `.gitattributes`** — 标准化 LF 行尾，消除 CRLF 警告
- [ ] **T11: scripts/check_env.sh** — 验证 sqlite3 / python / codex 可用性

---

## 假设清单（待验证 / 已验证）

- ⚠️ codex 对中文叙事的 review 质量未知 → **T5 验证中**
- ⚠️ `business-paths.txt` 配额烧速 → **T5 决策**
- ⚠️ 现有 narrative skills 与 cto-* commands 兼容性 → ✅ **已验证**（hooks 全套加载、SessionStart 正确触发、cto 输出风格生效）
- ⚠️ Era 切换端到端机制 → ✅ **已验证**（T1 完成，002 = 11/11 PASS，commit 44f89e2）
- ⚠️ Narrator 风格在跨卷场景下的稳定性 → **T3 验证中**（已写卷_001，T3 跑 era_002 7 tick 后 eval-001 解锁）
- ⚠️ Lore 与官方 canonical 一致性 → ✅ **已验证 97.5%**（LORE-COVERAGE-REPORT.md，P0=0）

## 红线提示

参见 [CONSTITUTION.md](CONSTITUTION.md)：
- 不动 `lore/`（CANON）
- 不写 LLM 调用 Python 代码
- narrator/agent 不出戏

## 历史记录

- **2026-05-06 第一次**：接入 ai-playbook v3.6.2（commit `c41cad8` / `2834baa`）
- **2026-05-06 第二次**：/cto-start 重跑，产出 4 件套 + 第一轮任务（commit `650cdb5` 基线）
- **2026-05-06 第三次**：T1 + T2 双里程碑（commit `44f89e2`）— Era 001 黑潮覆顶 / Era 002 黎明 / eval-002 11/11 PASS / 加 PhiLia093 seed soul / amphoreus CANON hook
- **2026-05-06 第四次**：1:1 复刻验证（待 commit）— LORE-COVERAGE-REPORT.md 97.5% 一致 / 22 项 P1 / P0=0 / 推进决策 = 直接进 T3
[2026-05-06T00:45:32+09:00] sub-agent finished
[2026-05-06T01:06:08+09:00] sub-agent finished
[2026-05-06T01:17:58+09:00] sub-agent finished
[2026-05-06T01:19:21+09:00] sub-agent finished
[2026-05-06T01:32:36+09:00] sub-agent finished
[2026-05-06T20:55:45+09:00] sub-agent finished
[2026-05-06T20:56:26+09:00] sub-agent finished
[2026-05-06T20:56:46+09:00] sub-agent finished
[2026-05-06T20:57:12+09:00] sub-agent finished
[2026-05-06T21:34:12+09:00] sub-agent finished
[2026-05-06T21:36:40+09:00] sub-agent finished
[2026-05-06T22:09:51+09:00] sub-agent finished
[2026-05-06T22:29:30+09:00] sub-agent finished
[2026-05-06T22:37:02+09:00] sub-agent finished
[2026-05-11T22:21:14+09:00] sub-agent finished
[2026-05-11T22:21:57+09:00] sub-agent finished
[2026-05-11T22:25:49+09:00] sub-agent finished
[2026-05-11T22:25:49+09:00] sub-agent finished
[2026-05-11T22:48:33+09:00] sub-agent finished
[2026-05-11T22:52:15+09:00] sub-agent finished
[2026-05-11T22:52:24+09:00] sub-agent finished
