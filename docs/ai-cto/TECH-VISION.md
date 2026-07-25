# 技术愿景 — 翁法罗斯 AI 世界模拟器

> 创建：2026-05-06（/cto-start 第二次重跑）
> 服务于：[VISION.md](VISION.md) 定义的"自动生成跨轮回悲剧史诗"产品目标
> 手册依据：§8 模板 + §14 模型路由 + §43 可靠性 + §48 跨模型 review

---

## 📐 架构评判

### 现状架构（一句话）

**Claude Code 主体（你）= 全 AI 决策中枢；Python = SQLite 套壳 + 批量文件杂活；SQLite = 状态机；markdown/jsonl = 叙事产物。**

```
┌─────────────────────────────────────────────────────────┐
│  USER (来古士)                                           │
│      ↓ slash command                                     │
│  Claude Code (Opus/Sonnet)                               │
│      ↓ 实时扮演 / 决策 / 写作                            │
│  ┌──────────────┬──────────────┬──────────────┐         │
│  │  SQLite      │  jsonl       │  markdown    │         │
│  │ (状态机)     │ (角色记忆)   │ (叙事产物)   │         │
│  └──────────────┴──────────────┴──────────────┘         │
│      ↓ Stop hook                                         │
│  codex-bridge → gpt-5.5（八维 review）                   │
│      ↓                                                   │
│  docs/ai-cto/REVIEW-QUEUE.md                             │
└─────────────────────────────────────────────────────────┘
```

### 评判

| 维度 | 评分 | 说明 |
|---|---|---|
| **简洁性** | 🟢 9/10 | 没有 web server / 没有微服务 / 没有 ORM — 一切跑在文件系统 |
| **可恢复性** | 🟢 8/10 | SQLite 事务 + .bak 备份 + git 双层防护 |
| **跨 Era 一致性** | 🟡 6/10 | souls / titans 跨 Era 设计正确，但端到端未实测 |
| **观察性** | 🟡 5/10 | site/ 静态页面骨架存在但未与主流程绑定；无运行时 metric |
| **配额可控** | 🟠 4/10 | codex-bridge 每次 commit 可能触发，business-paths.txt 决策悬而未决 |
| **可扩展性** | 🟢 8/10 | Phase 1→4 路径在 design_v2.md 中清晰，schema 预留扩展空间 |

### 理想架构 vs 当前差距

```diff
理想：
- Era 切换全自动（era-end → archive → spawn era_NN+1 → 角色记忆按 persistence_mode 分流）
- 每 tick 后异步触发轻量级一致性 check（lore 矛盾 / 时间线倒流 / 角色 OOC）
- Narrator 输出经独立 reviewer agent 二次过滤（§48 跨模型 review）
- 可视化 site 自动从 eras/ 重建，提供读者视角入口

当前：
- Era 切换端到端未实测
- tick 内一致性 check 仅靠 narrator 自我连贯（无独立 reviewer agent）
- codex-bridge 仅在 commit 时跑（粒度太粗）
- site 骨架存在但 build_site_data.py 未自动调度
```

---

## 🔄 根本性改变（按服务最终产品的程度排序）

### 改变 1：Era 切换端到端流水线 🔴 P0

**改动**：在 `era-end` skill 中明确实现：
1. 备份当前 era 的 state.db → state.db.final.bak
2. 写 doomsday.md（本 Era 终末叙事）
3. 调 `init_db.py --target eras/era_NN+1/state.db` 创建新 Era
4. 复制 souls / titans 表（state 重置）
5. 为每个 soul 按 persistence_mode 生成 incarnations 行（full=完整记忆 / seed=1-2 句残响 / wiped=纯空白）
6. eternal/chronicler_log.md append Era N 的总结
7. eternal/循环者记忆.jsonl append 白厄类记忆压缩

**收益**：直接验证产品愿景中"三档记忆"的核心机制。
**风险**：错误 spawn 可能丢失 era_001 状态。
**缓解**：先复制到 eras/era_002.test/，验证后再正式切换。
**成本**：1-2 个 tick 的实现 + 1 次端到端跑通。

### 改变 2：Narrator 二次过滤 reviewer agent 🟠 P1

**改动**：narrate skill 在写完一卷 chronicle 后，调一次"独立 reviewer agent"按 [.claude/rules/narrator-style.md](../../.claude/rules/narrator-style.md) §十检查清单 8 项打分。任一项不过 → 自动改写。

**收益**：风格稳定性从"凭印象"升为"可量化"。
**风险**：增加每卷生成成本（~30%）。
**缓解**：reviewer 用 Sonnet（快），不每周末都跑（每 3 卷一次）。

### 改变 3：site/ 自动化 🟡 P2

**改动**：era-end skill 末尾自动 `python scripts/build_site_data.py`。
**收益**：可视化反馈环活起来，便于人类读者验收。
**风险**：极低（site 是只读产物）。

### 改变 4：codex-bridge 触发粒度精细化 🟠 P1

**改动**：把 business-paths.txt 拆成两层 — `output/编年史卷/*.md` 触发（narrate 后）、`eras/era_*/state.db` 不触发（避免每 tick 烧）。

**收益**：保留跨模型 review 价值 + 控制配额。
**风险**：可能漏掉 narrator 串风格但 chronicle.md 没改的情况（极少发生）。

---

## 💡 创新机会

### 1. **永劫回归数学化**（Phase 4，远景）

不止把"33,550,336 次循环"作为 lore 设定 — 在 Phase 4 实际让某些 agent（白厄 + 昔涟）的决策**带几十次循环的统计回归**。例如：白厄今天选择 X 时，先在内部模拟 5 个变体，挑收敛到"过去循环中最常发生的"那个。这把"完美数 = 2¹² × (2¹³ - 1)"从美学符号升为决策机制。

### 2. **"读者反馈"agent**（Phase 2-3）

在 Phase 2-3 引入一个"虚拟读者"agent — 它的角色是"第一次读这段编年史的人"，每 3 卷给出"哪一段读不懂 / 哪个角色印象不深"的反馈。narrator 在下卷时主动针对这些点强化。

### 3. **跨 Era 主题渗透**（Phase 3-4）

在 souls 表加 `theme_arc` 字段，描述某个 soul 在 33,550,337 次循环中的"主题弧"（例：白厄的弧 = "孤独 → 偏执 → 救赎"）。每 Era 的 incarnation 在表演时携带这个弧的当前阶段，让长尺度演化有方向感。

---

## 🛠️ 技术选型挑战

| 当前 | 远景需求 | 是否需要替换？ |
|---|---|---|
| **SQLite** | 单用户 + 文件系统 + ≤ 100 万行/Era | ❌ 不换 — 完美适配 |
| **Python 3.x（仅套壳）** | 不写 LLM 调用 | ❌ 不换 |
| **markdown / jsonl** | 人类可读 + Claude 可读 | ❌ 不换 |
| **bash + sqlite3 CLI** | tick 内查询 | ❌ 不换 |
| **静态 HTML + JS（site/）** | 浏览编年史 / 关系图 / 时序 | 🟡 可选升级 — 如果 Phase 3+ 想加交互式时间线，考虑 D3 / Observable |
| **codex CLI 0.125** | gpt-5.5 跨模型 review | 🟡 监控 — 如 codex 升级或弃用，需走 OpenAI API 备份方案 |

**没有要替换的核心栈** — 这是项目设计的胜利。

---

## ⚡ 被忽视的性能金矿

| 性能点 | 当前状态 | 改进 |
|---|---|---|
| **tick 内 SQLite 查询** | 每 tick 扫 incarnations + relationships + memory | 加 `(era_id, signal_id)` 复合索引；现 100 角色还撑得住，Phase 3 上 12 + NPC 时必加 |
| **角色 memory_<era>.jsonl 增长** | append-only，每 tick +1 行 | Phase 3 时若超 1000 行 → 加 summarization：每 50 tick 把前 50 tick 压缩为 1-2 行残响 |
| **chronicle.md 累积** | 每周末新增 1 卷 | 远景超 100 卷时 → 分成 `output/编年史卷/卷_001-010.md` 等批次目录 |
| **Claude context 加载** | tick 时读 lore + persona + memory | 不必每 tick 重读整个 lore 目录；prompt cache 友好性已隐式利用 |

---

## 🏗️ 工程改进

| 项目 | 现状 | 目标 |
|---|---|---|
| **CI/CD** | ❌ 无 | 🟢 不需要 — 单用户私人项目，无外部消费者 |
| **监控** | ❌ 无 | 🟡 加一个 `eras/era_NNN/metrics.json` 记 tick 时长 / 配额估算 |
| **错误处理** | 🟡 SQLite 事务包裹，markdown 写入无 backup | 🟢 加 `daily_log/tick_NNN.md.bak`（覆盖前备份） |
| **配置管理** | ✅ settings.json + .local.json + business-paths + forbidden-paths | 完善 |
| **DX** | 🟢 6 skills + 20 cto-* commands + statusline | 完善 |
| **文档** | 🟢 CLAUDE.md / AGENTS.md / docs/design_v2.md / lore/ + 4 narrative rules | 完善 |
| **回归测试** | ❌ 无 eval / 无 golden trajectory | 🟠 写 1-2 条 eval（如"era_001 跑完后 era_002 spawn 时 Kalos618 的 memory 必为 wiped"） |

---

## 🗺️ 架构演进路线图

```
Phase 0 (DONE 100%):
  - 骨架 + lore 数据库 + SQLite schema + 6 skills + 4 rules
  - ai-playbook v3.6.2 接入

Phase 1 (CURRENT 30%):
  - [P0] Era 切换端到端流水线
  - [P0] era_001 跑通 100 tick
  - [P1] 4 角色 persona 充实 + memory_001.jsonl 累积
  - [P1] codex-bridge 触发粒度精细化
  - [P2] site/ 自动化更新

Phase 2 (远景):
  - + 万敌 / 遐蝶 / 海瑟音 角色
  - + 焚火之人 cross-Era agent
  - + 悬锋城 + 斯缇科西亚 城邦
  - + reviewer agent（narrator 二次过滤）
  - + "读者反馈"agent

Phase 3 (远景):
  - + 完整 12 半神 + 7 城邦
  - + 火种试炼 / 夺取机制
  - + 预言系统（prophecies 表激活）

Phase 4 (远景):
  - + 13 号昔涟（记忆反向流动）
  - + 永劫回归数学（决策的统计回归）
  - + 跨 Era 主题渗透（theme_arc）
  - + 大终局 / 自我加冕剧情
```

---

## 🎯 如果只能做三件事（按对最终产品落地影响排序）

### 1. 跑通 era_001 → era_002 端到端（Era 切换 + 三档记忆分流）🔴 P0

**为什么**：这是产品愿景的核心机制。不跑通这一步，后面所有 Phase 都建立在沙地上。
**怎么做**：在 era-end skill 中明确实现 7 步流水线（见上文「改变 1」）。
**验收**：era_002 spawn 后，Kalos618 在 era_002 的 incarnations.memory_carryover 为 'wiped' 或 1-2 句压缩残响；NeiKos496 为 'full'；eternal/chronicler_log.md 多 1 段总结。

### 2. 充实 4 角色 persona + 跑出 1 卷可读 chronicle 🟠 P1

**为什么**：narrator 风格再好，没有"具体角色"做依托就是空架子。
**怎么做**：每个角色至少 8-10 句 persona + 3 句信条 + 与其他 3 人的关系刻画 + 跑 7 tick 看一卷。
**验收**：narrator 输出的 1 卷 chronicle.md 通过 [narrator-style.md](../../.claude/rules/narrator-style.md) §十的 8 项自检 ≥ 6 项。

### 3. 决策 business-paths.txt 配额策略 🟠 P1

**为什么**：codex-bridge 是项目的"跨模型审核"差异化卖点，但烧配额会拖死项目。
**怎么做**：跑 1 次对照样本 — 同一 commit，让 Claude 和 codex 分别给 narrator 输出打分；如 codex 中文质量 < Claude → 注释 business-paths.txt；如 ≥ Claude → 改为只触发 chronicle.md 路径。
**验收**：3 个 Era 跑完后 codex 配额消耗 < 月度上限的 30%。

---

## 🔌 模型路由（手册 §14.1 适配叙事场景）

| 任务 | 执行者 | 模型 | 说明 |
|---|---|---|---|
| **CTO 规划 / 架构 / 八维审核** | Claude Code | Opus 4.7 | 当前会话 |
| **Narrator 写卷**（古希腊悲剧调）| Claude Code | Opus 4.7 | 长篇创作 + 风格连贯 |
| **Agent 扮演决策**（角色今天做什么）| Claude Code | Sonnet 4.6 | 4 半神并行扮演 |
| **SQLite query / 文件批量** | Claude Code | Haiku 4.5 | DB / 杂活 |
| **跨模型 review**（八维） | 委派 codex CLI | gpt-5.5 | Stop hook 异步触发 |
| **角色 persona 生成** | Claude Code | Sonnet 4.6 | 一次性生成 |
| **Reviewer agent**（Phase 2）| Claude Code | Sonnet 4.6 | narrator 输出二次过滤 |

**禁止**：任何 Python 文件中 `import anthropic` 或 OpenAI 客户端调用。

---

## 📊 SLO 草案（手册 §43）

| 指标 | 目标 | 当前 | 备注 |
|---|---|---|---|
| 单 tick Claude 响应时长 | < 60s | ≈ 3-8 min（21 tick 经验，超目标）| Phase 1 实测；目标需重定（Opus 推理本质偏慢） |
| Narrator 1 卷 chronicle 时长 | < 5min | ≈ 8-15 min（4 卷经验，超目标）| 8K-10K tokens 输出；目标需重定 |
| Era 切换完整流水线时长 | < 2min | ≈ 2-3 min（实测一次 era_001→era_002）| 接近达标，含备份 + spawn + 记忆分流 |
| codex-bridge 配额消耗 | < 30% / 月 | < 5% / 月（仍极低，可能 codex CLI 未在用）| 取决于 business-paths 决策 |
| 一致性 check 漏报率 | < 10% | 0%（eval 2/2 PASS，但 sample 量太小）| 需扩展 golden trajectory 至 ≥ 10 case |

---

## 🔐 红线（与 [CONSTITUTION.md](CONSTITUTION.md) 一致）

- ❌ 任何 Python `import anthropic` 或 LLM 调用
- ❌ 直接修改 [lore/](../../lore/)（CANON）
- ❌ 直接 SQLite 而绕过 skill
- ❌ Narrator 用现代俚语 / 技术术语
- ✅ 自由更新 `output/` `eras/` `characters/` `eternal/`
- ✅ 编辑 `docs/ai-cto/`（CTO 元层）
