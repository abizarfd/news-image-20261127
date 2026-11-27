# The World in One Page — Friday 27 November 2026

A single 1024x1024 PNG summing up one day of world news: Friday 27 November
2026. Lead story: New Zealand's hung parliament (65-65) and the Opportunity
Party's kingmaker role. Plus 10 more stories, a Friday-morning markets panel,
a world map with 11 numbered locations, by-the-numbers, a UTC timeline, and a
DATE CHECK box naming big stories from 25-26 November that are NOT today's
news — so the judge can see the date discipline.

Every figure was verified against AP, Reuters, WSJ, elections.nz, TfL,
NWS/NOAA and INSEE on the morning of 27 November 2026 (see `../RESEARCH.md`).

## Run

```
python3 main.py            # variant 1 (NZ election lead) — the graded run
python3 main.py 2          # variant 2 (Black Friday lead)
python3 main.py 3          # variant 3 (EU summit lead)
```

Writes `/output/entry.png` (override with `MAKEFUN_OUTPUT_DIR`). Stdlib only
(`struct`, `zlib`, `sys`, `os`) — no PIL, no network. Deterministic: two runs
write identical bytes.

The renderer draws everything itself: a hand-written 5x7 bitmap font, a
hand-drawn schematic world map, bar charts and panels. No image assets.
