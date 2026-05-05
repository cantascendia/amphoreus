"""
Phase 1 种子数据灌入脚本。

参照 docs/design_v2.md 第二部分 §F（MVP）+ §3.1（电信号 ID 总表）+ §2（十二泰坦）。

灌入：
  - 4 个 souls（白厄/阿格莱雅/那刻夏/缇宝）
  - 1 个 era_001（光历 4870 年起算，pollution=0.0，cycle_kind='eternal_recurrence'）
  - 4 个 incarnations 绑定 era_001
  - 12 个 titans（按 §2 表完整录入，state 全为 'alive'，coreflame 暂未转移）
  - **不插** prophecies / relationships / coreflame_transfers（留给 tick 自然生成）

用法：
    python scripts/seed_phase1.py
    python scripts/seed_phase1.py --target eras/era_001/state.db
    python scripts/seed_phase1.py --reseed   # 清空主表后重灌
"""

import argparse
import sqlite3
import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass


# ---------- 种子数据 ----------

# (signal_id, domain, primum_mobile, persistence_mode)
SOULS = [
    ("NeiKos496",   "负世", "νεῖκος 仇恨",      "full"),    # 白厄——唯一循环者
    ("Kalos618",    "浪漫", "καλός 美",          "wiped"),   # 阿格莱雅
    ("SkeMma720",   "理性", "σκέμμα 思辨",       "wiped"),   # 那刻夏
    ("HapLotes405", "通途", "ἁπλότης 单纯",      "wiped"),   # 缇宝
]

# 1 era_001
ERA_STATE = {
    "era_id": 1,
    "started_at_tick": 0,
    "light_calendar_year": 4870,
    "pollution": 0.0,
    "pollution_phase": "gilded",
    "flames_collected": 0,
    "cycle_kind": "eternal_recurrence",
    "intervene_points": 3,
    "overwrite_used": 0,
}

# 4 incarnations 绑定 era_001
# (signal_id, era_id, name, full_name, title, city, persona_seed, memory_carryover)
INCARNATIONS = [
    (
        "NeiKos496", 1, "白厄", "卡厄斯兰那 (Khaslana)", "焚火行者·循环者",
        "艾迪斯·艾律西亚（哀丽秘榭废墟）",
        "见 characters/NeiKos496/persona.md",
        # 白厄 persistence_mode='full'：跨 Era 完整记忆
        "full | 完整保留 33,550,336+ 次循环 | 引用 eternal/循环者记忆.jsonl",
    ),
    (
        "Kalos618", 1, "阿格莱雅", "Aglaea", "金织·奥赫玛执政官",
        "奥赫玛",
        "见 characters/Kalos618/persona.md",
        # wiped 但 persona 底色保留：在第七十二根金线前停手的执念是"种子残响"的最弱表现
        "wiped | 不记得任何往事 | 但金线在第七十二根处仍会无来由地颤",
    ),
    (
        "SkeMma720", 1, "那刻夏", "阿那克萨戈拉斯 (Anaxagoras)", "孢识学派创始者·神悟树庭七贤",
        "神悟树庭 (visiting 奥赫玛)",
        "见 characters/SkeMma720/persona.md",
        "wiped | 不记得前世 | 但本世早早走上孢识学派路径——这是 persona 底色",
    ),
    (
        "HapLotes405", 1, "缇宝", "缇里西庇俄丝 (Tribios)", "雅努萨波利斯圣女·三身分裂之主",
        "雅努萨波利斯 (分身常驻奥赫玛)",
        "见 characters/HapLotes405/persona.md",
        "wiped | 但通途神权令她可部分察觉门外的事——这是 wiped 模式中最微妙的种子残响",
    ),
]

# 12 titans 完整对照 (按 §2 表)
# (name, domain, title, group_type, state, coreflame_holder, successor_signal)
# 注：successor_signal 为外键引用 souls。Phase 1 仅 4 souls 入表，故只有这 4 位继任者写入；
# 其他 lore 上的继任者（EleOs252/SkoPeo365/ApoRia432/OreXis945/PoleMos600/EpieiKeia216/HubRis504）
# 留 NULL，待对应 Phase 2-3 时再 UPDATE。lore 关系记录在 lore/十二泰坦.md。
TITANS = [
    # 创生
    ("刻法勒",   "负世", "寰宇王座·黎明守护",          "创生", "alive", None, "NeiKos496"),    # 白厄（Phase 1 已有）
    ("瑟希斯",   "理性", "巨圣树·孢识授予者",          "创生", "alive", None, "SkeMma720"),    # 那刻夏（Phase 1 已有）
    ("墨涅塔",   "浪漫", "织爱者·金线之母",            "创生", "alive", None, "Kalos618"),     # 阿格莱雅（Phase 1 已有）
    # 支柱
    ("艾格勒",   "天空", "百眼天空巨鸟·黎明机器造主",  "支柱", "alive", None, None),           # 风堇 (Phase 2)
    ("吉奥里亚", "大地", "山脉之神·呼吸者",            "支柱", "alive", None, None),           # 荒笛/丹恒 (Phase 3)
    ("法吉娜",   "海洋", "满溢之杯·欢乐之海",          "支柱", "alive", None, None),           # 海瑟音 (Phase 2)
    # 灾厄
    ("扎格列斯", "诡计", "贼灵之父·幻影编织者",        "灾厄", "alive", None, None),           # 赛飞儿 (Phase 2)
    ("尼卡多利", "纷争", "悬锋移要·裂魂仪式之神",      "灾厄", "alive", None, None),           # 万敌 (Phase 2)
    ("塞纳托斯", "死亡", "终结之触·冥河之主",          "灾厄", "alive", None, None),           # 遐蝶 (Phase 2)
    # 命运
    ("欧洛尼斯", "岁月", "造月者·预言算碑之主",        "命运", "alive", None, None),           # 三月七/长夜月（特殊，待 Phase 4）
    ("塔兰顿",   "律法", "公正之秤·平衡币之主",        "命运", "alive", None, None),           # 刻律德菈 (Phase 2)
    ("雅努斯",   "通途", "千门之主·门径守护",          "命运", "alive", None, "HapLotes405"),  # 缇宝（Phase 1 已有）
]
# 隐藏第十三泰坦德谬歌——按 lore 设计**不入 souls 表**（来古士已将其除名），故此处亦不录入 titans。
# 待 Phase 4 引入昔涟时再以特殊方式追加 chronicler_entries。


# ---------- 灌入逻辑 ----------

def reseed_clear(con: sqlite3.Connection) -> None:
    """清空 Phase 1 涉及的主表（不删除 schema）。"""
    cur = con.cursor()
    # 删除顺序：先有外键引用的，再被引用的
    cur.execute("DELETE FROM coreflame_transfers;")
    cur.execute("DELETE FROM prophecies;")
    cur.execute("DELETE FROM relationships;")
    cur.execute("DELETE FROM pollution_events;")
    cur.execute("DELETE FROM chronicler_entries;")
    cur.execute("DELETE FROM incarnations;")
    cur.execute("DELETE FROM era_state;")
    cur.execute("DELETE FROM titans;")
    cur.execute("DELETE FROM souls;")
    # 重置 AUTOINCREMENT 计数（如果存在）
    cur.execute("DELETE FROM sqlite_sequence;")


def insert_souls(con: sqlite3.Connection) -> None:
    con.executemany(
        "INSERT INTO souls (signal_id, domain, primum_mobile, persistence_mode) VALUES (?, ?, ?, ?);",
        SOULS,
    )


def insert_era_state(con: sqlite3.Connection) -> None:
    con.execute(
        """
        INSERT INTO era_state (
            era_id, started_at_tick, light_calendar_year, pollution, pollution_phase,
            flames_collected, cycle_kind, intervene_points, overwrite_used
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            ERA_STATE["era_id"],
            ERA_STATE["started_at_tick"],
            ERA_STATE["light_calendar_year"],
            ERA_STATE["pollution"],
            ERA_STATE["pollution_phase"],
            ERA_STATE["flames_collected"],
            ERA_STATE["cycle_kind"],
            ERA_STATE["intervene_points"],
            ERA_STATE["overwrite_used"],
        ),
    )


def insert_incarnations(con: sqlite3.Connection) -> None:
    con.executemany(
        """
        INSERT INTO incarnations (
            signal_id, era_id, name, full_name, title, city, persona_seed, memory_carryover
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """,
        INCARNATIONS,
    )


def insert_titans(con: sqlite3.Connection) -> None:
    con.executemany(
        """
        INSERT INTO titans (name, domain, title, group_type, state, coreflame_holder, successor_signal)
        VALUES (?, ?, ?, ?, ?, ?, ?);
        """,
        TITANS,
    )


def seed(target_path: str, reseed: bool) -> None:
    target = Path(target_path)
    if not target.exists():
        print(f"[err] 目标不存在：{target}。请先跑 init_db.py。", file=sys.stderr)
        sys.exit(2)

    con = sqlite3.connect(str(target))
    try:
        con.execute("PRAGMA foreign_keys = ON;")
        cur = con.cursor()
        cur.execute("BEGIN;")

        if reseed:
            print("[reseed] 清空主表……")
            reseed_clear(con)

        # 防重复灌入：若 souls 已有数据则中止
        n_souls = con.execute("SELECT COUNT(*) FROM souls;").fetchone()[0]
        if n_souls > 0 and not reseed:
            con.rollback()
            print(f"[skip] souls 表已有 {n_souls} 条数据；如需重灌请加 --reseed", file=sys.stderr)
            return

        insert_souls(con)
        insert_era_state(con)
        insert_incarnations(con)
        insert_titans(con)

        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

    # 验证
    con = sqlite3.connect(str(target))
    try:
        n_souls = con.execute("SELECT COUNT(*) FROM souls;").fetchone()[0]
        n_inc   = con.execute("SELECT COUNT(*) FROM incarnations;").fetchone()[0]
        n_titan = con.execute("SELECT COUNT(*) FROM titans;").fetchone()[0]
        n_era   = con.execute("SELECT COUNT(*) FROM era_state;").fetchone()[0]
        era_row = con.execute(
            "SELECT era_id, light_calendar_year, pollution, pollution_phase, cycle_kind "
            "FROM era_state ORDER BY era_id DESC LIMIT 1;"
        ).fetchone()
    finally:
        con.close()

    print(f"[ok] Phase 1 种子已灌入 {target}：")
    print(f"     souls        : {n_souls}")
    print(f"     incarnations : {n_inc}")
    print(f"     titans       : {n_titan}")
    print(f"     era_state    : {n_era}  → {era_row}")


def main() -> int:
    parser = argparse.ArgumentParser(description="灌入 Phase 1 种子数据。")
    parser.add_argument(
        "--target",
        default="eras/era_001/state.db",
        help="目标 .db 路径（默认：eras/era_001/state.db）",
    )
    parser.add_argument(
        "--reseed",
        action="store_true",
        help="清空主表后重灌（warning：会丢失 chronicler_entries 等所有数据）。",
    )
    args = parser.parse_args()

    seed(args.target, args.reseed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
