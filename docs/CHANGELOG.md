# 翁法罗斯 AI 模拟器 · CHANGELOG

按光历日期记录。每次 schema 变更、skill 增改、规则变动都在此追加一行。

---

## 光历 4931 年自由之月第一日 · 项目开光（骨架就位）

> *如此事写就于光历 4931 年自由之月第一日，神礼观众于双耳壶之内见证。*

**初始骨架**（对应 Phase 1）：

- 项目目录骨架建立：`docs/` `lore/` `characters/` `eras/` `eternal/` `scripts/` `output/编年史卷/` `.claude/{rules,skills}/`
- 设计文档归位：`docs/design_v2.md`
- 规则文件 4 份：`.claude/rules/agent-roleplay.md` / `narrator-style.md` / `intervention-protocol.md` / `sqlite-conventions.md`
- lore 拆分：7 份基础文件 + 16 份角色档案（4 位 Phase 1 主角详尽，12 位辅角精炼）
- 脚本：`scripts/init_db.py`（9 张表 schema）+ `scripts/seed_phase1.py`（4 souls / 1 era / 4 incarnations / 12 titans）
- 角色 persona：`characters/{Kalos618,SkeMma720,HapLotes405,NeiKos496}/persona.md`
- Skills：`.claude/skills/{tick,intervene,narrate,era-status,era-end}/SKILL.md`

**Schema 状态**（version 1）：
- 9 张用户表：souls / incarnations / titans / coreflame_transfers / era_state / pollution_events / chronicler_entries / relationships / prophecies
- era_state 增字段：`intervene_points` (默认 3) / `overwrite_used` (默认 0)——为来古士 5 档介入预留
- titans 增字段：`successor_signal`——记录 lore 预定继承者（参考用，可 NULL）
- 8 个查询索引

**Phase 1 范围**：
- 启用域：浪漫（阿格莱雅）+ 理性（那刻夏）+ 通途（缇宝）+ 负世（白厄·循环者）
- 启用城邦：奥赫玛（含黎明云崖 / 半神议院 / 大理石浴场 / 阿格莱雅之屋 4 子地点）
- 不启用：火种试炼 / 焚火之人路径 / 多城邦 / 战斗系统 / 完整 12 半神

**未来计划**：
- Phase 2：+ 万敌 / 遐蝶 / 海瑟音 + 焚火之人 + 悬锋城 / 斯缇科西亚
- Phase 3：完整 12 半神 + 7 城邦 + 火种试炼 + 预言系统
- Phase 4：+ 昔涟（不在 souls 表的存在）+ 永劫数学 + 最终决战
