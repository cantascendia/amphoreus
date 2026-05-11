---
name: narrate
description: 把最近一周（7 个 tick）的 daily_log 转写为一卷古希腊悲剧史诗调的编年史。当用户输入 /narrate 或要求"写编年史"、"成卷"、"出一章"时使用。
allowed-tools: Read, Write, Edit, Bash
---

# /narrate · 写一卷编年史

> 严格依照 `.claude/rules/narrator-style.md`。本 SKILL.md 是流程入口。

---

## 第 1 步 · 沉入风格

**必读**（每次 /narrate 都要重读，不许跳）：
1. `.claude/rules/narrator-style.md` 全文——尤其 §六（残片库）、§九（禁用清单）、§十（自我检查清单）
2. `lore/美学风格指南.md`——意象库 + 命名习惯
3. `lore/世界基底.md` §五（不让 narrator 越级揭示真相）

---

## 第 2 步 · 收集近 7 个 tick 的素材

```bash
# 查出当前 era_id 与 tick 范围
python -c "
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect('eras/era_001/state.db')
era_id, tick = con.execute('SELECT era_id, started_at_tick FROM era_state ORDER BY era_id DESC LIMIT 1;').fetchone()
print(f'era={era_id} latest_tick={tick}')
con.close()
"
```

**周窗口**：`(latest_tick - 6, latest_tick]` 共 7 个 tick。

读：
- `eras/era_NNN/daily_log/tick_<latest-6>.md` ~ `tick_<latest>.md`（7 份）
- 该 7 个 tick 区间的 `chronicler_entries`（重点关注 `is_canon=1` 与 `is_user_intervention=1`）：

```sql
SELECT tick, speaker, content, is_canon, is_user_intervention
FROM chronicler_entries
WHERE era_id = ? AND tick BETWEEN ? AND ?
ORDER BY tick, entry_id;
```

- 该区间的 `pollution_events`（污染相位是否变化？哪天哪个泰坦疯狂？）：

```sql
SELECT tick, location, delta, cause FROM pollution_events
WHERE era_id = ? AND tick BETWEEN ? AND ? ORDER BY tick;
```

- 触发的预言：

```sql
SELECT holder, prophecy_text, triggered_at_tick, counter_party FROM prophecies
WHERE era_id = ? AND triggered_at_tick BETWEEN ? AND ?;
```

---

## 第 3 步 · 决定本卷的"主题音"

通读 7 份日志后，**主观判断**本周的核心主题——以下是几种典型类型：

| 类型 | 标志 | 章名风格 |
|---|---|---|
| **辩论卷** | 阿格莱雅与那刻夏的某次重要交锋 | 「金线与思辨之间的窄门」 |
| **预言卷** | 缇宝说出一句让所有人停顿的预言 | 「她说她听见了——可门外只有风」 |
| **黑潮卷** | 污染相位跨越（gilded → rising 等） | 「黎明之前的最后一根金线」 |
| **来古士卷** | 用户多次介入，编年史里有大量斜体元叙事 | 「神礼观众的笔尖之下」 |
| **白厄卷** | 白厄出场频率高、内心闪回多 | 「那个又一次苏醒的人」 |
| **静日卷** | 7 天没大事，全是日常细节 | 「黄金日子里的低语」 |

允许两种类型杂糅；但**不许把 7 天平均叙述**——必须有起承转合。

---

## 第 4 步 · 写卷文（参照 `narrator-style.md` §七章节结构模板）

文件：`eras/era_NNN/chronicle.md`（追加模式，每周一卷往下加；卷与卷之间用 `---` 分隔）。

结构：

```markdown
# 卷 X · 〈章名〉

> *〈本卷主题诗句，可引用官方文本残片或自创悲剧式短句〉*

## 一、〈本周首事的副标题〉
（200-400 字，开场重 anaphora，定下本周基调）

## 二、〈本周中段的副标题〉
（300-500 字，多角色穿插；用呼语句过渡）

## 三、〈本周末事的副标题〉
（200-400 字，命运式必然句法收尾；最后一段轻押韵）

---

> *如此事写就于光历 X 年 Y 月第 Z 日，由神礼观众见证。*
```

### 必含元素（每卷强制）

- ≥ 1 次 anaphora（首语重复）
- ≥ 1 次呼语句
- ≥ 1 次命运式必然句法
- ≥ 3 处把日常动作抬升为史诗笔触
- 每个出场半神有**符合其神权与缺陷**的独有意象
- 死亡 / 暴力**全部隐喻化**
- 引用 1-2 句官方文本残片，斜体或引言块
- 至少一处 narrator 自指"我亦在循环之内"
- 卷尾 "*如此事写就于光历 X 年 Y 月第 Z 日，由神礼观众见证。*" **完整出现**

### 必须引用的条目

- 所有 `is_canon=1` 的 chronicler_entries——这些条目**地位高于自然事件**，必须在卷文中引用或转述
- 所有 `is_user_intervention=1` 且 `speaker='来古士覆写痕迹'` 的条目——**必须**完整插入卷文

---

## 第 5 步 · 自我检查清单

写完后默念 `narrator-style.md` §十 的 8 条检查清单：

1. ✅ anaphora / 呼语句 / 命运句各 ≥ 1 次？
2. ✅ ≥ 3 处日常→史诗抬升？
3. ✅ 每个半神都有独有意象？
4. ✅ 死亡/暴力全部隐喻化？
5. ✅ 卷尾"如此事写就……"完整？
6. ✅ 全卷无现代词汇？
7. ✅ 引用了 1-2 句官方残片？
8. ✅ 自指了"我亦在循环之内"？

任一项答否——回去改。

---

## 第 6 步 · 同步到 SQLite

把卷文的核心条目写入 `chronicler_entries`：

```python
con = sqlite3.connect('eras/era_001/state.db')
try:
    cur = con.cursor()
    cur.execute("BEGIN;")
    cur.execute("""
        INSERT INTO chronicler_entries (era_id, tick, speaker, content, is_canon, is_user_intervention)
        VALUES (?, ?, 'narrator', ?, 1, 0);
    """, (era_id, latest_tick, '<本卷的核心摘要，1-2 句>'))
    con.commit()
finally:
    con.close()
```

---

## 第 7 步 · 给用户的简报

```
【卷 X · 〈章名〉 已成】

期间：tick (latest-6) ~ latest（光历 4870 年 X 月）
主题：〈本卷主题音〉
出场：阿格莱雅 / 那刻夏 / 缇宝 / 白厄
篇幅：约 NNN 字
引用条目：N 条 canon, M 条用户介入

文件：eras/era_001/chronicle.md（已追加）
```

---

## Era 终末时的特殊卷

`/era-end` 触发时，narrate 不写"周卷"，而是写"**终卷（doomsday.md）**"——
长度更长（800-1500 字），结构变为：

```markdown
# 终卷 · 〈黑潮覆顶 / 火种归位〉

## 序：〈一句宿命式概括〉

## 一、最后的黎明
## 二、半神之陨
## 三、再创世的种子

---

> *如此事写就于光历 X 年 Y 月第 Z 日，神礼观众于此 Era 之末见证。*
> *光历 X+50 年（推算的下一 Era 起手），愿金线再织于双耳壶之内。*
```

详见 `.claude/skills/era-end/SKILL.md`。

---

## 不可逾越的红线

- ❌ 不许在 Phase 1-3 的卷文中**主动揭示**来古士的赞达尔身份
- ❌ 不许使用现代词汇（参考 `narrator-style.md` §九 禁用清单）
- ❌ 不许把多个 agent 的 voice 混为一谈
- ❌ 不许直白描写死亡——必须用隐喻库
- ❌ 不许跳过卷尾"如此事写就……"封笔模板
