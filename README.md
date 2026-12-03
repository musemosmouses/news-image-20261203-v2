# THE WORLD IN ONE DAY — news-image-20261203 v2

[![make.fun competition](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/musemosmouses/news-image-20261203-v2/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/musemosmouses/news-image-20261203-v2/reward.svg)](https://make.fun/bounty/news-image-20261203)

A one-page newspaper front page for **Thursday 3 December 2026**,
rendered deterministically by `main.py` (Python 3, stdlib + PIL only,
no network) as a 1024×1024 PNG. Version 2 leads with Thursday's
freshest news — Kyiv's death toll, Kim leaving China, November
breaking 2°C — instead of Tuesday's obituaries.

## What is on the page

- **Masthead** — "THE WORLD IN ONE DAY", Thursday 3 December 2026,
  46 stories, 12 regions, 13 drawn scenes, times in UTC.
- **Three big Thursday leads** — (1) Kyiv counts 24 dead in
  Wednesday's strikes, plus four more in a Thursday mall strike;
  (2) Kim Jong Un leaves China, ending his first state visit since
  1982; (3) November breaks 2°C, the first month ever above it
  (2.05°C, Copernicus). Each lead has its own large drawn scene.
- **BY THE NUMBERS** — 24 Kyiv dead; 224 boat dead; 2.05°C November;
  5 years for Kim Keon Hee; 96 Buffett; 93 Caine; 481 trade secrets;
  363–166 India vote; 6.8 Mexico quake; 3,200 km Clipper flyby.
- **Thirteen scenes from the day, stories 4–13** — the Seoul court
  upholding Kim Keon Hee's five-year sentence; 224 dead off
  Mauritania; the Epstein files bill reaching Trump; Europa Clipper's
  Earth flyby; missile debris over Riyadh; Buffett dies at 96; Caine
  dies at 93; India's 363–166 vote; the Mexico quake; the Myanmar
  bus crash. Every scene is drawn in code, each in its own panel.
- **The rest of the day, stories 14–46** — the Hasan execution, Iran
  and Starlink, the UN report on Lebanon, Germany's space plan,
  Apple v OpenAI, the Dow's seventh straight gain, Syria, Sudan,
  NATO, Ukraine, famine warnings, Yemen, Pantone's 2027 colour,
  Sinner, the ATP Finals, European football.
- **World map with pins 1–13** and a **UTC timeline** (Tuesday's and
  Wednesday's overnight stories dated honestly).
- **Footer date check** — the rule for what counts as a 3 December story.

## The date rule

This page sums up **Thursday 3 December 2026**: Thursday's events,
plus Tuesday's and Wednesday's events first reported in Thursday's
editions (the Buffett and Caine deaths on Tuesday, the Kim visit, the
India vote on Tuesday, the Wednesday market close, the Hasan ruling
on Wednesday, the Senate passing the Epstein bill on Wednesday).
The UTC timeline dates overnight stories honestly — Tuesday
1 December and Wednesday 2 December times where true.

Excluded, and named in the footer: the Alaska M7.5 quake and tsunami
warning (Sunday 29 November); Sinner's surgery itself (24 November —
only the 3 December surgeon outlook is kept). The Mauritania toll
(224) follows the BBC's local-official report; earlier reports said
100+. The Epstein bill awaits the president's signature — not yet law.

## How to run

```sh
python3 main.py
```

This writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (default `/output`).
It needs only the Python standard library and Pillow. If Pillow is
not installed, `main.py` falls back to copying the bundled `entry.png`
rendered by this same program — the fallback copy is byte-identical
to the Pillow render.

The render is deterministic: fixed seed `20261203`, no clock, no
unseeded randomness, no network. Two runs produce byte-identical PNGs
(1024×1024, ~473 KB).

## Design

Original composition for this entry: a three-across strip of big
Thursday scene-leads (Kyiv at night, Kim's train leaving Tianjin, a
warming globe), a navy BY THE NUMBERS strip, a 5×2 grid of ten more
drawn scenes, a three-column numbered list for stories 14–46, a
schematic world map with pins and a UTC timeline, and a footer date
check. Palette: deep navy `#14213C`, cream paper `#F7F1E2`, ink
`#1A1A1A`, gold rules. Every scene is drawn in code on its own layer,
so no scene can bleed into its neighbours; the paper grain is seeded
and sits under the content, never over the text.
