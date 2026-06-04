---
name: financial-astrology-pattern-search
description: Research whether astrological aspect cycles correlate with forward returns across crypto, equities, ETFs, commodities, FX, or other investment assets. Use when testing Bitcoin-style astrology cycles, comparing assets, building pressure-trigger-release hypotheses, or creating exploratory market-cycle watchlists with hermetic-alpha-library.
license: MIT
compatibility: Requires Python 3.10+, network access for market data, and hermetic-alpha-library or a project that can install it.
metadata:
  author: wauputr4
  version: "1.0.0"
  repository: https://github.com/wauputr4/financial-astrology-skills
---

# Financial Astrology Pattern Search

Use this skill to run an exploratory financial astrology event study across investment assets. The default implementation uses [`hermetic-alpha-library`](https://github.com/wauputr4/hermetic-alpha-library) to fetch market candles, calculate planetary positions, scan aspects, and evaluate forward returns.

This skill is for research and hypothesis generation only. Do not frame findings as deterministic predictions or standalone buy/sell signals.

## Core workflow

1. Define the asset universe and data range.
2. Fetch daily OHLCV candles for each asset.
3. Generate planetary positions over the same date range.
4. Scan major aspects: conjunction, opposition, trine, square, sextile.
5. Collapse consecutive active aspect days into one event window.
6. Pick the nearest-exact day in each window using the minimum orb.
7. Measure forward returns from the exact day only.
8. Compare event returns against the same asset's own baseline return.
9. Split chronologically into train/test and prefer patterns that keep direction in both periods.
10. Report findings as candidate themes with limitations and a not-financial-advice disclaimer.

Load [references/workflow.md](references/workflow.md) when you need the full step-by-step protocol, scoring details, or future calendar rules.

## Default research configuration

Use these defaults unless the user specifies otherwise:

```text
bodies: moon, sun, mercury, venus, mars, jupiter, saturn, uranus, neptune, pluto
aspects: conjunction, opposition, trine, square, sextile
orb: 2.5 degrees
forward horizons: 3d, 7d, 14d, 30d, 60d, 90d
minimum train events: 3
minimum test events: 2
```

Run two passes when practical:

- **No Moon:** cleaner for slower cycle narratives.
- **With Moon:** more signals, but much higher multiple-testing risk.

For “big cycle” requests, emphasize Jupiter, Saturn, Uranus, Neptune, and Pluto, then test inner-planet contacts as short-term triggers.

## Asset examples

Yahoo Finance symbols commonly used by `hermetic-alpha-library`:

- Crypto: `BTC-USD`, `ETH-USD`, `SOL-USD`, `BNB-USD`, `XRP-USD`
- Equity ETFs: `SPY`, `QQQ`, `IWM`, `DIA`
- Macro ETFs: `GLD`, `SLV`, `TLT`, `HYG`, `UUP`, `USO`
- Sectors: `XLE`, `XLK`, `XLF`, `XLU`
- FX: `EURUSD=X`, `JPY=X`, `GBPUSD=X`

Always record the actual returned candle range and count. Short histories and sparse assets require stronger caveats.

## Use the bundled helper script

If the working environment has `hermetic-alpha-library` installed, run:

```bash
python3 scripts/cross_asset_event_study.py \
  --assets BTC-USD ETH-USD SPY QQQ GLD TLT \
  --start 2014-09-17 \
  --train-end 2020-12-31 \
  --output /tmp/financial-astro-event-study.json
```

If imports fail, install the library in the current project or clone it in a throwaway workspace:

```bash
git clone https://github.com/wauputr4/hermetic-alpha-library /tmp/hermetic-alpha-library
cd /tmp/hermetic-alpha-library
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -e ".[dev]"
```

Then rerun the helper script with that virtualenv active.

## Interpreting results

A candidate pattern is more interesting when:

- Train and test edges have the same sign versus baseline.
- Median return agrees with the average direction.
- Bullish percentage supports the same interpretation.
- Event count is not tiny.
- The same rule survives on related assets without retuning.

Use neutral language:

- Say “candidate,” “watch window,” “correlated with,” or “coincided with.”
- Do not say “predicts,” “causes,” or “guaranteed.”

For reporting, use [references/report-template.md](references/report-template.md). For statistical caution rules, load [references/anti-overfitting.md](references/anti-overfitting.md).

## Pressure → trigger → release model

When the user asks for a narrative theory, organize patterns into:

- **Pressure:** longer-horizon caution or compression themes, often involving Saturn or hard outer-planet contacts.
- **Trigger:** short-horizon ignition windows, often involving Mars or personal-planet aspects.
- **Release:** risk-on or rebound candidates, often discovered as a historically robust theme and then tested unchanged across assets.

Treat this model as a storytelling layer on top of measured event-study results, not as proof.

## Output requirements

Every final report must include:

- Asset list and actual period tested.
- Aspect configuration, orb, horizons, and train/test split.
- Same-asset baseline returns.
- Top bullish and weakest/bearish candidate patterns.
- Event counts, train edge, test edge, median, and bullish percentage where available.
- A note on sample size, multiple testing, regime changes, and data-source limits.
- Clear disclaimer: exploratory only, not financial advice.

## Gotchas

- Collapse aspect windows. Never count every active day around one aspect as independent evidence.
- Keep Moon results separate; Moon can flood the sample and dominate counts.
- Do not compare one asset's event return to another asset's baseline.
- Do not retune the theory for every asset and call it validation.
- For equities and ETFs, skip non-trading days unless you explicitly document a nearest-trading-day mapping rule.
- A strong average with a weak median is fragile; call it out.
