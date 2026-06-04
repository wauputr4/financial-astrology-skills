# Financial Astrology Skills

Open Agent Skills for exploratory financial astrology research across crypto, equities, ETFs, commodities, FX, and other investment assets.

This repository packages a reusable agent skill for finding astrological aspect-cycle patterns in market data using [`hermetic-alpha-library`](https://github.com/wauputr4/hermetic-alpha-library).

> skills.sh directory listing is pending indexing. The skill is already installable through the open `skills` CLI with `npx skills add wauputr4/financial-astrology-skills`.

> Not financial advice. These skills are for exploratory event studies, hypothesis generation, and reproducible research workflows. They do not produce standalone trading signals.

## Available skills

### financial-astrology-pattern-search

Research whether astrological aspect cycles correlate with forward returns across financial assets. The workflow fetches market candles, generates planetary positions, collapses multi-day aspect windows to nearest-exact event dates, compares forward returns to same-asset baselines, and validates candidate patterns with chronological train/test splits.

Use when you want to:

- Test Bitcoin-style astrology cycles on another asset such as ETH, SPY, QQQ, GLD, TLT, or EURUSD.
- Search for `pressure → trigger → release` market timing patterns.
- Build an exploratory future watchlist/calendar from historically validated themes.
- Compare whether a theme discovered on one asset survives unchanged on related assets.

## Install

```bash
npx skills add wauputr4/financial-astrology-skills
```

Install just this skill:

```bash
npx skills add wauputr4/financial-astrology-skills --skill financial-astrology-pattern-search
```

Use without installing:

```bash
npx skills use wauputr4/financial-astrology-skills --skill financial-astrology-pattern-search
```

## Repository structure

```text
skills.sh.json
skills/
└── financial-astrology-pattern-search/
    ├── SKILL.md
    ├── README.md
    ├── metadata.json
    ├── scripts/
    │   └── cross_asset_event_study.py
    └── references/
        ├── workflow.md
        ├── report-template.md
        └── anti-overfitting.md
```

The layout follows the open [Agent Skills](https://agentskills.io/specification) format used by [`skills`](https://github.com/vercel-labs/skills) and indexed by [skills.sh](https://skills.sh).

## Development / validation

From the repository root:

```bash
python3 -m py_compile skills/financial-astrology-pattern-search/scripts/cross_asset_event_study.py
npx skills add . --list
```

To run the bundled event-study helper in a project where `hermetic-alpha-library` is installed:

```bash
python3 skills/financial-astrology-pattern-search/scripts/cross_asset_event_study.py \
  --assets BTC-USD ETH-USD SPY QQQ GLD TLT \
  --start 2014-09-17 \
  --train-end 2020-12-31 \
  --output /tmp/financial-astro-event-study.json
```

## License

MIT
