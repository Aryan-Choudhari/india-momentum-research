#!/usr/bin/env python3
"""Compare dated and snapshot eligibility using entirely fictional market data."""
import argparse
import csv
from dataclasses import dataclass
from datetime import date, timedelta
import json
import math
from pathlib import Path
import random
import statistics

START_NAV = 100_000.0
LOOKBACK = 84
HOLDINGS = 6


@dataclass(frozen=True)
class Company:
    symbol: str
    added: date
    removed: date
    drift: float

    def eligible_on(self, day):
        return self.added <= day < self.removed


def synthetic_market(seed):
    rng = random.Random(seed)
    first = date(2018, 1, 1)
    boundary = date(2024, 1, 1)
    sessions = [
        first + timedelta(days=i)
        for i in range((boundary - first).days)
        if (first + timedelta(days=i)).weekday() < 5
    ]
    companies = []
    for i in range(36):
        added = first if i < 18 else date(2019 + (i - 18) // 6, 7, 1)
        removed = date(2020 + i // 3, 7, 1) if i < 9 else boundary
        companies.append(Company(f"DEMO{i + 1:02}", added, removed, rng.gauss(0.0002, 0.0004)))
    previous = {c.symbol: 100.0 for c in companies}
    opens, closes = [], []
    for i, day in enumerate(sessions):
        market_move = rng.gauss(0.0002, 0.008)
        session_open, session_close = {}, {}
        for j, c in enumerate(companies):
            price = previous[c.symbol] * math.exp(rng.gauss(0, 0.003))
            cycle = 0.0013 * math.sin(i / 120 + j * 0.75)
            end_effect = -0.003 if c.removed < boundary and 0 <= (c.removed - day).days < 100 else 0
            closing_price = price * math.exp(market_move + c.drift + cycle + end_effect + rng.gauss(0, 0.012))
            session_open[c.symbol] = price
            session_close[c.symbol] = closing_price
        opens.append(session_open)
        closes.append(session_close)
        previous = session_close
    return sessions, companies, opens, closes


def rebalance(holdings, cash, prices, targets, cost):
    nav = cash + sum(qty * prices[symbol] for symbol, qty in holdings.items())
    allocation = nav / len(targets) if targets else 0
    changes = {
        symbol: (allocation if symbol in targets else 0) - holdings.get(symbol, 0) * prices[symbol]
        for symbol in sorted(set(holdings) | set(targets))
    }
    turnover = 0.0
    for symbol, delta in changes.items():
        if delta < 0:
            holdings[symbol] = max(0.0, holdings.get(symbol, 0) + delta / prices[symbol])
            cash -= delta * (1 - cost)
            turnover -= delta
    requested = sum(max(0, delta) for delta in changes.values())
    scale = min(1.0, max(0.0, cash) / (requested * (1 + cost))) if requested else 0.0
    for symbol, delta in changes.items():
        if delta > 0:
            notional = delta * scale
            holdings[symbol] = holdings.get(symbol, 0) + notional / prices[symbol]
            cash -= notional * (1 + cost)
            turnover += notional
    return {s: q for s, q in holdings.items() if q > 1e-10}, cash, turnover


def simulate(sessions, companies, opens, closes, mode, cost):
    cash, holdings = START_NAV, {}
    snapshot = [c.symbol for c in companies if c.eligible_on(sessions[-1])]
    peak = START_NAV
    rows = []
    for i in range(LOOKBACK + 1, len(sessions)):
        day, signal_day = sessions[i], sessions[i - 1]
        turnover = 0.0
        signal = ""
        eligible_count = None
        target_symbols = ""
        ineligible_targets = None
        if not rows or day.month != signal_day.month:
            eligible = snapshot if mode == "final_snapshot" else [
                c.symbol for c in companies if c.eligible_on(signal_day)
            ]
            if mode == "dated_equal_weight":
                targets = eligible
            else:
                scores = {
                    symbol: closes[i - 1][symbol] / closes[i - 1 - LOOKBACK][symbol] - 1
                    for symbol in eligible
                }
                targets = sorted(scores, key=lambda symbol: (-scores[symbol], symbol))[:HOLDINGS]
            holdings, cash, turnover = rebalance(holdings, cash, opens[i], targets, cost)
            signal, eligible_count = signal_day.isoformat(), len(eligible)
            target_symbols = ";".join(targets)
            dated_eligible = {c.symbol for c in companies if c.eligible_on(signal_day)}
            ineligible_targets = len(set(targets) - dated_eligible)
        nav = cash + sum(qty * closes[i][symbol] for symbol, qty in holdings.items())
        peak = max(peak, nav)
        rows.append(dict(portfolio=mode, date=day.isoformat(), signal_date=signal,
                         nav=nav, drawdown_pct=100 * (nav / peak - 1), cash=cash,
                         holdings=len(holdings), traded_notional=turnover, eligible_names=eligible_count,
                         target_symbols=target_symbols, ineligible_targets=ineligible_targets))
    return rows


def summarize(rows):
    nav = [START_NAV] + [r["nav"] for r in rows]
    daily = [right / left - 1 for left, right in zip(nav, nav[1:])]
    vol = statistics.stdev(daily)
    return {
        "start": rows[0]["date"],
        "end": rows[-1]["date"],
        "sessions": len(rows),
        "cumulative_return_pct": 100 * (nav[-1] / START_NAV - 1),
        "cagr_pct": 100 * ((nav[-1] / START_NAV) ** (252 / len(rows)) - 1),
        "max_drawdown_pct": min(row["drawdown_pct"] for row in rows),
        "annual_volatility_pct": 100 * vol * math.sqrt(252),
        "annualized_sharpe_zero_rf": statistics.mean(daily) / vol * math.sqrt(252) if vol else None,
        "annual_gross_turnover_x": sum(row["traded_notional"] for row in rows) / statistics.mean(nav[1:]) * 252 / len(rows),
        "mean_holdings": statistics.mean(row["holdings"] for row in rows),
        "rebalance_days_with_ineligible_targets": sum((row["ineligible_targets"] or 0) > 0 for row in rows),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("demo_output"))
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--cost-bps", type=float, default=15)
    args = parser.parse_args()
    if not 0 <= args.cost_bps < 10_000:
        parser.error("--cost-bps must be in [0, 10000)")
    market = synthetic_market(args.seed)
    payload = {"data": "synthetic", "seed": args.seed, "cost_bps_per_side": args.cost_bps, "portfolios": {}}
    all_rows = []
    for mode in ("dated_momentum", "final_snapshot", "dated_equal_weight"):
        rows = simulate(*market, mode, args.cost_bps / 10_000)
        stats = summarize(rows)
        payload["portfolios"][mode] = stats
        all_rows.extend(rows)
        print(f"{mode:20} cumulative {stats['cumulative_return_pct']:+7.2f}%  "
              f"CAGR {stats['cagr_pct']:+6.2f}%  max drawdown {stats['max_drawdown_pct']:7.2f}%")
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(payload, indent=2) + "\n")
    with (args.output / "daily.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)


if __name__ == "__main__":
    main()
