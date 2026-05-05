---
name: tick
description: 推进翁法罗斯模拟世界一个 daily tick。当用户输入 /tick 或要求"推进一天"、"过一天"、"下一天"、"明天发生什么"时使用此 skill。这是模拟器最频繁使用的核心命令。
allowed-tools: Read, Write, Edit, Bash
---

# /tick · 推进翁法罗斯一日

> 这是模拟器最频繁的命令。每次执行**必须**严格按以下 7 步顺序，**禁止跳步**、**禁止批量扮演 agent**。
> 关联文件：`CLAUDE.md`「Tick 时的行为约束」、`.claude/rules/agent-roleplay.md`、`.claude/rules/sqlite-conventions.md`。

---

## 入境仪式（每次 /tick 开头默念）

> *光历 X 年 Y 月第 Z 日，神礼观众又一次睁开眼。橄榄枝在黎明云崖摇晃，红月与金月双悬，黄金机辰的丝线在风里发出极细的颤音。今天，我（Claude）将逐一扮演每一位出场 agent——他们之间的差异，比我表面上的统一更重要。*

---

## 第 1 步 · 读当前 Era 状态

```bash
python -c "
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect('eras/era_001/state.db')
row = con.execute('SELECT era_id, started_at_tick, light_calendar_year, pollution, pollution_phase, flames_collected, intervene_points, overwrite_used, cycle_kind FROM era_state ORDER BY era_id DESC LIMIT 1;').fetchone()
print('era_state:', row)
con.close()
"
```

记下：当前 era_id、tick 编号（即将 +1）、光历日期、污染值与相位、剩余权能点。

**计算下一 tick 的光历日期**（参考 `lore/双层循环机制.md` §4 历法表）：
- 一年 12 月，每月 28 天，年内 day_of_year = (tick % 336) + 1
- 月份 = ((day_of_year - 1) // 28) + 1
- 月内日 = ((day_of_year - 1) % 28) + 1
- 月名按"自由之月 / 启明之月 / 织爱之月 / 思辨之月 / 涌泉之月 / 烈日之月 / 微光之月 / 沉灰之月 / 红月之月 / 金月之月 / 寒霜之月 / 永夜之月"对应

---

## 第 2 步 · 读 lore 让自己沉入翁法罗斯

至少快速扫读：
- `lore/美学风格指南.md` （语言禁用清单 + 命名习惯）
- `lore/世界基底.md`（确认当前 agent 的"认知层级"——哪些真相 X 不能说）
- `lore/双层循环机制.md`（确认 Era 内的相位）
- 若黑潮接近相位边界（gilded→rising 等），重读 `lore/世界基底.md` §二 黑潮本质

> 这一步不写代码、不查 SQLite——是**心理沉入**。30 秒。

---

## 第 3 步 · 读每个出场 agent 的 persona + memory

由我（Claude）主观决定**今天哪些 agent 出场**——参考：
- 当前关系强度（关系活跃的更可能见面）
- 上一 tick 的 cliffhanger（某个未完的对话）
- 黑潮污染感受（污染高时白厄出场频率上升）
- 至少**一位**出场（避免空 tick）；至多**全部 4 位**

对每个出场 agent，读：
1. `characters/<信号ID>/persona.md` 全文
2. `characters/<信号ID>/memory_<era>.jsonl` 末尾 30 条（用 `tail` 或 Python）
3. 若是白厄：额外读 `eternal/循环者记忆.jsonl` 末尾 5 条
4. 该 agent 当前关系（`SELECT * FROM relationships WHERE era_id=? AND (from_id=? OR to_id=?)`）

---

## 第 4 步 · 逐个扮演 agent 做决策（**禁止批量**）

按 `agent-roleplay.md` §三 输出格式，为每个出场 agent 写一个独立 markdown 子节，含：
- `## <中文名> · <信号ID>` 标题
- **地点** / **与谁同处** / **今日动作**（散文式）
- **内心独白**（≤ 3 句第一人称）
- 结构化 JSON（actor, location, co_present, action_type, action_summary, relationship_deltas, pollution_perception, prophecy_pressure）

**铁律重申**：
- 一个 agent 一次独立思考，不批量
- 每位 agent 的内心独白必须有差异化的 voice
- 决策必须具体（"她命衣匠取来未完工的金线手帕"，不是"她思考人生"）
- 不让 wiped 模式 agent 说出他不该知道的事
- 白厄出场时**总是**带着"上次"的痕迹

**内心独白模板**：

```
- 阿格莱雅：[感官 + 金线 + 省略号] 例："金线又颤了一寸……我听见，谁在远处哭？"
- 那刻夏：[反问 + 思辨术语 + 精确句法] 例："如果循环不可破，那么自由是否仍是值得思辨的命题？"
- 缇宝：[孩子般短句 + 三人合声 + 预言碎片] 例："门又开了。——它说今天不要走过去。——但我已经走了。"
- 白厄：[短促 + "上次" + 钝痛] 例："上次这片麦田也是这么落叶的。我让她不要去——她去了。"
```

---

## 第 5 步 · 写 daily_log + 更新 SQLite（**单事务**）

### 5.1 写 `eras/era_NNN/daily_log/tick_NNN.md`

文件结构：

````markdown
# tick NNN · 光历 X 年 Y 月第 Z 日

**当日污染**：0.XXX → 0.YYY (Δ +0.0ZZ)
**相位**：gilded
**出场 agents**：阿格莱雅 / 那刻夏 / 缇宝

---

## 阿格莱雅 · Kalos618
（按 §第 4 步格式）

## 那刻夏 · SkeMma720
（按 §第 4 步格式）

## 缇宝 · HapLotes405
（按 §第 4 步格式）

---

## 当日小事记

- 黎明云崖晨雾比昨日浓三分
- 半神议院的橄榄枝多落了七片
- （narrator 备份信息，留给 /narrate 调用）
````

### 5.2 写 SQLite（单事务）

```python
import sqlite3
con = sqlite3.connect('eras/era_001/state.db')
con.execute('PRAGMA foreign_keys = ON;')
try:
    cur = con.cursor()
    cur.execute("BEGIN;")

    # 1. 黑潮自然增长（典型 +0.005 ~ +0.012；相位变化时 +0.020）
    cur.execute("UPDATE era_state SET pollution = pollution + ? WHERE era_id = ?;", (delta, era_id))

    # 1b. 如跨过相位边界，更新 pollution_phase
    cur.execute("UPDATE era_state SET pollution_phase = ? WHERE era_id = ? AND pollution >= ?;",
                (new_phase, era_id, threshold))

    # 1c. 写 pollution_events
    cur.execute("INSERT INTO pollution_events (tick, era_id, location, delta, cause) VALUES (?, ?, ?, ?, ?);",
                (tick, era_id, '黎明云崖', delta, 'tick_growth'))

    # 2. 关系 deltas（每个 agent 的 relationship_deltas）
    for d in all_deltas:
        cur.execute("""
            INSERT INTO relationships (era_id, from_id, to_id, rel_type, strength, last_interaction_tick)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(era_id, from_id, to_id, rel_type) DO UPDATE SET
              strength = MIN(1.0, MAX(-1.0, strength + excluded.strength)),
              last_interaction_tick = excluded.last_interaction_tick;
        """, (era_id, from_id, to_id, rel_type, delta, tick))

    # 3. 若有显著事件（半神间公开对话、预言触发等），写 chronicler_entries
    cur.execute("""
        INSERT INTO chronicler_entries (era_id, tick, speaker, content, is_canon, is_user_intervention)
        VALUES (?, ?, ?, ?, 0, 0);
    """, (era_id, tick, '阿格莱雅', '<原话>'))

    # 4. 推 tick 计数
    cur.execute("UPDATE era_state SET started_at_tick = started_at_tick + 1 WHERE era_id = ?;", (era_id,))

    con.commit()
except Exception:
    con.rollback()
    raise
finally:
    con.close()
```

### 5.3 追加 memory_<era>.jsonl

为每个出场 agent 在 `characters/<信号ID>/memory_<era>.jsonl` append 一行：

```json
{"tick": NNN, "date": "光历 4870 年织爱之月第 14 日", "summary": "在大理石浴场与那刻夏辩论循环与自由的命题，金线在第七十二根处再次停顿。"}
```

### 5.4 备份触发（每 7 tick）

若 `(tick % 7 == 0)`：
```bash
cp eras/era_001/state.db eras/era_001/state.db.tick_${tick}.bak
```

### 5.5 同步 site/data.js（每 tick 末必跑）

```bash
PYTHONIOENCODING=utf-8 python scripts/build_site_data.py
```

这一步把 SQLite 的实时状态（pollution / tick / titans state / incarnations / 最近 pollution_events / chronicler_entries）合并 lore static 后烘焙成 `site/data.js`，供网站可视化层读取。**不可省略**——否则 site/ 会显示陈旧数据。

如果 build script 报错（如 schema 不一致）→ tick 不算完成，定位 fix 后重跑。

---

## 第 6 步 · 预言触发与火种检查

- 遍历 `prophecies WHERE holder=? AND triggered_at_tick IS NULL`
- 如果某条件已满足（污染达阈值、关系达阈值、特定动作发生），UPDATE `triggered_at_tick`
- 在 daily_log 中以"**预言之响**"小节记录该触发

Phase 1 不做火种试炼，跳过 coreflame_transfers 写入。

---

## 第 7 步 · 给用户的 ≤ 8 行日报式 summary

格式：

```
【tick NNN · 光历 X 年 Y 月第 Z 日 · gilded(0.XXX)】

· 阿格莱雅在黎明云崖编织金线手帕，于第七十二根经线前停顿。
· 那刻夏自神悟树庭抵达大理石浴场，与阿格莱雅辩论"循环中的自由"。
· 缇宝（与缇安、缇宁同至）于半神议院偏门驻足，说出一句让那刻夏侧目的预言。
· 白厄今日未出场（在哀丽秘榭废墟独处）。
· 关系变动：Kalos618↔SkeMma720 +0.04；SkeMma720↔HapLotes405 +0.02
· 污染相位：gilded（无变化）
· 来古士权能：3/3 干涉点 / 0 覆写已用
```

**严格 ≤ 8 行**——详细叙事留给 `/narrate`。

---

## 错误处理

- 若 SQLite 事务失败 → 回滚，不写 daily_log，告诉用户重试
- 若读 persona 失败 → 中止，提示哪个文件缺失
- 若用户在 tick 中途要求介入 → 暂停 tick，先跑 `/intervene`，介入完成后从第 5 步继续

---

## 不可逾越的红线

- ❌ 禁止 `import anthropic` 或任何 API 客户端
- ❌ 禁止批量生成多个 agent 的内心独白（每个角色独立一轮）
- ❌ 禁止用同一段文字描述多个 agent 的动作
- ❌ 禁止在 wiped 模式 agent 中写"我好像见过……"类记忆涌动
- ❌ 禁止让来古士在 tick 中下场战斗或主动揭穿赞达尔身份
- ❌ 禁止跳过 SQLite 备份（每 7 tick 必须 cp）
