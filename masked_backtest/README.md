# Masked momentum backtest

This is a reproducible demonstration of the research workflow in the [India momentum case study](../README.md). It generates 36 fictional securities, synthetic daily open and close prices, and dated index entry and exit intervals. The strategy is a generic trailing-return rank. All names, parameters, and dates in the example are illustrative.

## Run

From the repository root, using Python 3.10 or later:

```bash
python masked_backtest/backtest.py --output demo_output
```

The program uses only the Python standard library. The default seed is `2026` and the default all-in cost is 15 bps per side. Change the seed with `--seed` to see how the comparison changes under a different synthetic price path.

The default command prints:

```text
dated_momentum       cumulative +714.79%  CAGR +42.93%  max drawdown  -11.95%
final_snapshot       cumulative +695.91%  CAGR +42.36%  max drawdown  -11.95%
dated_equal_weight   cumulative +138.91%  CAGR +15.99%  max drawdown  -14.45%
```

It also writes `demo_output/summary.json` and `demo_output/daily.csv`. In the JSON, `rebalance_days_with_ineligible_targets` is 36 for the final-snapshot portfolio and zero for both dated portfolios. That is the direct check for look-ahead in this synthetic example. To try 30 bps per side, rerun with `--cost-bps 30 --output demo_output_30bps`.

## What it compares

| Portfolio | Eligible universe on the signal date | Selection |
|---|---|---|
| Dated momentum | Membership as of that signal date | Top six by trailing 84-session return |
| Final snapshot | The final session’s membership applied to the whole history | Same ranking and holding count |
| Dated equal weight | Membership as of that signal date | All eligible names, equally weighted |

Membership changes represent entries and exits from a fictional index. The securities have price histories outside their membership intervals, so a strategy given the final snapshot can take positions before those names enter the index. The daily output records how many targets were outside the actual dated universe. This makes the look-ahead visible at the order decision level, even when the return difference runs in either direction.

After the initial warm-up, signals use the previous session’s close and trade at the next session’s open on the first session of each month. The cash account sells reductions first and scales purchases to available cash after costs. Fractional shares are allowed. The equal-weight reference trades on the same schedule and pays the same per-side cost.

## Outputs

- `summary.json` gives cumulative return, CAGR, annualized volatility, maximum drawdown, zero-cash-rate Sharpe, annual gross turnover, average holdings, and the number of rebalance dates with out-of-universe targets.
- `daily.csv` gives NAV, drawdown, cash, holdings count, traded notional, and each rebalance’s signal date and target symbols. Compare `signal_date` with the execution `date` to see the timing convention.

The synthetic market uses weekdays as sessions. Prices remain tradable throughout the example, including after membership exits. Dividends, suspensions, exchange holidays, order-book capacity, and market impact are outside the demonstration.
