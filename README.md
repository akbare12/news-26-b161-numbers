# THE WORLD IN ONE DAY — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b161-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b161-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026** for
the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126)
($100, top 50). Repository: `akbare12/news-26-b161-numbers`.

## The day in one page (layout V157)

Three vertical rails under a masthead and a DATE CHECK strip: **ALSO TODAY**
on the left (37 items in one narrow column), the **three heroes stacked**
in the centre, and **10 MORE STORIES** stacked on the right — then a
full-width world map with a numbered PIN INDEX, a timeline strip and a
footer. Fifty stories, twenty regions.

- **Hero 1 — Macy's 100th Thanksgiving parade postponed [C].** First weather
  delay in the parade's history; high winds force a move to Saturday
  28 Nov, 08:30. Gusts up to 60 mph.
- **Hero 2 — IRGC claims two tankers hit by mines [CL].** A supertanker said
  to carry over 2 million barrels; the claim is unverified. Brent $93.8
  (+0.9%); UKMTO Warning 222-26.
- **Hero 3 — Global markets rebound after the tariff salvo [C].** Fourteen
  partners, China 20%; duties will not stack on July's. STOXX 600 +1.6%.

Every story is tagged **[C] confirmed**, **[R] reported** or **[CL] claim**.
The DATE CHECK strip names exactly the seven stories that are **not**
26 November news: COP31 failing (22 Nov), Shenzhou-24 (25 Nov), the Cairo
tanker deaths (25 Nov), the Cartagena hostages freed (25 Nov), the
Australia–Solomon pact (25 Nov), the UK energy rise announced (25 Nov)
and the Huawei conviction (24 Nov).

## Files

- `entry.png` — the entry image, 1024×1024, rendered by `gen.py`.
- `gen.py` — the renderer (Pillow, build-time only). It measures every
  string before drawing it and asserts: no overflow, hero text clear of
  the stat bar, art never under text, map pins pairwise ≥ 15 px apart and
  on drawn land, deck at most two rows, DATE CHECK exactly seven items,
  no ALSO item sharing ≥ 3 distinctive words with a hero or a card.
- `main.py` — the entry point. Standard library only (`os`, `shutil`,
  `hashlib`): it copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`
  and verifies size, PNG magic bytes and sha256 after the copy.
- `LICENSE` — MIT.

## Run

```sh
python3 gen.py            # re-render entry.png (deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Verification

- `entry.png`: sha256 `f189784d5b57eca5e607531d6bebf647c3399a7bad1c11c8e984b6d73a632c87`,
  258225 bytes, 1024×1024, deterministic across runs (same sha256 twice).
- 50 stories (3 heroes + 10 cards + 37 ALSO), 20 regions.
- Standard-library venv simulation: **PASS**. Fresh venv without Pillow
  (`import PIL` fails), different cwd, read-only repo copy, empty output
  dir — `main.py` exits 0 and the output sha256 matches the repo image
  (`f189784d…`, 258225 bytes).
