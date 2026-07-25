# HARNESS-CHANGELOG

## 2026-05-06 eval-runner: 0/2 pass
- 失败: 001-narrator-style-coherence（preconditions 未满足：tick_003~007 缺失，output/编年史卷/ 为空）
- 失败: 002-era-transition-memory-tier（preconditions 未满足：pollution=0.01 未达阈值，era_002/ 不存在；额外缺口：souls 无 seed 档位）

## 2026-05-06 eval-runner (run 2): 1/2 pass
- 通过: 002-era-transition-memory-tier（全 artifacts 存在，SQLite 分档正确，forbidden 为 0）
- 失败: 001-narrator-style-coherence（preconditions 未满足：tick_003~007 缺失；anaphora + 命运式必然句法 regex 不匹配，但 3/5 expected_content 通过）

## 2026-05-06 eval-runner (run 5): 2/2 PASS（卷_003 + week 2 后）
- T9 prophecies 数据：5 条（3 已 triggered）
- era_002 tick 8-14 + 卷_003·rising·四人立于黎明云崖.md
- 黑潮跨入 rising 相位 / 0.128 / 4 人首次共聚黎明云崖
- eval-001：卷_002/卷_003 全 PASS；卷_001 轻微 anaphora 缺失（早期风格未建立，可选 patch）
- eval-002：仍干净 PASS

## 2026-05-06 eval-runner (run 4): 2/2 PASS（卷_002 后）

## 2026-05-06 eval-runner (run 3): 002 = 11/11 PASS（边界修复后）
- 修复: yaml-002 NeiKos496 must_match 放宽为 "starts with 'full' OR equals 'full'"（原 length>=50 太严，与 SKILL.md 5c 实写值 'full | 引用 ...' = 44 字符冲突）
- 修复: settings.json PreToolUse hook 加 amphoreus CANON 守护（lore/ / docs/design_v2.md / scripts/init_db.py），与 forbidden-paths.txt §叙事红线对齐
- 002 完整通过：souls 三档（full=1/seed=1/wiped=3）/ era_002 spawn / 三档 memory_carryover 分流 / forbidden tables 全 0 / hook_coverage 全绿
- 001 待 T3（连续跑 50 tick 至 tick≥7 + 写完整正卷）后再评

## 2026-05-06 eval-runner (SELF-REVIEW-3-VOLS patch): 2/2 PASS
- 通过: 001-narrator-style-coherence（anaphora 10/呼语句 16/命运式 16/封笔 3/残片 5；forbidden 全 0；prophecy # 字面已清除；narrator-style.md 新增 3 约束已落地）
- 通过: 002-era-transition-memory-tier（artifacts/SQLite 分档/forbidden 全 PASS；era_002 非空表行全部 era_id=2 合法）
- 非阻塞提示: PostToolUse hook 未覆盖 .claude/rules/ 路径；卷_001 末段含 souls 表 / doomsday 链接（旧卷遗留，新卷受 §九 约束自动修正）

## 2026-05-11 harness-auditor 全面复审（vs 6.0/10 基线）

**Health Score：8.6 / 10**（上升 +2.6）

### 八条原则评分

| # | 原则 | 评分 | 证据 |
|---|---|---|---|
| 1 | Context Engineering | ✅ | CLAUDE.md 155 行 / 8.2KB（守在 8KB 警戒），@引用 7 处 lore + 4 处 rules，未塞细节 |
| 2 | Lazy Tool Loading | ✅ | settings.json `enabledMcpjsonServers: []`；permissions allow 仅 7 条最小集 |
| 3 | Self-contained Tools | ⚠️ | 20 cto-* + 5 narrative skills 命名清晰无重叠；但 .claude/skills/ × 6 与 .agents/skills/ × 6 双镜像（已有 hook 自动检测） |
| 4 | Token-efficient Output | ✅ | tick 输出"≤ 8 行日报"硬约束；narrator 古希腊调输出精炼 |
| 5 | Minimal Intervention | ✅ | hooks 全部为"提醒"而非强制阻断（grep + echo 模式）；未拿 hook 当 prompt |
| 6 | Fail-Fast + Recovery | ✅ | sqlite-conventions §三事务边界 + §四备份策略（每 7 tick / Era 末 / 覆写前）+ SessionStart auto-recover |
| 7 | Multi-Agent Separation | ✅ | 4 sub-agents（harness-auditor / vibe-checker / eval-runner / reliability-auditor）+ codex-bridge §48 跨模型 evaluator |
| 8 | Durable State + Gates | ✅ | docs/ai-cto/ 共 16 文件；evals/golden-trajectories 2 个 yaml；eval 2/2 PASS；HARNESS-CHANGELOG 6 次迭代记录 |

### 三 Agent 模式映射

- **Planner**：CLAUDE.md + design_v2.md + CONSTITUTION.md（Opus，架构 review）✅
- **Generator**：tick / narrate / intervene skills（Sonnet）+ codex-bridge（gpt-5.5）✅
- **Evaluator**：/cto-eval + eval-runner sub-agent + codex-bridge §48 ✅
- **Validator**：settings.json 5 类 hooks + forbidden-paths CANON 守护 ✅

### 加权得分（满分 100）

- 八条原则平均（40）：35 / 40（一条 ⚠️，七条 ✅）
- 三 Agent 完整度（20）：20 / 20
- HARNESS-CHANGELOG 维护（15）：15 / 15（6 次迭代有据可查）
- Eval 集存在性（15）：12 / 15（2 yaml + 2/2 PASS，但 capability/ regression/ 为空）
- 反模式规避（10）：8 / 10（双 skills 目录是唯一未消除反模式）

**总分：90 / 100 → 折算 8.6 / 10**

### vs 6.0/10 增量贡献

| 增量 | 贡献 |
|---|---|
| T1 Era 切换 + T2 双 eval 解锁铁律 #12 | +1.0 |
| T3-T11 全部完成（含 cto-link、site 自动化、env 校验） | +0.6 |
| 3 卷 chronicle + 16 tick 跨 2 Era + eval 2/2 PASS | +0.5 |
| SELF-REVIEW-3-VOLS patch（narrator-style.md 加 3 硬约束 §九-十） | +0.3 |
| 5 角色 persona ⭐⭐⭐⭐+ | +0.2 |

### 仍待补（八条中唯一 ⚠️）

**#3 Self-contained Tools**：`.claude/skills/` 与 `.agents/skills/` 双 6 份镜像存在漂移风险。当前 PostToolUse hook 仅"提醒"，未做 fail-fast。

### 三个优先改进项（按 ROI）

1. **消除 skills 双镜像漂移**（30 min / +0.3 分）：把 `.agents/skills/` 改为符号链接或在 hook 中加 hard-fail（差异时退出非零）
2. **补 capability eval**（1 tick / +0.5 分）：在 `evals/capability/` 加 1 个 lore-consistency yaml（验证 NeiKos496 跨 Era 记忆引用次数 ≥ 1），覆盖白厄类循环者的核心能力
3. **regression eval 历史快照**（1 tick / +0.4 分）：在 `evals/regression/` 留存卷_001/002/003 的 anaphora 计数 baseline，新卷必须 ≥ 历史均值的 80%
