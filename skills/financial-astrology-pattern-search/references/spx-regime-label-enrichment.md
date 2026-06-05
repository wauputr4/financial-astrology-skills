# SPX Regime-Label Enrichment Pattern

Session pattern for researching which astrology aspect/theme buckets coincide with market states such as bull, bear, major peak, and major bottom.

## Use case

User asks: “research aspect/tema apa saat market bull / bear / peak / bottom” or similar.

## Core method

1. Fetch daily candles for the asset; for SPX use `^GSPC` and record actual returned date range/candle count.
2. Detect major drawdown cycles:
   - Track all-time-high close.
   - Once a decline reaches >=20%, retroactively mark the ATH as the major peak.
   - Major bottom = lowest close before recovery to the prior ATH.
   - Keep the recovery date for reporting, but for the **bear-state label** prefer active peak-to-bottom decline, not the full underwater period through recovery.
3. Build labels:
   - `bear`: trading days from major peak to major bottom.
   - `bull`: all other trading days.
   - `peak_window_30td`: ±30 trading days around each major peak.
   - `bottom_window_30td`: ±30 trading days around each major bottom.
   - `pre_peak_30td`: 30 trading days before the major peak.
   - `post_bottom_30td`: 30 trading days after the major bottom.
4. Generate aspects with hermetic-alpha, collapse active aspect windows into exact-date events, and map weekend/holiday exact dates to the next available trading day within a small documented lag such as 3 calendar days.
5. Aggregate events into buckets:
   - exact feature: `feature:jupiter_neptune_sextile`
   - generic tags: `planet:*`, `aspect:*`, `planet_aspect:*`, `pair:*`
   - families: `outer_outer`, `outer_personal`, hard/soft aspect families
   - predefined theory themes from the skill’s `THEME_RULES`.
6. For each bucket and label, compute enrichment rather than forward returns:
   - `n`: unique exact events in bucket
   - `observed`: events falling inside the label set
   - event rate vs base day share
   - edge in percentage points
   - lift = event rate / base rate
   - approximate binomial z-score as a heuristic ranking only.

## Reporting pattern

When the conversation is Indonesian, summarize simply:

- “This is not proof/prediction; it is an enrichment screen.”
- Explain bull, bear, peak, bottom separately.
- Emphasize that bull is often less distinctive for SPX because SPX baseline is mostly bull days.
- For peak/bottom, state that labels are hindsight-defined, so they are research labels, not live signals.
- Provide a working map: constructive background, decline pressure, peak-risk watchlist, bottom/reversal watchlist.

## SPX v0.1.1 example results

In one SPX run (`^GSPC`, 1927-12-30 to 2026-06-04, 24,723 candles), the labeling found 12 major drawdown cycles. Base shares were about 84.6% bull days, 15.4% active bear-decline days, and 3.0% each for ±30 trading-day peak/bottom windows.

Candidate themes from that run:

- Bear / pressure: Saturn opposition/conjunction themes, Uranus square themes, Jupiter–Uranus major aspects, Pluto–Saturn opposition, Saturn–Neptune trine.
- Peak risk: Jupiter–Neptune sextile, Jupiter–Uranus square, Uranus square themes, Neptune conjunction/sextile themes, Neptune–Venus conjunction, Mercury–Saturn sextile, Mercury–Pluto square.
- Bottom / reversal: Mars conjunction themes, Uranus conjunction themes, Pluto sextile themes, Mars–Pluto conjunction, Mars–Uranus conjunction, Sun–Venus conjunction, Jupiter–Saturn trine, Mercury–Uranus conjunction.
- Bull / constructive background: Saturn sextile, Pluto sextile, Jupiter–Saturn sextile/square, Jupiter–Pluto square; but bull enrichment is less unique because SPX spends most days outside active bear decline.

## Caveats

- Major peaks and bottoms are hindsight labels.
- Multiple testing is severe; freeze candidate themes before forward testing.
- Small outer-planet samples can create large-looking lifts.
- Validate on SPY, ES futures, Dow, Nasdaq, equal-weight SPX, and/or other risk assets before treating as a stable theory.
