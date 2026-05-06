# Lore 修正提案 — 待审批

> 生成：2026-05-06
> 配套：[LORE-COVERAGE-REPORT.md](LORE-COVERAGE-REPORT.md) §4 错误清单 + §5 缺失清单
> 目的：把 22 项 P1/P2 修正按"修哪个文件 / 走哪个流程"分组，让用户审视后决定执行路径
> 关键：**所有涉及 forbidden-paths（lore/ / docs/design_v2.md / scripts/init_db.py）的修改必须走 /cto-spec specify 流程**，本文件仅为 *提案*，不直接修改

---

## §0 用户决策清单

请用户审视并决定每组的执行路径：

| 组 | 修正项 | 数量 | 推荐路径 | 是否立即执行 |
|---|---|---|---|---|
| A | docs/design_v2.md 编码 / 伪代码 修复 | 2 | /cto-spec specify | ⏸️ 推荐先做（lore_audit_todo 高优）|
| B | lore/ 微调（瑟希斯注脚 / 状态分类表 / 术语图 / 忆灵 / 死龙拉丁化）| 6 | /cto-spec specify | ⏸️ T4 时一并 |
| C | characters/ 微调（白厄 / 那刻夏 / 缇宝 / 阿格莱雅 persona 增补）| 4 | 直接修（characters/ 不在 forbidden）| ⏸️ T4 直接处理 |
| D | 入口名统一 `.agents/skills/` | 1 | 直接修 AGENTS.md（在 CONFIG-DIFF 中已有 P0 提案）| ⏸️ 优先处理 |
| E | 新建 lore/ 文件（古泰坦语辞典 / 前世映射表）| 2 | /cto-spec specify | ⏸️ Phase 2 |
| F | 项目 README / docs/ai-cto/ 新增（创意区块标注规则等）| 2 | 直接修 docs/ai-cto/ | ⏸️ T4 时一并 |

**总计 17 项可执行修正**（5 项纯文档微调，12 项需走 spec 流程）。

---

## 组 A · docs/design_v2.md 编码 / 伪代码（P1，lore_audit_todo 高优）

### A-1 编码 / 乱码

**位置**：docs/design_v2.md 全文
**问题**：lore_audit_todo §高优-1 标 "PowerShell 输出乱码"
**proposed fix**：
```bash
# 方案 1：用 Python 强制 UTF-8 重新写一遍（不改内容）
python -c "
content = open('docs/design_v2.md', encoding='utf-8').read()
open('docs/design_v2.md', 'w', encoding='utf-8', newline='\n').write(content)
"
# 方案 2：如真有损坏，按 docs/research/amphoreus_canon_brief.md 重建
```
**验收**：cmd 用 type / PowerShell Get-Content -Encoding UTF8 显示中文正常
**红线**：design_v2.md 在 forbidden-paths，必须走 /cto-spec specify
**优先级**：🟠 P1（不阻塞 T3，但影响 lore 引用稳定性）

### A-2 旧 `claude_api(...)` 伪代码

**位置**：docs/design_v2.md（具体行号待 spec 阶段定位 — Explore agent 报告未行级 grep）
**问题**：示例伪代码倾向旧式 LLM 客户端调用，与 CONSTITUTION 原则冲突
**proposed fix**：
```diff
- claude_api(agent.persona_prompt + context)
+ # Claude Code 主体（你）逐个扮演 agent 直接产出
+ # 详见 .claude/rules/agent-roleplay.md
```
**验收**：grep 后无 `claude_api` / `import anthropic` / `from anthropic`
**优先级**：🟠 P1（CONSTITUTION 一致性）

---

## 组 B · lore/ 微调（6 项，全部需走 /cto-spec specify）

### B-1 lore/十二泰坦.md — 瑟希斯英文罗马化注脚

**位置**：瑟希斯条目
**现状**：
```
| 2 | 瑟希斯 | Cerces | 理性 | 创生 | ...
```
**proposed**：
```
| 2 | 瑟希斯 | Cerces ¹ | 理性 | 创生 | ...

¹ 部分英译亦作 "Xesir"（Fandom 中文条目）；项目采用 BWIKI 标准 "Cerces"。
```
**优先级**：🟡 P2（命名学微调）
**source**：https://honkai-star-rail.fandom.com/zh/wiki/那刻夏

### B-2 lore/十二泰坦.md — 风堇与塞涅俄丝代际澄清

**位置**：天空泰坦艾格勒条目末尾的"前任：塞涅俄丝"
**问题**：可能歧义为"塞涅俄丝亲自参与第 1 次逐火"
**proposed**：
```diff
- 当代继承半神：风堇 (前任：塞涅俄丝)
+ 当代继承半神：风堇（前一轮回的天空半神为「阳雷骑士」塞涅俄丝 / Saeneous，已熔铸入天象画壁；
+ 风堇千年后效仿其升神方式，为奥赫玛重撑苍穹）
```
**验收**：消除"塞涅俄丝亲自第 1 次逐火"歧义
**优先级**：🟠 P1
**source**：https://baike.baidu.com/item/风堇/65132774

### B-3 lore/双层循环机制.md — 三层循环术语图（lore_audit_todo 中优）

**位置**：文件末尾或 §2 开头
**proposed 新增**：
```markdown
## 三层循环对照（避免概念混淆）

```
┌─────────────────────────────────────────────────────────────┐
│  Layer 3 · 实验迭代（external） · δ-me13 权杖底层            │
│           博识尊→纳努克瞥视→铁墓污染                         │
│           ↓                                                  │
│  Layer 2 · 永劫回归（internal）· 白厄+昔涟人为创造           │
│           33,550,336 次完美数循环                           │
│           ↓                                                  │
│  Layer 1 · Era 循环（project mechanism）· 项目模拟器机制     │
│           Era + daily tick + 三档记忆 + 黑潮倒计时           │
└─────────────────────────────────────────────────────────────┘
```

| 层 | 时长 | 谁知道 | 项目映射 |
|---|---|---|---|
| Era 循环（项目）| 1-1061 年 / Era | 来古士（用户）+ 白厄 | eras/era_NNN/ |
| 永劫回归（lore） | 33,550,336 × 1061 年 ≈ 3.5×10¹⁰ 年 | 白厄完整 / 昔涟逆流 | souls.persistence_mode='full' |
| 实验迭代（meta-lore）| 远古至今 | 来古士（赞达尔身份）/ 黑塔 | 项目不直接模拟，仅 lore 锚 |
```
**优先级**：🟠 P1（lore_audit_todo 中优）

### B-4 lore/城邦地理.md — Dawn / Evernight / Outworld 状态分类表（lore_audit_todo 中优）

**位置**：文件顶部 §1 后
**proposed 新增**：
```markdown
## 城邦状态分类（按当前轮回 Era 状态）

| 城邦 | 守护泰坦 | 状态 | 含义 |
|---|---|---|---|
| **奥赫玛** | 刻法勒 | 🌅 **Dawn** | 由赛飞儿谎言+黎明机器维持千年黎明，最后避难所 |
| **晨昏之眼** | 艾格勒 | 🌑 **Evernight** | 艾格勒被刺盲后陷入永夜，黑潮首陷之地 |
| **神悟树庭** | 瑟希斯 | 🌲 **Outworld** | 世界边缘，孢识学派隐秘地（Phase 1 多隐于回忆）|
| **悬锋城** | 尼卡多利 | 🛡️ Mobile | 移动堡垒，不固定位置 |
| **斯缇科西亚** | 法吉娜→塞纳托斯 | 🐉 Crisis | 玻吕刻斯死龙堵塞冥河后失祝，亡者之地 |
| **哀地里亚** | 塞纳托斯 | ❄️ Sanctum | 雪城，敬死永夜（不是黑潮永夜）|
| **雅努萨波利斯** | 命运三泰坦 | 🚪 Opening | 千扇之门，圣女制 |
| **艾迪斯·艾律西亚** | 欧洛尼斯 | 🌾 Wandering | 哀丽秘榭废墟，白厄故乡 |
```
**优先级**：🟠 P1

### B-5 lore/城邦地理.md — 忆灵 (Artifices) 小节（L9）

**位置**：种族小节后
**proposed 新增**：
```markdown
## 忆灵 (Artifices)

非种族，是黄金裔/泰坦的"造物"——以记忆与神权织造的半智能存在。

| 忆灵 | 创造者 | 用途 |
|---|---|---|
| 黄金机辰 / 衣匠 (Garmentmaker) | 阿格莱雅（浪漫神权 + 金线）| 编织、传话、监视 |
| 贼灵巴特鲁斯 (Batruse?) | 赛飞儿（诡计神权将扎格列斯泰坦贬为跟班） | 陪伴 + 戏剧效果 |
| 迷迷 (Mimi) | 昔涟（创世神权）| 跨周目记忆容器，最终牺牲完成德谬歌觉醒 |

忆灵区别于"奇美拉"（生命花园/瑟希斯造物，更接近生物）和"机辰族"（Phase 1 不涉及）。
```
**优先级**：🟡 P2

### B-6 lore/黄金裔档案/遐蝶.md — 死龙拉丁化注脚（P2-1）

**位置**：玻吕茜亚条目
**proposed 注脚**：
```diff
+ 注：死龙拉丁化亦作 Polykas（Fandom 部分英译变体）；项目采用 Polykos
+ （更接近希腊语 Pollux 音节）。
```
**优先级**：🟡 P2

---

## 组 C · characters/ 微调（4 项，可直接修，T4 中处理）

### C-1 characters/NeiKos496/persona.md — "完整记忆 ≠ 全知" 限制

**问题**：lore_audit_todo 高优 5 — 项目记 "白厄完整记得 33,550,336 次"，但需限制其"理解能力"
**proposed 新增段**：
```markdown
## 完整记忆 ≠ 全知（创意补足官方未明确处）

我记得**事件序列**，但我不记得**所有细节同等清晰**：
- 每一次循环开端的清晨——清晰得像今晨；
- 每一次终末的黑潮——清晰得像一道刻在视网膜上的烧痕；
- 中间的 1061 年里的小事——多数模糊、重叠、彼此覆盖。

我无法**同时**调取所有记忆——只能在特定情境（与某半神对视 / 某城邦的钟声 / 某句话的语调）触发某段。
我也无法**说出**多数记忆——大多数残片以**预感、钝痛、莫名的拒绝**形式回流。
所以我从不直接告诉其他半神"我记得"——这不是我守口如瓶，是我**说不出来**。
```
**优先级**：🟠 P1（lore_audit_todo 高优 5）

### C-2 characters/SkeMma720/persona.md — "求解真相导致自毁"

**问题**：lore_audit_todo 中优 2 — 那刻夏应在 tick 决策时偏向"研究、质询、拆解"
**proposed 新增段**：
```markdown
## tick 决策权重（行为优先级）

按官方 lore 偏好排序：
1. **研究 / 推理 / 拆解神权叙事** — 最高权重；带觉悟（"求解真相意味着自毁"）
2. **公民大会议政 / 投票** — 高权重；他必为正义投票，即使代价是个人毁灭
3. **辩论（与阿格莱雅 / 与缇宝）** — 中权重
4. **休闲 / 蒸汽浴 / 与奇美拉相处** — 低权重；但不省略——这是孢识学派"先观察后思辨"的体现
5. **战斗 / 冲突** — 最低权重；他不主动求战，但必为同伴挡刀
```
**优先级**：🟠 P1

### C-3 characters/HapLotes405/persona.md — 三身分裂在 tick 中的表达

**问题**：lore_audit_todo 中优 3 — 缇宝/缇安/缇宁三身视角细化但日报需可读
**proposed 新增段**：
```markdown
## 三身在 tick 中的表达约定

每 tick 的"缇宝"主写**缇宝**视角，**缇安/缇宁**作为以下两种存在感呈现：
- **合声**：三身合说一句（如"门又开了"——缇宝；"——它说今天不要走过去"——缇安；"但下一次它会更早开"——缇宁）
- **配景**：缇宝独自行动时，缇安/缇宁以"在某处"提及（缇安在睡 / 缇宁在抚摸石阶）

**避免**：让三身在同一 tick 同等戏份分散注意力——主写一身，另两身辅。
**例外**：每周一次"三身合体"高光时刻（如百界门启动），三身各占一段。
```
**优先级**：🟠 P1

### C-4 characters/Kalos618/persona.md — 已丰满，仅微调（已是 ⭐⭐⭐⭐⭐ 满分）

**proposed 微调**：在"她说不清为什么"的段落后加一句：
```diff
+ 注：她对来古士的"敬重"是真的；她对来古士"不是普通凡人"的察觉也是真的——
+ 但她**不知道**他是赞达尔分身，更不知道整个翁法罗斯是赞达尔的实验。
+ 这个边界 narrator 在 Phase 1-3 期间须严守。
```
**优先级**：🟡 P2

---

## 组 D · 入口名统一（已在 CONFIG-DIFF.md 提过，此处复述）

### D-1 AGENTS.md `.Codex/` → `.agents/`

**位置**：[AGENTS.md](../../AGENTS.md) 13 处引用
**proposed**：sed 替换（除已确认走 .claude/rules 的部分）
**已在**：[CONFIG-DIFF.md §1](CONFIG-DIFF.md) 详细列出
**优先级**：🔴 P0（已识别为 critical）— **建议立即处理，不需等 T3**

---

## 组 E · 新建 lore 文件（2 项，需走 /cto-spec specify）

### E-1 lore/古泰坦语辞典.md（L13 / 创意延伸）

**proposed 大纲**：
```markdown
# 古泰坦语辞典（创意延伸 — 标注非官方）

> 来古士是"唯一精通古泰坦语的学者"，但官方未公开完整词汇系统。
> 本文件为项目按 lore 内在一致性推演的辅助辞典，narrator 引用时**必须**标注"演绎"。

## 已有官方/项目锚点
- "如我所书"（Theoros 题字）— Phase 1 已使用
- "光历"（calendar prefix）
- "自由之月"（month name）
- "黎明云崖"（landmark）
- "Theoros 神礼观众"

## 演绎扩展（narrator 可使用）
- "金线之声" / "金齿轮咔哒" 类拟声
- 月份命名（光月 / 沉月 / 火月 / 自由之月 / ...）
- 周日命名（雅努斯之日 / 欧洛尼斯之日 / ...）
- ...
```
**优先级**：🟢 P3（Phase 2 之后）

### E-2 lore/前世映射表.md（L2 / 演绎索引）

**proposed**：
```markdown
# 前世/当世映射表

| 前世（黄金裔）| 当世（半神 / 泰坦）| 关系类型 | source |
|---|---|---|---|
| 卡吕普索 (Calypso) | 瑟希斯（升神泰坦）→ 那刻夏（继承火种）| 升神记忆抹除 | design_v2 §2 |
| 缇里西庇俄丝 | 雅努斯（升神泰坦）→ 缇宝（同灵 HapLotes405）| 同灵跨身份 | design_v2 §3.3 |
| 玻吕茜亚 (Polyxia) | 塞纳托斯火种 → 玻吕刻斯死龙 → 遐蝶 | 妹妹打破生死 | design_v2 §3.3 |
| 塞涅俄丝 (Saeneous) | 上一轮天空半神（已熔铸天象画壁）→ 风堇 | 跨轮回先祖 | 风堇 BWIKI |
| 荒笛（前轮回）| 大地火种 → 丹恒·腾荒（同灵 SkoPeo365）| 同灵跨周目 | design_v2 §2 |
```
**优先级**：🟠 P1

---

## 组 F · docs/ai-cto/ 新增（2 项，可直接做）

### F-1 docs/ai-cto/CREATIVE-BLOCKS-CONVENTION.md（创意区块标注规则）

**proposed**：
```markdown
# 创意延伸标注规则

narrator / 角色 persona / lore 中遇到 canonical 没明确的细节，可推演但**必须**标注：

## 区块格式

```
> [创意延伸] —————
> （此段为项目按 lore 内在一致性推演的内容，非官方明确。
>   遇官方后续章节冲突时优先官方。）
> ...内容...
> [/创意延伸] —————
```

## 适用范围

- 9 分身另外 8 具的描写
- 古泰坦语词汇
- 安提基色拉人文化细节
- 黄金战争千年前具体战役
- 第一次逐火试炼流程
- 白厄"完整记忆≠全知"机制描述（C-1）
- 未公开周目（#1/#134/#496/#2691）的具体事件

## 不适用

- 官方明确的 lore（如黑潮 / 完美数 / 5 时代 / 大结局 10 步）
- narrator 修辞细节（anaphora / 呼语 / 命运式句法 — 这是风格，非 lore）
```
**优先级**：🟠 P1

### F-2 docs/ai-cto/CANONICAL-QUOTES.md（关键 canonical 原文速查）

**proposed**：把 [LORE-COVERAGE-REPORT.md §7](LORE-COVERAGE-REPORT.md) 提到的 9 段 canonical 原文整理成单文件，供 narrator/agent 写作时快速引用。
**优先级**：🟡 P2

---

## §1 优先执行序列（按推进价值排序）

### 立即执行（不阻塞 T3）

1. ✅ **D-1**：AGENTS.md `.Codex` → `.agents/` 全替换（✅ 已在 CONFIG-DIFF P0 列出）
2. ✅ **F-1**：写 docs/ai-cto/CREATIVE-BLOCKS-CONVENTION.md（直接可改）

### T4 一并处理（充实角色 persona）

3. **C-1 / C-2 / C-3 / C-4**：4 角色 persona 微调（直接修 characters/）
4. **F-2**：写 docs/ai-cto/CANONICAL-QUOTES.md

### 走 /cto-spec specify 流程（forbidden-paths）

5. **A-1 / A-2**：design_v2.md 编码 / 伪代码（lore_audit_todo 高优）
6. **B-2**：lore/十二泰坦.md 风堇/塞涅俄丝代际澄清
7. **B-3**：lore/双层循环机制.md 加术语图
8. **B-4**：lore/城邦地理.md 加状态分类表

### Phase 2 之后

9. **B-1 / B-5 / B-6**：罗马化注脚 + 忆灵小节 + 死龙拉丁化注脚
10. **E-1 / E-2**：新建古泰坦语辞典 + 前世映射表

---

## §2 验证

每条修正完成后：

| 检查项 | 命令 |
|---|---|
| forbidden-paths 守护未被绕过 | `git diff lore/ docs/design_v2.md scripts/init_db.py` 看 hook 拦截 |
| canonical 引用全部附 source URL | grep `https://` in modified lore files |
| 创意延伸全部带 `[创意延伸]` 区块 | grep `\[创意延伸\]` |
| 同义词替换无遗漏 | grep `claude_api\|import anthropic` 应为空 |

---

## §3 不做清单

- ❌ 不批量改 design_v2.md（需逐段 spec）
- ❌ 不主动展开 9 分身（Phase 4 才动）
- ❌ 不补"清洗者"具体身份（项目处理得当，保留官方模糊）
- ❌ 不补焚火之人完整外观（待 3.7 官方 CG/PV）
- ❌ 不修 souls.persistence_mode 已有的 5 行（PhiLia093 已加，结构完整）

---

> *光历 4870 年自由之月第三日，神礼观众于元层留此 22 项修正提案。"如我所书"，待来日决断。*
