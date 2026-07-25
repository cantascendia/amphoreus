#!/usr/bin/env bash
# scripts/check_env.sh — 翁法罗斯模拟器环境验证
# 验证 Python / SQLite / codex / git 等关键工具可用性
# 用法：bash scripts/check_env.sh

set -uo pipefail
# 注意：不用 set -e，要走完所有检查再汇总报告

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 1

# 颜色（部分 Windows 终端不支持，但不影响功能）
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
RESET='\033[0m'

declare -i PASS=0
declare -i WARN=0
declare -i FAIL=0

ok()    { echo -e "${GREEN}✅ $*${RESET}"; PASS+=1; }
warn()  { echo -e "${YELLOW}⚠️  $*${RESET}"; WARN+=1; }
fail()  { echo -e "${RED}❌ $*${RESET}"; FAIL+=1; }
info()  { echo "ℹ️  $*"; }

echo "🔍 翁法罗斯模拟器环境验证 — $(date '+%Y-%m-%d %H:%M:%S')"
echo "📁 项目根：$ROOT"
echo

# ============================================
# 1. Python（必需）
# ============================================
echo "=== Python ==="
if command -v python >/dev/null 2>&1; then
    PYVER=$(python --version 2>&1)
    PYMAJOR=$(python -c "import sys; print(sys.version_info[0])" 2>/dev/null || echo "?")
    if [ "$PYMAJOR" = "3" ]; then
        ok "Python: $PYVER"
    else
        fail "Python 主版本不是 3：$PYVER"
    fi
else
    fail "python 未找到（PATH 中）"
fi

# 关键 stdlib 模块
for mod in sqlite3 json pathlib argparse; do
    if python -c "import $mod" 2>/dev/null; then
        ok "Python stdlib: $mod"
    else
        fail "Python 缺 stdlib 模块: $mod"
    fi
done

# UTF-8 编码（Windows 关键）
if python -c "import sys; sys.stdout.reconfigure(encoding='utf-8')" 2>/dev/null; then
    ok "Python UTF-8 reconfigure 可用"
else
    warn "Python UTF-8 reconfigure 不可用（旧版 Python<3.7 或非标准实现）"
fi

# 红线：禁止 anthropic 包出现
if python -c "import anthropic" 2>/dev/null; then
    fail "💀 红线警告：anthropic 包已安装！项目硬规则禁止 import anthropic / LLM 调用。"
    info "   清理：pip uninstall anthropic"
else
    ok "anthropic 包未安装（符合 CONSTITUTION.md 红线）"
fi

echo

# ============================================
# 2. SQLite CLI（可选，主用 Python sqlite3）
# ============================================
echo "=== SQLite ==="
if command -v sqlite3 >/dev/null 2>&1; then
    SQLVER=$(sqlite3 --version 2>&1 | awk '{print $1}')
    ok "sqlite3 CLI: $SQLVER"
else
    warn "sqlite3 CLI 未找到（不阻塞——主流程用 Python sqlite3 模块；仅调试时需要）"
    info "   可选安装：Windows → choco install sqlite / Linux → apt install sqlite3"
fi

# 验证 era_001 / era_002 状态
for era in era_001 era_002; do
    db_path="eras/$era/state.db"
    if [ -f "$db_path" ]; then
        ROWS=$(python -c "
import sqlite3
con = sqlite3.connect('$db_path')
n = con.execute('SELECT COUNT(*) FROM souls;').fetchone()[0]
print(n)
con.close()
" 2>/dev/null || echo "?")
        if [ "$ROWS" != "?" ] && [ "$ROWS" -gt 0 ]; then
            ok "$db_path 可读（souls=$ROWS）"
        else
            fail "$db_path schema 异常或无数据"
        fi
    else
        warn "$db_path 不存在（如尚未跑过 init_db.py 是正常）"
    fi
done

echo

# ============================================
# 3. Git
# ============================================
echo "=== Git ==="
if command -v git >/dev/null 2>&1; then
    GITVER=$(git --version 2>&1 | awk '{print $3}')
    ok "git: $GITVER"

    if git rev-parse --git-dir >/dev/null 2>&1; then
        BRANCH=$(git rev-parse --abbrev-ref HEAD 2>/dev/null || echo "?")
        ok "git repo: branch=$BRANCH"

        # 红线：检查未提交的 forbidden 路径改动
        FORBIDDEN_DIFF=$(git diff HEAD lore/ docs/design_v2.md scripts/init_db.py CLAUDE.md AGENTS.md docs/ai-cto/CONSTITUTION.md 2>/dev/null | wc -l)
        if [ "$FORBIDDEN_DIFF" -eq 0 ]; then
            ok "forbidden-paths 守护通过（lore/ design_v2.md init_db.py 等未触动）"
        else
            warn "检测到 forbidden 路径未提交改动（$FORBIDDEN_DIFF 行 diff）— 检查 git diff"
        fi
    else
        fail "当前目录不是 git repo"
    fi
else
    fail "git 未找到"
fi

echo

# ============================================
# 4. Codex CLI（可选，仅跨模型 review 用）
# ============================================
echo "=== Codex CLI（可选）==="
if command -v codex >/dev/null 2>&1; then
    CODEXVER=$(codex --version 2>&1 | head -1 || echo "?")
    ok "codex CLI: $CODEXVER"
    info "   §48 跨模型 review 可用"
else
    warn "codex CLI 未找到（不阻塞——若 scripts/business-paths.txt 启用了路径，commit 后 codex-bridge 会失败）"
    info "   安装：详见 docs/ai-cto/CONSTITUTION.md / handbook §48"
    info "   或：清空 scripts/business-paths.txt 关闭 codex-bridge"
fi

echo

# ============================================
# 5. 项目结构核心目录
# ============================================
echo "=== 项目结构 ==="
for d in lore characters eras eternal output/编年史卷 docs/ai-cto evals/golden-trajectories scripts .claude/rules .claude/skills .agents/skills; do
    if [ -d "$d" ]; then
        FILES=$(find "$d" -maxdepth 2 -type f 2>/dev/null | wc -l)
        ok "$d/ ($FILES files)"
    else
        warn "$d/ 不存在"
    fi
done

echo

# ============================================
# 6. forbidden-paths.txt / business-paths.txt
# ============================================
echo "=== Path Lists ==="
for f in scripts/forbidden-paths.txt scripts/business-paths.txt; do
    if [ -f "$f" ]; then
        LINES=$(grep -cv '^\s*\(#\|$\)' "$f" 2>/dev/null || echo 0)
        ok "$f ($LINES active rules)"
    else
        warn "$f 不存在"
    fi
done

echo

# ============================================
# 汇总
# ============================================
echo "═══════════════════════════════════════════"
echo "📊 检查结果："
echo -e "   ${GREEN}✅ PASS: $PASS${RESET}"
echo -e "   ${YELLOW}⚠️  WARN: $WARN${RESET}"
echo -e "   ${RED}❌ FAIL: $FAIL${RESET}"
echo

if [ "$FAIL" -gt 0 ]; then
    echo -e "${RED}⛔ 环境有问题，请先解决 FAIL 项再继续。${RESET}"
    exit 1
elif [ "$WARN" -gt 0 ]; then
    echo -e "${YELLOW}⚠️  环境基本就绪，但有 $WARN 项 WARN 建议关注。${RESET}"
    exit 0
else
    echo -e "${GREEN}🎉 环境完美，可以开始 /tick / /narrate / /era-end。${RESET}"
    exit 0
fi
