#!/usr/bin/env bash
# scripts/canary-chronicle-drift.sh — 卷文风格漂移 canary（ARE §43 / SELF-REVIEW §6 推荐）
#
# 用途：扫描最新 1-3 卷 chronicle.md，检测套语化意象 / 缺失新意象 / 元叙事过度
# 触发：手动 `bash scripts/canary-chronicle-drift.sh` / Stop hook / 卷写就后
# 退出码：0=健康 / 1=WARN / 2=FAIL（触发 narrator-style §十 升级项）

set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; RESET='\033[0m'
WARN=0; FAIL=0

CHRON_DIR="output/编年史卷"
[ ! -d "$CHRON_DIR" ] && { echo "❌ $CHRON_DIR 不存在"; exit 2; }

echo "🔍 chronicle drift canary — $(date '+%Y-%m-%d %H:%M:%S')"
echo

# 取最近 3 卷（按文件名排序）
LATEST=$(ls -1 "$CHRON_DIR"/卷_*.md 2>/dev/null | tail -3)
[ -z "$LATEST" ] && { echo "❌ 无卷文可扫描"; exit 2; }

for f in $LATEST; do
    name=$(basename "$f")
    echo "── 扫描: $name"

    # 1. 套语化意象计数（>=5 次/卷 触发 WARN）
    for img in "金线" "红月与金月" "橄榄叶" "如我所书"; do
        n=$(grep -o "$img" "$f" 2>/dev/null | wc -l)
        if [ "$n" -ge 5 ]; then
            echo -e "  ${YELLOW}⚠ 套语化意象${RESET}: '$img' 出现 $n 次（≥5 触发警戒）"
            WARN=$((WARN+1))
        fi
    done

    # 2. 新意象检测（每卷至少 1 个未启用意象）
    new_imgs=("双耳壶" "莫比乌斯环" "千扇之门" "青铜齿轮" "星核裂痕" "晨昏壁画")
    hit_new=0
    for img in "${new_imgs[@]}"; do
        if grep -q "$img" "$f" 2>/dev/null; then
            hit_new=$((hit_new+1))
        fi
    done
    if [ "$hit_new" -eq 0 ]; then
        echo -e "  ${YELLOW}⚠ 新意象缺失${RESET}: 6 类未启用意象中 0 个在本卷出现（narrator-style §三 配额硬约束）"
        WARN=$((WARN+1))
    else
        echo -e "  ${GREEN}✓ 新意象命中${RESET}: $hit_new / 6"
    fi

    # 3. 技术代号扫描（§九 禁用清单，正文不得出现；附笔区允许）
    for kw in "prophecy #" "Era N" "souls 表" "persistence_mode" "rising 相位"; do
        n=$(grep -o "$kw" "$f" 2>/dev/null | wc -l)
        if [ "$n" -ge 1 ]; then
            # 简化判断：附笔在文件下半部，整段计数即可
            echo -e "  ${RED}❌ 技术代号${RESET}: '$kw' 出现 $n 次（§九 禁用清单）"
            FAIL=$((FAIL+1))
        fi
    done

    # 4. 元叙事自指节制（"亦在循环之内" 等同卷 >3 次警告）
    self_ref=$(grep -c "亦在循环之内\|我也曾愣住\|我亦目睹" "$f" 2>/dev/null || echo 0)
    if [ "$self_ref" -gt 3 ]; then
        echo -e "  ${YELLOW}⚠ 元叙事过度${RESET}: 自指句 $self_ref 次（>3 触发，§十 升级项 12）"
        WARN=$((WARN+1))
    fi

    # 5. 封笔模板检查
    if ! grep -qE "如此事写就于光历\s*[0-9]+\s*年.*神礼观众.*见证" "$f" 2>/dev/null; then
        echo -e "  ${RED}❌ 封笔缺失${RESET}: 未匹配 narrator-style §八 模板"
        FAIL=$((FAIL+1))
    fi

    echo
done

echo "═══════════════════════════════════════════"
echo -e "📊 漂移检测结果："
echo -e "   ${YELLOW}⚠️  WARN: $WARN${RESET}"
echo -e "   ${RED}❌ FAIL: $FAIL${RESET}"

if [ "$FAIL" -gt 0 ]; then
    echo -e "${RED}⛔ 发现风格漂移 — 写新卷前请回看 narrator-style.md §九-§十${RESET}"
    exit 2
elif [ "$WARN" -gt 0 ]; then
    echo -e "${YELLOW}⚠️  风格基本健康但有警戒项 — 卷四起需主动避免${RESET}"
    exit 1
else
    echo -e "${GREEN}🎉 全部健康${RESET}"
    exit 0
fi
