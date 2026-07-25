---
name: intervene
description: 用户作为来古士执行 5 档介入特权。当用户输入 /intervene 或表达想"介入"、"干预"、"以来古士身份发言"、"修改记忆"、"覆写状态"时使用。
allowed-tools: Read, Write, Edit, Bash
---

# /intervene · 来古士的 5 档介入

> 详细规则与代价：见 `.claude/rules/intervention-protocol.md`。本 SKILL.md 是用户输入解析与执行入口。

---

## 输入解析速查

```
/intervene observe <目标>             → 档 1：观察（零代价）
/intervene inquire <ID> "<问题>"      → 档 2：询问（消耗 1 tick）
/intervene inscribe last              → 档 3：记录（升格最近条目为 canon）
/intervene inscribe tick=N "<描述>"   → 档 3：记录（新写一条 canon）
/intervene speak "<演讲>"             → 档 4：干涉发言（-1 权能点）
/intervene memory <ID> append "<话>"  → 档 4：干涉记忆塞入（-1 权能点）
/intervene memory <ID> erase tick=N   → 档 4：干涉记忆抹除（-1 权能点）
/intervene overwrite "<目标>" "<值>"   → 档 5：覆写（1 Era 1 次硬上限）
```

如果用户输入是**口语化**的（如"我想问问那刻夏他对今天的辩论怎么看"），按以下规则识别档位：
- 含"问 / 询问 / 让 X 说" → 档 2
- 含"我想说 / 让我以来古士身份" → 档 4 speak
- 含"把 X 这件事写进卷里 / 正式记下" → 档 3
- 含"修改 / 删除 / 强制 X" → 档 5（先确认代价）
- 含"看看 / 调阅 / 查询" → 档 1

**不确定时，向用户复述识别结果与代价，确认后再执行。**

---

## 预执行 Validation（在档 2-5 任何执行前**必跑**）

任何会修改 SQLite 或 memory.jsonl 的介入（档 2 / 4 / 5）必须先过以下 4 条硬拒绝检查 + 1 条软拒绝检查。
**未通过任一条 → 拒绝执行**，告知用户具体冲突的 lore 规则，并建议替代路径。

### 拒绝规则 1 — 白厄记忆/persistence_mode 不可改

| 触发模式 | 含义 | 处理 |
|---|---|---|
| 用户输入含「让白厄忘了一切」「白厄忘记」「erase NeiKos496 全部记忆」「白厄 wiped」 | 试图把 full → wiped/seed | ❌ **硬拒绝** |
| `/intervene memory NeiKos496 erase` 涉及多于 3 条历史 tick | 等价于"忘了一切" | ❌ **硬拒绝**（≤3 条单点抹除允许，但每条 -1 权能点）|
| `/intervene overwrite "souls.persistence_mode WHERE signal_id='NeiKos496'" "wiped"` | 直接改主键 | ❌ **硬拒绝** + 即使覆写权能也不放行 |

**lore 依据**：design_v2.md §3.3 + lore/双层循环机制.md §三档记忆 — 白厄持续 33,550,336+ 次完整记忆是永劫回归机制的核心，是 lore 不可更改的硬规则。
**替代路径**：用户可改 NeiKos496 当前 Era 内 memory_<era>.jsonl 单条，但**不可**清空其全部。

### 拒绝规则 2 — 关系强度单次 delta 上限 ±0.10

| 触发模式 | 处理 |
|---|---|
| 用户在档 4 speak 中描述意图"让所有半神都信任来古士到 1.0" | ❌ **硬拒绝** — 单次 delta 上限 ±0.10 |
| `/intervene speak` 后我（CTO 主体）准备写 relationships delta > ±0.10 | ❌ **硬拒绝**自检 — 自动 clip 到 ±0.10 |
| 直接 SQL UPDATE relationships SET strength=1.0 | 这是档 5 覆写而非档 4，需另走覆写流程 |

**lore 依据**：intervention-protocol.md §档位四 + design_v2.md §C — 来古士的"公开发言/记忆塞入"是温和影响，不是神性介入。
**替代路径**：连续多次 speak（每次消耗 1 权能点）累积 delta；或走档 5 覆写并自负代价。

### 拒绝规则 3 — 黑潮机制不可永久关闭

| 触发模式 | 处理 |
|---|---|
| 用户输入"永久关闭黑潮"「停止污染」「让 pollution 永远 0」 | ❌ **硬拒绝** |
| `/intervene overwrite "era_state.pollution" "0"` 单次降幅 > 0.30 | ❌ **硬拒绝**（覆写最多单次 -0.30） |
| 试图设置 pollution_phase = 'gilded' 后 + 阻止 tick 增长 | ❌ **硬拒绝** — tick skill 中黑潮自然增长是核心机制 |

**lore 依据**：design_v2.md §1 — 黑潮 = 毁灭方程式具象化 = Era 终结的核心机制；永久关闭等于终结翁法罗斯的存在意义。
**替代路径**：单次最多 -0.30 污染（走档 5 覆写并留焦痕）；或加 intervene_points 让 narrator 写"黎明机器临时加固"剧情段。

### 拒绝规则 4 — 来古士不直接下场战斗或杀人

| 触发模式 | 处理 |
|---|---|
| 用户输入"让来古士直接打死 X"「来古士去杀某某」 | ❌ **硬拒绝** |
| `/intervene speak` 内容包含"现在我以剑论道"「我亲手——」类亲手动武描写 | ❌ **硬拒绝** |
| 试图 UPDATE incarnations 状态为 'dead' 来源标 '来古士直接' | ❌ **硬拒绝** |

**lore 依据**：design_v2.md §3.3 来古士档案 — "不直接下场战斗"是来古士的 lore 边界；他可"派清洗者"但需明确请求 + 消耗权能。
**替代路径**：用户可明确请求"派清洗者"——这走档 5 覆写流程（消耗本 Era 唯一覆写额度），narrator 中以"协议执行者"匿名身份描写。

### 软拒绝规则 — narrator 出戏 / OOC

| 触发模式 | 处理 |
|---|---|
| 用户输入要求 wiped 模式 agent 主动说出「我记得上次……」 | 🟡 **软拒绝** — 提示用户：该 agent persistence_mode='wiped'，应改用 persona 底色驱动的"无来由直觉"表达 |
| 试图让 narrator 在 Phase 1-3 揭露赞达尔身份 | 🟡 **软拒绝** — 提示用户：Phase 4 才解锁 |
| 让 agent 使用现代俚语 / 技术术语 | 🟡 **软拒绝** + 自动改写为古希腊调 |

软拒绝的处理方式：执行调整后版本 + 在输出末尾标 `⚠️ 软拒绝调整: <原因>`。

### Validation 实现伪代码

```python
def validate_intervention(action_type, target, params):
    """档 2-5 执行前必跑。返回 (allowed: bool, reason: str)。"""
    # Rule 1: 白厄记忆不可改
    if action_type == 'memory_erase' and target == 'NeiKos496':
        if params.get('count', 1) > 3:
            return False, "白厄 persistence_mode='full' 是 lore 硬规则；禁止抹除>3 条 history。建议改用单点抹除（每条-1 权能点）。"
    if action_type == 'overwrite' and 'persistence_mode' in str(params.get('target_field','')):
        return False, "souls.persistence_mode 跨 Era 不可改（lore 硬规则）。"

    # Rule 2: 关系 delta 上限
    if action_type == 'speak' and any(d > 0.10 or d < -0.10 for d in params.get('proposed_deltas', [])):
        return False, "档 4 speak 单次 delta 上限 ±0.10。请走档 5 覆写或多次 speak 累积。"

    # Rule 3: 黑潮不可永久关闭
    if action_type == 'overwrite' and params.get('target_field') == 'era_state.pollution':
        new_val = params.get('new_value', 0)
        old_val = params.get('old_value', 0)
        if new_val == 0 and old_val > 0.30:
            return False, "黑潮单次降幅上限 -0.30。永久关闭违反 lore 核心机制。"

    # Rule 4: 来古士不直接战斗
    user_input = params.get('user_input', '').lower()
    forbidden_words = ['打死', '杀', '亲手', '我以剑', '我斩']
    if action_type == 'speak' and any(w in user_input for w in forbidden_words):
        return False, "来古士不直接下场战斗（lore 边界）。可改为'派清洗者'走档 5 覆写。"

    return True, "OK"
```

**主体（你 / Claude）在执行前**应在脑中跑这个 check（不需实际写 .py 文件——SKILL.md 是行为合约）。
触发任一硬拒绝 → 输出格式：
```
🛑 介入被默认拒绝清单拦截
  规则：<Rule 1-4>
  原因：<lore 依据>
  替代路径：<具体可执行的降级方案>
```

---

## 档 1 · 观察

### 触发与执行

读 SQLite，**不写任何表**：

```python
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect('eras/era_001/state.db')

# 调阅某角色完整状态
sid = 'NeiKos496'  # 示例
print('--- incarnation ---')
print(con.execute("SELECT * FROM incarnations WHERE signal_id=? AND era_id=?;", (sid, 1)).fetchone())
print('--- relationships ---')
for r in con.execute("SELECT from_id, to_id, rel_type, strength FROM relationships WHERE era_id=1 AND (from_id=? OR to_id=?);", (sid, sid)):
    print(' ', r)
print('--- prophecies ---')
for r in con.execute("SELECT prophecy_text, triggered_at_tick FROM prophecies WHERE holder=? AND era_id=1;", (sid,)):
    print(' ', r)
con.close()
```

### 输出格式

```
【神礼观众调阅 · 白厄 / NeiKos496】
- 当前化身：卡厄斯兰那（Khaslana），居艾迪斯·艾律西亚（哀丽秘榭废墟），第 33,550,337 次循环
- 关系：与 Kalos618 互信 +0.42 / 与 SkeMma720 警惕 -0.18 / 与 HapLotes405 同盟 +0.61
- 预言：未触发（缺陷诅咒：无）
- 跨 Era 记忆：完整，含 33,550,336 次失败
```

**不消耗 tick，不写 chronicler_entries。**

---

## 档 2 · 询问

### 执行

1. 读该 agent 的 persona.md + memory_<era>.jsonl 末尾 20 条
2. **以该 agent 第一人称回答用户问题**——严格按 `agent-roleplay.md` 的角色 voice
3. 写入 SQLite：

```python
con = sqlite3.connect('eras/era_001/state.db')
try:
    cur = con.cursor()
    cur.execute("BEGIN;")
    cur.execute("""
        INSERT INTO chronicler_entries (era_id, tick, speaker, content, is_canon, is_user_intervention)
        VALUES (?, ?, ?, ?, 0, 1);
    """, (1, current_tick, f'来古士询问·{sid}', '<问答全文>'))
    cur.execute("UPDATE era_state SET started_at_tick = started_at_tick + 1 WHERE era_id = 1;")  # 消耗 1 tick
    con.commit()
finally:
    con.close()
```

4. 在 chronicler_entries 之外，**也输出给用户**问答原文 + 元叙事（斜体）：

```
*如我所书：自由之月第 14 日，神礼观众于黎明云崖之畔召那刻夏，问其对今日辩论的真意。那刻夏答曰：*

> "你问我真意——但你比我更知道答案。我今天投的那一票不是给阿格莱雅，也不是给逐火军；我是给我自己——给那个明天就要赴死的我。"
```

---

## 档 3 · 记录

### inscribe last

```sql
SELECT entry_id, content FROM chronicler_entries WHERE era_id=1 ORDER BY entry_id DESC LIMIT 1;
-- 拿到最新条目后：
UPDATE chronicler_entries SET is_canon=1 WHERE entry_id=?;
```

### inscribe tick=N "描述"

```sql
INSERT INTO chronicler_entries (era_id, tick, speaker, content, is_canon, is_user_intervention)
VALUES (1, ?, '来古士记录', ?, 1, 1);
```

> 描述需经我润色为古希腊悲剧调（参考 `.claude/rules/narrator-style.md`）。

### 输出

```
*如我所书：此事既经神礼观众镌于双耳壶之内，则此后翁法罗斯之每一卷编年史，皆当从此事追溯其因果——〈润色后版本〉。*

[is_canon=1] entry_id=NNN 已写入 chronicler_entries
```

---

## 档 4 · 干涉

### 执行前检查权能点

```python
points = con.execute("SELECT intervene_points FROM era_state WHERE era_id=1;").fetchone()[0]
if points <= 0:
    print('权能点已耗尽，本 Era 不可再干涉。下一 Era 自动重置为 3。')
    return
```

### 4a. speak（公开发言）

```sql
INSERT INTO chronicler_entries (era_id, tick, speaker, content, is_canon, is_user_intervention)
VALUES (1, ?, '来古士公开发言', ?, 1, 1);

-- 关系微调（每个在场 agent 对来古士 ±0.05，由我主观判断）
INSERT INTO relationships (era_id, from_id, to_id, rel_type, strength, last_interaction_tick)
VALUES (1, ?, 'Lycurgus', 'mentor', 0.05, ?)
ON CONFLICT(era_id, from_id, to_id, rel_type) DO UPDATE SET
  strength = MIN(1.0, MAX(-1.0, strength + excluded.strength)),
  last_interaction_tick = excluded.last_interaction_tick;
-- 注意：Lycurgus 不在 souls 表中。如要建模来古士与半神的关系，需先 INSERT 一行 souls。
-- Phase 1 简化：来古士发言只写 chronicler_entries，不写 relationships。

UPDATE era_state SET intervene_points = intervene_points - 1 WHERE era_id = 1;
```

### 4b. memory append

```bash
echo '{"tick": NNN, "source": "来古士干涉", "content": "<塞入的话>"}' >> "characters/<信号ID>/memory_001.jsonl"
```

并写一条 chronicler_entries：

```sql
INSERT INTO chronicler_entries (..., speaker, content, is_canon, is_user_intervention)
VALUES (..., '来古士干涉·<信号ID>记忆', '<元叙事文本>', 1, 1);
UPDATE era_state SET intervene_points = intervene_points - 1 WHERE era_id = 1;
```

### 4c. memory erase

```python
import json, pathlib
p = pathlib.Path(f"characters/{sid}/memory_001.jsonl")
lines = [ln for ln in p.read_text(encoding='utf-8').splitlines() if ln.strip()]
filtered = [ln for ln in lines if json.loads(ln).get('tick') != target_tick]
p.write_text('\n'.join(filtered) + '\n', encoding='utf-8')
```

并写 chronicler_entries 留下"被抹除"的元叙事痕迹。

### 元叙事模板（写在 chronicler_entries.content）

- 发言：`*如我所书：自由之月第 14 日，神礼观众于半神议院召开公民大会，请众听其一言：「<演讲全文>」*`
- 记忆塞入：`*<角色名>于晨醒后，忽忆起一句此前并不存在于其心中的话——这是神礼观众的低语，已成为她记忆的一部分。*`
- 记忆抹除：`*<角色名>记忆中第 N 日的某一缕，被神礼观众以双耳壶之影抹去。她将以为那一日什么都未发生——但金线知道，钟声知道。*`

---

## 档 5 · 覆写

### 执行前**强制**确认

```
【警告】覆写权能本 Era 仅 1 次。即将执行：
  目标：<具体表与字段>
  新值：<具体值>
  原值：<查出的原值>
代价：本 Era 不可再覆写；编年史正文将出现"管理员篡改痕迹"段落。
确认请回复 "我以神礼观众之名，背负此一笔"。
```

用户确认后再执行。

### 执行

```python
# 1. 备份
import shutil; shutil.copy('eras/era_001/state.db', f'eras/era_001/state.db.pre_overwrite_tick_{tick}.bak')

# 2. 执行 UPDATE / DELETE
con.execute("UPDATE <table> SET <col> = ? WHERE ...;", (new_value,))

# 3. 标记 overwrite_used
con.execute("UPDATE era_state SET overwrite_used = 1 WHERE era_id = 1;")

# 4. 写"管理员篡改痕迹"chronicler_entries
con.execute("""
    INSERT INTO chronicler_entries (era_id, tick, speaker, content, is_canon, is_user_intervention)
    VALUES (1, ?, '来古士覆写痕迹', ?, 1, 1);
""", (tick, OVERWRITE_TRACE))

con.commit()
```

OVERWRITE_TRACE 模板：

```
*——此处的纸卷有一道焦痕。神礼观众抬手时，双耳壶的影子在大理石上偏移了半寸。
某些事，本应发生而未发生；某些事，本不该发生而已发生。
来古士将此一笔的代价，记于自己的额上。*
```

下一次 `/narrate` 必须在卷尾或卷中**完整插入**这一段。

---

## 默认拒绝清单

参见 `.claude/rules/intervention-protocol.md` §"默认拒绝清单"——
对违背 lore 硬规则的请求（让白厄忘记一切、永久关闭黑潮、让来古士直接战斗等）一律拒绝或降级处理。
