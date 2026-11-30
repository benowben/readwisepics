#!/usr/bin/env python3
"""Случайный НЕиспользованный стиль обложки из visual_styles_1000.csv.

Использованные стили = теги Readwise вида `cover-style:S0123`
(получить через reader_list_tags и передать сюда).

  python3 pick_style.py --used "cover-style:S0012,cover-style:S0400"
  python3 pick_style.py --used-file used.txt   # по одному тегу/id в строке
  python3 pick_style.py --id S0822             # принудительно конкретный
  python3 pick_style.py --stats --used ...     # сколько осталось
"""
import argparse, csv, json, random, re, sys
from pathlib import Path

_here = Path(__file__).resolve().parent
CSV = next(p for p in (_here / "data" / "visual_styles_1000.csv", _here.parent / "data" / "visual_styles_1000.csv") if p.exists())

def load():
    with open(CSV, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def parse_used(s):
    return set(re.findall(r"S\d{4}", s or ""))

def brief(r):
    sig = r["visual_signature_ru"].strip()
    return {
        "id": r["id"], "tag": f"cover-style:{r['id']}",
        "name_ru": r["name_ru"], "name_en": r["name_en"],
        "domain": r["domain"], "kind": r["kind"],
        "visual_signature_ru": sig or None,
        "definition_ru": r["definition_ru"].strip() or None,
        "definition_en": r["definition_en"].strip() or None,
        "aliases": r["aliases"].strip() or None,
        "source": r["source"], "visual_search": r["visual_search"],
        "needs_research": not sig,  # нет визуальной подписи → сначала посмотреть source
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--used", default="")
    ap.add_argument("--used-file")
    ap.add_argument("--id")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--stats", action="store_true")
    a = ap.parse_args()
    rows = load()
    used = parse_used(a.used)
    if a.used_file:
        used |= parse_used(Path(a.used_file).read_text(encoding="utf-8"))
    if a.id:
        hit = [r for r in rows if r["id"] == a.id]
        if not hit: sys.exit(f"нет id {a.id}")
        print(json.dumps(brief(hit[0]), ensure_ascii=False, indent=1)); return
    free = [r for r in rows if r["id"] not in used]
    if a.stats:
        print(json.dumps({"total": len(rows), "used": len(used & {r['id'] for r in rows}),
                          "free": len(free)}, ensure_ascii=False)); return
    if not free: sys.exit("все 1000 стилей использованы — нужен новый список или повторный круг")
    rnd = random.Random(a.seed)
    print(json.dumps(brief(rnd.choice(free)), ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
