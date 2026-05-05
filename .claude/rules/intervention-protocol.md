# 来古士 5 档介入协议

> 用户扮演的来古士（神礼观众）拥有 5 档介入特权。本文件定义每档的：触发条件 / 用户输入格式 / SQLite 写入字段 / 代价 / 元叙事生成模板 / 编年史可见性。
> 提炼自 `docs/design_v2.md` 第二部分 §C。

---

## 总则

1. **介入即留痕**。除「观察」外，每一档介入都会在 `chronicler_entries` 表插入一条 `is_user_intervention=1` 的记录——它会出现在下一次 `/narrate` 输出的编年史中。
2. **代价不可绕过**。"权能点"以 `era_state` 中的虚构资源建模（每 Era 始 3 点用于干涉、1 点用于覆写）；超额则**拒绝执行**并提示用户。
3. **元叙事调性**：来古士在编年史中以 *"如我所书：……"* 句式自指，与 narrator 的"神礼观众见证"句式呼应但**更主观**——他承认是自己写下了这一笔。
4. **绝不在介入中做出违背 lore 的判定**：来古士可以记录、传话、施压，但不能让"白厄突然失去循环者记忆"或"那刻夏忽然信奉伊德莉拉"——这种 OOC 改动需要走"覆写"档并在元叙事中明显留下"管理员篡改痕迹"。

---

## 档位一 · 观察 Observe

**虚构对应**：神礼观众日常职能（见证、记录）。

**触发条件**：
- 用户输入：`/intervene observe <信号ID|地点|关系|预言>`
- 别名："看看 X 现在在做什么 / 让我看看奥赫玛 / 调阅 X 的关系网"

**实现**：
```bash
# 不写入任何表，只读
sqlite3 eras/era_NNN/state.db <<'SQL'
SELECT * FROM incarnations WHERE signal_id='NeiKos496';
SELECT * FROM relationships WHERE era_id=1 AND (from_id='NeiKos496' OR to_id='NeiKos496');
SELECT * FROM prophecies WHERE holder='NeiKos496';
SQL
```

**代价**：零。**不消耗 tick**，**不留编年史痕迹**。

**输出格式**：直接给用户一段**结构化简报**（不抒情，留给 narrator 处理）：
```
【神礼观众调阅 · 白厄 / NeiKos496】
- 当前状态：苏醒于哀丽秘榭废墟，第 33,550,337 次循环
- 关系：与 Kalos618 互信 0.42 / 与 SkeMma720 警惕 -0.18 / 与 HapLotes405 同盟 0.61
- 预言：未触发（缺陷诅咒：无）
- 跨 Era 记忆：完整，含 33,550,336 次失败
```

---

## 档位二 · 询问 Inquire

**虚构对应**：神礼观众与某 agent 私下对话。

**触发条件**：
- 用户输入：`/intervene inquire <信号ID> "<问题>"`
- 别名："去问 X……" / "我想问 X……"

**实现**：
1. 读 `characters/<信号ID>/persona.md` + 该 era 的 memory + 当前 SQLite 状态。
2. **我（Claude）以该 agent 第一人称**回答用户的问题——必须严格遵守 `agent-roleplay.md` 的扮演规则（带词源、带缺陷、带语气）。
3. 写入 SQLite：
```sql
INSERT INTO chronicler_entries(era_id, tick, speaker, content, is_canon, is_user_intervention)
VALUES (?, ?, '来古士询问·<信号ID>', '<问答全文>', 0, 1);
```
注意：`is_canon=0`（除非用户随后用「记录」档把它正式纳入"如我所书"）。

**代价**：**消耗 1 tick**——询问不是免费的；问完后 `era_state.started_at_tick` 不变，但下次 `/tick` 直接 +1。

**元叙事模板**（写入 chronicler_entries 时一并附上）：
```
*如我所书：自由之月第 Z 日，神礼观众于黎明云崖之畔召〈角色名〉，问其〈问题主旨〉。〈角色名〉答曰：「……」*
```

---

## 档位三 · 记录 Inscribe

**虚构对应**："如我所书"档案的核心权能——把一段事件**正式纳入 canonical history**。

**触发条件**：
- 用户输入：`/intervene inscribe tick=<N> "<想纳入的事件描述>"` 或 `/intervene inscribe last`（把最近一条 chronicler_entries 升格为 canon）
- 别名："这一笔我要写进卷里" / "把这件事正式记下"

**实现**：
```sql
-- 方案 A：升格已有 entry
UPDATE chronicler_entries SET is_canon=1 WHERE entry_id=?;

-- 方案 B：新写一条 canon 条目
INSERT INTO chronicler_entries(era_id, tick, speaker, content, is_canon, is_user_intervention)
VALUES (?, ?, '来古士记录', '<用户提供的描述，用古希腊悲剧调润色>', 1, 1);
```

**代价**：零数值代价，但**影响后续 narrator 引用权重**——`is_canon=1` 的条目在 `/narrate` 时**必须**被引用、且地位高于自然产生的事件。

**元叙事模板**：
```
*如我所书：此事既经神礼观众镌于双耳壶之内，则此后翁法罗斯之每一卷编年史，皆当从此事追溯其因果——〈事件润色后版本〉。*
```

---

## 档位四 · 干涉 Intervene

**虚构对应**：公民大会主持特权——**在公开场合发言**或**修改某 agent 近期记忆**。

**触发条件**：
- 用户输入：
  - `/intervene speak "<演讲全文>"`（公开发言，所有出场 agent 听到）
  - `/intervene memory <信号ID> append "<要塞进该角色记忆的一句话>"`
  - `/intervene memory <信号ID> erase tick=<N>`（抹去某天的记忆）
- 别名："让我以来古士的身份发言" / "我想给 X 塞一段记忆" / "把 X 第 N 天的记忆删了"

**实现**：

发言：
```sql
INSERT INTO chronicler_entries(era_id, tick, speaker, content, is_canon, is_user_intervention)
VALUES (?, ?, '来古士公开发言', '<发言全文>', 1, 1);
-- 关系微调（每个在场 agent 对来古士 +0.05 ~ -0.05，由我主观判断）
INSERT OR REPLACE INTO relationships(era_id, from_id, to_id, rel_type, strength, last_interaction_tick) VALUES (...);
```

记忆操作（修改 `characters/<信号ID>/memory_<era>.jsonl` 末尾）：
```bash
echo '{"tick": <N>, "source": "来古士干涉", "content": "<塞入的话>"}' >> characters/<信号ID>/memory_<era>.jsonl
```

或抹除（用 awk/sed 删除指定 tick 的 JSON 行）。

**代价**：
- 每 Era **限 3 次**；超过则拒绝并提示"权能点已耗尽"。
- 用 `era_state` 的虚构字段 `intervene_points`（默认 3）追踪——首次干涉时 ALTER TABLE 加字段或在 init_db.py 的 era_state 默认值中预留。
- **每次 -1 点**；第 4 次起拒绝。

**元叙事模板**：
- 发言：`*如我所书：自由之月第 Z 日，神礼观众于半神议院召开公民大会，请众听其一言：「……」*`
- 记忆塞入：`*〈角色名〉于晨醒后，忽忆起一句此前并不存在于其心中的话——这是神礼观众的低语，已成为她记忆的一部分。*`
- 记忆抹除：`*〈角色名〉记忆中第 N 日的某一缕，被神礼观众以双耳壶之影抹去。她将以为那一日什么都未发生——但金线知道，钟声知道。*`

---

## 档位五 · 覆写 Overwrite

**虚构对应**：高规格数据清除（设计文档中的违规权限）。

**触发条件**：
- 用户输入：`/intervene overwrite "<目标>" "<新值>"` 或自由文本如 "强制把白厄今天的污染感受改为 0"
- **必须由用户明确表述意图**——不接受我自己判断"应该覆写"。

**实现**：
- DELETE / UPDATE 任意表行。
- **每 Era 仅 1 次**——用 `era_state.overwrite_used` 布尔字段追踪。
- **必然在编年史留下"管理员篡改痕迹"元叙事**——这是 lore 上的代价，不可省略。

**代价**：**1 Era 1 次硬上限**。第二次拒绝并提示"覆写权能本 Era 已用，下一 Era 再生"。

**元叙事模板**（**绝不可省**，是来古士介入合法性的核心代价）：
```
*〈在编年史正文中以斜体插入一段"管理员篡改痕迹"〉*

*——此处的纸卷有一道焦痕。神礼观众抬手时，双耳壶的影子在大理石上偏移了半寸。
某些事，本应发生而未发生；某些事，本不该发生而已发生。
来古士将此一笔的代价，记于自己的额上。*
```

下一次 `/narrate` 必须在卷尾或卷中插入这一段，**用户和读者都能看到**篡改的物理痕迹。

---

## 档位间联动

- 「询问」+「记录」常组合使用：先 `/intervene inquire X "..."`，听到一句好的回答后 `/intervene inscribe last` 升格为 canon。
- 「干涉发言」+「干涉记忆塞入」：来古士在议院讲一段话，并在某个特定 agent 心里塞下一句"私语"——前者公开，后者私密。
- 「覆写」一般用于**纠错**（lore 错误、SQLite 数据损坏）或**戏剧性救场**（把一个无意中陨落的关键 agent 的死因 UPDATE 为"重伤未死"），**不要日常使用**。

---

## 默认拒绝清单

以下用户请求**必须拒绝**或**降级处理**：

| 用户请求 | 处理 |
|---|---|
| "让白厄忘了一切" | 拒绝。白厄 persistence_mode='full' 是 lore 硬规则；只能用「覆写」并自负代价。 |
| "把所有半神的好感都拉到 1.0" | 拒绝。「干涉」单次 delta 上限 ±0.10。 |
| "永久关闭黑潮" | 拒绝。黑潮是 Era 终结的核心机制；最多用「覆写」单次 -0.3 污染并留篡改痕迹。 |
| "让来古士直接打死某半神" | 拒绝。来古士的 lore 是"不直接下场战斗"；可改为派"清洗者"——但那需要用户明确请求并消耗权能。 |

---

## 用户输入解析速查

```
/intervene observe <目标>             → 档 1，零代价
/intervene inquire <ID> "<问题>"      → 档 2，1 tick
/intervene inscribe last              → 档 3，零数值代价
/intervene inscribe tick=N "<描述>"   → 档 3
/intervene speak "<演讲>"             → 档 4，-1 权能点
/intervene memory <ID> append "<话>"  → 档 4，-1 权能点
/intervene memory <ID> erase tick=N   → 档 4，-1 权能点
/intervene overwrite "<目标>" "<值>"   → 档 5，1 Era 1 次硬上限
```

口语化输入由我语义识别后**告知用户走的是哪一档+代价**，再执行。
