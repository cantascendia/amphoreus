---
name: era-status
description: 查询并报告当前 Era 状态——黑潮污染、火种持有、活跃半神、近期事件。当用户输入 /era-status 或问"现在怎样"、"状态"、"污染多少"时使用。
allowed-tools: Read, Bash
---

# /era-status · 当前 Era 状态简报

> 只读 skill，零代价。给用户一份**简洁的仪表盘**——不抒情、不扮演 agent、不写文件。

---

## 执行

```bash
python -c "
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect('eras/era_001/state.db')

# 1. era_state
era = con.execute('''SELECT era_id, started_at_tick, light_calendar_year, pollution, pollution_phase,
                            flames_collected, cycle_kind, intervene_points, overwrite_used
                     FROM era_state ORDER BY era_id DESC LIMIT 1;''').fetchone()
print('=== Era 状态 ===')
print(f'  era_id           : {era[0]}')
print(f'  当前 tick         : {era[1]}')
print(f'  光历              : {era[2]} 年')
print(f'  污染              : {era[3]:.3f}  ({era[4]})')
print(f'  火种已收          : {era[5]} / 12')
print(f'  循环类型          : {era[6]}')
print(f'  来古士干涉点      : {era[7]} / 3')
print(f'  来古士覆写已用    : {bool(era[8])}')
print()

# 2. 活跃半神
print('=== 活跃化身 ===')
for r in con.execute('''SELECT i.name, i.signal_id, i.title, i.city, s.persistence_mode
                        FROM incarnations i JOIN souls s ON i.signal_id = s.signal_id
                        WHERE i.era_id = ? ORDER BY i.incarnation_id;''', (era[0],)):
    print(f'  - {r[0]} ({r[1]}) · {r[2]} · {r[3]} · 记忆模式 {r[4]}')
print()

# 3. 泰坦状态分布
print('=== 十二泰坦 ===')
counts = {}
for r in con.execute('SELECT state, COUNT(*) FROM titans GROUP BY state;'):
    counts[r[0]] = r[1]
for st in ['alive', 'corrupted', 'dead', 'flame_taken', 'slumber']:
    print(f'  {st:12s}: {counts.get(st, 0)}')
print()

# 4. 近 3 tick 的 chronicler_entries
print('=== 近 3 tick 的关键条目 ===')
for r in con.execute('''SELECT tick, speaker, substr(content, 1, 80), is_canon, is_user_intervention
                        FROM chronicler_entries
                        WHERE era_id = ? AND tick > ?
                        ORDER BY tick DESC, entry_id DESC LIMIT 10;''',
                     (era[0], max(0, era[1] - 3))):
    flag = ''
    if r[3]: flag += '★canon '
    if r[4]: flag += '✱来古士'
    print(f'  tick {r[0]:3d} | {r[1]:25s} | {flag}')
    print(f'           {r[2]}')
print()

# 5. 近 3 tick 的污染事件
print('=== 近 3 tick 的污染事件 ===')
for r in con.execute('''SELECT tick, location, delta, cause FROM pollution_events
                        WHERE era_id = ? AND tick > ? ORDER BY tick DESC LIMIT 10;''',
                     (era[0], max(0, era[1] - 3))):
    print(f'  tick {r[0]:3d} | {r[1]:20s} | Δ{r[2]:+.3f} | {r[3]}')
print()

# 6. 已触发预言
trig = con.execute('SELECT COUNT(*) FROM prophecies WHERE era_id=? AND triggered_at_tick IS NOT NULL;', (era[0],)).fetchone()[0]
total = con.execute('SELECT COUNT(*) FROM prophecies WHERE era_id=?;', (era[0],)).fetchone()[0]
print(f'=== 预言 ===  已触发 {trig} / 总数 {total}')
con.close()
"
```

---

## 输出风格

- **结构化**——不写散文，给一个仪表盘
- **不抒情**——这是来古士的工作日志，不是编年史
- 用户可基于这份简报判断"是否该 /tick / /intervene / /narrate / /era-end"

---

## 不写入任何表 / 文件

零代价。
