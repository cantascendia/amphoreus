---
name: era-end
description: 检查再创世触发条件（pollution>=1.0 或 flames_collected>=12），若满足则执行 Era 终末仪式（黑潮覆顶或火种归位）并 spawn 下一 Era（清零短期记忆、保留循环者完整记忆、保留来古士编年史）。
allowed-tools: Read, Write, Edit, Bash
---

# /era-end · 再创世仪式

> 这是 Phase 1 的"压轴 skill"——验证记忆三档的物理实现。
> 关联文件：`.claude/rules/sqlite-conventions.md` §八（跨 Era spawn 处理）、`lore/双层循环机制.md` §五。

---

## 第 1 步 · 检查触发条件

```bash
python -c "
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect('eras/era_001/state.db')
era_id, tick, pollution, phase, flames, cycle = con.execute(
    'SELECT era_id, started_at_tick, pollution, pollution_phase, flames_collected, cycle_kind FROM era_state ORDER BY era_id DESC LIMIT 1;'
).fetchone()
print(f'era={era_id} tick={tick} pollution={pollution:.3f} ({phase}) flames={flames}/12 cycle={cycle}')
trigger = None
if pollution >= 1.0:
    trigger = 'apocalypse'
elif flames >= 12:
    trigger = 'genesis'
print(f'trigger = {trigger}')
con.close()
"
```

- `pollution >= 1.0` → 触发**黑潮覆顶**（`apocalypse` 路径）
- `flames_collected >= 12` → 触发**火种归位**（`genesis` 路径）
- 都不满足 → **不执行**，告诉用户"尚未到时辰，黑潮 X.XXX/1.000，火种 N/12"

> **强制确认**：即使条件满足，也要先告知用户"即将关闭 Era N，spawn Era N+1，操作不可逆。确认请回复 '让黑潮覆顶' / '愿火种归位'"。

---

## 第 2 步 · 写终卷 doomsday.md

调用 `/narrate` 的"Era 终末特殊卷"分支（详见 `.claude/skills/narrate/SKILL.md` 末尾）。

输出至 `eras/era_NNN/doomsday.md`，800-1500 字，结构：

```markdown
# 终卷 · 〈黑潮覆顶 / 火种归位〉· 光历 X 年 X 月

> *〈一句宿命式概括，可引用："末日的黑潮降临大地，神明堕入疯狂，凡人举戈相向。"〉*

## 序：〈一句开篇凝练〉

## 一、最后的黎明
（300-400 字。本 Era 末日前的最后一个清晨：阿格莱雅的金线、那刻夏的最后一卷羊皮纸、缇宝的最后一句预言、白厄的最后一次回望。anaphora 强烈。）

## 二、半神之陨
（400-500 字。半神逐一以隐喻方式陨落——金线断、火种熄、门关上、麦田归青烟。死亡全部隐喻化。每个角色一个独立段落。）

## 三、再创世的种子
（300-400 字。来古士以神礼观众视角写下"如此事如何归零"——但不揭穿赞达尔身份。最后一段轻押韵。）

---

> *如此事写就于光历 X 年 X 月第 X 日，神礼观众于此 Era 之末见证。*
> *光历 X+50 年（推算的下一 Era 起手），愿金线再织于双耳壶之内。*
```

---

## 第 3 步 · 整理本 Era 全编年史 → output/编年史卷/

把本 Era 的 `chronicle.md` + `doomsday.md` 合并为一本**整卷**：

```
output/编年史卷/卷 NNN · 〈本 Era 主题命名〉.md
```

主题命名由我（Claude）根据本 Era 的核心张力起一个章名，如：
- 「金线与思辨之间的窄门」
- 「黎明云崖的最后一次低语」
- 「黄金日子里的低语」

---

## 第 4 步 · 更新 eternal/ 永恒层

### 4a. `eternal/chronicler_log.md`

来古士的总编年史，**append 一段** Era N 的总结（150-300 字，古希腊调）：

```markdown
## Era 001 · 〈本 Era 章名〉

光历 4870 年至 X 年，共 NNN 个 tick。
〈本 Era 的核心命运 / 关键事件 / 半神的去向，3-5 句〉
〈本 Era 的"残响"——下一 Era 起手时还会回响的一句话或一个意象〉

> *如此事写就于光历 X 年 X 月，神礼观众于 Era 之间的虚空中见证。*
```

### 4b. `eternal/循环者记忆.jsonl`

为白厄（NeiKos496）append 一条压缩记忆：

```json
{"era_id": 1, "summary": "Era 001：在哀丽秘榭废墟独处的春天与那一次未送出的金线。阿格莱雅死于黑潮覆顶之夜，那刻夏在大笑中赴死，缇宝说出最后一句『下一次门会更早开』。", "key_loss": "Cyrene 仍未出现", "key_gain": "对那刻夏的钝痛感激"}
```

下一 Era 起手时白厄读这个文件，"想起"上一次的失败。

---

## 第 5 步 · 备份与 spawn 新 Era

### 5a. 备份

```bash
cp eras/era_001/state.db eras/era_001/state.db.final.bak
```

### 5b. 创建 era_002

```bash
mkdir -p eras/era_002/daily_log
python scripts/init_db.py --target eras/era_002/state.db --reset
```

### 5c. 复制 souls + titans（带状态重置）

```python
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

src = sqlite3.connect('eras/era_001/state.db')
dst = sqlite3.connect('eras/era_002/state.db')
dst.execute('PRAGMA foreign_keys = ON;')

try:
    cur = dst.cursor()
    cur.execute('BEGIN;')

    # 复制 souls（不变）
    for r in src.execute('SELECT signal_id, domain, primum_mobile, persistence_mode FROM souls;'):
        cur.execute('INSERT INTO souls (signal_id, domain, primum_mobile, persistence_mode) VALUES (?, ?, ?, ?);', r)

    # 复制 titans（state 重置为 'alive'，coreflame_holder 清空，successor_signal 保留）
    for r in src.execute('SELECT name, domain, title, group_type, successor_signal FROM titans;'):
        cur.execute('INSERT INTO titans (name, domain, title, group_type, state, coreflame_holder, successor_signal) VALUES (?, ?, ?, ?, ?, ?, ?);',
                    (r[0], r[1], r[2], r[3], 'alive', None, r[4]))

    # 新建 era_state（era_id+1, light_calendar_year +50）
    src_era = src.execute('SELECT era_id, light_calendar_year, cycle_kind FROM era_state ORDER BY era_id DESC LIMIT 1;').fetchone()
    cur.execute('''INSERT INTO era_state (era_id, started_at_tick, light_calendar_year, pollution, pollution_phase,
                                          flames_collected, cycle_kind, intervene_points, overwrite_used)
                   VALUES (?, 0, ?, 0.0, 'gilded', 0, ?, 3, 0);''',
                (src_era[0] + 1, src_era[1] + 50, src_era[2]))

    # 新建 incarnations
    for r in src.execute('SELECT signal_id, name, full_name, title, city, persona_seed FROM incarnations WHERE era_id = ?;', (src_era[0],)):
        sid = r[0]
        # 决定 memory_carryover
        pmode = src.execute('SELECT persistence_mode FROM souls WHERE signal_id=?;', (sid,)).fetchone()[0]
        if pmode == 'full':
            carry = 'full | 引用 eternal/循环者记忆.jsonl'
        elif pmode == 'seed':
            carry = '<由 Era N 终末时手写的 1-2 句压缩残响>'
        else:
            # wiped 但 persona 底色保留：模糊残响
            carry = '<wiped> | 但 persona 底色保留'
        cur.execute('''INSERT INTO incarnations (signal_id, era_id, name, full_name, title, city, persona_seed, memory_carryover)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?);''',
                    (sid, src_era[0] + 1, r[1], r[2], r[3], r[4], r[5], carry))

    dst.commit()
finally:
    src.close()
    dst.close()
```

### 5d. 角色文件夹处理

- `characters/<信号ID>/persona.md` — **不动**
- `characters/<信号ID>/memory_001.jsonl` — **保留**在原位（作为 Era 1 的化石）
- `characters/<信号ID>/memory_002.jsonl` — **新建**空文件

```bash
for sid in NeiKos496 Kalos618 SkeMma720 HapLotes405; do
    : > "characters/$sid/memory_002.jsonl"
done
```

---

## 第 6 步 · 给用户的"再创世"宣告

```
【Era 001 终结 · Era 002 开始】

终末类型：黑潮覆顶 (apocalypse)  /  火种归位 (genesis)
本 Era 持续：tick 0 ~ NNN（光历 4870 ~ X 年）

物理变化：
- eras/era_001/doomsday.md 已写入
- eras/era_001/state.db.final.bak 已备份
- eras/era_002/state.db 已 spawn
- eternal/chronicler_log.md 已 append Era 001 总结
- eternal/循环者记忆.jsonl 已 append 白厄的 Era 001 压缩记忆
- 4 个角色的 memory_002.jsonl 已新建（空）

记忆三档验证：
- NeiKos496（白厄）  : full   → 完整保留 33,550,337 次失败的钝痛
- Kalos618（阿格莱雅）: wiped → persona 底色保留，但她不记得任何 Era 001 的事
- SkeMma720（那刻夏）: wiped → 同上
- HapLotes405（缇宝）: wiped → 同上（但通途神权令她偶尔察觉门外的"上一次"）

下一 tick 起，请用 /tick 推进 Era 002 的第一日。
```

---

## 第 7 步 · 同步 site/data.js（**必须**，与 tick skill §5.5 对齐）

Era 切换是项目最大的状态变化——必须重新烘焙 site 可视化数据：

```bash
PYTHONIOENCODING=utf-8 python scripts/build_site_data.py
```

无 `--era` 参数时脚本**自动检测** `eras/` 下最大编号 era（即刚 spawn 的新 Era）。
预期输出形如：`[ok] wrote site\data.js  (XXXXX bytes)  era_id=2  tick=0`。

如失败 → era-end **不算完成**，定位 fix 后重跑此步。
如希望保留旧 Era 视图（叙事回溯需要），可显式 `python scripts/build_site_data.py --era 1`。

---

## 第 8 步 · 触发跨模型 review（codex-bridge / 通过 Stop hook 异步）

如 `scripts/business-paths.txt` 含 `eras/` 或 `output/` 路径——本次 commit 后 Stop hook 会自动调 codex-bridge，gpt-5.5 跑 8 维评审，结果落 `docs/ai-cto/REVIEW-QUEUE.md`。
此步**不需用户主动操作**，但应提示用户"下次 SessionStart 自动加载 review 结果"。

---

## 不可逾越的红线

- ❌ 触发条件未满足时，**绝不**执行 era-end（即使用户要求；提示用户先 /tick 推进或用 /intervene 加污染）
- ❌ 不许跳过 doomsday.md 直接 spawn——终卷是 Era 的悲剧史诗心脏
- ❌ 不许复制 prophecies / relationships / pollution_events / chronicler_entries / coreflame_transfers / daily_log/——这些都是 Era 内的
- ❌ 不许在 spawn 时让白厄的 persistence_mode 改变——这是 lore 硬规则
- ❌ 不许在终卷中**主动揭示**赞达尔身份（即使 Era 终末也不行；唯有 Phase 4 用户明确触发"3.5 章节级别剧情"时才解锁）
