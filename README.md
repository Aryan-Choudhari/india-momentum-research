# Developing an Indian equity momentum strategy

**Aryan Choudhari** · MS Financial Engineering, NYU Tandon ·
[Live paper-trading record](https://github.com/Aryan-Choudhari/india-momentum-paper-performance) ·
[Runnable masked backtest](masked_backtest/README.md)

## Results at a glance

| Question | Result |
|---|---|
| Does survivorship bias matter? | Same prices and schedule, Jan 2023 to May 2026: **+218.94%** with current constituents vs **+28.22%** with reconstructed historical membership (Nifty 500: +47.07%). Paired bootstrap gap: 190.72 points, 95% interval [58.62, 563.53]. |
| Selected configuration | **39.60% CAGR, -29.67% max drawdown** vs 13.45% and -38.30% for Nifty 500 (Apr 2016 to Nov 2026 backtest). [OWNER TO FILL: cost and fill assumptions for this run] Historical selection bias applies. The return and recovery comparison covered 18,144 configurations. No deflated Sharpe is reported. |
| Alpha or size exposure? | Four-factor intercept 15.19% [2.12%, 28.25%] under the loosest liquidity screen, but -0.92% [-10.69%, 8.84%] under the strictest, where the size loading fell from 0.53 to 0.23. |
| How much cost can it absorb? | Modeled return falls below Nifty 500 near 83 bps per side (daily rebalance) and 105 bps (monthly). |
| Does retuning help? | No. The fixed starting configuration returned +559%; retuning cadences returned +27% to +248%. |
| Forward test | The paper pilot began on 2026-11-26 with next-session VWAP fills. The published code fingerprint covers the prospective comparison after November 30. Too short to judge. |

![Common-period equity for current constituents, reconstructed historical membership and Nifty 500](figures/nifty750-equity.png)

**Main limitations:** incomplete coverage of delisted stocks, a retrospective market-cap proxy, a single historical
path, and a configuration selected after inspecting the same history.

## Table of contents

- [Executive summary](#executive-summary)
  - [Key findings](#key-findings)
- [How to read the results](#how-to-read-the-results)
- [Part I — Internship strategy](#part-i--internship-strategy)
  - [1. The internship and starting hypothesis](#1-the-internship-and-starting-hypothesis)
  - [2. The first challenge was building the dataset](#2-the-first-challenge-was-building-the-dataset)
  - [3. What changed across the early experiments](#3-what-changed-across-the-early-experiments)
  - [4. Why I moved toward explainable rules](#4-why-i-moved-toward-explainable-rules)
  - [5. Broadening the NSE universe](#5-broadening-the-nse-universe)
  - [6. Screening for liquidity within market-cap groups](#6-screening-for-liquidity-within-market-cap-groups)
  - [7. Internship handoff](#7-internship-handoff)
- [Part II — Independent India research](#part-ii--independent-india-research)
  - [8. Checking what changed when I rebuilt the universe](#8-checking-what-changed-when-i-rebuilt-the-universe)
  - [9. Turning liquidity into a dated eligibility rule](#9-turning-liquidity-into-a-dated-eligibility-rule)
  - [10. How much of the return came from size exposure?](#10-how-much-of-the-return-came-from-size-exposure)
  - [11. Assessing whether a position was practical to trade](#11-assessing-whether-a-position-was-practical-to-trade)
  - [12. Balancing returns and drawdowns](#12-balancing-returns-and-drawdowns)
  - [13. Cost and capacity stress](#13-cost-and-capacity-stress)
  - [14. Distinguishing a shallower loss from a faster recovery](#14-distinguishing-a-shallower-loss-from-a-faster-recovery)
  - [15. How I overfit the backtest](#15-how-i-overfit-the-backtest)
    - [What I changed after recognizing it](#what-i-changed-after-recognizing-it)
  - [16. Strategy selected for paper trading](#16-strategy-selected-for-paper-trading)
  - [17. Forward paper trading](#17-forward-paper-trading)
  - [18. Future work](#18-future-work)
- [Foundational reading](#foundational-reading)
- [Author and contact](#author-and-contact)

## Executive summary

In my independent research, using current Nifty Total Market constituents throughout the January 2023 to May 2026 comparison produced **+218.94%**. With the same refreshed price inputs and strategy schedule, reconstructed historical eligibility produced **+28.22%**, below the **+47.07%** Nifty 500 price benchmark. That reversal changed how I built and evaluated the strategy.

I interned with the same firm twice during my undergraduation: first for three months in my second year, then for nearly five months during my final semester, from January to May 2026. Developing a trading strategy was one of my responsibilities across that internship experience. I explored whether a long-only momentum portfolio could identify outperformers in Indian equities while accounting for liquidity, turnover, and drawdown. The biggest change in my approach came when I realized that the earliest results depended on which stocks I allowed the backtest to see. That shifted my focus from refining the signal to fixing the universe and understanding what each experiment could actually tell me. I completed and delivered a strategy to the firm. After the internship, I independently developed the substantially different strategy and paper trading system discussed in the second half of this report.

### Key findings

- In the matched January 2023–May 2026 diagnostic, dated eligibility reduced cumulative return from **+219% to +28%**.
- In a retrospective comparison, the fixed starting configuration earned **+559%** and beat every retuning cadence on cumulative return. Annual retuning had a shallower drawdown.
- The modeled return crossed below Nifty 500 near **83 bps per side** for daily rebalancing and **105 bps** for monthly.
- The p90 screen had the lowest size loading, and its four-factor intercept was statistically indistinguishable from zero.

## How to read the results

The internship figures describe what the early experiments reported, including the constituent-selection problem. The independent comparisons are historical simulations. Their periods, universes, and execution assumptions differ across studies, so I compare figures within each study. Point-in-time turnover and reconstructed membership improve the inputs, but incomplete historical coverage and retrospective market-cap estimates still limit what the backtests can establish. The live deployment described in the handoff section refers to the firm’s internship strategy. The forward paper record refers to my later, independently developed strategy. I annualize CAGR as (ending NAV / starting NAV) raised to the power 252 divided by the number of trading sessions, minus one. This convention can give a slightly higher figure than calendar-year annualization when the sample averages fewer than 252 sessions per year.

<details>
<summary>Part I: Internship strategy (click to expand)</summary>

## Part I — Internship strategy

### 1. The internship and starting hypothesis

The two internship periods gave the project room to develop. I spent three months with the firm in my second year and returned in my final semester to continue the work for nearly five months. The January–May 2026 placement ended with a working strategy and a code handoff. The early research notes below illustrate the experiments that shaped the work. I do not assign individual experiments to the first or second placement where the surviving records do not establish that chronology.

I began with momentum because I could turn the idea into a testable question: after ranking stocks on past performance, did the leaders continue to outperform? Jegadeesh and Titman’s study of US equities gave me a reason to investigate that pattern. My task was to see how a long-only version behaved in the Indian market, where the strategy was intended to be deployed.

### 2. The first challenge was building the dataset

I initially asked to use the firm’s data provider. My supervisor asked me to source and ingest the data myself so I could learn how to handle the problems that arise before a backtest ever runs. I found fewer freely available options with the historical coverage I needed for India than for the US. I settled on Yahoo Finance through `yfinance` as a practical starting point and collected daily data from January 2016.

I began with the Nifty 100 and Nifty 200 to see how the strategy behaved in two different stock pools. The mistake was using the constituents available at the time of the research throughout the historical test. That excluded former constituents and let the backtest use future index membership to decide which stocks it could have bought years earlier. I modeled trading costs at a fixed 0.25% per side, inclusive of fees and slippage. Even after those costs, one early run showed roughly 65% CAGR. I remembered reading how few market participants beat their benchmark consistently over many years. The size and persistence of my apparent edge made me question the result, and it drew scrutiny at the firm. I went back to the universe construction. I include that figure only to explain why I investigated the backtest.

### 3. What changed across the early experiments

The table shows selected **cumulative returns and maximum drawdowns** from the early research notes, covering January 2016 to early February 2026. The runs used retrospective constituent lists and slightly different end dates. I include them to show what I learned from the swings between variants. They are exploratory results and do not establish deployable performance. The enhanced rule-based variant replaced the single return lookback with momentum measured over multiple horizons and a measure of acceleration. Its exit rules also changed.

| Method | Early internship experiments |
|---|---|
| Period and universe | Jan 2016 to early Feb 2026, then-current Nifty 100 or Nifty 200 members |
| Signal and weighting | Trailing returns or a composite momentum score, with and without ML ranking. Equal-weight targets. |
| Rebalance and size | Every 21 trading sessions, 15 target stocks in the variants shown |
| Modeled costs | 25 bps all-in per side |
| Benchmark | Nifty 100 or Nifty 200 price index, matching the universe. Neither benchmark reinvests dividends. |

| Exploratory variant | Nifty 200 universe return | Max drawdown | Nifty 100 universe return | Max drawdown |
|---|---:|---:|---:|---:|
| Rolling momentum baseline | +86% | −21% | +64.5% | −24.5% |
| Baseline with ML ranking | +109% | −18.5% | +59% | −24% |
| Enhanced rule-based momentum | +642% | −32% | +536% | −30% |
| Enhanced momentum with ML reranking | +439% | −27.4% | +323.5% | −25% |
| Benchmark price index | +316% | −35% | +292% | −35% |

- **I checked whether an ML layer could improve the baseline.** On the Nifty 200 universe, cumulative return rose by 23 percentage points and drawdown was 2.5 points shallower. On the Nifty 100 universe, return fell by 5.5 points. That was enough to make me question whether the improvement generalized across universes.
- **I strengthened the momentum rules and checked the risk trade-off.** On the Nifty 200 universe, reported return rose from 86% to 642%, while maximum drawdown deepened from 21% to 32%. The ranking and exit rules both changed, so I could not attribute the swing to either change alone.
- **I tested ML again as a reranker.** Compared with enhanced rule-based momentum, cumulative return fell by 203 percentage points in the Nifty 200 universe and by 212.5 points in the Nifty 100. Drawdown became shallower in both. I took that as a trade-off worth measuring, with little evidence that the ML layer consistently improved stock selection.

The model comparisons also changed what I looked for in a backtest. I had initially treated benchmark outperformance as the main test. By the time I had compared several variants, I wanted to be able to trace a change in the equity curve back to a change in the system. The baseline underperformed both benchmarks despite shallower drawdowns. Improving the ranking and changing the exits together produced a much stronger curve, but it left an open question about which change mattered. That distinction became a reason to preserve controls and isolate variables in the later research.

### 4. Why I moved toward explainable rules

The experiments showed how sensitive the outcome was to the universe, ranking, and exit settings. They also showed that my ML variants could disrupt a useful ranking without adding consistent value. The size and frequency of the dataset may have limited what the models could learn. I did not test that hypothesis further. My mentors encouraged me to build a strategy whose trades I could explain from the inputs and rules, so I focused on decisions I could audit directly.

### 5. Broadening the NSE universe

Following feedback from my mentors and further reading, I broadened the search for momentum beyond the index constituents. I downloaded the available historical price and volume data for equities then trading on the NSE. This removed the specific filter that had restricted earlier tests to companies that later made it into a major index. The new starting list still left out stocks that had already delisted or otherwise disappeared from the available data, so survivorship bias remained.

I accounted for stock splits and bonus issues and checked the quality of the historical series before using them in the backtest. After the preprocessing and review, my mentors and I considered the data suitable for further experiments within those coverage limits.

### 6. Screening for liquidity within market-cap groups

The broader universe exposed a practical problem. Some of the strongest momentum signals came from microcaps and nanocaps whose trading activity fell short of what the firm needed. The firm managed a significant asset base. In some of these names, even a routine purchase or sale at the firm’s scale could account for enough of the day’s trading to move the price. That mattered on entry and on exit, when the strategy might need to sell quickly.

I used historical price and volume to estimate average daily traded value. A single market-wide turnover ranking would tend to favor large caps, so I grouped stocks by estimated market capitalization and ranked them by turnover within each group. I used turnover deciles to see where a stock stood relative to peers of similar size before it could enter the momentum ranking.

The API did not provide a historical market-cap series. I used current market cap, share price, and free-float information as reference points, then approximated historical changes in share count and free float where the available data allowed. This produced a size proxy for grouping stocks. Using a later share count or free-float snapshot to classify an earlier observation introduces look-ahead bias. Aligning prices for corporate actions does not reconstruct historical shares outstanding or free float.

The firm later grouped clients by risk profile to better match their different tolerances. The screen helped filter out thinly traded candidates while keeping the search open across company sizes. High turnover relative to other small companies still did not guarantee enough traded value for the firm’s order size. I treated the ranking as a way to improve candidate selection, with historical membership and execution capacity still subject to the limits of the data.

This work separated two questions I had initially treated as one. A relative turnover rank asks whether a stock trades more actively than comparable companies. An absolute turnover floor or a participation limit asks whether the portfolio can actually trade the size it wants. A small stock can pass the first test and fail the second. A market-cap estimate helped me compare peers but could not substitute for evidence about trading activity or the likely impact of an order.

### 7. Internship handoff

I handed over a complete codebase that generated trading signals at each rebalance. The internship strategy went live when I left, with nearly 10% of the firm’s total assets under management allocated to it. The firm commended my work and offered me a full-time role, which I declined to pursue a master’s degree.

Contractual obligations limit the performance and implementation details I can disclose about the strategy delivered to the firm. Part II covers work I developed independently after the internship and goes into greater quantitative detail on the experiments, methodology, and results.

</details>

## Part II — Independent India research

Once the internship ended, I continued researching Indian equity momentum independently. The current strategy is my own intellectual property. It builds on what I learned during the internship, but it generates signals differently and is substantially different from the version I delivered. The comparisons below come from my independent research.

### 8. Checking what changed when I rebuilt the universe

In one diagnostic, I held the refreshed prices and strategy schedule fixed and changed the eligible universe. Through May 4, 2026, the Nifty Total Market current-constituent snapshot returned **+218.94%** with a maximum drawdown of **−31.33%**. The reconstructed historical membership run returned **+28.22%** with a maximum drawdown of **−50.17%**, against **+47.07%** for the common benchmark. That comparison showed how much the conclusion could change when eligibility was dated properly. The historical roster still had coverage gaps, so I treat the difference as sensitivity to the universe construction.

| Method | Universe comparison |
|---|---|
| Common period | Jan 3, 2023–May 4, 2026, 814 sessions |
| Universe | Current Nifty Total Market snapshot vs reconstructed dated Nifty 500 and Nifty Microcap 250 membership |
| Signal and portfolio | Blended trailing returns, equal-weight targets, up to 12 stocks |
| Rebalance | Same archived fold schedule in both runs, with rebalance intervals varying by fold |
| Costs | 10 bps modeled slippage per side |
| Benchmark | Nifty 500 price index, via Yahoo Finance `^CRSLDX`, with no dividend reinvestment |

| Series | Annualized volatility | Maximum drawdown | Excess Sharpe | 95% bootstrap interval |
|---|---:|---:|---:|---:|
| Current constituents | 21.45% | −31.33% | 1.57 | [0.09, 3.14] |
| Historical membership | 22.95% | −50.17% | 0.15 | [−1.07, 1.46] |
| Nifty 500 price index | 13.78% | −18.84% | 0.72 | [−0.37, 1.83] |

![Common-period equity for current constituents, reconstructed historical membership and Nifty 500](figures/nifty750-equity.png)

Volatility and drawdowns use the full common window. All Sharpe ratios in this report use daily excess returns over IIM Ahmedabad’s 91-day Treasury bill series and annualize with √252. That release ends December 31, 2025, so Sharpe uses 735 paired sessions for this comparison and 2,401 for studies beginning in April 2016. Return and drawdown retain each study’s full stated window.

The **190.72 percentage-point** gap in cumulative return between the snapshot and historical runs had a paired 95% bootstrap interval of **[58.62, 563.53] points**. The excess-Sharpe gap was **+1.43**, with an interval of **[+0.76, +2.13]**. The historical-membership minus benchmark excess-Sharpe gap was **−0.57**, with an interval of **[−1.58, +0.37]**. I used 5,000 paired 20-session block draws. Checks at 10 and 40 sessions gave the same conclusions about whether each interval included zero. These intervals measure sampling uncertainty within the archived paths. They do not account for reconstruction errors or selection bias. See Lo (2002) for why serial dependence matters when interpreting Sharpe ratios.

This comparison used Yahoo’s dividend-adjusted equity history against a price index. Both strategy arms share the same convention, so the snapshot-versus-historical comparison holds it fixed. The mismatch favors the strategy relative to the benchmark. It cannot explain why the historical-membership return fell short. The size of the shortfall on a matched dividend basis remains unmeasured.

### 9. Turning liquidity into a dated eligibility rule

The later research also tested a separate broad-market screen using a trailing median of daily traded value. At each decision date, the builder used stock price and volume observations available through the prior completed benchmark session. It recorded the cutoff and the dates on which each stock entered or left the eligible universe. That made it possible to inspect why a candidate was admitted without reconstructing eligibility from the final list of trades.

In a matched historical comparison, I kept the ranking and portfolio settings fixed and varied only the market-wide turnover percentile. A higher percentile made the screen more selective. The results were uneven.

| Method | Matched liquidity sweep |
|---|---|
| Period and universe | Apr 1, 2016–Feb 3, 2026, broad NSE archive |
| Signal and weighting | Same multifactor momentum ranking and equal-weight core targets across the rows |
| Rebalance and size | Rebalance on composition changes, 12-stock core target |
| Starting account | ₹10 lakh |
| Cost and benchmark | 10 bps per side, Nifty 500 price index (`^CRSLDX`) |

| Turnover screen | Median eligible names | Avg. holdings | CAGR | Max drawdown | Underwater | Volatility | Excess Sharpe | Gross annual turnover |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Above p30 | 1,125 | 8.65 | 37.71% | −35.07% | 540 sessions | 21.29% | 1.36 | 18.56× |
| Above p70 | 482 | 9.61 | 29.22% | −44.18% | 604 sessions | 22.57% | 1.04 | 17.59× |
| Above p90 | 161 | 10.08 | 19.82% | −32.28% | 698 sessions | 20.21% | 0.74 | 14.14× |
| Nifty 500 price index | — | — | 14.37% | −38.30% | 332 sessions | 16.08% | 0.59 | — |

Eligible counts are medians across the study dates, before the strategy’s additional filters. Gross annual turnover adds buys and sells, divides by mean daily NAV, and scales to 252 sessions. It is distinct from a stock’s daily traded value. With this level of portfolio turnover, a fixed per-side allowance may understate the cost of smaller or harder-to-trade names.

These are historical comparisons from April 2016 to February 2026. The 90th-percentile screen reduced the worst drawdown compared with the 30th-percentile screen, but it also produced less return and a longer recovery. The 70th-percentile run had a deeper drawdown than either. One historical path cannot distinguish a persistent effect from sample noise. I resampled the matched paths in 20-session blocks. The 95% interval for the p70 drawdown minus the p30 drawdown was **[−18.25, +11.37] percentage points**. Against p90 it was **[−21.24, +11.25] points**. Both intervals cross zero, so I would not treat the ordering as stable. The liquidity sweep uses a split- and bonus-adjusted archive with no dividend cash credit, against a price index. The archive incompletely covers former listings. Prior-session turnover makes the liquidity rule dated, but it cannot restore securities missing from the archive. A liquidity screen can make a candidate set more practical for execution while changing what kind of momentum the portfolio captures. This sweep tested market-wide percentiles. It does not measure the effect of ranking turnover within size groups.

Chui et al. (2023) found stronger and more persistent momentum in the most liquid group of their BSE sample. That makes liquidity worth testing as a characteristic of the signal as well as a condition for execution. Their turnover-ratio measure, exchange, and portfolio construction differ from mine, so their finding does not establish which percentile should work here. [Published study](https://doi.org/10.1016/j.pacfin.2023.102193)

### 10. How much of the return came from size exposure?

I regressed daily net strategy returns less the risk-free rate on the Indian market, size, value, and momentum factors. I used IIM Ahmedabad’s December 2025 daily release and aligned 2,401 sessions from April 1, 2016 to December 31, 2025. The annualized intercept is 252 times the daily intercept. Its interval uses heteroskedasticity and autocorrelation robust standard errors with five lags.

| Screen | Market | Size | Value | Momentum | Annualized intercept (95% interval) |
|---|---:|---:|---:|---:|---:|
| p30 | 0.46 | 0.53 | 0.45 | 0.44 | 15.19% [2.12%, 28.25%] |
| p70 | 0.61 | 0.54 | 0.45 | 0.45 | 7.95% [−4.34%, 20.25%] |
| p90 | 0.64 | 0.23 | 0.38 | 0.44 | −0.92% [−10.69%, 8.84%] |

Size exposure was materially higher in p30 and p70 than p90. Momentum loadings were similar across all three. The positive p30 intercept is a historical diagnostic on a selected configuration. Its interval does not adjust for the search, and the IIMA factors use total returns while the strategy paths omit cash dividends. That omission lowers measured strategy returns. With factor exposures held fixed, it tends to depress the intercept. The exact difference also depends on how dividend returns covary with the factors. [IIM Ahmedabad factor data and methodology](https://faculty.iima.ac.in/iffm/Indian-Fama-French-Momentum/)

### 11. Assessing whether a position was practical to trade

For my independent research, I wanted to know how well the same strategy could build and unwind positions as the account grew. That made order size part of the evaluation. A stock’s turnover ranking helped me assess whether it belonged in the candidate universe. To assess execution, I also needed to consider the proposed order relative to the stock’s traded value, on both entry and exit. Historical turnover can help flag trades that are too large, but it cannot tell me how much I could have executed at a given price.

### 12. Balancing returns and drawdowns

I chose to balance returns with drawdown depth. When momentum unwinds, former laggards can rebound sharply, particularly after a broad correction, while the portfolio may take time to recover. Daniel and Moskowitz document how such rebounds can hurt long-short momentum. That provides context for the reversal risk I watched in a long-only portfolio. I tracked time underwater separately. A drawdown of 50% can look tolerable when a finished backtest shows the eventual recovery. Living through that loss without knowing when it will recover is a different decision. I evaluated that trade-off against the size and duration of losses I would be willing to sit through.

One independent comparison made the trade-off concrete. Under the same listed liquidity and execution constraints, the daily version returned **27.80% CAGR** with a **−30.14%** maximum drawdown. The monthly counterpart returned **26.03% CAGR** with a **−23.22%** drawdown. The slower schedule gave up some modeled return and reduced the depth of the worst loss. I used comparisons like this to judge whether extra return was worth the additional risk.

| Method | Daily vs monthly rebalance |
|---|---|
| Period and universe | Apr 1, 2016–Feb 3, 2026, same liquidity- and capacity-screened NSE universe |
| Signal and weighting | Regular multifactor momentum, equal-weight targets, up to 12 core names |
| Rebalance | Daily vs monthly, with risk exits evaluated separately |
| Starting account | ₹10 lakh |
| Cost and benchmark | 20 bps per side, modeled participation limits, Nifty 500 price index (`^CRSLDX`) |

| Schedule | CAGR | Maximum drawdown | Volatility | Excess Sharpe | Avg. holdings | Gross annual turnover |
|---|---:|---:|---:|---:|---:|---:|
| Daily | 27.80% | −30.14% | 21.46% | 1.02 | 9.09 | 18.24× |
| Monthly | 26.03% | −23.22% | 18.37% | 1.09 | 7.46 | 11.22× |
| Nifty 500 price index | 14.37% | −38.30% | 16.08% | 0.59 | — | — |

![Drawdown from each strategy’s running peak under daily and monthly rebalancing](figures/underwater.png)

The monthly run reduced gross turnover as well as maximum drawdown. Its excess Sharpe was higher over the matched risk-free window despite a lower full-period CAGR.


### 13. Cost and capacity stress

I replayed both schedules on the same frozen inputs and reproduced their original daily equity paths at ₹10 lakh and 20 bps per side. The stress tests allow the account to respond to higher costs and reduced purchasing power. They omit a separate dividend cash ledger. The historical universe has incomplete former-listing coverage, and the market-cap screen compounds that limitation by excluding names without current implied share data.

| Modeled cost per side | Daily CAGR | Daily excess Sharpe | Monthly CAGR | Monthly excess Sharpe |
|---|---:|---:|---:|---:|
| 20 bps (1×) | 27.80% | 1.02 | 26.03% | 1.09 |
| 40 bps (2×) | 23.36% | 0.86 | 23.19% | 0.97 |
| 60 bps (3×) | 19.06% | 0.70 | 20.39% | 0.84 |

The first sampled crossing below the price benchmark’s CAGR was bracketed near **83 bps per side** for daily and **105 bps** for monthly. These are historical cost sensitivities for the ₹10 lakh account, and do not establish a tradable fee or market-impact break-even at larger sizes.

![Simulated CAGR and order attempts above the participation cap across starting account sizes](figures/capacity.png)

At ₹1 crore, **8.5%** of tradable order attempts in the daily run and **30.2%** in the monthly run exceeded the limit. At ₹100 crore, those shares were **86.1%** and **77.2%**, respectively. I counted each tradable rebalance or stop order whose requested size exceeded the remaining modeled participation allowance, before cash constraints. The chart spans illustrative account sizes and does not disclose the firm’s book size. Path changes make the daily curve uneven. At smaller scale, concentrating trades on monthly rebalance dates plausibly explains the higher cap-hit share. At larger sizes, the path of deferred fills and cash changes, so the ordering can reverse. A participation cap restricts quantity but does not model spread, queue position, or nonlinear market impact.

### 14. Distinguishing a shallower loss from a faster recovery

I also compared the regular momentum portfolio with blends that added a separate momentum sleeve. One blend reduced maximum drawdown from **−30.04% to −26.73%**, while the longest underwater episode fell only from **627 to 614 trading sessions**. The difference mattered to me because a portfolio can suffer a smaller peak-to-trough loss and still spend almost as long below its previous high.

I used the historical return and recovery grid to see how much that distinction could change the selection. The highest-return candidate in the reported shortlist had **32.39% CAGR**, a **−40.92%** maximum drawdown, and a **700-session** longest underwater period. Under a 500-session recovery limit, the highest-return candidate in the shortlist had **13.46% CAGR**, a **−30.48%** maximum drawdown, and **460 sessions** underwater. These are outcomes selected from a large historical search. They helped me understand the trade-offs in the sample, and I would need new evidence to know whether the same choices hold up going forward.

### 15. How I overfit the backtest

I overfit the research process by repeatedly using the same historical windows to try alternatives and judge what worked. Fixing point-in-time eligibility addressed one source of bias. It did not protect me from choosing a variant because its settings happened to suit the same history I had inspected. The return and recovery comparison pooled **18,144 configurations** across three grids (3,888 + 10,368 + 3,888). Similar configurations share signals, names, and market regimes, so 18,144 is a count of evaluated configurations, not a count of independent trials. It also excludes informal experiments from earlier stages.

The historical retuning comparison used a walk-forward rule. On each selection date, the selector ranked 96 predefined candidates using performance strictly before that date. The account then applied the chosen configuration going forward with its existing holdings and cash. In the continuous April 2016 to October 2026 comparison, the monthly policy made 114 selection decisions and returned **+26.90%**. The annual policy made nine selection decisions and returned **+248.26%**. The continuous comparison used the same 252-session selection window and shared first-year anchor. It used the same modeled costs and participation rules as the independent capacity studies and evaluated the portfolio against the Nifty 500 price index. The gap shows sensitivity to the retuning cadence. It does not identify a causal cost of overfitting or establish annual retuning as a winning rule out of sample. Choosing a cadence after comparing those paths would itself reuse the evaluation history. Later share-count inputs also limit what the retrospective comparison can establish.

I extended the common starting configuration through the same April 1, 2016–October 30, 2026 window without retuning. The fixed account reproduced the first 252 sessions of all four adaptive accounts. Its configuration was the shared starting rule, selected independently of the full-period ranking.

| Policy | Cumulative return | Maximum drawdown | Excess Sharpe |
|---|---:|---:|---:|
| Monthly retuning | +26.90% | −40.59% | −0.23 |
| Quarterly retuning | +167.36% | −36.95% | 0.26 |
| Semiannual retuning | +174.75% | −38.63% | 0.32 |
| Annual retuning | +248.26% | −35.46% | 0.45 |
| Fixed starting configuration | +559.30% | −41.02% | 0.78 |
| Nifty 500 price index | +239.36% | −38.30% | 0.59 |

*Return and drawdown run through October 30, 2026. Excess Sharpe uses the paired T-bill window ending December 31, 2025.*

The benchmark’s lower October figure comes from a decline in the archived price series. The Nifty 500 closed at **23,446.30** on February 3 and **21,895.90** on October 30, a **6.61%** decline. Measured from the same pre-window base, the cumulative gain fell from **+263.39%** to **+239.36%**.

Annual retuning beat the benchmark on cumulative return by a narrow margin and had a shallower drawdown than the fixed account. The fixed account had the highest return and Sharpe of these comparisons. That changed my interpretation of the original cadence ranking. It shows that more adaptation did not pay for itself in this sample under the modeled rules.

#### What I changed after recognizing it

I changed how I evaluated new ideas. Instead of judging a new rule by its best run, I kept a baseline and compared changes under the same dates, universe, and execution assumptions where possible. The liquidity comparison varies the turnover threshold while holding the ranking and portfolio settings fixed. The rebalance comparison holds the signal and trading constraints fixed. Those controls made it easier to identify what drove a change in the results. Because I had already inspected the historical windows, the comparisons remained exploratory.

For adaptive tuning, I used walk-forward selection so each decision relied on returns observed before that date. This addressed the timing of individual decisions. The choice of which candidates and retuning schedules to investigate still reflected earlier research. I then began recording the independent strategy’s signals and simulated fills as sessions arrived. That created a forward record. Its initial snapshot is too short to judge whether the strategy generalizes.

Bailey and López de Prado’s [Deflated Sharpe Ratio](https://doi.org/10.2139/ssrn.2460551) addresses the inflation of a selected Sharpe ratio after many trials and accounts for non-normal returns. A defensible calculation would require a comparable set of trial return series, estimates of return skewness and kurtosis, and a justified treatment of dependence among trials. I have not reported a DSR. My next test would log each trial, predefine what will be selected and how, and freeze the settings before examining a later evaluation period.

### 16. Strategy selected for paper trading

I selected a long-only NSE equity momentum strategy for the forward paper portfolio. It first screens stocks for size and liquidity, then ranks eligible names on persistent price strength. A market breadth check governs when the portfolio takes exposure. A separate entry check can pass over a high-ranking stock that has recently weakened. Existing positions are evaluated under their own retention and exit rules, including a stop based on the closing price.

The strategy reviews the portfolio after each trading session. If the target basket is unchanged, existing share quantities stay fixed and weights drift with prices. When a stock enters or exits, the simulator attempts to rebalance the entire target basket toward equal weights. This lets the strategy respond to a change in the names it wants to hold without trading every day merely to restore weights.

The archived backtest for the selected signal configuration covers **April 1, 2016 to November 19, 2026**.

| Historical comparison | CAGR | Maximum drawdown |
|---|---:|---:|
| Selected momentum configuration | 39.60% | −29.67% |
| Nifty 500 price index | 13.45% | −38.30% |

A recent working paper by Vijaykumar (2026) compares ten momentum definitions under the same portfolio construction in India and finds substantial variation in returns and downside behavior. That is a useful reason to compare explicit signal definitions under common assumptions. It does not validate the particular configuration I selected. [Working paper](https://doi.org/10.2139/ssrn.7394980)

I selected the configuration after reviewing historical variants, so these results are subject to selection bias. The underlying archive has incomplete coverage of former listings, and the historical size screen uses a retrospective market-cap proxy. The archived backtest and the paper simulator also use different fill conventions. The backtest provides context for the configuration I chose. The forward record measures the implementation as new sessions arrive.

### 17. Forward paper trading

[View the automatically updated performance chart and daily history](https://github.com/Aryan-Choudhari/india-momentum-paper-performance). The chart compares paper NAV with the Nifty 500 price index, both rebased to 100 at the reconciled November 30 close. The weekday workflow publishes verified valuations after the 6:00 PM IST run. If data is delayed, the page shows the last verified date. The public history contains aggregate values and drawdowns.


I added paper trading after the internship to build a dated record of how the independent strategy behaves as new sessions arrive. The workflow saves each signal, simulates fills at next-session NSE VWAP with modeled slippage, and reports holdings, cash, and portfolio value. In revision `0b3db03`, the simulator compares the held symbols with the incoming target basket. If the sets match, share quantities stay fixed. If a symbol enters or exits, it attempts to move the entire basket, including retained names, to the signal’s equal-weight target quantities. Those quantities are set before execution. Sales fund purchases, and missing executable VWAP or limited cash can leave the portfolio short of target.

The first recorded signal was **Nov 26, 2026**, with **one simulated fill session** on Nov 27 in the saved snapshot. The corrected ledger recorded **12 buys**. Starting from ₹100,000, the end-of-session NAV was **₹99,627.41** (−0.37%). The modeled buy fills cost **₹99.04 more than raw VWAP** across the actual paper quantities. That is **10 bps of traded notional**, as designed. A matched replay of the same quantities at the NSE opening prices plus the historical engine’s 20 bps cost would have cost **₹98,264.53**, versus **₹99,136.90** at paper VWAP plus 10 bps. On that session, the paper fills cost about **₹872 more**. Holding quantities fixed isolates those execution assumptions for the pilot. This is one session, and it does not measure realized slippage or capacity.

The November 26 signal began a pilot. The execution code changed on November 29, including the rebalance rule, so I cannot treat the pilot as one frozen strategy. The November 30 run used revision `0b3db03`. The [paper protocol](paper-protocol.json) records its code and workflow fingerprint for the prospective comparison starting after November 30. I published the [dated fingerprint](https://gist.github.com/Aryan-Choudhari/06878ce04af0cc3d1eb2dda0a6346699) before that evaluation window. A later material change starts a new version.

The paper record gives me a way to review signals, simulated fills, and subsequent performance without choosing the evaluation period after seeing the outcome. One early reconciliation showed that an equity-series filter had omitted valid trades in three stocks. I corrected the filter after checking their exchange records. The published figures from this workflow will be labeled as paper results because the fills are simulated.

### 18. Future work

#### Completed data-reconstruction and market-cap checks

Since drafting this plan, I built a local dated NSE archive and used it to test how much the historical universe and market-cap inputs affect a fixed strategy replay. The archive spans January 2016 through December 1, 2026: **2,702 sessions and about 5.6 million equity rows**. It combines dated exchange trading records, index closes, security records, corporate-action and delisting references, and dated share-count evidence. The archive and its processing code are not included in this public repository; this section reports the methodology and findings.

The archive is substantially broader than a current-constituent list, but it is not complete. Usable historical market-cap estimates cover **92.3% of all equity rows** and **88.2% from 2016–2023**. Coverage is especially weak in January 2016. Some historical exchange reports were unavailable directly and required preserved exchange-attributed mirrors and supplementary filings. Former listings are represented when their dated trading records survive. These constraints mean I describe the universe as reconstructed and dated, not perfectly survivorship-free.

I then compared the earlier retrospective share-count proxy with dated exchange-based cap estimates using the same exchange bars, liquidity rule, execution model, and ₹20,000 crore ceiling. This replay used a within-cap p70 turnover screen, a ₹10 lakh starting NAV, 10 bps per side, and returns from January 10, 2017 through November 19, 2026. Among eligible stock-dates in that audit, dated caps were available for **97.62%**, versus **80.38%** for the legacy proxy. In the native-coverage replay, the dated-cap portfolio returned **26.76% CAGR with −32.24% maximum drawdown**, while the legacy-proxy version returned **22.49% with −39.37% drawdown**. The paired 95% interval for their CAGR difference included zero, so this single historical comparison does not establish a reliable return advantage. The dated estimates are the better primary input because their availability and threshold decisions are more defensible for a historical test, not because the observed return gap is guaranteed to persist.

I also tested a hybrid that carries an earlier dated capitalization forward using subsequent split-adjusted prices, subject to age limits and breaks around structural events. In a replay over January 10, 2017 through December 1, 2026, with the same ₹20,000 crore/p70 screen and 10 bps per side, a 63-session maximum gap recovered **27,044 stock-dates** and raised coverage from **97.63% to 98.25%**. Its point estimates were lower than the dated-cap baseline: **23.57% versus 26.43% CAGR**, and **−37.98% versus −32.24% maximum drawdown**. The paired uncertainty interval crossed zero. The hybrid is therefore documented as a sensitivity method; it does not replace dated caps as the default.

These cap-proxy replays are separate experiments from the **39.60% CAGR** configuration reported above. They use a different sample start, exchange archive, and execution implementation, so their results do not revise or validate that headline figure directly.

#### Remaining work

I plan to continue improving coverage for early years and former listings, check unresolved ticker, corporate-action, suspension, and delisting cases, and extend the archive as new exchange records become available. Dabi and Dabi (2026) provide a starting point for ingestion with a workflow using legacy NSE and UDiFF bhavcopy files. I would track historical trading eligibility and official index membership as separate fields so each comparison answers a clear question. [Working paper](https://doi.org/10.2139/ssrn.6850938)


I want to test whether market regime detection can help decide when to keep momentum exposure, reduce it, or wait. I plan to start with observable inputs such as market breadth and volatility, compare them with a fixed momentum baseline, and test changes on later periods in chronological order. I’ll track how often the regime changes, how much the switches cost, and whether they improve drawdown and time underwater.

I also want to explore mean reversion as a separate strategy and test whether it complements momentum during sharp reversals. I’ll first evaluate it on its own under the same liquidity and execution assumptions. Then I’ll compare a simple blend with a regime-based allocation to see whether either improves risk and return after costs. The forward paper record will give me another way to evaluate any rules I settle on. Agarwal (2026) reports that a volatility-dependent difference between momentum and reversal in Nifty 50 stocks was statistically significant in 2010–2019 but did not replicate in 2020–2025. The paper also reports losses for its long–short reversal portfolio after modeled costs. Given that evidence, I would predefine the regime rule, use only lagged observations, and compare it with fixed momentum and a fixed blend on an untouched period. The working paper studies a large-cap, long–short design, so its results motivate the test rather than predict the outcome for my long-only portfolio. [Working paper](https://doi.org/10.2139/ssrn.7704338)

The case study includes a [runnable masked backtest](masked_backtest/README.md) using synthetic prices, fictional membership histories, and a generic momentum rule. Its results illustrate the research workflow. The historical studies in this report use separate data and strategy implementations.

## Foundational reading

Jegadeesh, N., & Titman, S. (1993). *Returns to Buying Winners and Selling Losers: Implications for Stock Market Efficiency*. The Journal of Finance, 48(1), 65–91. [Publisher and DOI](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x).

A [PDF copy](https://www.chesler.us/resources/academia/jegadeesh_returns.pdf) is available for reading. The local reference PDF is excluded from Git so the public version can cite the paper without redistributing the publisher PDF.

Daniel, K., & Moskowitz, T. J. (2016). *Momentum Crashes*. Journal of Financial Economics, 122(2), 221–247. [DOI](https://doi.org/10.1016/j.jfineco.2015.12.002).

Bailey, D. H., & López de Prado, M. (2014). *The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality*. Journal of Portfolio Management, 40(5), 94–107. [Author paper](https://doi.org/10.2139/ssrn.2460551).

Lo, A. W. (2002). *The Statistics of Sharpe Ratios*. Financial Analysts Journal, 58(4), 36–52. [DOI](https://doi.org/10.2469/faj.v58.n4.2453).

Agarwalla, S. K., Jacob, J., & Varma, J. R. (2013). *Four factor model in Indian equities market*. IIM Ahmedabad Working Paper No. 2013-09-05. [Working paper](https://faculty.iima.ac.in/iffm/Indian-Fama-French-Momentum/four-factors-India-90s-onwards-IIM-WP-Version.pdf).

## Author and contact

**Aryan Choudhari**\
M.S. in Financial Engineering candidate, NYU Tandon School of Engineering\
B.Tech. in Computer Science and Engineering, IIIT Guwahati\
[aryanchoudhari09@gmail.com](mailto:aryanchoudhari09@gmail.com)
