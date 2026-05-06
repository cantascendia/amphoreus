#!/usr/bin/env python3
"""
build_site_data.py — 从 eras/era_NNN/state.db 生成 site/data.js

策略 hybrid：
  - DB 实时：era_state、titans.state、incarnations、pollution_events
  - 静态 lore fallback：城邦坐标 / motto / 完整 13 黄金裔名册 / 5 个 Era 摘要

用法：
    python scripts/build_site_data.py [--era 1]
"""
from __future__ import annotations
import argparse
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "eras" / "era_001" / "state.db"
OUTPUT = ROOT / "site" / "data.js"

# ---------------------------------------------------------------------------
# 静态 lore — DB 中没有的部分
# ---------------------------------------------------------------------------

STATIC_ERAS = [
    {"id":"init","name":"启蒙世","en":"Era of Awakening",
     "summary":"十二泰坦自神明投下的火种中诞生，混沌被秩序取代，刻法勒立于中心。",
     "span":"前光历 · 不可纪元",
     "events":[
         {"tag":"创世","text":"刻法勒立于混沌中心，时间、空间、因果自其神体流溢。"},
         {"tag":"编织","text":"墨涅塔、瑟希斯、欧洛尼斯三泰坦编织命运的金线。"}],
     "pollution":0.00,"sealed":True},
    {"id":"making","name":"造物世","en":"Era of Making",
     "summary":"艾格勒掌昼，欧洛尼斯掌夜。六月既出，留其二：红月与金月。",
     "span":"光历 0 — 光历 1200",
     "events":[
         {"tag":"昼","text":"艾格勒以百眼之姿俯瞰，光芒分昼。"},
         {"tag":"夜","text":"欧洛尼斯造六月，最终仅留红月与金月。"},
         {"tag":"山","text":"吉奥里亚耸众山，开沟壑，为大地立骨。"}],
     "pollution":0.00,"sealed":True},
    {"id":"gold","name":"黄金世","en":"Golden Era",
     "summary":"泰坦与凡人共处，神谕由「神礼观众」传递。城邦兴起。",
     "span":"光历 1200 — 光历 3600",
     "events":[
         {"tag":"神谕","text":"吕枯耳戈斯多次面陈刻法勒，传世人凡音。"},
         {"tag":"城邦","text":"奥赫玛、雅努萨波利斯、悬锋城、神悟树庭次第建立。"}],
     "pollution":0.07,"sealed":True},
    {"id":"strife","name":"纷争世","en":"Era of Strife",
     "summary":"黑潮自地平线外诞生。尼卡多利首先接触并失去神志。瑟希斯失去神体，墨涅塔以丝线收拢。",
     "span":"光历 3600 — 光历 3870",
     "events":[
         {"tag":"黑潮","text":"不可名状的黑潮席卷世界，影响所及，神志尽失。"},
         {"tag":"丝线","text":"墨涅塔搜集瑟希斯四散之躯，金线由此降世。"},
         {"tag":"元凶","text":"塞纳托斯被公认为黑潮元凶。"}],
     "pollution":0.34,"sealed":True},
    {"id":"fading","name":"幻灭世","en":"Era of Fading",
     "summary":"刻法勒神性黯淡，献出火种，留下创世神谕：黄金裔将取回十二火种，再造翁法罗斯。",
     "span":"光历 3870 — 光历 4931",
     "events":[
         {"tag":"神谕","text":"众神时代落幕，黄金裔之名响彻人间。"},
         {"tag":"逐火","text":"第一次逐火之旅以失败告终；阳雷骑士剑指天空。"},
         {"tag":"回归","text":"昔涟与白厄约，永劫回归启动。计算停滞于最终阶段。"}],
     "pollution":0.92,"sealed":False},
]

# 完整 13 黄金裔名册（DB.incarnations 仅 seed 4 个；其余从 lore fallback）
STATIC_HEIRS_CATALOG = [
    {"id":"aglaea","name":"阿格莱雅","en":"Aglaea","signal":"Kalos618","path":"浪漫 · Beauty",
     "inherits":"mnestia","flaw":"同理心缓慢被侵蚀","city":"okhema","sigil":"◈"},
    {"id":"mydei","name":"万敌","en":"Mydei","signal":"PoleMos600","path":"纷争 · The Hunt",
     "inherits":"nikador","flaw":"裂魂代价 / 五分自我","city":"kremnos","sigil":"✕"},
    {"id":"anaxa","name":"那刻夏","en":"Anaxa","signal":"SkeMma720","path":"理性 · Erudition",
     "inherits":"cerces","flaw":"焰核内燃 / 无法回头","city":"tree-court","sigil":"⌬"},
    {"id":"castorice","name":"遐蝶","en":"Castorice","signal":"EpieiKeia216","path":"死亡 · Equilibrium",
     "inherits":"thanatos","flaw":"触者必殁 / 双生残缺","city":"styxia","sigil":"☘"},
    {"id":"tribbie","name":"缇宝","en":"Tribbie","signal":"HapLotes405","path":"门径 · Harmony",
     "inherits":"janusa","flaw":"神力将耗尽，化为娃娃","city":"janusopolis","sigil":"◯◯◯"},
    {"id":"phainon","name":"白厄","en":"Phainon","signal":"NeiKos496","path":"负世 · Destruction",
     "inherits":"kephale","flaw":"完美无瑕 / 唯一的轮回者","city":"aedes-elysiae","sigil":"☉"},
    {"id":"cipher","name":"赛飞儿","en":"Cipher","signal":"OreXis945","path":"诡计 · Elation",
     "inherits":"fuli","flaw":"谎言反噬 / 难辨真伪","city":"okhema","sigil":"✺"},
    {"id":"cerydra","name":"刻律德菈","en":"Cerydra","signal":"HubRis504","path":"律法 · Order",
     "inherits":"—","flaw":"律法以人命为代价","city":"okhema","sigil":"⚖"},
    {"id":"hysilens","name":"海瑟音","en":"Hysilens","signal":"ApoRia432","path":"海洋 · Nihility",
     "inherits":"hyacine","flaw":"千年孤眠 / 守狱者","city":"styxia","sigil":"〰"},
    {"id":"hyacine","name":"风堇","en":"Hyacine","signal":"EleOs252","path":"天空 · Preservation",
     "inherits":"aigle","flaw":"光之治愈，自身渐熄","city":"okhema","sigil":"✶"},
    {"id":"terravox","name":"丹恒·腾荒","en":"TerraVox","signal":"SkoPeo365","path":"大地 · Permanence",
     "inherits":"georios","flaw":"掣地的伏龙 / 异乡之客","city":"wandering","sigil":"⟁"},
    {"id":"cyrene","name":"昔涟","en":"Cyrene","signal":"PhiLia093","path":"岁月 · Remembrance",
     "inherits":"oronyx","flaw":"记忆漏洞 / 被反复抹除","city":"aedes-elysiae","sigil":"∞"},
    {"id":"trailblazer","name":"开拓者","en":"Trailblazer","signal":"External-Var",
     "path":"开拓 · Trailblaze","inherits":"岁月（暂代）","flaw":"外来变量 / 已死之人",
     "city":"external","sigil":"☆"},
]

# 城邦坐标 / motto — DB 暂无，全部 lore-static
STATIC_CITIES = [
    {"id":"okhema","name":"奥赫玛","en":"Okhema","titan":"mnestia",
     "motto":"云石与沐浴之圣城","pollution":0.18,"x":0.42,"y":0.46,"status":"shining"},
    {"id":"janusopolis","name":"雅努萨波利斯","en":"Janusopolis","titan":"janusa",
     "motto":"千门之城 / 神谕之城","pollution":0.22,"x":0.66,"y":0.32,"status":"opening"},
    {"id":"kremnos","name":"悬锋城","en":"Castrum Kremnos","titan":"nikador",
     "motto":"移动的战争堡垒","pollution":0.55,"x":0.18,"y":0.30,"status":"mobile"},
    {"id":"styxia","name":"斯缇科西亚","en":"Styxia","titan":"thanatos",
     "motto":"亡灵之河的渡口","pollution":0.71,"x":0.74,"y":0.66,"status":"crisis"},
    {"id":"tree-court","name":"神悟树庭","en":"Twilight Court","titan":"cerces",
     "motto":"理性之巨树 / 七贤人","pollution":0.34,"x":0.30,"y":0.68,"status":"stable"},
    {"id":"aedes-elysiae","name":"哀丽秘榭","en":"Aedes Elysiae","titan":"demiurge",
     "motto":"记忆构筑之故乡","pollution":0.05,"x":0.50,"y":0.18,"status":"sanctum"},
    {"id":"dawncliff","name":"黎明云崖","en":"Dawncloud Cliff","titan":"aigle",
     "motto":"日光最初降临之处","pollution":0.12,"x":0.86,"y":0.50,"status":"shining"},
]

# titans 的 path / domain 映射（DB 只有 name/domain/title/state，path 是 lore 元数据）
TITAN_PATH_MAP = {
    "刻法勒":("kephale","负世","Destruction"),
    "艾格勒":("aigle","天空","Preservation"),
    "欧洛尼斯":("oronyx","岁月","Remembrance"),
    "墨涅塔":("mnestia","浪漫","Beauty"),
    "塞纳托斯":("thanatos","死亡","Equilibrium"),
    "瑟希斯":("cerces","理性","Erudition"),
    "吉奥里亚":("georios","大地","Permanence"),
    "尼卡多利":("nikador","纷争","The Hunt"),
    "雅努斯":("janusa","通途","Harmony"),
    "扎格列斯":("fuli","诡计","Elation"),
    "法吉娜":("hyacine","海洋","Nihility"),
    "塔兰顿":("talanton","律法","Order"),
}

# ---------------------------------------------------------------------------
# DB 读取
# ---------------------------------------------------------------------------

def read_db(db_path: Path) -> dict:
    if not db_path.exists():
        print(f"[warn] DB 不存在：{db_path} — 仅生成 lore fallback", file=sys.stderr)
        return {}
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    state = dict(cur.execute("SELECT * FROM era_state ORDER BY era_id DESC LIMIT 1").fetchone() or {})
    souls = [dict(r) for r in cur.execute("SELECT * FROM souls").fetchall()]
    titans_db = [dict(r) for r in cur.execute("SELECT * FROM titans").fetchall()]
    incarnations = [dict(r) for r in cur.execute(
        "SELECT * FROM incarnations WHERE era_id=?", (state.get("era_id"),)).fetchall()]
    pollution_events = [dict(r) for r in cur.execute(
        "SELECT * FROM pollution_events WHERE era_id=? ORDER BY tick DESC LIMIT 20",
        (state.get("era_id"),)).fetchall()]
    chronicler = [dict(r) for r in cur.execute(
        "SELECT * FROM chronicler_entries WHERE era_id=? ORDER BY tick DESC LIMIT 10",
        (state.get("era_id"),)).fetchall()]
    relationships = [dict(r) for r in cur.execute(
        "SELECT * FROM relationships WHERE era_id=?", (state.get("era_id"),)).fetchall()]
    # city_state 自 v2 schema 起；老库可能没有
    try:
        cities_db = [dict(r) for r in cur.execute(
            "SELECT * FROM city_state WHERE era_id=? ORDER BY pollution DESC",
            (state.get("era_id"),)).fetchall()]
    except sqlite3.OperationalError:
        cities_db = []

    con.close()
    return {
        "state": state,
        "souls": {s["signal_id"]: s for s in souls},
        "titans": titans_db,
        "incarnations": {i["signal_id"]: i for i in incarnations},
        "pollution_events": pollution_events,
        "chronicler": chronicler,
        "relationships": relationships,
        "cities": cities_db,
    }

# ---------------------------------------------------------------------------
# 数据合并
# ---------------------------------------------------------------------------

def build_experiment(db: dict) -> dict:
    s = db.get("state", {})
    return {
        "scepter": "δ-me13",
        "administrator": "Lygus · 来古士 · 吕枯耳戈斯",
        "administrator_signal": "Leoreia300 (masquerade) / Zandr·壹·桑原 (truth)",
        "progress": round(s.get("flames_collected", 0) / 12, 4) if s else 0.0001,
        "current_cycle": s.get("era_id", 1),
        "current_tick": s.get("started_at_tick", 0),
        "light_calendar_year": s.get("light_calendar_year", 4870),
        "pollution": s.get("pollution", 0.0),
        "pollution_phase": s.get("pollution_phase", "gilded"),
        "intervene_points": s.get("intervene_points", 3),
        "overwrite_used": bool(s.get("overwrite_used", 0)),
        "target_cycles": 33550337,
        "era_internal": "Era Nova · 启始世",
        "coreflames_collected": s.get("flames_collected", 0),
        "coreflames_total": 12,
        "next_milestone": "第一次「再创世」 — 待 12 火种归位",
        "primum_mobile_factors": 12,
        "nous_observed_at_cycle": 28371292,
    }


def build_titans(db: dict) -> list[dict]:
    db_titans = {t["name"]: t for t in db.get("titans", [])}
    out = []
    for cn, (tid, domain, path) in TITAN_PATH_MAP.items():
        d = db_titans.get(cn, {})
        # DB.state → 视觉态映射
        state_map = {"alive": "weaving", "corrupted": "mad", "dead": "lost",
                     "flame_taken": "hollowed", "slumber": "observing"}
        out.append({
            "id": tid,
            "name": cn,
            "en": d.get("name", "") if False else cn,  # keep CN-only; mock used en
            "domain": domain,
            "path": path,
            "state": state_map.get(d.get("state"), "weaving"),
            "coreflame": "unbroken" if d.get("state") == "alive" else "missing",
            "title": d.get("title", ""),
            "successor": d.get("successor_signal"),
        })
    # 隐藏 13 号
    out.append({"id":"demiurge","name":"德谬歌","en":"Demiurge","domain":"记忆/创世",
                "path":"Genesis","state":"lost","coreflame":"missing"})
    return out


def build_heirs(db: dict) -> list[dict]:
    incarnations = db.get("incarnations", {})
    out = []
    for h in STATIC_HEIRS_CATALOG:
        sig = h["signal"]
        inc = incarnations.get(sig)
        souls = db.get("souls", {})
        soul = souls.get(sig)
        # 以 DB 中实际 persistence_mode 决定 status
        if inc and soul:
            mode = soul.get("persistence_mode", "wiped")
            status = "looper" if mode == "full" else "alive"
            extra = {"title": inc.get("title", ""), "city_cn": inc.get("city", "")}
        else:
            status = h.get("status", "alive")
            extra = {}
        out.append({**h, "status": status, **extra})
    return out


def build_logs(db: dict) -> list[dict]:
    """合并 pollution_events + chronicler_entries → 时序日志（截断版）"""
    logs = []
    for ev in db.get("pollution_events", []):
        delta = ev.get("delta", 0)
        level = "CRIT" if delta > 0.05 else "WARN" if delta > 0.02 else "INFO"
        logs.append({
            "ts": f"光历 · tick {ev['tick']:03d}",
            "level": level,
            "txt": f"Black Tide Δ={delta:+.3f} at {ev.get('location','—')} "
                   f"(cause: {ev.get('cause','tick_growth')})",
        })
    for ce in db.get("chronicler", []):
        logs.append({
            "ts": f"光历 · tick {ce['tick']:03d}",
            "level": "CANON" if ce.get("is_canon") else "INFO",
            "txt": f"[{ce.get('speaker','—')}] {ce.get('content','')[:120]}",
        })
    # 若 DB 空 — fallback 几条 lore-static 日志
    if not logs:
        logs = [
            {"ts":"光历 4870 · 自由之月 · 21","level":"INFO",
             "txt":"Cycle 1 initiated. Twelve factors loaded. Coreflames anchored."},
            {"ts":"光历 4870 · 自由之月 · 21","level":"INFO",
             "txt":"Signal NeiKos496 (Phainon) — looper trait recurring across extrapolations."},
            {"ts":"光历 4870 · 自由之月 · 23","level":"WARN",
             "txt":"Black Tide vector held within tolerance. Within nominal first-cycle band."},
        ]
    return logs


def build_canon_entries(db: dict) -> list[dict]:
    """is_canon=1 的 chronicler_entries 全文，按 tick 升序，供 codex/chronicle 渲染。"""
    out = []
    for ce in sorted(db.get("chronicler", []), key=lambda x: x.get("tick", 0)):
        if not ce.get("is_canon"):
            continue
        out.append({
            "tick": ce.get("tick"),
            "era_id": ce.get("era_id"),
            "speaker": ce.get("speaker", "—"),
            "content": ce.get("content", ""),
            "is_user_intervention": bool(ce.get("is_user_intervention", 0)),
        })
    return out


def build_cities(db: dict) -> list[dict]:
    """优先使用 DB.city_state（实时 pollution）；DB 空表回退 lore-static。"""
    db_cities = db.get("cities", [])
    if not db_cities:
        return STATIC_CITIES
    out = []
    for c in db_cities:
        out.append({
            "id":        c.get("city_id"),
            "name":      c.get("name"),
            "en":        c.get("en"),
            "titan":     c.get("titan"),
            "motto":     c.get("motto"),
            "pollution": c.get("pollution", 0.0),
            "x":         c.get("map_x", 0.5),
            "y":         c.get("map_y", 0.5),
            "status":    c.get("status", "shining"),
        })
    return out

# ---------------------------------------------------------------------------
# 输出
# ---------------------------------------------------------------------------

JS_TEMPLATE = """/* Amphoreus — canonical data spine
   翁法罗斯 · 数据中枢
   AUTO-GENERATED by scripts/build_site_data.py — DO NOT EDIT BY HAND.
   Source: {db_path}
   Generated for era_id={era_id} tick={tick} pollution={pollution:.4f}
*/

window.AMPH = (function () {{
  const EXPERIMENT = {experiment};
  const ERAS = {eras};
  const TITANS = {titans};
  const HEIRS = {heirs};
  const CITIES = {cities};
  const LOGS = {logs};
  const CANON_ENTRIES = {canon};
  const VIEW_MODES = {{
    classical: {{ label: '古典视角', sub: 'Mortal eyes' }},
    lygus:     {{ label: '来古士视角', sub: 'Administrator' }},
  }};
  return {{ EXPERIMENT, ERAS, TITANS, HEIRS, CITIES, LOGS, CANON_ENTRIES, VIEW_MODES }};
}})();
"""


def detect_latest_era() -> int:
    """扫描 eras/era_NNN/ 目录返回最大编号。无任何 era 时返回 1。"""
    eras_dir = ROOT / "eras"
    if not eras_dir.exists():
        return 1
    latest = 0
    for d in eras_dir.iterdir():
        if d.is_dir() and d.name.startswith("era_") and (d / "state.db").exists():
            try:
                n = int(d.name.split("_")[1])
                if n > latest:
                    latest = n
            except (ValueError, IndexError):
                pass
    return latest if latest > 0 else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--era", type=int, default=None,
                        help="era id (默认自动检测 eras/ 下最大编号)")
    parser.add_argument("--db", type=Path, default=None, help="path to state.db")
    args = parser.parse_args()

    era_id = args.era if args.era is not None else detect_latest_era()
    db_path = args.db or (ROOT / "eras" / f"era_{era_id:03d}" / "state.db")
    db = read_db(db_path)

    payload = {
        "experiment": json.dumps(build_experiment(db), ensure_ascii=False, indent=2),
        "eras":       json.dumps(STATIC_ERAS, ensure_ascii=False, indent=2),
        "titans":     json.dumps(build_titans(db), ensure_ascii=False, indent=2),
        "heirs":      json.dumps(build_heirs(db), ensure_ascii=False, indent=2),
        "cities":     json.dumps(build_cities(db), ensure_ascii=False, indent=2),
        "logs":       json.dumps(build_logs(db), ensure_ascii=False, indent=2),
        "canon":      json.dumps(build_canon_entries(db), ensure_ascii=False, indent=2),
        "db_path":    str(db_path.relative_to(ROOT)) if db_path.exists() else "(missing)",
        "era_id":     db.get("state", {}).get("era_id", "—"),
        "tick":       db.get("state", {}).get("started_at_tick", "—"),
        "pollution":  db.get("state", {}).get("pollution", 0.0),
    }
    out = JS_TEMPLATE.format(**payload)

    OUTPUT.write_text(out, encoding="utf-8")
    print(f"[ok] wrote {OUTPUT.relative_to(ROOT)}  "
          f"({len(out):,} bytes)  era_id={payload['era_id']}  tick={payload['tick']}")


if __name__ == "__main__":
    main()
