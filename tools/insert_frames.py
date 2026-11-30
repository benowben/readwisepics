#!/usr/bin/env python3
"""Вставить кадры из видео в читабельную версию.

  python3 -I insert_frames.py readable_final.md frames.json out.md
frames.json: [{"mark": 600, "url": "https://..."}, ...]  (mark — секунды)

Кадр ставится отдельным блоком ПЕРЕД первым абзацем, в котором есть таймкод >= mark
(т.е. сразу после абзаца, где пересекается отметка). Текст не меняется — скрипт
сам проверяет, что после удаления вставок файл совпадает с исходным.
"""
import json, re, sys

TS = re.compile(r"\[(\d+(?::\d{2}){1,2})\]")

def sec(t):
    s = 0
    for p in t.split(":"): s = s * 60 + int(p)
    return s

def fmt(m):
    h, r = divmod(m, 3600); mi, s = divmod(r, 60)
    return f"{h}:{mi:02d}:{s:02d}" if h else f"{mi}:{s:02d}"

def main():
    src, fj, out = sys.argv[1:4]
    text = open(src, encoding="utf-8").read()
    frames = sorted(json.load(open(fj, encoding="utf-8")), key=lambda f: f["mark"])
    head, sep, body = text.partition("\n---\n")
    if not sep: head, body = "", text
    blocks = body.split("\n\n")
    res, fi = [], 0
    for b in blocks:
        tss = [sec(x) for x in TS.findall(b)] if re.match(r"\*\*\d+\.\*\*", b.strip()) else []
        while fi < len(frames) and tss and max(tss) >= frames[fi]["mark"]:
            f = frames[fi]; lab = fmt(f["mark"])
            res.append(f"![Кадр {lab}]({f['url']})\n*Кадр [{lab}]*"); fi += 1
        res.append(b)
    for f in frames[fi:]:  # хвост (если отметка позже последнего таймкода)
        lab = fmt(f["mark"]); res.append(f"![Кадр {lab}]({f['url']})\n*Кадр [{lab}]*")
    new = head + sep + "\n\n".join(res)
    check = re.sub(r"!\[Кадр [^\]]+\]\([^)]+\)\n\*Кадр \[[^\]]+\]\*\n\n", "", new)
    assert check == text, "текст изменился при вставке кадров"
    open(out, "w", encoding="utf-8").write(new)
    print(f"вставлено кадров: {len(frames)}")

if __name__ == "__main__":
    main()
