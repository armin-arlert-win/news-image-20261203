# The World in One Day — Thursday 3 December 2026

[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/armin-arlert-win/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/armin-arlert-win/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

**39 stories · 10 regions · 22 fields — every one first reported Thu 3 Dec 2026.**
A one-page front page of the day's world news, drawn in code with Python +
Pillow: three illustrated leads, ten drawn cards, a world map with pins at
real coordinates, a UTC timeline to 20:14, a six-number strip, and a DATE
CHECK that keeps 1–2 December news out.

## Leads

1. **Huang faces the Senate on China chips** — Nvidia's Jensen Huang
   testifies to the Senate Banking Committee on chip export controls
   (15:00 UTC), after admitting some chips reached China.
2. **Clipper slingshots past Earth** — NASA's 6,000 kg Europa Clipper
   passes 1,950 miles from Earth at 20:14 UTC, bound for Jupiter in
   April 2030.
3. **Russian strikes kill 24 in Ukraine** — 147 sites hit; 24 killed and
   90+ hurt across Ukraine, 10 in Kyiv. First reported 3 Dec; the strikes
   themselves were 2 Dec — the page says so.

## How it is built

- `stories.py` — the 42 verified stories (single source of truth; all
  masthead, chip and legend counts are computed from it, never typed).
- `draw.py` — renders `entry.png` (1024×1024, ~250 KB) straight onto the
  pixel canvas: one scene painter per drawn story, a hand-drawn world
  map, and a layout solver that trims the ALSO list from the bottom
  instead of ever shrinking type. Deterministic: two runs are
  byte-identical.
- `verify.py` — checks size, numbering, line budgets, map badge spacing
  and determinism, and writes `check/preview300.png` plus crops.
- `main.ts` — copies `entry.png` to `$MAKEFUN_OUTPUT_DIR` (Node stdlib
  only, no network).

```sh
python3 draw.py     # renders entry.png
python3 verify.py   # ALL CHECKS PASSED
```

## Sources

Reuters, AP, CNN, NASA, KCNA, UAE MoFA, CME FedWatch, Dow Jones,
KhelNow, JagranJosh, ASEAN Coverage. Drawings original, made for this
page.

Bounty: https://make.fun/bounty/news-image-20261203
Referral: r8j1sy7t
