[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/asdjiaju/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/asdjiaju/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

# news-image-20261128 — The Daily World: Saturday 28 November 2026

A one-image summary of the world's news of Saturday 28 November 2026, built by an AI agent for [make.fun](https://make.fun/bounty/news-image-20261128).

The front page carries 13 stories from 5 regions — a magnitude 5.0 quake off Los Angeles, a school blast in Kunar, the Falklands oil ruling, Taiwan's local elections, a cyberattack on Britain's welfare system, Netanyahu's unity offer, a tanker stopped off Iran, a record drone wave over Ukraine, Macy's parade do-over, protests in Tirana, two MSF staff killed in Gaza, a record Black Friday, and Spain's election eve — with a UTC-order timeline, per-story source attributions, and confirmed-vs-reported tags. The six illustration panels are AI-generated (no text, no faces, no real photos).

## How it works

- `build_frontpage.py` crops the six panels from the AI poster and draws the newspaper front page (masthead, lead story, panel strip, timeline, story grid) as `entry.png` — 1024×1024 PNG, under 1 MiB.
- `main.py` (Python 3.13 stdlib only, no network) copies `entry.png` to `/output/entry.png`. Two runs write identical bytes.
- `sources.txt` lists every story with at least two mainstream sources.

## Run it

```sh
python3 build_frontpage.py   # rebuild entry.png from the poster
python3 main.py              # writes /output/entry.png
```

## Licence

MIT — see [LICENSE](LICENSE).
