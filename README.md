# When "$1" Isn't One: Stablecoin Discounts and Market Fragmentation

**Team Bayes on the River**, Columbia University Mathematics of Finance. Nigel Li (captain), William Yizhen Qiu.
One of six winning papers in the 2026 IAQF Academic Affiliate Membership Student Competition.

Full paper: [`paper/Columbia_Bayes_on_the_River.pdf`](paper/Columbia_Bayes_on_the_River.pdf) · Addendum: [`paper/CIP_Addendum.pdf`](paper/CIP_Addendum.pdf) · Slides: [`presentation/Winners_Panel_Slides.pdf`](presentation/Winners_Panel_Slides.pdf)

This README is a short version of the study with the main figures inline. Every number and figure below can be regenerated from the code in this repository.

---

## Abstract

Crypto spot markets quote BTC against USD, USDT and USDC, and treat the two stablecoins as one dollar. When USDC lost its peg in March 2023, that assumption failed in real time. We use the de-peg as a natural experiment on unit-of-account risk. On one-minute data from Binance.US, Coinbase, Kraken and Bybit, we measure how far BTC/USDC drifted from BTC/USD, how much of the gap the stablecoin discount explains, how fast the gap closed, and whether arbitrageurs could trade it. The raw gap peaked above 1,300 bps. The stablecoin discount accounts for most of it, but a residual of venue and quote-book fragmentation remains. Price impact in BTC/USDC rose by about 64 times and illiquidity by about 4.4 times. The half-life of the gap rose from 3.2 minutes before the event to 602.7 minutes during it, so the largest dislocations were also the ones that were slowest and costliest to trade.

## 1. Motivation and research questions

Dollar-pegged stablecoins serve as quote currency, collateral and settlement asset across crypto markets. If a stablecoin is trusted, BTC/USD, BTC/USDT and BTC/USDC are three views of one price and arbitrage keeps them together. If its redemption value is in doubt, the quote currency itself becomes a risky asset, and the same bitcoin can sell for different effective dollar prices in different books.

We ask five questions.

1. How large did law-of-one-price (LOP) deviations across USD, USDT and USDC quotes become?
2. How much of the deviation is the stablecoin's own discount, and how much is market structure?
3. How did spreads, depth, price impact and volatility differ by quote currency during the crisis?
4. How fast did deviations close, and when did arbitrage stop paying after costs?
5. What does this imply for stablecoin regulation such as the GENIUS Act?

## 2. Data and design

| Item | Detail |
|---|---|
| Sample | March 1 to 21, 2023, one-minute bars, 30,240 observations |
| Prices | Binance.US and Coinbase OHLCV for BTC/USD, BTC/USDT, BTC/USDC, plus USDC/USD and USDT/USD |
| Liquidity | Binance public trade archive, aggregated to one minute (Kyle's lambda, Amihud, spread and depth proxies) |
| Validation | Kraken and Bybit trades aggregated to one minute |
| Regimes | Pre-crisis (Mar 1 to 9), crisis (Mar 10 to 12), recovery (Mar 13 to 15), post-crisis (Mar 16 to 21) |

The regime windows are fixed in advance and applied to every dataset. Data collection lives in [`pipeline/`](pipeline/).

## 3. Method

**The wedge.** For a stablecoin quote currency q, the log wedge between BTC/q and BTC/USD, net of the stablecoin's own dollar rate, is

$$
b_t^{(q)} = \ln P_t^{\mathrm{BTC}/q} - \ln P_t^{\mathrm{BTC}/\mathrm{USD}} - \ln S_t^{q/\mathrm{USD}} .
$$

The raw BTC/q versus BTC/USD gap splits into a stablecoin FX leg and a residual market-structure leg. We test the wedge for stationarity (ADF, Engle-Granger) and attribute its variance to the two legs by regime.

**Persistence.** Within each regime we fit an AR(1) and convert it to an Ornstein-Uhlenbeck half-life:

$$
b_{t+1} = \alpha + \phi\, b_t + \varepsilon_{t+1}, \qquad t_{1/2} = \frac{\ln 2}{-\ln\phi \,/\, \Delta t}, \quad \Delta t = 1\ \text{minute}.
$$

**Liquidity.** Kyle's lambda $\lambda_t = |\Delta p_t| / (|q_t| + \epsilon)$ for price impact, Amihud illiquidity $|r_t| / \mathrm{Volume}_t$, a high-low spread proxy and a volume-over-spread depth proxy.

**Tradability.** A deviation counts as actionable when $|b_t|$ exceeds the round-trip cost hurdle (fees, slippage, execution frictions). We report hit rates at 10, 26 and 71 bps.

## 4. Results

Figures 1 to 9 carry the paper's numbering and captions. Figures labelled S1 to S5 are supporting outputs from the notebooks that the paper reports as tables or in prose.

### 4.1 The wedge opened and USDC carried it

BTC/USDC traded far from BTC/USD during the crisis while the pre-crisis median sat near zero. The raw gap peaked above 1,300 bps.

<img src="figures/master/master_fig1_price_lop_overview.png" alt="Price and LOP overview" width="100%">

*Figure 1. Price and LOP overview.*

USDC fell to roughly 0.90 dollars in hourly data, with a single one-minute print as low as 0.62, and its median crisis discount was about 300 bps on both Binance.US and Kraken. USDT traded at a premium over the same days rather than at a discount.

<img src="figures/master/master_fig3_stablecoin_depeg.png" alt="Stablecoin FX deviations, volume shares and LOP decomposition" width="100%">

*Figure 5. Stablecoin FX deviations, volume shares, and LOP decomposition (Binance.US; Mar 1 to 21, 2023). Panels: (A) USDC/USD in crisis window; (B) log FX deviations from parity for USDC and USDT; (C) BTC volume share by quote currency; (D) LOP decomposition for the USDC wedge into the FX leg and the residual basis.*

### 4.2 Most of the gap is the stablecoin, but a residual remains

The two legs of the basis are almost perfectly negatively correlated (about -0.997 in the crisis), and their interaction accounts for about 49.9% of total basis variance. After removing the FX leg, a residual wedge persists. We attribute it to venue and quote-book segmentation.

<img src="figures/br/br_fig1_basis_timeseries.png" alt="Basis risk decomposition, BTC/USDT vs BTC/USD" width="100%">

*Figure 3. Basis risk decomposition, BTC/USDT vs BTC/USD (Binance.US, 1-min). Panel A is the cross-venue leg x, panel B the stablecoin FX leg y, panel C the residual basis b = x - y.*

<img src="figures/br/br_fig2_variance_shares.png" alt="Variance attribution of basis by regime" width="100%">

*Figure 2. Variance attribution of basis by regime.*

<img src="figures/master/master_fig9_crisis_deep_dive.png" alt="Crisis window deep dive" width="100%">

*Figure S1. March 10 to 13 in detail. The wedge, implied liquidity stress and order-flow imbalance move together.*

### 4.3 Liquidity deteriorated where the wedge was largest

Price impact in BTC/USDC rose by about 64 times and Amihud illiquidity by about 4.4 times. The spread proxy roughly doubled, from 3.67 to 7.51 bps in BTC/USDT and from 4.62 to 9.31 bps in BTC/USD.

<img src="figures/master/master_fig6_kyle_lambda.png" alt="Kyle's lambda by pair and regime" width="100%">

*Figure 7. Kyle's lambda (price impact) by pair and regime.*

<img src="figures/lop/fig_x_spread_depth_vol.png" alt="Spread, depth and volatility by regime" width="100%">

*Figure S2. Spread, depth and realized volatility by quote currency and regime (paper Table X). BTC/USDC is omitted from panel A because the spread proxy is not available for that pair.*

Regressing the wedge on liquidity and volatility keeps the regime indicators economically large, which supports reading the stress regime itself as a driver.

<img src="figures/master/master_fig11_regression_coefs.png" alt="Regression coefficients for LOP drivers" width="100%">

*Figure S3. Regression coefficients for the drivers of the wedge.*

### 4.4 Deviations became slow, and slow is expensive

The AR(1) persistence parameter moves toward one in the crisis. The implied half-life is 3.2 minutes before the crisis, 602.7 minutes during it (about ten hours), 37.7 minutes in the recovery and 18.7 minutes afterwards. A three-minute half-life is a pricing blip. A ten-hour one is an inventory, funding and drawdown problem.

<img src="figures/ou/ou_fig2_impulse_response.png" alt="OU impulse response by regime" width="100%">

*Figure 4. OU impulse response to a 1-sigma shock by regime.*

### 4.5 Arbitrage was least available when the wedge was largest

In the crisis, 52.8% of minutes cleared a 10 bps cost hurdle and 49.7% cleared 26 bps, but only 16.9% cleared 71 bps. The deviations that looked most attractive coincided with the widest spreads and slowest convergence.

<img src="figures/arb/arb_fig3_cost_hurdle.png" alt="Cost hurdle exceedance" width="100%">

*Figure S4. Share of minutes in which the wedge exceeds each round-trip cost hurdle (paper Table V).*

### 4.6 The stress was not one exchange

Kraken shows the same USDC discount as Binance.US, and cross-venue USDC deviations correlate at about 0.91 in the crisis. Bybit data show the offshore market reflecting the same shock.

<img src="figures/kraken/kraken_fig2_stablecoin_fx.png" alt="Stablecoin FX deviations across venues" width="100%">

*Figure 6. Stablecoin FX deviations across venues, Binance.US vs Kraken, March 2023.*

<img src="figures/bybit/bybit_fig3_lead_lag.png" alt="Bybit lead-lag" width="100%">

*Figure S5. Lead-lag evidence from Bybit.*

### 4.7 Policy reading

If redemption credibility shortens half-lives, as stronger reserve and disclosure rules aim to do, expected holding time and tail exceedance fall with it. We vary the half-life in a GENIUS Act sensitivity exercise.

<img src="figures/lop/fig_r1_genius_sensitivity.png" alt="GENIUS Act sensitivity" width="100%">

*Figures 8 and 9. Sensitivity of arbitrage metrics to a hypothetical half-life reduction (expected holding time; hit rate for |deviation| > 20 bps; MAE P99), and the sensitivity table of assumptions into OU speed and other arbitrage metrics.*

## 5. Addendum: stablecoin cross-currency basis

The CIP addendum links stablecoin premia to the cross-currency basis. It builds a synthetic USD/stablecoin forward from perpetual swap prices, $\mathrm{Basis}_t = F_t/S_t - 1$, and compares USDT and USDC across regimes. USDC is more sought after in stress and USDT in rallies, and the two have been converging. See [`paper/CIP_Addendum.pdf`](paper/CIP_Addendum.pdf).

## 6. Problems and limitations

- **Proxies, not order books.** Spreads and depth come from high-low ranges and trade volume, not quoted depth. They track stress well but understate true quoted spreads.
- **Short USDC liquidity history.** Binance listed BTC/USDC on March 12, so tick-level BTC/USDC liquidity covers only March 12 to 21. The crisis onset is not covered for that pair.
- **One event.** The identification rests on a single episode with fixed regime windows. Stronger claims need other stablecoin stress events.
- **Cost hurdles are scenarios.** The 10, 26 and 71 bps hurdles bracket plausible execution costs and are not fitted to a specific desk.
- **Residual interpretation.** The residual leg is what remains after removing the stablecoin FX leg. We attribute it to fragmentation, and transfer frictions and jurisdictional segmentation cannot be separated from it with spot data alone.
- **Venue coverage.** Binance.US and Coinbase carry the core panel. Kraken and Bybit validate the stablecoin shock but do not replicate every liquidity measure.

## 7. Repository layout

```
paper/          Paper, CIP addendum, IAQF winners notice, competition prompt
presentation/   Winners Panel slides
pipeline/       Data collection
analysis/       Scripts for the paper's tables
notebooks/      Notebooks for the paper's figures, numbered in reading order
data/           Analysis panels (parquet)
figures/        Output figures, one folder per notebook
results/        Output tables (csv)
```

## 8. Reproduction

```bash
pip install pandas numpy scipy matplotlib seaborn statsmodels pyarrow requests jupyter
```

The panels in `data/` are the ones used in the paper. To rebuild them:

```bash
python pipeline/generate_data.py --skip-l2   # price panels, about 5 minutes
python pipeline/generate_data.py             # adds tick-level liquidity data, about 20 GB
python pipeline/fetch_cross_exchange.py      # Kraken and Bybit panels
```

Tables:

```bash
python analysis/compute_table_vii.py         # stablecoin discounts by regime and venue
python analysis/compute_table_x.py           # spread, depth and volatility by regime
python analysis/compute_sensitivity_table.py # GENIUS Act sensitivity
```

| Notebook | Produces | Needs |
|---|---|---|
| `01_master_analysis` | Figures 1, 5, 7, S1, S3 | price panels and tick-level liquidity data |
| `02_basis_risk` | Figures 2 and 3 | price panels and tick-level liquidity data |
| `03_ou_mean_reversion` | Figure 4 and half-lives | downloads Binance.US data itself |
| `04_arbitrage_simulation` | Figure S4 and arbitrage PnL | price panels and tick-level liquidity data |
| `05_cross_exchange_kraken` | Figure 6 | `data/cross_exchange/kraken_*` |
| `06_cross_exchange_bybit` | Figure S5 | `data/cross_exchange/bybit_*` |

Run notebooks from inside `notebooks/`, then run `python analysis/plot_figures.py` last. It redraws Figures 1 to 6, 8, 9 and S2 in a consistent style from the panels in `data/` and overwrites the notebooks' versions. The tick-level files (`l2_*.parquet`) are too large to host, so notebooks 01, 02 and 04 need the full `generate_data.py` run. Figures 7, S1, S3, S4 and S5 come from the notebooks.

## 9. Data sources

Binance.US and Coinbase (one-minute OHLCV), Binance public archive at data.binance.vision (tick trades), Kraken REST API and Bybit public spot archive (cross-venue checks). All are free and public.

## 10. Citation

Li, N. and Qiu, W. Y. (2026). *When "$1" Isn't One: Stablecoin Discounts and Market Fragmentation.* IAQF Academic Affiliate Membership Student Competition, Team Bayes on the River.
