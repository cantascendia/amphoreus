# -*- coding: utf-8 -*-
"""
Phase 2 入库脚本 — 把三位戏剧冲突驱动者（万敌 / 海瑟音 / 遐蝶）注入 era_002 的 SQLite。

写入：
  - souls：三行（wiped 模式；古希腊词源标 primum_mobile）
  - incarnations：三行 placeholder（Era 002，尚未出场）

事务：单一 BEGIN/COMMIT；失败回滚。
按 .claude/rules/sqlite-conventions.md 参数化查询。
"""
import sys, io, os, sqlite3
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

DB = os.path.join(os.path.dirname(__file__), '..', 'eras', 'era_002', 'state.db')
DB = os.path.abspath(DB)

SOULS = [
    ('PoleMos600',   '纷争', 'πόλεμος 战争',       'wiped'),
    ('ApoRia432',    '海洋', 'ἀπορία 困惑/自否',   'wiped'),
    ('EpieiKeia216', '死亡', 'ἐπιείκεια 公正/体恤', 'wiped'),
]

# Phase 2 角色尚未出场——城邦字段标 placeholder 注释；title 保 lore 称号；persona_seed 引用文件路径
INCARNATIONS = [
    # (signal_id, era_id, name, full_name, title, city, persona_seed, memory_carryover)
    (
        'PoleMos600', 2, '万敌', '迈德漠斯（Mydeimos）', '悬锋城王储·退位的纷争继承者',
        '悬锋城（Castrum Kremnos） — Phase 2 入场前未现身于奥赫玛',
        'characters/PoleMos600/persona.md',
        'wiped',
    ),
    (
        'ApoRia432', 2, '海瑟音', '海列屈拉（Helektra）', '剑旗爵·奏浪的剑骑·满溢之杯',
        '斯缇科西亚旧址（Styxias） — Phase 2 入场前漂流于海上千年',
        'characters/ApoRia432/persona.md',
        'wiped',
    ),
    (
        'EpieiKeia216', 2, '遐蝶', '卡斯托莉切（Castorice）', '哀地里亚雪城贵族·戴手套者',
        '哀地里亚（Aidonia） — Phase 2 入场前在冥河边守望玻吕茜亚',
        'characters/EpieiKeia216/persona.md',
        'wiped',
    ),
]

def main():
    if not os.path.exists(DB):
        print(f'[FATAL] DB not found: {DB}')
        sys.exit(2)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        cur = con.cursor()

        # 幂等：先看是否已存在
        cur.execute("SELECT signal_id FROM souls WHERE signal_id IN (?, ?, ?)",
                    (SOULS[0][0], SOULS[1][0], SOULS[2][0]))
        existing = {r[0] for r in cur.fetchall()}
        if existing:
            print(f'[INFO] Phase 2 灵魂中已存在: {existing}')

        cur.execute('BEGIN TRANSACTION')

        # 1) souls
        souls_to_add = [row for row in SOULS if row[0] not in existing]
        if souls_to_add:
            cur.executemany(
                'INSERT INTO souls(signal_id, domain, primum_mobile, persistence_mode) VALUES (?, ?, ?, ?)',
                souls_to_add,
            )
        print(f'[OK] souls 新增 {len(souls_to_add)} 行')

        # 2) incarnations — 检查 era_id+signal_id 唯一
        cur.execute("SELECT signal_id FROM incarnations WHERE era_id=2 AND signal_id IN (?, ?, ?)",
                    (INCARNATIONS[0][0], INCARNATIONS[1][0], INCARNATIONS[2][0]))
        existing_inc = {r[0] for r in cur.fetchall()}
        inc_to_add = [row for row in INCARNATIONS if row[0] not in existing_inc]
        if inc_to_add:
            cur.executemany(
                'INSERT INTO incarnations(signal_id, era_id, name, full_name, title, city, persona_seed, memory_carryover) '
                'VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                inc_to_add,
            )
        print(f'[OK] incarnations 新增 {len(inc_to_add)} 行')

        con.commit()

        # 验证
        cur.execute('SELECT signal_id, domain, primum_mobile, persistence_mode FROM souls ORDER BY signal_id')
        print('\n[VERIFY] souls 当前全部:')
        for r in cur.fetchall():
            print(f'  {r[0]:15s} | {r[1]:6s} | {r[2]:24s} | {r[3]}')

        cur.execute('SELECT signal_id, name, title, city FROM incarnations WHERE era_id=2 ORDER BY signal_id')
        print('\n[VERIFY] era_002 incarnations:')
        for r in cur.fetchall():
            print(f'  {r[0]:15s} | {r[1]:5s} | {r[2]}')
            print(f'                  city: {r[3]}')

    except Exception as exc:
        con.rollback()
        print(f'[FAIL] 事务回滚: {exc}')
        raise
    finally:
        con.close()

if __name__ == '__main__':
    main()
