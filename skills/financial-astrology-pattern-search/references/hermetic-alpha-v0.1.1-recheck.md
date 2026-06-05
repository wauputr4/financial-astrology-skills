# Hermetic Alpha v0.1.1 BTC Recheck Notes

Use this reference when a user asks whether a `hermetic-alpha` library release changes prior BTC astrology-cycle research.

## Durable release-specific lessons

- Package distribution name is `hermetic-alpha` / `hermetic_alpha`, not `hermetic-alpha-library`.
  - Verify with:
    ```bash
    python - <<'PY'
    import importlib.metadata
    print(importlib.metadata.version('hermetic-alpha'))
    PY
    ```
- v0.1.1 added practical research workflows/examples, especially:
  - `examples/real_market_astronomy_return_case.py`
  - multi-asset real-market runs
  - walk-forward evaluation
  - permutation tests
  - bootstrap CIs
  - CSV/JSON export consistency
- In the v0.1.1 example script, aspect event study uses all joined active aspect days. That is useful for smoke-testing the library and broad statistical workflow, but it is **not equivalent** to the preferred exact-event workflow that collapses each multi-day aspect window to the minimum-orb date.
- For continuity comparisons against older research, rerun the same prior experiment scripts under the new tag first; do not rely only on the new example script because methodology may differ.

## Clean recheck pattern

```bash
WORK=/tmp/hermetic-alpha-v011-recheck
rm -rf "$WORK"
git clone --depth 1 --branch v0.1.1 https://github.com/wauputr4/hermetic-alpha-library "$WORK"
cd "$WORK"
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install -e '.[dev,ephemeris]'
python - <<'PY'
import importlib.metadata
from hermetic_alpha.astro import SwissEphemerisAdapter
print('dist_version', importlib.metadata.version('hermetic-alpha'))
a = SwissEphemerisAdapter()
print('engine', a.engine_name, 'backend', a.backend_version)
PY
python -m pytest -q
```

Expected verification for v0.1.1 at the time of the BTC recheck:

- `hermetic-alpha 0.1.1`
- `engine pyswisseph backend 20230604`
- `519 passed`

## Continuity comparison pattern

1. Locate prior JSON outputs or prior scripts for the BTC experiment.
2. Copy the prior experiment scripts into the fresh tag checkout.
3. Run them under the new venv.
4. Compare old vs new JSON at rounded precision (e.g. 3 decimals) to separate real changes from formatting/rounding.
5. Report whether the thesis changes, not just whether bytes differ.

Example comparison fields:

- baseline returns and bullish probabilities
- top/bottom feature names and order
- event counts / exact-date counts
- avg/median return by horizon
- train/test edge direction
- permutation p-values if available

## BTC v0.1.1 continuity result from 2026-06-04 recheck

Using prior BTC scripts rerun on v0.1.1:

- Big-cycle top features were unchanged:
  - `jupiter_saturn_conjunction`: 54 events/days, 46.233% avg 30d, 41.621% median 30d, 96.296% bullish, permutation p=0.0005
  - `jupiter_pluto_square`: 152 events/days, 24.363% avg 30d
  - `jupiter_neptune_opposition`: 85 events/days, 21.263% avg 30d
- Big-cycle weak features were unchanged:
  - `jupiter_neptune_conjunction`: -23.254% avg 30d
  - `jupiter_saturn_trine`: -6.782% avg 30d
  - `jupiter_pluto_sextile`: -5.944% avg 30d
- Inner/personal-planet top features were unchanged:
  - `mars_mercury_sextile`: 106 events/days, 12.696% avg 30d
  - `mars_mercury_trine`: 60 events/days, 11.247% avg 30d
  - `mars_sun_conjunction`: 80 events/days, 10.984% avg 30d
- Baseline 30d changed only by rounding: old 6.060% vs v0.1.1 6.059%.

Thesis did **not** materially change:

- `venus_opposition_riskon` remained a relatively healthier train/test theme: avg 30d 8.458%, train edge +3.170 pp, test edge +1.346 pp.
- `mercury_venus_cooldown` remained a cooldown/weak-window candidate: avg 30d 0.413%, train edge -4.100 pp, test edge -7.304 pp.
- Mars inner aspects remained interesting but less stable out-of-sample at 30d; treat them as short-term trigger candidates needing 3–14d validation.
- Saturn conjunction should be described as pressure/compression context, not mechanically bearish.
- Jupiter-Saturn conjunction remained spectacular but sample-small/epoch-specific, so do not state it as a general law.

## How to report to the requester

Use a concise answer-first structure:

1. “Tidak berubah secara material” / “Berubah di bagian X.”
2. Verification commands/results.
3. Top old vs new numbers.
4. Thesis impact.
5. Caveat: exploratory only, not financial advice.
