# Financial astrology event-study workflow

## 1. Frame the question

Capture:

- Asset symbols
- Date range
- Whether the request is broad discovery or validation of an existing theory
- Whether Moon should be included
- Whether the user wants a future calendar/watchlist

Default to exploratory language. Do not promise prediction.

## 2. Fetch candles

Use `YahooFinanceProvider.fetch_daily(asset, start, end)` from `hermetic-alpha-library` when available.

For each asset, record:

- first candle date
- last candle date
- candle count
- data source

If a symbol fails, retry with common Yahoo symbol variants. If it still fails, report the failure and continue with the remaining assets.

## 3. Generate aspects

Default bodies:

```python
["moon", "sun", "mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"]
```

Default aspects:

```python
["conjunction", "opposition", "trine", "square", "sextile"]
```

Default orb: `2.5` degrees.

Run a no-Moon pass when the topic is “large cycles” or when Moon overwhelms the result count.

## 4. Collapse windows

Group raw aspect rows by ordered feature:

```text
body-a_body-b_aspect
```

Examples:

```text
mars_sun_conjunction
pluto_venus_opposition
jupiter_saturn_square
```

Collapse consecutive active days for the same feature into a single window. Pick the row with minimum orb as the exact event date. Measure returns from exact dates only.

## 5. Compute labels and baseline

Use forward returns for horizons:

```text
3d, 7d, 14d, 30d, 60d, 90d
```

For each asset/horizon:

- baseline average return across all valid days
- event average return
- event median return
- bullish percentage (`return > 0`)
- train/test edge versus baseline

## 6. Split train/test

Use chronological splits. For BTC-style crypto history, train through `2020-12-31` is a useful default. For shorter assets, use a 60/40 chronological split and label results as weaker.

Scoring heuristic:

```text
train_edge = train_avg_return - baseline_avg_return
test_edge  = test_avg_return  - baseline_avg_return
same_direction = train_edge and test_edge have same sign
robustness_score = average absolute edge if same_direction; otherwise disagreement penalty
```

Prioritize same-direction train/test results over highest average return.

## 7. Cross-asset validation

Two modes:

### Discovery mode

Search every asset independently, then compare repeated themes across assets.

### Anchored-theory mode

Take a theory discovered on one asset and test it unchanged on others. This is stronger than reselecting the best feature for every asset.

Example anchored BTC theory to test unchanged:

- Venus opposition with Mars/Jupiter/Saturn/Uranus/Pluto → release candidate
- Mars conjunction/trine with Sun/Mercury/Venus → short-term trigger candidate
- Saturn conjunction with personal planets → pressure/caution candidate
- Mercury-Venus conjunction/sextile → cooldown candidate

## 8. Future calendar/watchlist

Only build future calendars after defining the rules. Generate future aspect windows, classify them, and label as watch windows:

- `bullish_release`
- `bullish_trigger`
- `pressure_warning`
- `cooldown_warning`
- `mixed_watch`

Explain typical horizons:

- trigger: 3–14 days
- release: 7–30 days
- pressure/cooldown: 30–90 days

Never call future windows predictions or trade instructions.
