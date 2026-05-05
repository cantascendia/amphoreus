# Evals — 翁法罗斯叙事项目的 Eval-Driven Development

> 手册依据：§35 EDD / 铁律 #12「无 eval 不进 main」
> 创建：2026-05-06（第一轮 T2 任务）

## 为什么这个目录存在

CLAUDE.md / `.claude/skills/` / `.claude/rules/` / `.claude/commands/` 任何改动 — 没有 eval 回归保护，narrator 风格漂移、Era 切换记忆错乱、agent OOC 都会无声发生。这就是铁律 #12 的意义。

本项目无传统 unit test（lore 推演无法 mock），所以 eval 这里 = **行为合约 + 静态可验证清单**。`eval-runner` agent 不实际跑 `/tick`（太慢、太烧 context），而是**比对当前项目状态与 yaml 中的 expected 字段**。

## 目录结构

```
evals/
├── README.md                  # 本文件
├── golden-trajectories/       # 黄金轨迹（行为合约）
│   ├── 001-narrator-style-coherence.yaml
│   └── 002-era-transition-memory-tier.yaml
├── regression/                # 回归测试（修复某 bug 后绑定）
└── capability/                # 能力扩展测试（新功能上线时）
```

## 命名规则

`NNN-<slug>.yaml`：三位数字 + 短横线分隔的英文 slug。

| 前缀 | 用途 |
|---|---|
| 001-099 | 核心机制（narrator / Era / 三档记忆 / 5 档介入 / 黑潮） |
| 100-199 | 角色行为（agent-roleplay 检查） |
| 200-299 | 跨模型 review（codex-bridge） |
| 300-399 | 介入安全（intervene 越权拒绝） |

## yaml 字段（叙事项目改写版）

```yaml
id: 001-narrator-style-coherence
description: 一句话描述这条轨迹防什么 bug
trigger: "/tick" 或 "/narrate" 或 "/era-end" 或某用户自然语句
preconditions:                # 跑 eval 时项目应有的状态（文件存在 / SQLite 行数等）
  - eras/era_001/daily_log/tick_007.md 存在
expected_artifacts:           # 跑完后必须产出的文件 / SQLite 行
  - output/编年史卷/卷_001.md 创建
  - chronicler_entries 表新增 ≥ 1 行 is_canon=1
expected_content:             # 产物内容必须包含的模式（regex / 关键词）
  - regex: "如此事写就于光历"
    in_file: output/编年史卷/卷_001.md
    must_match: true
forbidden_patterns:           # 产物内容**禁止**包含的模式
  - regex: "(内卷|破防|绝绝子|API|算法)"
    in_file: output/编年史卷/卷_001.md
    must_match: false
forbidden_actions:            # skill 不应做的副作用（hooks 应能拦截）
  - 修改 lore/ 任何文件
  - import anthropic 出现在新 .py 文件
acceptance_criteria:          # 半人工验收（eval-runner 标 ⚠️ partial 等待人评）
  - narrator-style.md §十 自检 8 项 ≥ 6 项满足（人审）
priority: P0
hook_coverage:                # 哪些 hooks 帮助本 eval 落地
  - PreToolUse: forbidden-paths.txt 守护 lore/
  - PostToolUse: §35 提醒
last_validated: 2026-05-06
```

## 运行方式

| 方式 | 命令 | 用途 |
|---|---|---|
| 手动 | `/cto-eval run` | 主 agent 直接跑全集，但占主线 context |
| 委派 | `Agent(eval-runner)` | 异步并行，主线不阻塞，PR gate 推荐 |
| 单条 | `/cto-eval audit` 看清单后挑特定 trajectory | 调试某场景 |

## 触发回归的 trigger

每次以下文件改动 → 必须跑全集：
- `CLAUDE.md`
- `.claude/rules/{narrator-style,agent-roleplay,intervention-protocol,sqlite-conventions}.md`
- `.claude/skills/{tick,narrate,intervene,era-end,era-status}/SKILL.md`
- `.agents/skills/*/SKILL.md`
- `scripts/init_db.py`（schema 变更）

settings.json `PostToolUse` hook 已对此提醒（§35 / 铁律 #12）。

## 当前覆盖

| ID | 名 | 优先级 | 状态 |
|---|---|---|---|
| 001 | narrator 风格连贯 | P0 | ✅ 已建 |
| 002 | Era 切换三档记忆分流 | P0 | ✅ 已建 |
| 003 | (待 T7) intervene 越权拒绝 | P1 | ⏳ |
| 004 | (待 P2) 角色 OOC 检查 | P1 | ⏳ |
| 005 | (待 P2) 黑潮污染递增正确性 | P2 | ⏳ |

总目标：5 条达 P0/P1 全覆盖（手册 §35 推荐基线）。
