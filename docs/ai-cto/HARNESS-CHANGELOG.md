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
