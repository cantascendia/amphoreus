"""
翁法罗斯 SQLite Schema 初始化脚本。

按 docs/design_v2.md 第二部分 §B 建表，共 9 张：
  souls / incarnations / titans / coreflame_transfers / era_state /
  pollution_events / chronicler_entries / relationships / prophecies

用法：
    python scripts/init_db.py                          # 默认创建 eras/era_001/state.db
    python scripts/init_db.py --target eras/era_002/state.db
    python scripts/init_db.py --reset                  # 已存在则先删除再重建
"""

import argparse
import os
import sqlite3
import sys
from pathlib import Path

# Windows 控制台默认 cp932/cp936 不能稳定输出 UTF-8 中文；强制 stdout/stderr 走 UTF-8
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass


SCHEMA_SQL = """
-- 信号 ID 是跨 Era 不变的"灵魂"主键
CREATE TABLE IF NOT EXISTS souls (
    signal_id        TEXT PRIMARY KEY,        -- 'NeiKos496', 'Kalos618', ...
    domain           TEXT,                    -- '负世', '浪漫', '海洋', ...
    primum_mobile    TEXT,                    -- 古希腊伦理词原型
    persistence_mode TEXT NOT NULL DEFAULT 'wiped'
                          CHECK (persistence_mode IN ('full', 'seed', 'wiped'))
);

-- 每个 Era 中的"化身"——同一灵魂在不同 Era 的本世人格
CREATE TABLE IF NOT EXISTS incarnations (
    incarnation_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    signal_id        TEXT NOT NULL REFERENCES souls(signal_id),
    era_id           INTEGER NOT NULL,
    name             TEXT,                    -- '阿格莱雅', '白厄', ...
    full_name        TEXT,                    -- '迈德漠斯', '卡厄斯兰那', ...
    title            TEXT,                    -- '金织', '剑旗爵', ...
    city             TEXT,                    -- '奥赫玛', '悬锋城', ...
    persona_seed     TEXT,                    -- 引用 characters/<信号ID>/persona.md 的简介或 placeholder
    memory_carryover TEXT                     -- 上一世的"残响"（1-2 句压缩）；'full' 表示完整记忆
);

-- 十二泰坦
CREATE TABLE IF NOT EXISTS titans (
    titan_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT NOT NULL,           -- '刻法勒', '艾格勒', '法吉娜', ...
    domain            TEXT NOT NULL,           -- '负世', '天空', '海洋', ...
    title             TEXT,                    -- '寰宇王座', '暮光之眼', ...
    group_type        TEXT,                    -- '支柱'|'创生'|'灾厄'|'命运'|'隐藏'
    state             TEXT NOT NULL DEFAULT 'alive'
                           CHECK (state IN ('alive', 'corrupted', 'dead', 'flame_taken', 'slumber')),
    coreflame_holder  TEXT REFERENCES souls(signal_id),  -- 当前火种持有者；NULL 表示泰坦自持
    successor_signal  TEXT REFERENCES souls(signal_id)   -- lore 中预定的继承者（参考用）
);

-- 火种试炼/转移历史
CREATE TABLE IF NOT EXISTS coreflame_transfers (
    transfer_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    titan_id      INTEGER NOT NULL REFERENCES titans(titan_id),
    from_holder   TEXT,                       -- 可能为 NULL（泰坦自持时）
    to_holder     TEXT REFERENCES souls(signal_id),
    era_id        INTEGER NOT NULL,
    tick          INTEGER NOT NULL,
    method        TEXT NOT NULL
                       CHECK (method IN ('trial_pass', 'duel_kill', 'sacrifice', 'abandon')),
    prophecy      TEXT                         -- 神谕预言（缺陷诅咒文本）
);

-- 当前 Era 状态
CREATE TABLE IF NOT EXISTS era_state (
    era_id              INTEGER PRIMARY KEY,
    started_at_tick     INTEGER NOT NULL DEFAULT 0,
    light_calendar_year INTEGER NOT NULL,      -- 翁法罗斯光历
    pollution           REAL    NOT NULL DEFAULT 0.0,
    pollution_phase     TEXT    NOT NULL DEFAULT 'gilded'
                                CHECK (pollution_phase IN ('gilded', 'rising', 'crisis', 'apocalypse')),
    flames_collected    INTEGER NOT NULL DEFAULT 0,
    cycle_kind          TEXT    NOT NULL DEFAULT 'standard'
                                CHECK (cycle_kind IN ('standard', 'eternal_recurrence')),
    intervene_points    INTEGER NOT NULL DEFAULT 3,    -- 来古士「干涉」档每 Era 限 3 次
    overwrite_used      INTEGER NOT NULL DEFAULT 0     -- 来古士「覆写」档 1 Era 1 次硬上限
);

-- 黑潮事件
CREATE TABLE IF NOT EXISTS pollution_events (
    event_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    tick      INTEGER NOT NULL,
    era_id    INTEGER NOT NULL,
    location  TEXT,
    delta     REAL NOT NULL,
    cause     TEXT NOT NULL
                   CHECK (cause IN ('tick_growth', 'titan_madness', 'demigod_death', 'user_intervention'))
);

-- 编年史条目（Chronicler 视角的输出）
CREATE TABLE IF NOT EXISTS chronicler_entries (
    entry_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    era_id              INTEGER NOT NULL,
    tick                INTEGER NOT NULL,
    speaker             TEXT NOT NULL,        -- '来古士' | 'narrator' | agent 中文名 | '来古士询问·<ID>'
    content             TEXT NOT NULL,
    is_canon            INTEGER NOT NULL DEFAULT 0,  -- 0/1
    is_user_intervention INTEGER NOT NULL DEFAULT 0  -- 0/1
);

-- 角色间关系（每 Era 重置）
CREATE TABLE IF NOT EXISTS relationships (
    era_id                INTEGER NOT NULL,
    from_id               TEXT NOT NULL REFERENCES souls(signal_id),
    to_id                 TEXT NOT NULL REFERENCES souls(signal_id),
    rel_type              TEXT NOT NULL
                               CHECK (rel_type IN ('ally', 'enemy', 'lover', 'mentor',
                                                   'rival', 'prophesied_killer', 'kin', 'other')),
    strength              REAL NOT NULL DEFAULT 0.0,    -- -1.0 ~ 1.0
    last_interaction_tick INTEGER,
    PRIMARY KEY (era_id, from_id, to_id, rel_type)
);

-- 神谕预言（每个半神背负的诅咒）
CREATE TABLE IF NOT EXISTS prophecies (
    prophecy_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    holder             TEXT NOT NULL REFERENCES souls(signal_id),
    era_id             INTEGER NOT NULL,
    prophecy_text      TEXT NOT NULL,         -- '金血的领袖将失去人性' / '不死之王终将弑父'
    triggered_at_tick  INTEGER,               -- NULL = 未触发
    counter_party      TEXT REFERENCES souls(signal_id)   -- 谁是"应验者"
);

-- 城邦状态（每 Era 一份；坐标 / motto 跨 Era 不变，pollution / status 随 tick 变化）
CREATE TABLE IF NOT EXISTS city_state (
    era_id     INTEGER NOT NULL,
    city_id    TEXT NOT NULL,                 -- 'okhema', 'kremnos', 'styxia', ...
    name       TEXT NOT NULL,                 -- '奥赫玛' 中文名
    en         TEXT NOT NULL,                 -- 'Okhema' 英文名
    titan      TEXT,                          -- 所奉泰坦 id（'mnestia' 等）
    motto      TEXT,                          -- '云石与沐浴之圣城'
    pollution  REAL NOT NULL DEFAULT 0.0,     -- 0.0 ~ 1.0
    status     TEXT NOT NULL DEFAULT 'shining'
                    CHECK (status IN ('shining','opening','mobile','crisis','stable',
                                      'sanctum','wandering','external','overrun','silent')),
    map_x      REAL NOT NULL DEFAULT 0.5,     -- 0..1 归一化坐标（site 地图渲染用）
    map_y      REAL NOT NULL DEFAULT 0.5,
    PRIMARY KEY (era_id, city_id)
);

-- 索引（查询热点）
CREATE INDEX IF NOT EXISTS idx_incarnations_era ON incarnations(era_id);
CREATE INDEX IF NOT EXISTS idx_incarnations_signal ON incarnations(signal_id);
CREATE INDEX IF NOT EXISTS idx_chronicler_era_tick ON chronicler_entries(era_id, tick);
CREATE INDEX IF NOT EXISTS idx_pollution_events_era_tick ON pollution_events(era_id, tick);
CREATE INDEX IF NOT EXISTS idx_relationships_from ON relationships(era_id, from_id);
CREATE INDEX IF NOT EXISTS idx_relationships_to ON relationships(era_id, to_id);
CREATE INDEX IF NOT EXISTS idx_prophecies_holder ON prophecies(holder, era_id);
CREATE INDEX IF NOT EXISTS idx_coreflame_transfers_era ON coreflame_transfers(era_id, tick);
CREATE INDEX IF NOT EXISTS idx_city_state_era ON city_state(era_id);
"""


# 7 个城邦的 lore-static 基底（坐标 / motto / 所奉泰坦）。每次 init 都会幂等播种到 era_id=1。
CITIES_SEED = [
    # (city_id, name_cn, en, titan_id, motto, default_pollution, status, x, y)
    ("okhema",        "奥赫玛",       "Okhema",          "mnestia",   "云石与沐浴之圣城",   0.18, "shining",   0.42, 0.46),
    ("janusopolis",   "雅努萨波利斯", "Janusopolis",     "janusa",    "千门之城 / 神谕之城", 0.22, "opening",   0.66, 0.32),
    ("kremnos",       "悬锋城",       "Castrum Kremnos", "nikador",   "移动的战争堡垒",     0.55, "mobile",    0.18, 0.30),
    ("styxia",        "斯缇科西亚",   "Styxia",          "thanatos",  "亡灵之河的渡口",     0.71, "crisis",    0.74, 0.66),
    ("tree-court",    "神悟树庭",     "Twilight Court",  "cerces",    "理性之巨树 / 七贤人", 0.34, "stable",    0.30, 0.68),
    ("aedes-elysiae", "哀丽秘榭",     "Aedes Elysiae",   "demiurge",  "记忆构筑之故乡",     0.05, "sanctum",   0.50, 0.18),
    ("dawncliff",     "黎明云崖",     "Dawncloud Cliff", "aigle",     "日光最初降临之处",   0.12, "shining",   0.86, 0.50),
]


def seed_cities(con: sqlite3.Connection, era_id: int = 1) -> int:
    """幂等播种 city_state（INSERT OR IGNORE — 已存在则保留 tick 累积的 pollution）"""
    cur = con.cursor()
    inserted = 0
    for c in CITIES_SEED:
        cur.execute(
            """INSERT OR IGNORE INTO city_state
               (era_id, city_id, name, en, titan, motto, pollution, status, map_x, map_y)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
            (era_id, *c),
        )
        inserted += cur.rowcount
    con.commit()
    return inserted


def init_db(target_path: str, reset: bool) -> None:
    target = Path(target_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.exists():
        if reset:
            print(f"[reset] 删除已存在的 {target}")
            target.unlink()
        else:
            print(f"[skip] 目标已存在：{target}（如需重建请加 --reset）")

    con = sqlite3.connect(str(target))
    try:
        con.execute("PRAGMA foreign_keys = ON;")
        con.executescript(SCHEMA_SQL)
        con.commit()
        # 幂等播种 city_state — era_id 从路径推导，eras/era_NNN/state.db
        try:
            era_id = int(target.parent.name.split("_")[-1])
        except (ValueError, IndexError):
            era_id = 1
        n_cities = seed_cities(con, era_id=era_id)
        if n_cities:
            print(f"[seed] 向 era_id={era_id} 播种 {n_cities} 个城邦（city_state）")
    finally:
        con.close()

    # 验证：列出所有表
    con = sqlite3.connect(str(target))
    try:
        rows = con.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
        ).fetchall()
    finally:
        con.close()

    print(f"[ok] 已在 {target} 中建立 {len(rows)} 张表：")
    for (name,) in rows:
        print(f"     - {name}")


def main() -> int:
    parser = argparse.ArgumentParser(description="初始化翁法罗斯 SQLite schema。")
    parser.add_argument(
        "--target",
        default="eras/era_001/state.db",
        help="目标 .db 路径（默认：eras/era_001/state.db）",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="若目标已存在，先删除再重建。",
    )
    args = parser.parse_args()

    init_db(args.target, args.reset)
    return 0


if __name__ == "__main__":
    sys.exit(main())
