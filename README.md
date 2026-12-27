# Developing and Validating a Systematic Equity Momentum Strategy

**Aryan Choudhari** · MS Financial Engineering, NYU Tandon

[Live Paper Trading Performance](https://github.com/Aryan-Choudhari/india-momentum-paper-performance) · [Interactive Performance Chart](https://aryan-choudhari.github.io/india-momentum-paper-performance/) · [Runnable Masked Backtest](masked_backtest/README.md)

This project documents the development, validation and implementation of a systematic, long-only equity momentum strategy for Indian markets.

The research originated during two undergraduate internships, where I developed a trading strategy subsequently deployed with approximately **10% of the firm's assets under management (AUM)**. Following the internship, I independently developed a substantially different strategy, extending the research into historical universe reconstruction, multifactor momentum, liquidity screening, portfolio construction and systematic risk management.

The independent research culminated in a functioning automated paper-trading system, supported by historical backtesting, statistical analysis and a reconstructed NSE equity dataset containing **5.62 million observations across 2,702 trading sessions**.

## Results at a glance

### Selected strategy on reconstructed NSE data

| Original engine | Earlier archive | Reconstructed NSE archive |
|---|---:|---:|
| Strategy CAGR | 39.77% | **36.88%** |
| Nifty 500 price index CAGR | 13.39% | 13.30% |
| Strategy maximum drawdown | −29.67% | −30.19% |
| Strategy annualized volatility | 22.33% | 21.18% |

*January 10, 2017–November 19, 2026. Same trading rules and calendar endpoints, with 16 additional sessions in the NSE archive. The archived April 2016 start produced 39.60% CAGR. Historical selection bias and same-close stop fills limit interpretation. [See the comparison and execution assumptions](#what-changed-when-i-replaced-the-historical-data).*

### Separate NSE replay for historical universe and execution research

The following table and chart use a separate simulator with participation limits. It earned **26.76% CAGR** through November 19 and **26.43%** through December 1.

| Metric | Momentum strategy replay | Nifty 500 |
|---|---:|---:|
| CAGR | **26.43%** | 13.50% |
| Annualized volatility | 21.45% | 16.16% |
| Maximum drawdown | **−32.24%** | −38.30% |
| Excess Sharpe ratio | **0.88** | 0.59 |
| Calmar ratio | **0.82** | 0.35 |

*January 10, 2017–December 1, 2026. Separate historical replay using dated exchange records, reconstructed market capitalization and modeled execution constraints. Excess Sharpe calculated through December 2025.*

![Growth of ₹100 in the separate 26.43% CAGR NSE replay and Nifty 500 price index](figures/dated-replay.png)

### Research highlights

| Research dimension | Finding |
|---|---|
| Historical universe reconstruction | 5.62 million observations across 2,702 trading sessions |
| Survivorship-bias sensitivity | A 0.16 percentage-point CAGR difference between current and dated rosters in the controlled size-and-liquidity replay |
| Historical market-cap reconstruction | 97.62% coverage of eligible stock-dates in the proxy audit |
| Parameter research | 18,144 configurations evaluated in the return and recovery study |
| Factor attribution | Four-factor regression with HAC-adjusted statistical inference |
| Transaction cost sensitivity | Estimated benchmark crossover at 83–105 bps per side in separate rebalance experiments |
| Forward implementation | Automated daily signal generation, paper execution and performance monitoring |

[View forward paper-trading performance](https://aryan-choudhari.github.io/india-momentum-paper-performance/)

## Table of contents

- [Executive summary](#executive-summary)
  - [Key findings](#key-findings)
- [How to read the results](#how-to-read-the-results)
- [Part I — Internship and strategy development](#part-i--internship-and-strategy-development)
  - [1. The internship and starting hypothesis](#1-the-internship-and-starting-hypothesis)
  - [2. The first challenge was building the dataset](#2-the-first-challenge-was-building-the-dataset)
  - [3. What changed across the early experiments](#3-what-changed-across-the-early-experiments)
  - [4. Why I moved toward explainable rules](#4-why-i-moved-toward-explainable-rules)
  - [5. Broadening the NSE universe](#5-broadening-the-nse-universe)
  - [6. Screening for liquidity within market-cap groups](#6-screening-for-liquidity-within-market-cap-groups)
  - [7. Internship handoff](#7-internship-handoff)
- [Part II — Independent quantitative research](#part-ii--independent-quantitative-research)
  - [8. How index membership changed the result](#8-how-index-membership-changed-the-result)
  - [9. Turning liquidity into a dated eligibility rule](#9-turning-liquidity-into-a-dated-eligibility-rule)
  - [10. How much of the return came from size exposure?](#10-how-much-of-the-return-came-from-size-exposure)
  - [11. Assessing whether a position was practical to trade](#11-assessing-whether-a-position-was-practical-to-trade)
  - [12. Balancing returns and drawdowns](#12-balancing-returns-and-drawdowns)
  - [13. Cost and capacity stress](#13-cost-and-capacity-stress)
  - [14. Distinguishing a shallower loss from a faster recovery](#14-distinguishing-a-shallower-loss-from-a-faster-recovery)
  - [15. Parameter selection, overfitting and walk-forward validation](#15-parameter-selection-overfitting-and-walk-forward-validation)
  - [16. Final strategy architecture and historical performance](#16-final-strategy-architecture-and-historical-performance)
- [Part III — Independent validation and implementation](#part-iii--independent-validation-and-implementation)
  - [17. Historical universe reconstruction and survivorship bias](#17-historical-universe-reconstruction-and-survivorship-bias)
  - [18. Automated execution simulation and forward validation](#18-automated-execution-simulation-and-forward-validation)
  - [19. Conclusion](#19-conclusion)
  - [20. Research extensions and remaining limitations](#20-research-extensions-and-remaining-limitations)
- [Foundational reading](#foundational-reading)
- [Author and contact](#author-and-contact)

## Executive summary

Using reconstructed NSE prices and dated market caps, the original strategy engine earned **36.88% CAGR** against **13.30%** for the Nifty 500 price index. Over the same calendar window, January 10, 2017 through November 19, 2026, the earlier archive produced **39.77% CAGR**. The difference was 2.89 percentage points across the two data sources. The original full-window result of **39.60%** starts in April 2016.

I set out to build a long-only Indian equity strategy that could outperform the Nifty 500 after trading costs while keeping losses and turnover manageable. Across two undergraduate internships I delivered a working signal generator that the firm deployed. After the internship I independently developed the strategy I now track through automated paper trading.

The reconstructed run spent as long as **628 trading sessions below a previous peak**. That made recovery time a separate consideration alongside return and drawdown depth.

An earlier index experiment showed why the first question mattered. Replacing today's constituents with dated membership cut cumulative return from 218.94% to 28.22%. I rebuilt the broader market from exchange records so a company could qualify on a historical date even if it later disappeared.

In a separate replay on those records, the momentum portfolio earned **26.43% CAGR** against **13.50%** for the benchmark. Restricting that replay to the current roster gave 26.27%. The small observed difference was encouraging, though the interval around it was wide. The archive, dates and execution assumptions also changed between the original backtest and this replay. Only the two arms within the replay isolate the roster decision.

### Key findings

- **Data sensitivity.** In the original engine, the reconstructed archive reduced CAGR by 2.89 percentage points and annualized volatility by 1.14 points. The archives differ by 16 sessions.
- **Historical eligibility mattered differently across studies.** The dated portfolio bought 23 securities absent from the current roster. Similar aggregate returns can conceal different trades.
- **Trading costs mattered even at modest account sizes.** Doubling the cost assumption reduced the dated replay’s CAGR from 26.43% to 23.46%.
- **More frequent tuning did not improve the historical result.** In a retrospective comparison, a fixed starting configuration earned +559% cumulatively and beat all four retuning schedules. Annual retuning had a shallower drawdown.
- **The forward record is still young.** It already allows daily reconciliation of simulated fills, holdings and cash. Longer observation is needed to assess performance across market conditions.

## How to read the results

The internship figures describe what the early experiments reported, including the constituent-selection problem. The independent comparisons are historical simulations. Their periods, universes, and execution assumptions differ across studies, so I compare figures within each study. Point-in-time turnover and reconstructed membership improve the inputs, but incomplete historical coverage and retrospective market-cap estimates still limit what the backtests can establish. The live deployment described in the handoff section refers to the firm’s internship strategy. The forward paper record refers to my later, independently developed strategy. I annualize returns using 252 trading sessions per year. The original engine uses the number of intervals between daily observations (sessions minus one). The separate exchange replay counts sessions from a preceding base value. This convention can give a slightly higher figure than calendar-year annualization when the sample averages fewer than 252 sessions per year.

The report describes the research methods and outcomes. The production signal, thresholds and portfolio rules remain private. The [masked backtest](masked_backtest/README.md) demonstrates the workflow with fictional securities and a separate illustrative rule.

## Part I — Internship and strategy development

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

## Part II — Independent quantitative research

Once the internship ended, I continued researching Indian equity momentum independently. The current strategy is my own intellectual property. It builds on what I learned during the internship, but it generates signals differently and is substantially different from the version I delivered. The comparisons below come from my independent research.

### 8. How index membership changed the result

In one diagnostic, I held the refreshed prices and strategy schedule fixed and changed the eligible universe. Through May 4, 2026, the Nifty Total Market current-constituent snapshot returned **+218.94%** with a maximum drawdown of **−31.33%**. The reconstructed historical membership run returned **+28.22%** with a maximum drawdown of **−50.17%**, against **+47.07%** for the common benchmark. That comparison showed how much the conclusion could change when eligibility was dated properly. The historical roster still had coverage gaps, so I treat the difference as sensitivity to the universe construction.

| Method | Universe comparison |
|---|---|
| Common period | Jan 3, 2023–May 4, 2026, 814 sessions |
| Universe | Current Nifty Total Market snapshot vs reconstructed dated Nifty 500 and Nifty Microcap 250 membership |
| Signal and portfolio | Same momentum portfolio in both arms |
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
| Signal and weighting | Same multifactor ranking and weighting across screens |
| Rebalance and size | Same rebalance policy and portfolio size across screens |
| Starting account | ₹10 lakh |
| Cost and benchmark | 10 bps per side, Nifty 500 price index (`^CRSLDX`) |

| Turnover screen | Median eligible names | Avg. holdings | CAGR | Max drawdown | Underwater | Volatility | Excess Sharpe | Gross annual turnover |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Broad | 1,125 | 8.65 | 37.71% | −35.07% | 540 sessions | 21.29% | 1.36 | 18.56× |
| Intermediate | 482 | 9.61 | 29.22% | −44.18% | 604 sessions | 22.57% | 1.04 | 17.59× |
| Strict | 161 | 10.08 | 19.82% | −32.28% | 698 sessions | 20.21% | 0.74 | 14.14× |
| Nifty 500 price index | — | — | 14.37% | −38.30% | 332 sessions | 16.08% | 0.59 | — |

Eligible counts are medians across the study dates, before the strategy’s additional filters. Gross annual turnover adds buys and sells, divides by mean daily NAV, and scales to 252 sessions. It is distinct from a stock’s daily traded value. With this level of portfolio turnover, a fixed per-side allowance may understate the cost of smaller or harder-to-trade names.

These are historical comparisons from April 2016 to February 2026. The strict screen reduced the worst drawdown compared with the broad screen, but it also produced less return and a longer recovery. The intermediate run had a deeper drawdown than either. One historical path cannot distinguish a persistent effect from sample noise. I resampled the matched paths in 20-session blocks. The 95% interval for the intermediate screen drawdown minus the broad screen drawdown was **[−18.25, +11.37] percentage points**. Against the strict screen it was **[−21.24, +11.25] points**. Both intervals cross zero, so I would not treat the ordering as stable. The liquidity sweep uses a split- and bonus-adjusted archive with no dividend cash credit, against a price index. The archive incompletely covers former listings. Prior-session turnover makes the liquidity rule dated, but it cannot restore securities missing from the archive. A liquidity screen can make a candidate set more practical for execution while changing what kind of momentum the portfolio captures. This sweep tested market-wide percentiles. It does not measure the effect of ranking turnover within size groups.

Chui et al. (2023) found stronger and more persistent momentum in the most liquid group of their BSE sample. That makes liquidity worth testing as a characteristic of the signal as well as a condition for execution. Their turnover-ratio measure, exchange, and portfolio construction differ from mine, so their finding does not establish which percentile should work here. [Published study](https://doi.org/10.1016/j.pacfin.2023.102193)

### 10. How much of the return came from size exposure?

I regressed daily net strategy returns less the risk-free rate on the Indian market, size, value, and momentum factors. I used IIM Ahmedabad’s December 2025 daily release and aligned 2,401 sessions from April 1, 2016 to December 31, 2025. The annualized intercept is 252 times the daily intercept. Its interval uses heteroskedasticity and autocorrelation robust standard errors with five lags.

| Screen | Market | Size | Value | Momentum | Annualized intercept (95% interval) |
|---|---:|---:|---:|---:|---:|
| Broad | 0.46 | 0.53 | 0.45 | 0.44 | 15.19% [2.12%, 28.25%] |
| Intermediate | 0.61 | 0.54 | 0.45 | 0.45 | 7.95% [−4.34%, 20.25%] |
| Strict | 0.64 | 0.23 | 0.38 | 0.44 | −0.92% [−10.69%, 8.84%] |

Size exposure was materially higher under the broad and intermediate screens than under the strict screen. Momentum loadings were similar across all three. The positive broad screen intercept is a historical diagnostic on a selected configuration. Its interval does not adjust for the search, and the IIMA factors use total returns while the strategy paths omit cash dividends. That omission lowers measured strategy returns. With factor exposures held fixed, it tends to depress the intercept. The exact difference also depends on how dividend returns covary with the factors. [IIM Ahmedabad factor data and methodology](https://faculty.iima.ac.in/iffm/Indian-Fama-French-Momentum/)

### 11. Assessing whether a position was practical to trade

For my independent research, I wanted to know how well the same strategy could build and unwind positions as the account grew. That made order size part of the evaluation. A stock’s turnover ranking helped me assess whether it belonged in the candidate universe. To assess execution, I also needed to consider the proposed order relative to the stock’s traded value, on both entry and exit. Historical turnover can help flag trades that are too large, but it cannot tell me how much I could have executed at a given price.

### 12. Balancing returns and drawdowns

I chose to balance returns with drawdown depth. When momentum unwinds, former laggards can rebound sharply, particularly after a broad correction, while the portfolio may take time to recover. Daniel and Moskowitz document how such rebounds can hurt long-short momentum. That provides context for the reversal risk I watched in a long-only portfolio. I tracked time underwater separately. A drawdown of 50% can look tolerable when a finished backtest shows the eventual recovery. Living through that loss without knowing when it will recover is a different decision. I evaluated that trade-off against the size and duration of losses I would be willing to sit through.

One independent comparison made the trade-off concrete. Under the same listed liquidity and execution constraints, the daily version returned **27.80% CAGR** with a **−30.14%** maximum drawdown. The monthly counterpart returned **26.03% CAGR** with a **−23.22%** drawdown. The slower schedule gave up some modeled return and reduced the depth of the worst loss. I used comparisons like this to judge whether extra return was worth the additional risk.

| Method | Daily vs monthly rebalance |
|---|---|
| Period and universe | Apr 1, 2016–Feb 3, 2026, same liquidity- and capacity-screened NSE universe |
| Signal and weighting | Same multifactor ranking and weighting across schedules |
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

### 15. Parameter selection, overfitting and walk-forward validation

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

#### Revised experimental methodology

I changed how I evaluated new ideas. Instead of judging a new rule by its best run, I kept a baseline and compared changes under the same dates, universe, and execution assumptions where possible. The liquidity comparison varies the turnover threshold while holding the ranking and portfolio settings fixed. The rebalance comparison holds the signal and trading constraints fixed. Those controls made it easier to identify what drove a change in the results. Because I had already inspected the historical windows, the comparisons remained exploratory.

For adaptive tuning, I used walk-forward selection so each decision relied on returns observed before that date. This addressed the timing of individual decisions. The choice of which candidates and retuning schedules to investigate still reflected earlier research. I then began recording the independent strategy’s signals and simulated fills as sessions arrived. That created a forward record. Its initial snapshot is too short to judge whether the strategy generalizes.

Bailey and López de Prado’s [Deflated Sharpe Ratio](https://doi.org/10.2139/ssrn.2460551) addresses the inflation of a selected Sharpe ratio after many trials and accounts for non-normal returns. A defensible calculation would require a comparable set of trial return series, estimates of return skewness and kurtosis, and a justified treatment of dependence among trials. I have not reported a DSR. My next test would log each trial, predefine what will be selected and how, and freeze the settings before examining a later evaluation period.

### 16. Final strategy architecture and historical performance

The independent system evaluates price momentum across liquid NSE equities and adjusts exposure as market conditions change. It reviews existing holdings and potential replacements separately.

The daily workflow produces a proposed portfolio and records simulated execution. This lets me examine whether differences between intended positions and simulated fills accumulate over time.

The archived simulation began with ₹10 lakh. It charged 10 bps per side and modeled ordinary rebalances at the next open, with a separate same-close assumption for stops. It covers **April 1, 2016 to November 19, 2026**.

| Historical comparison | CAGR | Maximum drawdown |
|---|---:|---:|
| Selected momentum configuration | 39.60% | −29.67% |
| Nifty 500 price index | 13.45% | −38.30% |

#### What changed when I replaced the historical data?

I first reproduced the archived **39.60% CAGR** and matched its daily equity curve. The exchange archive starts in January 2016, so I allowed a year of signal history and restarted both portfolios on January 10, 2017. I kept the original trading logic and cost assumptions fixed and adapted the inputs to accept exchange prices, linked security histories and dated market caps.

| Original engine, Jan 10, 2017–Nov 19, 2026 | Earlier archive | Reconstructed NSE archive |
|---|---:|---:|
| Trading sessions | 2,426 | 2,442 |
| Strategy CAGR | 39.77% | **36.88%** |
| Nifty 500 price index CAGR | 13.39% | 13.30% |
| Maximum drawdown | −29.67% | −30.19% |
| Annualized volatility | 22.33% | 21.18% |
| Longest time underwater | 635 sessions | 628 sessions |
| Ending value of ₹10 lakh | ₹2.51 crore | ₹2.09 crore |

The reconstructed run earned **2.89 percentage points less per year** and its worst drawdown deepened by **0.53 points**, using unrounded figures. Both archives span the same calendar dates, but the exchange series has 16 additional sessions. Prices, security coverage, adjustments and cap estimates changed together. The difference measures their combined effect, including the trading calendar. It cannot isolate survivorship bias.

The original engine assumes a stop observed at the close can fill at that same close. That assumption can overstate execution quality. Two holdings were flagged as stale or locked at the final session’s open. The ending NAV therefore warrants caution as an estimate of liquidation proceeds.

#### Why the separate replay earned a different return

Through November 19, the separate NSE simulator earned **26.76% CAGR** versus **36.88%** for the original engine on exchange data. The **10.12-point** gap reflects differences across implementations, including how they handle participation limits, trading interruptions and corporate actions. I have not isolated the contribution of each difference. Extending the separate replay through December 1 produced **26.43% CAGR**. That replay tests sensitivity to roster and cap inputs under its own execution assumptions.

A recent working paper by Vijaykumar (2026) compares ten momentum definitions under the same portfolio construction in India and finds substantial variation in returns and downside behavior. That is a useful reason to compare explicit signal definitions under common assumptions. It does not validate the particular configuration I selected. [Working paper](https://doi.org/10.2139/ssrn.7394980)

I selected the configuration after reviewing historical variants, so these results are subject to selection bias. The underlying archive has incomplete coverage of former listings, and the historical size screen uses a retrospective market-cap proxy. The archived backtest and the paper simulator also use different fill conventions. The backtest provides context for the configuration I chose. The forward record measures the implementation as new sessions arrive.

## Part III — Independent validation and implementation

### 17. Historical universe reconstruction and survivorship bias

The original backtest left two questions open. Would the strategy still perform when former listings could qualify? Would replacing retrospective share estimates change which companies entered the portfolio? I held the strategy design fixed within each comparison and changed one data input at a time.

#### Building a point-in-time universe from NSE trading records

The index comparison in Section 8 told me how much membership dates could matter. For the broader NSE studies, I wanted to recover securities that had traded during the backtest and later disappeared from the price archive. I rebuilt the dataset from daily NSE cash-market bhavcopies, using the legacy format through July 5, 2024 and UDiFF from July 8 onward. I normalized both formats to the same fields, checked the session dates against the exchange reports, and kept a checksum manifest so I could audit and reproduce the build. The historical universe starts from the securities observed in each session’s trading records. I kept today’s roster as a reference and treated historical index membership as a separate input. [NSE daily reports](https://www.nseindia.com/all-reports)

I linked symbol and series changes using dated security records and ISINs where the evidence supported continuity. For liquidity, I used the exchange’s reported rupee turnover and calculated daily VWAP by dividing traded value by shares traded. I kept raw prices for execution modeling and built price-only signal histories by applying confirmed splits, bonuses, and consolidations from their effective dates. More complex actions, including rights issues, mergers, and demergers, were flagged for review. The Nifty 500 price index has a close for every confirmed session in the build.

For historical market cap, I used the NSE’s same-session published value where available. I otherwise multiplied the raw close by the issued share count from that day’s security master or the latest usable filing. Dated BSE filings helped fill gaps for verified cross-listed issuers. A filing entered the dataset only after its recorded release date, with revisions subject to their own availability dates. I rejected stale counts and counts that crossed unresolved corporate actions, adjusted for confirmed intervening splits and bonuses, and left market cap blank where the evidence was insufficient. This avoids projecting today’s share count backwards and leaves a record of which source and availability date supported each estimate. [NSE shareholding filings](https://www.nseindia.com/companies-listing/corporate-filings-shareholding-pattern)

| Coverage check | Result |
|---|---:|
| Archive window | Jan 1, 2016–Dec 1, 2026 |
| Confirmed sessions | 2,702 |
| Daily security rows | 5,624,057 |
| ISINs matched to subsequent delistings | 195 |
| Rows with usable market cap | 92.3% overall, 88.2% in 2016–2023 |
| January 2016 cap coverage among each session’s 200 most-traded mainboard issuer stocks | 18.5% |

I also compared estimated market caps with archived NSE cap snapshots on matching securities. That checks agreement where both values exist. The coverage audit shows how much is missing and is especially important at the start of the sample. A bhavcopy can omit a listed security on a day it did not trade, and the last observed close cannot establish the proceeds of an exit after suspension or delisting. Dabi and Dabi (2026) describe an ingestion workflow using both NSE bhavcopy formats and show how those files can support research on liquidity-ranked universes. [Working paper](https://doi.org/10.2139/ssrn.6850938)

#### Testing the strategy on the exchange archive

The earlier index study showed how severely a current-constituent shortcut could distort an index backtest. I ran a separate test to see how much that problem mattered for the broader NSE strategy. Both runs used the same exchange price history, multifactor signal, portfolio rules, and execution assumptions. One restricted candidates to the current roster throughout. The other drew candidates from the securities observed trading at each historical signal date. The liquidity cutoff, breadth measure, and ranks were recalculated within each eligible universe.

| Method | Matched NSE replay |
|---|---|
| Evaluation window | Jan 10, 2017–Dec 1, 2026, 2,449 sessions after signal warm-up |
| Universe | Traded NSE mainboard equities, with the current roster restriction applied to one arm |
| Portfolio | Same long-only multifactor portfolio construction in both arms |
| Execution | ₹10 lakh starting capital, next-session opening prices, 10 bps per side, and an order-size cap tied to lagged traded value |
| Benchmark | NSE Nifty 500 price index. Equity prices reflect confirmed splits and bonuses. The portfolio receives no dividend cash credit. |

| Screen | Current roster CAGR | Dated roster CAGR | Current roster max drawdown | Dated roster max drawdown | Dated roster excess Sharpe |
|---|---:|---:|---:|---:|---:|
| Size ceiling and within-size liquidity screen | 26.27% | **26.43%** | −32.60% | **−32.24%** | 0.88 |
| Same liquidity percentile with no size ceiling | 26.79% | 22.32% | −42.38% | −41.90% | 0.70 |
| Nifty 500 price index | 13.50% | 13.50% | −38.30% | −38.30% | 0.59 |

For the size-and-liquidity screen, the **+0.16 percentage-point** CAGR difference had a paired 95% interval of **[−5.28, +5.52] points** using 20-session blocks. For the uncapped screen, the gap was **−4.46 points**, with an interval of **[−10.79, +1.22] points**. The two comparisons show how the effect of changing the roster can depend on the screen. Doubling modeled costs to 20 bps per side brought the size-and-liquidity runs to **23.47%** and **23.46%** CAGR, respectively. The dated version traded **20.55× NAV annually** on a gross basis at the original cost assumption, so even small changes in execution cost mattered.

The first replay exposed a problem of its own. After some splits, the exchange switched ISINs and the simulator carried the old holdings at stale prices even though the companies were still trading. I checked the transitions against exchange records, linked continuing securities, and accounted for verified share entitlements in selected mergers. A separate stress check marked positions at zero while they had gone at least 20 sessions without a trade. That left the dated size-and-liquidity CAGR at **26.43%** and deepened its maximum drawdown to **−33.02%**. This tests sensitivity to stale marks. Actual recovery after an unresolved suspension or delisting can still differ.

The observed roster effect varied across screens. Both arms used the same dated cap data, so I ran a separate audit to isolate the effect of the earlier cap proxy.

#### Auditing the earlier market-cap proxy

I reconstructed the old proxy from the archived adjusted close and the retrospective share estimate referenced by the original experiment. That share count was then applied backwards, so later issuance, buybacks, and restructurings could affect historical estimates. I matched the proxy to dated NSE caps by security and session. The comparison covered mainboard equities with enough trading history to compute the liquidity screen. The old proxy covered **80.38%** of those stock-dates and the dated source covered **97.62%**. On the **3.44 million** stock-dates covered by both, the median absolute relative error was **0.24%**, with a **34.55%** error at the 90th percentile.

The two sources gave the same cap-screen decision on **99.21%** of matched stock-dates. Agreement fell to **92.33%** within 25% of the cutoff, where errors are more likely to change eligibility. Among observations in that band that passed under dated caps, the old proxy excluded **10.79%**. I also checked the subset where the exchange published capitalization directly. Agreement near the cutoff was **95.59%** in that subset, which begins in February 2024.

I then replayed the strategy on the same dated trading universe from **Jan 10, 2017 to Nov 19, 2026**, holding prices, signal rules, rebalancing, fill conventions, and costs fixed. The first pair used each source's original coverage. The second recomputed eligibility and liquidity using only the stock-dates covered by both sources.

| Cap coverage | Old proxy CAGR | Dated cap CAGR | Old proxy max drawdown | Dated cap max drawdown | Median held-name overlap |
|---|---:|---:|---:|---:|---:|
| Original coverage per source | 22.49% | 26.76% | −39.37% | −32.24% | 50.00% |
| Stock-dates covered by both | 21.59% | 25.36% | −39.37% | −36.30% | 71.43% |

Held-name overlap is the intersection divided by the union on days when either run held stocks. The Nifty 500 price index returned **13.37% annualized** on the same window. The old proxy trailed dated caps by **4.26 points** with original coverage and **3.77 points** with common coverage. The paired 95% intervals using 20-session blocks were **[−13.11, +3.83]** and **[−10.30, +2.19]** points, respectively. Both include zero.

The old proxy was a reasonable first approximation for many covered names. I chose dated caps for future historical experiments because they cover more of the trading universe, avoid backcasting later share counts, and lead to materially different portfolio choices. The earlier **39.60%** backtest in Section 16 used different data, dates, and execution assumptions, so the difference from that archived result cannot be assigned to the cap proxy alone.

#### Testing a fallback for gaps in dated market caps

The cap audit raised a narrower question. If no cap was available on a signal date, could an earlier dated observation provide a useful estimate? I kept every available dated cap. For gaps, I took the last usable cap for the same security and scaled it by the change in the split-adjusted closing price. That carries forward the earlier share count in a common price basis. The estimate expired after a fixed number of trading sessions or when the underlying share information became too old. An unresolved corporate action stopped the carry until a new dated observation was available. Any remaining gaps stayed missing.

The 63-session fallback raised coverage from **97.63% to 98.25%** among stock-dates with enough trading history for the liquidity screen, recovering **27,044** observations. Coverage in 2018 rose from **93.09% to 96.29%**. Extending the window to 126 sessions raised overall coverage only to **98.28%**. I withheld blocks of known caps to test how the fallback behaved with only earlier observations. On the recovered caps originally published by NSE, the fallback reproduced the size-screen decision **99.997%** of the time in that test. In actual gaps, I could check **50** filled observations against separate dated exchange snapshots. **49** agreed on eligibility. This smaller check matters because deliberately hidden caps often come from periods with an unchanged share count.

I ran the same dated-universe backtest from **Jan 10, 2017 to Dec 1, 2026**, varying only whether the fallback could supply a missing cap. I also tested whether withholding fallback estimates near the cutoff improved the result.

| Cap input | CAGR | Maximum drawdown | Excess Sharpe |
|---|---:|---:|---:|
| Dated baseline | **26.43%** | **−32.24%** | **0.88** |
| 21-session fallback | 25.31% | −34.95% | 0.83 |
| 63-session fallback | 23.57% | −37.98% | 0.76 |
| 63-session fallback with a buffer around the cutoff | 23.74% | −37.98% | 0.77 |

The **−2.86 percentage-point** CAGR difference for the 63-session fallback had a paired 95% interval of **[−6.48, +0.57] points**. The test shows why I treat more complete coverage and stronger strategy performance as separate claims. The fallback can recover plausible caps, but even a few additional names can move the liquidity cutoff and change which stocks enter a concentrated portfolio. I use the dated baseline for headline results and retain the hybrid as a sensitivity check for missing data.

### 18. Automated execution simulation and forward validation

[Interactive performance chart](https://aryan-choudhari.github.io/india-momentum-paper-performance/) · [Verified daily history](https://github.com/Aryan-Choudhari/india-momentum-paper-performance/blob/main/history.csv)

[![Forward paper portfolio and Nifty 500 price index since November 30](https://raw.githubusercontent.com/Aryan-Choudhari/india-momentum-paper-performance/main/performance.svg)](https://aryan-choudhari.github.io/india-momentum-paper-performance/)

The chart rebases both series to 100 at the reconciled November 30, 2026 close. It updates when verified valuations become available. Each point reflects simulated cash plus the closing value of holdings. I track the paper account separately from any actual trades.

After the internship I built a workflow that records signals and simulates execution at the following session’s NSE volume-weighted average price (VWAP), with 10 basis points of slippage per side. Cash and available prices constrain fills. Brokerage, taxes, dividend cash and adjustments to held shares for corporate actions are excluded.

#### Reconciling the pilot

An early filter omitted valid trades in three securities. I checked the exchange records, corrected the filter and reconciled the ledger. The **November 26, 2026** signal generated simulated fills on November 27. Starting from ₹100,000, the corrected account closed at **₹99,627.41** (−0.37%). Modeled slippage added ₹99.04 to the raw VWAP cost. The same quantities priced at the open with a separate 20 bps cost assumption would have cost ₹98,264.53, compared with ₹99,136.90 in the simulation. That ₹872 difference illustrates how the fill convention can affect a single session. It cannot establish market impact at scale.

#### Changes to the paper protocol

The pilot’s execution rules changed on November 29. The [paper protocol](paper-protocol.json) and [dated fingerprint](https://gist.github.com/Aryan-Choudhari/06878ce04af0cc3d1eb2dda0a6346699) identify the November 30 implementation. Beginning with the December 4 workflow, sizing incorporated gains and losses using the latest available marked NAV. The published series spans that change. I treat it as a continuous account history with multiple implementation versions.

### 19. Conclusion

I delivered a working strategy to the firm and subsequently built an independent system that now generates daily signals and tracks simulated execution. The original engine earned 36.88% CAGR on reconstructed data. The separate roster replay also outperformed the benchmark when former listings could qualify. In that replay, the portfolio also had a shallower maximum drawdown than the index, although its annualized volatility was higher.

The data audit changed how I will evaluate future ideas. The original cap proxy often classified a company correctly when both sources had data, yet missing observations changed the holdings materially. I now use dated capitalization as the research baseline and measure what happens when gaps are filled. The outstanding question is whether I can shorten difficult recovery periods without giving up too much return after costs.

### 20. Research extensions and remaining limitations

I will extend the exchange archive and investigate gaps in early filings and former listings. The roster replay, cap audit, and fallback test in Section 17 establish the data baseline for the next experiments. I plan to use exchange-based trading records and dated caps, report coverage by period and size group, and use the bounded fallback to check how remaining cap gaps affect the results. I’ll investigate unresolved corporate actions when they affect eligibility or holdings.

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
