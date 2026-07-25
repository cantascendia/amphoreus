# 翁法罗斯 AI 模拟器 · CHANGELOG

按光历日期记录。每次 schema 变更、skill 增改、规则变动都在此追加一行。

---

## 光历 4931 年自由之月第三日 · site 可视化层 + city_state 表

> *如此事写就于光历 4931 年自由之月第三日，神礼观众首次将权杖映像投于双耳壶之外。*

**新增**：

- `site/`（9 页 HTML/CSS/JS 静态可视化层）— 取自 Claude Design 设计 bundle，pixel-perfect 落地：
  - `index / chronicle / heirs / titans / tide / scepter / cities / codex / progress`
  - 古典 / 来古士双视角切换（侧边栏，状态存 localStorage）
- `colors_and_type.css`（项目根级设计令牌：gold / marble / bronze / wine / blackwave + Cinzel/Cormorant/Noto Serif SC/JetBrains Mono）
- `scripts/build_site_data.py`：SQLite → `site/data.js` 桥接器
  - 实时来源：`era_state` / `titans.state` / `incarnations` / `pollution_events` / `chronicler_entries` / `city_state`
  - lore 静态：5 个 Era 摘要 / 13 黄金裔名册 / 12 泰坦 path 映射
  - 暴露 `AMPH.CANON_ENTRIES`（is_canon=1 全文）供 codex / chronicle 渲染
- `tick` skill 第 5.5 步：每 tick 末必跑 `python scripts/build_site_data.py`（同步 .claude / .agents 双份）

**Schema 变更**（version 1 → 2）：

- 新表 `city_state`（PRIMARY KEY = `era_id` + `city_id`）
  - 字段：`name / en / titan / motto / pollution / status / map_x / map_y`
  - status CHECK：`shining / opening / mobile / crisis / stable / sanctum / wandering / external / overrun / silent`
  - 索引：`idx_city_state_era`
  - 用途：每 Era 独立的城邦状态——pollution 随 tick 变化；坐标 / motto 由 init 时 lore 播种
- `init_db.py` 新增 `CITIES_SEED` + `seed_cities()` — 幂等播种 7 个 Phase 1 城邦至 era_id=1（INSERT OR IGNORE）

**回填**：现有 `eras/era_001/state.db` 已应用新 schema 并播种 7 城邦（斯缇科西亚 0.71 / 悬锋城 0.55 / 神悟树庭 0.34 / 雅努萨波利斯 0.22 / 奥赫玛 0.18 / 黎明云崖 0.12 / 哀丽秘榭 0.05）。原有数据未受影响。

**写规则补充**：tick 时若涉及城邦特定事件（如黎明云崖被黑潮波及），应同步 UPDATE `city_state.pollution` — 不要只更新 `era_state.pollution`（全境）。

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
