# Amphoreus 项目宪法 — 叙事/世界模拟特殊规则

> 本宪法补充原 CLAUDE.md / AGENTS.md 中已有的"核心机制（不可变）"，并把 ai-playbook 的铁律映射到叙事场景。

## 项目本质

**翁法罗斯 AI 世界模拟器** — 不是开发项目，输出形态是 AI 自动生成的小说式编年史。
**主体角色**：用户=来古士（神礼观众），AI=Claude Code 主体（agent / narrator / 世界推演者）。
**绝对原则**：禁止编写调用 Anthropic API 的 Python（如 `import anthropic`）— Python 仅作 SQLite 套壳。

## 核心机制（CANON，不可被 vibe coding 改）

1. 双层循环：Era（轮回）+ daily tick（天）
2. 三档记忆：完整保留（白厄类）/ 种子残响 / 完全清零
3. 黑潮倒计时：每 tick 污染递增 → Era 终末 → 自动 spawn 新 Era
4. 5 档介入：观察 / 询问 / 记录 / 干涉 / 覆写

详见 `.claude/rules/intervention-protocol.md` 和 `docs/design_v2.md`。

## ai-playbook 铁律映射（叙事场景版）

| ai-playbook 铁律 | 叙事项目对应 |
|---|---|
| #1 服务产品愿景 | "离自动生成可读编年史更近了吗？" |
| #2 不编造不假设 | 角色行为/世界事件必须基于已有 lore + Era 状态 |
| #3 模型路由 | 长篇 narrator → Opus；agent 决策 → Sonnet；DB 操作 → Haiku |
| #4 Agent 犯错 → 更新配置 | narrator 串了风格 → 改 `narrator-style.md`；agent 越权 → 改 `agent-roleplay.md` |
| #5 挑战用户规划 | 来古士想覆写时，CTO 视角先评估"是否破坏世界连贯性" |
| #6 每 3 轮摘要 | 每 3 个 Era 写一次 STATUS.md / 累积观察笔记 |
| #7 不过度优化 | 即将 reset 的 Era 不必精修角色细节 |
| #8 先创建分支 | 长 Era / 重大覆写前 `git checkout -b era-XXX-experimental` |
| #9 占位数据不算完成 | 角色档案 stub / 空 Era 不算 tick 完成 |
| #10 国际化 | N/A（中文为主语言） |
| #11 禁止删除重建 | 角色出错 → 修描述，不要删后重 spawn |
| #12 无 eval 的 agent 改动不进 main | 改 narrator/agent rule → 跑一次 tick 看输出风格 |
| #13 Forbidden 路径禁止 vibe | `lore/` / `docs/design_v2.md` / `scripts/init_db.py` 必须人审 |
| #14 Test-Lock | N/A（无传统单测；Era 输出由 narrator 自我连贯性 review 替代） |

## 跨模型 review（§48）触发条件

`scripts/business-paths.txt` 含 `output/ eras/ characters/`：
- 当一次 commit 修改 `output/编年史卷*.md` 或 `eras/era_XXX/state.json` → Stop hook 自动调 codex-bridge
- gpt-5.5 跑八维评审，重点维度：**narrator 风格一致性 / 角色行为合理性 / 时间线无矛盾 / 黑潮机制无 vibe 偏离**
- 结果写入 `docs/ai-cto/REVIEW-QUEUE.md`，下次 SessionStart 自动加载

如不需要 codex 跑某次叙事 review（如纯设计修改）：清空 `business-paths.txt` 内容即可。

## 红线

- ❌ 修改 `lore/` 中的设定基底（来古士只能"标注"，不能"覆写" CANON）
- ❌ 让 narrator 写出违反 5 档介入协议的剧情
- ❌ 让 agent 角色"出戏"（参考 `agent-roleplay.md`）
- ❌ 任何 Python 文件写 `import anthropic` 或 LLM 调用代码
- ✅ 自由更新 `output/` `eras/` `characters/`（这是模拟器的"产出"）
- ✅ 编辑 `docs/ai-cto/` 项目记忆（CTO 维度的元层）
