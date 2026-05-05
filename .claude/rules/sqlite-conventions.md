# SQLite 规范

> 所有 `/tick`、`/intervene`、`/era-end` 等 skill 在写入 SQLite 时遵守本规范。
> 目标：可读性、可恢复性、与 lore 的语义一致性。

---

## 一、命名

| 类型 | 规则 | 示例 |
|---|---|---|
| 表名 | 小写 + 复数 + 下划线 | `souls`, `incarnations`, `pollution_events`, `chronicler_entries` |
| 字段名 | 小写 + 下划线 + 英文 | `signal_id`, `era_id`, `is_canon`, `light_calendar_year` |
| 主键 | 单字段 `<entity>_id INTEGER PRIMARY KEY`；souls 例外用 `signal_id TEXT PRIMARY KEY` | |
| 外键 | 字段名带 `_id` 后缀；REFERENCES 写明 | `era_id INTEGER REFERENCES era_state(era_id)` |
| 时间 | 用 `tick INTEGER`（Era 内本地）或 `light_calendar_year INTEGER`（光历）；**不用 unix timestamp** | |

---

## 二、字段值——枚举一律用中文

读起来要像翁法罗斯本地档案，不像数据库表。

| 字段 | 取值集合 |
|---|---|
| `souls.persistence_mode` | `full` / `seed` / `wiped`（这三个**保留英文**——是技术档位，非 lore 词） |
| `titans.state` | `alive` / `corrupted` / `dead` / `flame_taken` / `slumber`（同上，技术状态） |
| `titans.group_type` | `支柱` / `创生` / `灾厄` / `命运` / `隐藏`（**中文**——是 lore 词） |
| `era_state.pollution_phase` | `gilded` / `rising` / `crisis` / `apocalypse`（技术档位）<br>对应 lore 翻译：黄金世 / 渐起世 / 危厄世 / 末日世 |
| `era_state.cycle_kind` | `standard` / `eternal_recurrence`（技术档位） |
| `coreflame_transfers.method` | `trial_pass` / `duel_kill` / `sacrifice` / `abandon`（技术档位） |
| `relationships.rel_type` | `ally` / `enemy` / `lover` / `mentor` / `rival` / `prophesied_killer`（技术档位） |
| `pollution_events.cause` | `tick_growth` / `titan_madness` / `demigod_death` / `user_intervention`（技术档位） |
| `chronicler_entries.speaker` | **中文人物名 / 角色身份**——如 `'来古士'`、`'narrator'`、`'阿格莱雅'`、`'来古士询问·NeiKos496'` |
| `chronicler_entries.content` | **中文叙事正文**——古希腊悲剧调，由我润色 |
| `incarnations.name / full_name / title / city` | **中文**——如 `'阿格莱雅'`、`'卡厄斯兰那'`、`'金织'`、`'奥赫玛'` |
| `prophecies.prophecy_text` | **中文神谕原文**——如 `'金血的领袖将在第七卷之后失却人性'` |

**记忆要点**：技术档位（区分内部状态机的字段）保英文；叙事内容（写进编年史会被读者看到的字段）一律中文。

---

## 三、事务边界

每个 `/tick` = **一个事务**：

```python
import sqlite3
con = sqlite3.connect("eras/era_001/state.db")
try:
    cur = con.cursor()
    # 1. 黑潮增长
    cur.execute("UPDATE era_state SET pollution = pollution + ? WHERE era_id=?", (...))
    # 2. 写日志条目
    cur.executemany("INSERT INTO chronicler_entries (...) VALUES (?, ?, ?, ?, ?, ?)", [...])
    # 3. 关系更新
    cur.executemany("INSERT OR REPLACE INTO relationships (...) VALUES (...)", [...])
    # 4. 推 tick 计数
    cur.execute("UPDATE era_state SET started_at_tick = started_at_tick + 1 WHERE era_id=?", (...))
    con.commit()
except Exception:
    con.rollback()
    raise
finally:
    con.close()
```

**关键**：tick 内任何一步失败，整个 tick 回滚——避免出现"半人半神"状态（pollution 涨了但日志没写）。

**Bash 调 sqlite3 CLI 时**显式用 transaction：

```bash
sqlite3 eras/era_001/state.db <<'SQL'
BEGIN TRANSACTION;
INSERT INTO chronicler_entries (era_id, tick, speaker, content, is_canon, is_user_intervention)
VALUES (1, 7, '来古士', '...', 1, 1);
UPDATE era_state SET pollution = pollution + 0.012 WHERE era_id = 1;
COMMIT;
SQL
```

---

## 四、备份策略

| 触发时刻 | 操作 |
|---|---|
| **每 7 个 tick**（一周末） | `cp eras/era_NNN/state.db eras/era_NNN/state.db.tick_NNN.bak` |
| **Era 结束前最后一 tick** | `cp eras/era_NNN/state.db eras/era_NNN/state.db.final.bak` |
| **「覆写」介入前** | `cp eras/era_NNN/state.db eras/era_NNN/state.db.pre_overwrite_tick_NNN.bak` |
| **Schema 变更** | 全 era 全备份 + `docs/CHANGELOG.md` 记录 |

`.bak` 文件由 `.gitignore` 屏蔽，不进 git 历史；它们的存在只是为了 Ctrl+C 后人工恢复或灾难恢复。

---

## 五、Schema 变更流程

1. **不在 tick 中变更 schema**——tick 只读写已有表。
2. 任何 ALTER TABLE / CREATE TABLE 必须在 `scripts/init_db.py` 中明确写好；新增表时先 backup 再变更。
3. 变更前后**必须**：
   - 在 `docs/CHANGELOG.md` 加一行（光历日期 + 变更摘要）
   - 备份当前 era 的 state.db
   - 测试：旧数据是否仍可读
4. **绝不**手工 `sqlite3 ... ALTER TABLE` 而不更新 init_db.py。

---

## 六、查询习惯

### 读"当前 Era 状态"

```sql
SELECT era_id, started_at_tick, light_calendar_year, pollution, pollution_phase, flames_collected, cycle_kind
FROM era_state
ORDER BY era_id DESC LIMIT 1;
```

### 读"今天谁出场"

由我（Claude）在 tick 时主观决定 active_agents——SQLite 不预存"出场表"。判定依据：persona、当前关系、近期事件、地点。

### 读"X 角色的关系网"

```sql
SELECT r.from_id, r.to_id, r.rel_type, r.strength, r.last_interaction_tick
FROM relationships r
WHERE r.era_id = ? AND (r.from_id = ? OR r.to_id = ?)
ORDER BY ABS(r.strength) DESC;
```

### 读"近 N 个 tick 的所有日志"

主要走文件系统：`eras/era_NNN/daily_log/tick_NNN.md`（更适合 narrator 阅读叙事）。
SQLite 中只读 `chronicler_entries`：

```sql
SELECT tick, speaker, content, is_canon FROM chronicler_entries
WHERE era_id = ? AND tick BETWEEN ? AND ?
ORDER BY tick, entry_id;
```

---

## 七、值得记入 SQLite vs 仅写日志的判断

| 类型 | 写 SQLite | 仅写 daily_log/tick_NNN.md |
|---|---|---|
| 关系强度变化 | ✅ relationships | 同时也写入日志 |
| 角色具体动作的散文叙述 | ❌ | ✅ 写日志，让 narrator 读 |
| 黑潮污染数值 | ✅ era_state + pollution_events | |
| 一段对话原文 | ✅ chronicler_entries（如果是来古士介入） / 否则 ❌ 仅日志 | |
| 火种转移 | ✅ coreflame_transfers + titans.state + titans.coreflame_holder | |
| 角色今日心情 | ❌ | ✅ 仅日志（结构化 JSON-in-markdown） |
| 预言触发 | ✅ prophecies.triggered_at_tick | + 日志 |

**原则**：会在多个 tick / Era 之间被查询的"状态"——进 SQLite；只在叙事中被回放的"事件细节"——进日志文件。

---

## 八、跨 Era spawn 时的 SQLite 处理

`/era-end` 触发时：

1. 备份当前 `eras/era_NNN/state.db` 为 `state.db.final.bak`
2. **新建** `eras/era_(N+1)/state.db`（运行 `init_db.py --target eras/era_NNN+1/state.db`）
3. **复制** souls 表（不变，跨 Era 主键）
4. **复制** titans 表（state 字段重置为 `'alive'`，coreflame_holder 清空——下一 Era 重新积累）
5. **新建** era_state 行（era_id+1, light_calendar_year 跳到下一段）
6. **新建** incarnations 行（每个 soul 一个新化身；`memory_carryover` 字段：白厄填 `'full'`、其他填一句压缩残响 / 'wiped'）
7. **不复制** prophecies / relationships / pollution_events / chronicler_entries / coreflame_transfers——这些都是 Era 内的。
8. **不复制** `daily_log/`——下一 Era 全新开始。
9. `eternal/循环者记忆.jsonl` append 一条 Era N 的关键事件压缩（白厄读这个）。
10. `eternal/chronicler_log.md` append 一段 Era N 的总结（来古士的总编年史）。

---

## 九、安全清单

- ✅ 永远用 **参数化查询** （`?` 占位 + tuple），不要字符串拼接 SQL——避免单引号在中文字符串中的注入风险。
- ✅ 写 daily_log/tick_NNN.md 前先 `cur.execute("BEGIN")`，commit 后再 fs 写文件——日志比数据库晚一点没事，反过来不行。
- ✅ 任何 DELETE / UPDATE 涉及多行的，先 SELECT COUNT 确认影响行数。
- ❌ 不允许在 SKILL.md 的 body 中给我（Claude）写"DROP TABLE"或"DELETE FROM souls" 之类语句。
- ❌ 不允许 sqlite3 CLI 在没有事务包裹的情况下批量写入（ctrl-c 会留下半态）。

---

## 十、调试速查

```bash
# 查看 schema
sqlite3 eras/era_001/state.db ".schema"

# 查看所有表行数
sqlite3 eras/era_001/state.db <<'SQL'
SELECT 'souls', COUNT(*) FROM souls
UNION ALL SELECT 'titans', COUNT(*) FROM titans
UNION ALL SELECT 'incarnations', COUNT(*) FROM incarnations
UNION ALL SELECT 'era_state', COUNT(*) FROM era_state
UNION ALL SELECT 'chronicler_entries', COUNT(*) FROM chronicler_entries
UNION ALL SELECT 'relationships', COUNT(*) FROM relationships
UNION ALL SELECT 'prophecies', COUNT(*) FROM prophecies
UNION ALL SELECT 'pollution_events', COUNT(*) FROM pollution_events
UNION ALL SELECT 'coreflame_transfers', COUNT(*) FROM coreflame_transfers;
SQL

# 导出当前 Era 全部叙事条目为 markdown
sqlite3 -header -column eras/era_001/state.db \
  "SELECT tick, speaker, content FROM chronicler_entries WHERE era_id=1 ORDER BY tick;"
```
