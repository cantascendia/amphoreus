#!/usr/bin/env bash
# check-skills-sync.sh — fail-fast 验证 .claude/skills/ 与 .agents/skills/ 双镜像一致
#
# 用途：消除 skills 双位置漂移（harness-auditor 改进 1）。
#   - 退出码 0：所有同名 SKILL.md 字节级一致
#   - 退出码 2：至少一对不一致（输出 diff 并指明同步命令）
#   - 退出码 3：环境异常（sha256sum 缺失 / 目录不存在）
#
# 调用位置：
#   - .claude/settings.json PostToolUse hook（编辑 skills 后立即阻断）
#   - pre-commit / CI（可选）
#   - 手动：bash scripts/check-skills-sync.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLAUDE_DIR="$REPO_ROOT/.claude/skills"
AGENTS_DIR="$REPO_ROOT/.agents/skills"

if [ ! -d "$CLAUDE_DIR" ] || [ ! -d "$AGENTS_DIR" ]; then
  echo "❌ check-skills-sync: skills 目录缺失（.claude=$CLAUDE_DIR / .agents=$AGENTS_DIR）" >&2
  exit 3
fi

if ! command -v sha256sum >/dev/null 2>&1; then
  echo "❌ check-skills-sync: sha256sum 不可用（请安装 coreutils 或在 git-bash 环境运行）" >&2
  exit 3
fi

DRIFTED=()
for claude_skill in "$CLAUDE_DIR"/*/SKILL.md; do
  [ -f "$claude_skill" ] || continue
  rel="${claude_skill#$CLAUDE_DIR/}"            # e.g. tick/SKILL.md
  agents_skill="$AGENTS_DIR/$rel"
  if [ ! -f "$agents_skill" ]; then
    DRIFTED+=("MISSING in .agents: $rel")
    continue
  fi
  c_hash=$(sha256sum "$claude_skill" | awk '{print $1}')
  a_hash=$(sha256sum "$agents_skill" | awk '{print $1}')
  if [ "$c_hash" != "$a_hash" ]; then
    DRIFTED+=("DIFF: $rel  (.claude=${c_hash:0:8} .agents=${a_hash:0:8})")
  fi
done

# 反向：.agents 独有的也是漂移
for agents_skill in "$AGENTS_DIR"/*/SKILL.md; do
  [ -f "$agents_skill" ] || continue
  rel="${agents_skill#$AGENTS_DIR/}"
  if [ ! -f "$CLAUDE_DIR/$rel" ]; then
    DRIFTED+=("MISSING in .claude: $rel")
  fi
done

if [ ${#DRIFTED[@]} -eq 0 ]; then
  echo "✅ check-skills-sync: .claude/skills/ 与 .agents/skills/ 完全一致"
  exit 0
fi

echo "🛑 check-skills-sync: 发现 ${#DRIFTED[@]} 处漂移：" >&2
for d in "${DRIFTED[@]}"; do
  echo "  - $d" >&2
done
echo "" >&2
echo "同步命令（择一执行后重跑本脚本）：" >&2
echo "  以 .claude 为准：cp -r .claude/skills/* .agents/skills/" >&2
echo "  以 .agents 为准：cp -r .agents/skills/* .claude/skills/" >&2
exit 2
