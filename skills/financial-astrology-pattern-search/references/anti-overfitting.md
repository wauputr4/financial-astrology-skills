# Anti-overfitting rules

Financial astrology event studies are vulnerable to false positives. Enforce these rules.

## Required controls

1. **Same-asset baseline** — compare event returns only against the same asset and period.
2. **Chronological validation** — split train/test by time, not random shuffle.
3. **Window collapse** — one aspect window equals one exact-date event.
4. **Minimum events** — reject patterns with too few train/test samples unless clearly labeled as narrative-only.
5. **Median check** — report median and bullish percentage, not just average.
6. **Moon separation** — analyze Moon-inclusive results separately from slower-cycle results.
7. **Cross-asset validation** — test anchored theories unchanged on related assets.
8. **No causal language** — correlation is not causation.
9. **No trade calls** — no buy/sell/short/long instructions.
10. **Report failures** — include weak or bearish patterns, not only exciting bullish ones.

## Red flags

- A pattern looks great only because of one extreme return.
- Train is bullish but test is bearish, or vice versa.
- The agent keeps changing orb, horizons, split date, and body set until the result looks good.
- Calendar output is written like a prediction rather than a watchlist.
- The report ignores regime changes such as COVID, rate hikes, ETF launch, halving cycles, or asset-specific structural breaks.

## Safe language

Prefer:

- candidate pattern
- exploratory signal
- event window
- watchlist
- historically coincided with
- out-of-sample check

Avoid:

- predicts
- guarantees
- buy here
- sell here
- astrology caused the move
- proven edge
