"""Verify entry.png for news-image-20261203 before submit.

Checks: PNG 1024x1024 and <=1 MiB; story numbering 1..N; every shown
story has headline + detail + source; all copy fits its line budget
with the real fonts; >=35 stories, >=9 regions, >=20 fields shown;
map badges >=16px apart; render is deterministic (sha256 stable).
Also writes check/preview300.png + crops for visual review.
"""

import hashlib
import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw
import stories as S

HERE = os.path.dirname(os.path.abspath(__file__))
FAILURES = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" — " + detail if detail else ""))
    if not ok:
        FAILURES.append(name)


def main():
    path = os.path.join(HERE, "entry.png")
    img = Image.open(path)
    size = os.path.getsize(path)
    check("png 1024x1024", img.size == (1024, 1024), str(img.size))
    check("png <= 1 MiB", size <= 1024 * 1024, "%d bytes" % size)
    check("png < 350 KB target", size < 350 * 1024, "%d bytes" % size)

    # numbering
    nums = [s["n"] for s in S.STORIES]
    check("numbering 1..N", nums == list(range(1, len(S.STORIES) + 1)),
          str(nums[:3]) + "..." + str(nums[-1]))

    n_also = draw.choose_also_count()
    shown = draw.shown_stories(n_also)
    check("shown >= 35", len(shown) >= 35, "shown=%d" % len(shown))
    regions = {s["region"] for s in shown}
    check("regions >= 9", len(regions) >= 9, "%d %s" % (len(regions), sorted(regions)))
    fields = {s["field"] for s in shown}
    check("fields >= 20", len(fields) >= 20, "%d" % len(fields))

    for s in shown:
        if not (s.get("headline") and s.get("detail") and s.get("source")):
            check("story %d has headline+detail+source" % s["n"], False)

    # line budgets with the real fonts
    colw = (draw.CW - 2 * 12) // 3
    for s in S.STORIES[:3]:
        hl, ok = draw.fit(s["headline"], draw.font("serifb", 27), colw, 2)
        check("lead %d headline <= 2 lines" % s["n"], ok, str(hl))
        dt, ok = draw.fit(s["detail"], draw.font("sans", 13), colw, 2)
        check("lead %d detail <= 2 lines" % s["n"], ok, str(dt))
        wy, ok = draw.fit(s["why"], draw.font("sansi", 11), colw, 2)
        check("lead %d why <= 2 lines" % s["n"], ok, str(wy))
    twd = 482 - draw.CARD_ART_W - 8 - 8
    for s in S.STORIES[3:13]:
        hl, ok = draw.fit(s["headline"], draw.font("sansb", 16), twd, 2)
        check("card %d headline <= 2 lines" % s["n"], ok, str(hl))
        bd, ok = draw.fit(s["detail"], draw.font("sans", 12), twd, 2)
        check("card %d body <= 2 lines" % s["n"], ok, str(bd))

    # stat strip comes only from shown stories
    stats = draw.pick_stats(shown)
    check("stat strip has 6 numbers", len(stats) == 6, str(stats))

    # map badge spacing (same spiral rule as draw_map)
    total, lead_h, card_rows, map_h = draw.measure_total(n_also)
    map_x, map_w = draw.M, 496
    y_map = 6 + 80 + 37 + 16 + 34 + (lead_h + 6) + (card_rows + 6) + 2 + 13
    sx = map_w / 360.0
    sy = map_h / (draw.MAP_LAT_TOP - draw.MAP_LAT_BOT)
    placed = []
    min_d = 999
    for st in S.STORIES[:13]:
        pinx = max(map_x + 3, min(map_x + map_w - 3,
                                  map_x + (st["lon"] + 180) * sx))
        piny = max(y_map + 3, min(y_map + map_h - 3,
                                  y_map + (draw.MAP_LAT_TOP - st["lat"]) * sy))
        bx, by = pinx, piny
        found = False
        for radius in range(11, 46, 6):
            for k in range(12):
                ang = k * math.pi / 6
                cx = pinx + radius * math.cos(ang)
                cy = piny + radius * math.sin(ang) * 0.7
                cx = max(map_x + 9, min(map_x + map_w - 9, cx))
                cy = max(y_map + 9, min(y_map + map_h - 9, cy))
                if all((cx - ox) ** 2 + (cy - oy) ** 2 >= 17 ** 2
                       for ox, oy in placed):
                    bx, by, found = cx, cy, True
                    break
            if found:
                break
        for ox, oy in placed:
            min_d = min(min_d, math.hypot(bx - ox, by - oy))
        placed.append((bx, by))
    check("map badges >= 16px apart", min_d >= 16, "min=%.1fpx" % min_d)

    # DATE CHECK depth
    check("DATE CHECK >= 15 items", len(S.DATE_CHECK) >= 15,
          "%d items" % len(S.DATE_CHECK))
    check("NOT YET present", len(S.NOT_YET) >= 4, "%d items" % len(S.NOT_YET))
    check("timeline reaches 20:14", S.TIMELINE[-1][0] == "20:14",
          str(S.TIMELINE[-1]))

    # determinism: re-render and compare sha256
    h1 = hashlib.sha256(open(path, "rb").read()).hexdigest()
    draw.build()
    h2 = hashlib.sha256(open(path, "rb").read()).hexdigest()
    check("deterministic render (sha256 stable)", h1 == h2, h1[:12])

    # previews + crops
    os.makedirs(os.path.join(HERE, "check"), exist_ok=True)
    img2 = Image.open(path)
    img2.resize((300, 300), Image.LANCZOS).save(
        os.path.join(HERE, "check", "preview300.png"), optimize=True)
    y_leads = 6 + 80 + 37 + 16 + 34
    y_cards = y_leads + lead_h + 6
    crops = {
        "crop_lead1.png": (draw.M, y_leads, draw.M + colw, y_leads + lead_h),
        "crop_card4.png": (draw.M, y_cards, draw.M + 482,
                           y_cards + draw.card_text_height(S.STORIES[3]) + 4),
        "crop_map.png": (map_x, y_map, map_x + map_w, y_map + map_h),
        "crop_also.png": (map_x + map_w + 12, y_map,
                          draw.M + draw.CW, y_map + map_h),
    }
    for name, box in crops.items():
        img2.crop(box).save(os.path.join(HERE, "check", name), optimize=True)
    print("wrote check/preview300.png + %d crops" % len(crops))
    print("shown=%d also=%d regions=%d fields=%d bottom=%d"
          % (len(shown), n_also, len(regions), len(fields), total))

    if FAILURES:
        print("RESULT: %d CHECK(S) FAILED: %s" % (len(FAILURES), FAILURES))
        sys.exit(1)
    print("RESULT: ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
