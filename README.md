# When "$1" Isn't One: Stablecoin Discounts and Market Fragmentation

Code, data and figures behind our paper on the March 2023 USDC de-peg. We are Team Bayes on the River (Columbia University, Mathematics of Finance): Nigel Li (captain) and William Yizhen Qiu. The paper was selected as one of six winners of the 2026 IAQF Academic Affiliate Membership Student Competition.

Everything here is meant to reproduce the numbers and figures in the paper, and nothing else.

## What we found

During the de-peg, BTC quoted in USDC traded far from BTC quoted in USD, and the gap took much longer to close.

- The BTC/USDC versus BTC/USD gap peaked above 1,300 bps. Before the event its median was close to zero.
- USDC traded at a median discount of about 300 bps during the crisis, on both Binance.US and Kraken. The two venues moved together (correlation about 0.91), so this was a market-wide shock and not one exchange's problem.
- Most of the gap is the stablecoin discount itself, but a residual remains after we adjust for it. That residual is the part that venue and quote-book fragmentation explains.
- Price impact (Kyle's lambda) in BTC/USDC rose by roughly 64 times and Amihud illiquidity by roughly 4.4 times, and quoted spreads roughly doubled.
- The half-life of the gap went from 3.2 minutes before the crisis to 602.7 minutes (about ten hours) during it. A three-minute dislocation is noise. A ten-hour one is an inventory and funding problem.
- Over half the minutes in the crisis cleared a 10 bps round-trip cost hurdle, but only 17% cleared a 71 bps hurdle, and those were the minutes when trading was hardest.

## How we measure it

For a stablecoin quote currency q, the wedge between BTC/q and BTC/USD is

$$
b_t^{(q)} = \ln P_t^{\mathrm{BTC}/q} - \ln P_t^{\mathrm{BTC}/\mathrm{USD}} - \ln S_t^{q/\mathrm{USD}} .
$$

If the stablecoin is worth a dollar and arbitrage works, this is zero. We split the raw gap into a stablecoin FX leg and a residual market-structure leg, then fit a regime-specific AR(1) to the wedge and convert it to an Ornstein-Uhlenbeck half-life:

$$
b_{t+1} = \alpha + \phi\, b_t + \varepsilon_{t+1}, \qquad t_{1/2} = \frac{\ln 2}{-\ln \phi / \Delta t}, \quad \Delta t = 1\ \text{minute}.
$$

Liquidity is measured with Kyle's lambda, Amihud illiquidity, a high-low spread proxy and a volume-based depth proxy. We call a deviation tradable only when $|b_t|$ exceeds the round-trip cost.

Sample: March 1 to 21, 2023, one-minute bars (30,240 observations). Four fixed regimes: pre-crisis (Mar 1 to 9), crisis (Mar 10 to 12), recovery (Mar 13 to 15), post-crisis (Mar 16 to 21).

## Repository layout

```
paper/          The paper, the CIP addendum, the IAQF winners notice and the competition prompt
presentation/   Slides from the IAQF Winners Panel (January 2027)
pipeline/       Data collection
analysis/       Scripts that build the paper's tables
notebooks/      Notebooks that build the paper's figures, numbered in reading order
data/           The analysis panels used in the paper (parquet)
figures/        Output figures, one folder per notebook
results/        Output tables (csv)
```

## Reproducing the results

Install the dependencies:

```bash
pip install pandas numpy scipy matplotlib seaborn statsmodels pyarrow requests jupyter
```

The panels in `data/` are the ones we used, so you can skip straight to the analysis. To rebuild them:

```bash
python pipeline/generate_data.py --skip-l2   # price panels, about 5 minutes
python pipeline/generate_data.py             # adds the tick-level liquidity data, about 20 GB and an hour or more
python pipeline/fetch_cross_exchange.py      # Kraken and Bybit panels
```

Then run the tables and notebooks:

```bash
python analysis/compute_table_vii.py         # stablecoin discounts by regime and venue
python analysis/compute_table_x.py           # spread, depth and volatility by regime
python analysis/compute_sensitivity_table.py # GENIUS Act half-life sensitivity
```

| Notebook | What it produces | Needs |
|---|---|---|
| `01_master_analysis.ipynb` | Price and wedge overview, de-peg dynamics, price impact, regressions | price panels and tick-level liquidity data |
| `02_basis_risk.ipynb` | Variance decomposition of the wedge, moments, tail exceedance | price panels and tick-level liquidity data |
| `03_ou_mean_reversion.ipynb` | AR(1) and OU half-lives by regime, impulse responses | downloads Binance.US data itself |
| `04_arbitrage_simulation.ipynb` | Basis against cost hurdles, profitability, cumulative PnL | price panels and tick-level liquidity data |
| `05_cross_exchange_kraken.ipynb` | Kraken wedge and stablecoin deviations | `data/cross_exchange/kraken_*` |
| `06_cross_exchange_bybit.ipynb` | Bybit crisis window and lead-lag | `data/cross_exchange/bybit_*` |

Run notebooks from inside `notebooks/`. The tick-level liquidity files (`l2_*.parquet`) are too large to host, so notebooks 01, 02 and 04 need the full `generate_data.py` run.

## Where each result lives

| Paper item | Source |
|---|---|
| Price and wedge overview, de-peg, price impact, regressions | `notebooks/01_master_analysis.ipynb`, `figures/master/` |
| Variance shares and tail exceedance | `notebooks/02_basis_risk.ipynb`, `figures/br/` |
| Half-lives and impulse responses | `notebooks/03_ou_mean_reversion.ipynb`, `figures/ou/` |
| Cost hurdles and arbitrage PnL | `notebooks/04_arbitrage_simulation.ipynb`, `figures/arb/` |
| Cross-exchange evidence | notebooks 05 and 06, `figures/kraken/`, `figures/bybit/` |
| Spread, depth and volatility table | `analysis/compute_table_x.py`, `results/`, `figures/lop/` |
| GENIUS Act sensitivity | `analysis/compute_sensitivity_table.py`, `results/`, `figures/lop/` |
| Stablecoin discounts by venue (Table VII) | `analysis/compute_table_vii.py` (prints to the terminal) |

## Data sources

Binance.US and Coinbase for one-minute OHLCV, the Binance public archive (data.binance.vision) for tick-level trades, Kraken's REST API and Bybit's public spot archive for the cross-exchange checks. All are free and public.

## Addendum

The CIP addendum links stablecoin premia to the cross-currency basis. It builds a synthetic USD/stablecoin forward from perpetual swap prices and compares the USDT and USDC basis across regimes. USDC is more sought after in stress and USDT during rallies, and the two have been converging. See `paper/CIP_Addendum.pdf`.

## Citation

Li, N. and Qiu, W. Y. (2026). *When "$1" Isn't One: Stablecoin Discounts and Market Fragmentation.* IAQF Academic Affiliate Membership Student Competition, Team Bayes on the River.
