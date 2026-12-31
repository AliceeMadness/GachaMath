"""Genera lo que necesita la web a partir de data/ y tools/reglas.py:

  docs/data/cartas.json           catálogo
  docs/data/explicaciones/*.json  explicación larga de cada carta
  supabase/instalar.sql           tablas y reglas, para pegar en el SQL Editor de Supabase
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import reglas
from cartas import BASE, BY_RARITY, CARDS, DETAILS, FIELDS, GROUPS, RARITIES, RENAMED, TYPES, ULTRA


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, "utf8", newline="\n")


def dump(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def quote(text):
    return "'" + text.replace("'", "''") + "'"


def sets():
    """Minicolecciones con cartas: id, texto, tamaño, premio, (campo o tipo, valor)."""
    out = []
    for qid, text, (kind, value) in reglas.SETS:
        if kind == "grupo":
            size = sum(1 for c in BASE if value in c.get("groups", ()))
        else:
            size = sum(1 for c in BASE if c["type" if kind == "tipo" else "field"] == value)
        if size:
            out.append((qid, text, size, reglas.set_reward(size), (kind, value)))
    return out


def sql():
    rules = {k: v for k, v in vars(reglas).items() if k.isupper() and isinstance(v, (int, float, str))}
    rules |= {
        "TRADE_MIN_AGE": reglas.TRADE_MIN_HOURS * 3600,
        "EMAIL_DOMAIN_RE": re.escape(reglas.EMAIL_DOMAIN),
        "RAREZAS": ",\n".join(f"  ({quote(r['id'])}, {i}, {r['points']}, {r['odds']})" for i, r in enumerate(RARITIES)),
        "CARTAS": ",\n".join(f"  ({quote(c['id'])}, {quote(c['rarity'])}, {quote(c['type'])}, {quote(c['field'])}, "
                              f"array[{', '.join(quote(g) for g in c.get('groups', []))}]::text[], {quote(c['name'])}, "
                              f"{'null' if c.get('year') is None else c['year']})" for c in CARDS),
        "ULTRA_ODDS": repr(reglas.ULTRA_ODDS),
        "RENOMBRADAS": ",\n".join(f"  ({quote(a)}, {quote(b)})" for a, b in RENAMED.items()),
    }
    rows = []
    for daily, group in ((True, reglas.DAILY), (False, reglas.MILESTONES)):
        for qid, text, key, goal, reward in group:
            goal = goal or (len(BASE) if key == "unique" else len(BY_RARITY[key]))
            rows.append(f"  ({quote(qid)}, {len(rows)}, {quote(text)}, {quote(key)}, {goal}, {reward}, {str(daily).lower()})")
    for qid, text, size, reward, (kind, value) in sets():
        rows.append(f"  ({quote(qid)}, {len(rows)}, {quote(text)}, {quote(kind + ':' + value)}, {size}, {reward}, false)")
    rules["MISIONES"] = ",\n".join(rows)
    template = (ROOT / "supabase" / "plantilla.sql").read_text("utf8")
    # Si falta una regla, KeyError: mejor aquí que en Supabase.
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(rules[m[1]]), template)


def main():
    missing = [c["id"] for c in CARDS if c["id"] not in DETAILS]
    if missing:
        raise SystemExit("Cartas sin explicación: " + ", ".join(missing))
    write(ROOT / "docs/data/cartas.json", dump({
        "cards": [{k: v for k, v in c.items() if k not in ("wiki", "year")} for c in CARDS],
        "rarities": RARITIES, "fields": FIELDS, "types": TYPES, "groups": GROUPS, "renamed": RENAMED,
        "rules": {"size": reglas.PACK_SIZE, "every": reglas.PACK_SECONDS, "everyWeekend": reglas.PACK_SECONDS_WEEKEND,
                  "streakMax": reglas.STREAK_MAX, "max": reglas.PACK_MAX, "holo": reglas.HOLO_ODDS,
                  "holoMult": reglas.HOLO_MULT, "tradeMax": reglas.TRADE_MAX_CARDS, "tradeHours": reglas.TRADE_MIN_HOURS,
                  "nameMax": reglas.NAME_MAX,
                  "tradeOpened": reglas.TRADE_MIN_OPENED, "tradeRatio": reglas.TRADE_MAX_RATIO,
                  "tradeDaily": reglas.TRADE_MAX_DAILY, "pity": reglas.PITY_PACKS,
                  "pityLegendary": reglas.PITY_LEGENDARY, "upgrade": reglas.UPGRADE_COST,
                  "ultra": reglas.ULTRA_ODDS, "marketMax": reglas.MARKET_MAX,
                  "noteMax": reglas.NOTE_MAX, "chatMax": reglas.CHAT_MAX, "chatList": reglas.CHAT_LIST,
                  "games": {"chronoCards": reglas.CHRONO_CARDS, "chronoSeconds": reglas.CHRONO_SECONDS, "chronoGoal": reglas.CHRONO_GOAL,
                            "chronoReward": reglas.CHRONO_REWARD, "hiloSeconds": reglas.HILO_SECONDS, "hiloGoal": reglas.HILO_GOAL,
                            "hiloReward": reglas.HILO_REWARD, "puzzleSide": reglas.PUZZLE_SIDE, "puzzleReward": reglas.PUZZLE_REWARD,
                            "puzzleNameReward": reglas.PUZZLE_NAME_REWARD}},
    }))
    for card in CARDS:
        write(ROOT / f"docs/data/explicaciones/{card['id']}.json", dump(DETAILS[card["id"]]))
    write(ROOT / "supabase/instalar.sql", sql())
    print(f"{len(CARDS)} cartas. Si has cambiado cartas o reglas, vuelve a ejecutar supabase/instalar.sql en Supabase.")


if __name__ == "__main__":
    main()
