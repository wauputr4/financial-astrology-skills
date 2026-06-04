#!/usr/bin/env python3
"""Cross-asset financial astrology event-study helper.

Requires hermetic-alpha-library in the active Python environment:
    pip install git+https://github.com/wauputr4/hermetic-alpha-library

This script is intentionally exploratory and does not produce trading signals.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta, timezone
from pathlib import Path
from typing import Any

def load_hermetic_alpha():
    """Import hermetic-alpha-library lazily so --help works without dependencies."""
    try:
        from hermetic_alpha.astro import (  # type: ignore
            SwissEphemerisAdapter,
            generate_planet_positions,
            scan_aspect_series,
        )
        from hermetic_alpha.labels import add_candle_forward_returns  # type: ignore
        from hermetic_alpha.market.providers import YahooFinanceProvider  # type: ignore
    except Exception as exc:  # pragma: no cover - dependency error path
        raise SystemExit(
            "Missing hermetic-alpha-library. Install it first, for example:\n"
            "  pip install git+https://github.com/wauputr4/hermetic-alpha-library\n"
            f"Original import error: {exc}"
        )
    return SwissEphemerisAdapter, generate_planet_positions, scan_aspect_series, add_candle_forward_returns, YahooFinanceProvider


DEFAULT_BODIES = [
    "sun",
    "mercury",
    "venus",
    "mars",
    "jupiter",
    "saturn",
    "uranus",
    "neptune",
    "pluto",
]
ASPECTS = ["conjunction", "opposition", "trine", "square", "sextile"]
HORIZONS = [3, 7, 14, 30, 60, 90]


@dataclass(frozen=True)
class WindowEvent:
    feature: str
    start_idx: int
    end_idx: int
    exact_idx: int
    min_orb: float
    max_strength: float


def pct(value: float | None) -> float | None:
    return None if value is None else round(value * 100, 3)


def valid(value: Any) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(float(value))


def forward_return(labels: list[dict[str, Any]], idx: int, horizon: int) -> float | None:
    if idx < 0 or idx >= len(labels):
        return None
    value = labels[idx].get(f"return_{horizon}d")
    return float(value) if valid(value) else None


def feature_key(event: Any) -> str:
    body_a, body_b = sorted([event.body_a, event.body_b])
    return f"{body_a}_{body_b}_{event.aspect}"


def block_to_event(feature: str, block: list[tuple[int, Any]]) -> WindowEvent:
    exact_idx, exact_event = min(block, key=lambda row: (float(row[1].orb), row[0]))
    return WindowEvent(
        feature=feature,
        start_idx=block[0][0],
        end_idx=block[-1][0],
        exact_idx=exact_idx,
        min_orb=float(exact_event.orb),
        max_strength=max(float(event.strength) for _, event in block),
    )


def build_window_events(events: list[Any], timestamp_to_idx: dict[Any, int]) -> list[WindowEvent]:
    by_feature: dict[str, list[tuple[int, Any]]] = defaultdict(list)
    for event in events:
        idx = timestamp_to_idx.get(event.timestamp)
        if idx is not None:
            by_feature[feature_key(event)].append((idx, event))

    windows: list[WindowEvent] = []
    for feature, rows in by_feature.items():
        rows = sorted(rows, key=lambda row: row[0])
        block: list[tuple[int, Any]] = []
        previous_idx: int | None = None
        for idx, event in rows:
            if previous_idx is None or idx <= previous_idx + 1:
                block.append((idx, event))
            else:
                windows.append(block_to_event(feature, block))
                block = [(idx, event)]
            previous_idx = idx
        if block:
            windows.append(block_to_event(feature, block))
    return sorted(windows, key=lambda event: (event.feature, event.exact_idx))


def summarize(values: list[float | None]) -> dict[str, Any]:
    clean = [value for value in values if value is not None]
    if not clean:
        return {"n": 0, "avg_pct": None, "median_pct": None, "bullish_pct": None, "min_pct": None, "max_pct": None}
    return {
        "n": len(clean),
        "avg_pct": pct(statistics.mean(clean)),
        "median_pct": pct(statistics.median(clean)),
        "bullish_pct": pct(sum(value > 0 for value in clean) / len(clean)),
        "min_pct": pct(min(clean)),
        "max_pct": pct(max(clean)),
    }


def choose_train_cut_idx(candles: list[Any], train_end: str | None) -> int:
    if train_end:
        candidates = [
            idx for idx, candle in enumerate(candles) if candle.timestamp.date().isoformat() <= train_end
        ]
        if candidates:
            return max(candidates)
    return max(0, int(len(candles) * 0.6) - 1)


def score_feature(
    feature: str,
    events: list[WindowEvent],
    labels: list[dict[str, Any]],
    candles: list[Any],
    train_cut_idx: int,
    baseline: dict[int, list[float]],
    min_train_events: int,
    min_test_events: int,
) -> dict[str, Any] | None:
    train_events = [event for event in events if event.exact_idx <= train_cut_idx]
    test_events = [event for event in events if event.exact_idx > train_cut_idx]
    if len(train_events) < min_train_events or len(test_events) < min_test_events:
        return None

    horizons: dict[str, Any] = {}
    best: tuple[float, int] | None = None

    for horizon in HORIZONS:
        train_values = [forward_return(labels, event.exact_idx, horizon) for event in train_events]
        test_values = [forward_return(labels, event.exact_idx, horizon) for event in test_events]
        all_values = [forward_return(labels, event.exact_idx, horizon) for event in events]
        clean_train = [value for value in train_values if value is not None]
        clean_test = [value for value in test_values if value is not None]
        if len(clean_train) < min_train_events or len(clean_test) < min_test_events:
            continue

        baseline_avg = statistics.mean(baseline[horizon])
        train_edge = statistics.mean(clean_train) - baseline_avg
        test_edge = statistics.mean(clean_test) - baseline_avg
        same_direction = (train_edge >= 0 and test_edge >= 0) or (train_edge <= 0 and test_edge <= 0)
        robustness = (abs(train_edge) + abs(test_edge)) / 2 if same_direction else -abs(train_edge - test_edge)

        horizons[str(horizon)] = {
            "baseline_avg_pct": pct(baseline_avg),
            "train": summarize(train_values),
            "test": summarize(test_values),
            "all": summarize(all_values),
            "train_edge_pp": round(train_edge * 100, 3),
            "test_edge_pp": round(test_edge * 100, 3),
            "same_direction": same_direction,
            "robustness_score_pp": round(robustness * 100, 3),
        }
        candidate = (robustness, horizon)
        if best is None or candidate > best:
            best = candidate

    if not horizons or best is None:
        return None

    best_horizon = best[1]
    return {
        "feature": feature,
        "event_count": len(events),
        "train_events": len(train_events),
        "test_events": len(test_events),
        "first_exact": candles[events[0].exact_idx].timestamp.date().isoformat(),
        "last_exact": candles[events[-1].exact_idx].timestamp.date().isoformat(),
        "avg_window_days": round(statistics.mean(event.end_idx - event.start_idx + 1 for event in events), 2),
        "best_horizon": best_horizon,
        "best_robustness_score_pp": horizons[str(best_horizon)]["robustness_score_pp"],
        "best_train_edge_pp": horizons[str(best_horizon)]["train_edge_pp"],
        "best_test_edge_pp": horizons[str(best_horizon)]["test_edge_pp"],
        "horizons": horizons,
    }


def run_asset(args: argparse.Namespace, asset: str) -> dict[str, Any]:
    (
        SwissEphemerisAdapter,
        generate_planet_positions,
        scan_aspect_series,
        add_candle_forward_returns,
        YahooFinanceProvider,
    ) = load_hermetic_alpha()
    provider = YahooFinanceProvider(timeout=args.timeout)
    candles = provider.fetch_daily(asset, args.start, args.end or date.today().isoformat())
    labels = add_candle_forward_returns(candles, HORIZONS)
    timestamp_to_idx = {candle.timestamp: idx for idx, candle in enumerate(candles)}
    train_cut_idx = choose_train_cut_idx(candles, args.train_end)

    bodies = list(DEFAULT_BODIES)
    if args.with_moon:
        bodies = ["moon", *bodies]

    adapter = SwissEphemerisAdapter()
    positions = generate_planet_positions(
        adapter,
        candles[0].timestamp.astimezone(timezone.utc),
        candles[-1].timestamp.astimezone(timezone.utc),
        timedelta(days=1),
        bodies,
    )
    aspect_days = scan_aspect_series(positions, {aspect: args.orb for aspect in ASPECTS})
    windows = build_window_events(aspect_days, timestamp_to_idx)

    baseline = {horizon: [forward_return(labels, idx, horizon) for idx in range(len(labels))] for horizon in HORIZONS}
    baseline = {horizon: [value for value in values if value is not None] for horizon, values in baseline.items()}

    by_feature: dict[str, list[WindowEvent]] = defaultdict(list)
    for event in windows:
        by_feature[event.feature].append(event)

    scored = []
    for feature, feature_events in by_feature.items():
        score = score_feature(
            feature,
            sorted(feature_events, key=lambda event: event.exact_idx),
            labels,
            candles,
            train_cut_idx,
            baseline,
            args.min_train_events,
            args.min_test_events,
        )
        if score:
            scored.append(score)

    robust = sorted(scored, key=lambda row: row["best_robustness_score_pp"], reverse=True)
    weak = sorted(scored, key=lambda row: row["best_robustness_score_pp"])
    return {
        "asset": asset,
        "period": {
            "start": candles[0].timestamp.date().isoformat(),
            "end": candles[-1].timestamp.date().isoformat(),
            "candles": len(candles),
            "train_cut_date": candles[train_cut_idx].timestamp.date().isoformat(),
        },
        "config": {
            "bodies": bodies,
            "aspects": ASPECTS,
            "orb_degrees": args.orb,
            "horizons_days": HORIZONS,
            "min_train_events": args.min_train_events,
            "min_test_events": args.min_test_events,
        },
        "baseline": {str(horizon): summarize(values) for horizon, values in baseline.items()},
        "counts": {
            "positions": len(positions),
            "raw_aspect_days": len(aspect_days),
            "exact_windows": len(windows),
            "features_scored": len(scored),
        },
        "top_robust_features": robust[: args.top_n],
        "weakest_robust_features": weak[: args.top_n],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Cross-asset financial astrology event study")
    parser.add_argument("--assets", nargs="+", required=True, help="Yahoo Finance symbols, e.g. BTC-USD ETH-USD SPY")
    parser.add_argument("--start", default="2014-09-17", help="Inclusive start date YYYY-MM-DD")
    parser.add_argument("--end", default=None, help="Inclusive end date YYYY-MM-DD; defaults to today")
    parser.add_argument("--train-end", default="2020-12-31", help="Train period end date; falls back to 60/40 split if outside range")
    parser.add_argument("--with-moon", action="store_true", help="Include Moon in body set")
    parser.add_argument("--orb", type=float, default=2.5, help="Aspect orb in degrees")
    parser.add_argument("--min-train-events", type=int, default=3)
    parser.add_argument("--min-test-events", type=int, default=2)
    parser.add_argument("--top-n", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=30)
    parser.add_argument("--output", default="-", help="Output JSON path, or '-' for stdout")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    results = []
    errors = []
    for asset in args.assets:
        try:
            results.append(run_asset(args, asset))
        except Exception as exc:  # pragma: no cover - runtime data/provider errors
            errors.append({"asset": asset, "error": str(exc)})

    payload = {
        "experiment": "cross-asset financial astrology exact-aspect event study",
        "results": results,
        "errors": errors,
        "disclaimer": "Exploratory research only. Not financial advice or a standalone trading signal.",
    }
    text = json.dumps(payload, indent=2, sort_keys=True)
    if args.output == "-":
        print(text)
    else:
        Path(args.output).write_text(text + "\n")
        print(args.output)


if __name__ == "__main__":
    main()
