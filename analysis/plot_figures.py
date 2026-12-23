"""
plot_figures.py
Redraws the paper figures that can be built from the panels in data/.

    python analysis/plot_figures.py

Writes (paper numbering):
  figures/master/master_fig1_price_lop_overview.png   Figure 1
  figures/br/br_fig2_variance_shares.png               Figure 2
  figures/br/br_fig1_basis_timeseries.png              Figure 3
  figures/ou/ou_fig2_impulse_response.png              Figure 4
  figures/master/master_fig3_stablecoin_depeg.png      Figure 5
  figures/kraken/kraken_fig2_stablecoin_fx.png         Figure 6
  figures/lop/fig_r1_genius_sensitivity.png            Figures 8 and 9
  figures/lop/fig_x_spread_depth_vol.png               Figure S2

Figures 7, S1, S3 and S5 need the tick-level files or the regression
outputs and come from the notebooks.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = Path(__file__).resolve().parent.parent
PARQ = ROOT / "data" / "parquet"
CROSS = ROOT / "data" / "cross_exchange"
FIG = ROOT / "figures"

NAVY, BLUE, LIGHT = "#0A2C57", "#1D6FB8", "#9CC3E6"
RED, GOLD, GREY = "#C0272D", "#C99A2E", "#6B7280"
REG = ["pre_crisis", "crisis", "recovery", "post"]
REG_NAME = {"pre_crisis": "Pre-crisis", "crisis": "Crisis",
            "recovery": "Recovery", "post": "Post-crisis"}
REG_FILL = {"pre_crisis": "#F3F6FA", "crisis": "#FBE6E6",
            "recovery": "#FFF3DC", "post": "#E9F3EA"}
REG_SPAN = {"pre_crisis": ("2023-03-01", "2023-03-10"),
            "crisis": ("2023-03-10", "2023-03-13"),
            "recovery": ("2023-03-13", "2023-03-16"),
            "post": ("2023-03-16", "2023-03-22")}

plt.rcParams.update({
    "figure.dpi": 100, "savefig.dpi": 200, "font.family": "DejaVu Sans",
    "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.labelsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#444", "axes.grid": True, "grid.color": "#E3E6EA",
    "grid.linewidth": 0.7, "axes.axisbelow": True,
    "legend.frameon": False, "legend.fontsize": 8.5,
    "xtick.color": "#333", "ytick.color": "#333",
})


def load_panel():
    p = pd.read_parquet(PARQ / "panel_1min.parquet")
    p["timestamp_utc"] = pd.to_datetime(p["timestamp_utc"], utc=True)
    p = p.set_index("timestamp_utc").sort_index()
    p["x_usdt"] = (np.log(p.mid_bnus_btcusdt) - np.log(p.mid_bnus_btcusd)) * 1e4
    p["y_usdt"] = p.log_usdt_usd_dev
    p["b_usdt"] = p.x_usdt - p.y_usdt
    p["x_usdc"] = p.lop_bnus_usdc_vs_usd
    p["fx_usdc"] = p.log_usdc_usd_dev
    p["res_usdc"] = p.x_usdc - p.fx_usdc  # b = x - y, the paper's convention
    return p


def bands(ax, labels=False, xmin=None, xmax=None):
    for r in REG:
        a, b = (pd.Timestamp(t, tz="UTC") for t in REG_SPAN[r])
        if xmin is not None:
            a, b = max(a, xmin), min(b, xmax)
        if a >= b:
            continue
        ax.axvspan(a, b, color=REG_FILL[r], lw=0, zorder=0)
        if labels:
            ax.text(a + (b - a) / 2, 1.015, REG_NAME[r], transform=ax.get_xaxis_transform(),
                    ha="center", va="bottom", fontsize=8.5, color=GREY)


def dates(ax, interval=2, fmt="%b %d"):
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=interval))
    ax.xaxis.set_major_formatter(mdates.DateFormatter(fmt))


def save(fig, rel):
    out = FIG / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", rel)


# ── Figure 1 ──────────────────────────────────────────────────────────────
def fig1(p):
    h = p.resample("1h").mean(numeric_only=True)
    z0, z1 = pd.Timestamp("2023-03-09", tz="UTC"), pd.Timestamp("2023-03-14", tz="UTC")
    fig, ax = plt.subplots(3, 1, figsize=(10, 9.2), gridspec_kw={"height_ratios": [1, 1, 1.15]})
    a = ax[0]
    bands(a, labels=True)
    a.plot(h.index, h.mid_bnus_btcusd, color=NAVY, lw=1.4, label="BTC/USD")
    a.plot(h.index, h.mid_bnus_btcusdt, color=GOLD, lw=1.0, label="BTC/USDT")
    a.plot(h.index, h.mid_bnus_btcusdc, color=RED, lw=1.0, label="BTC/USDC")
    a.set_ylabel("BTC price (USD)")
    a.set_title("A  BTC price by quote currency (hourly)", pad=22)
    a.legend(ncol=3, loc="upper left")
    a.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
    a.axvspan(z0, z1, fill=False, ec=GREY, ls="--", lw=0.8)
    a.text(z1, a.get_ylim()[0], " zoom in B ", va="bottom", ha="right", fontsize=8, color=GREY)
    a = ax[1]
    m = p.loc[z0:z1]
    a.plot(m.index, m.mid_bnus_btcusd, color=NAVY, lw=1.4, label="BTC/USD")
    a.plot(m.index, m.mid_bnus_btcusdt, color=GOLD, lw=0.9, label="BTC/USDT")
    a.plot(m.index, m.mid_bnus_btcusdc, color=RED, lw=0.9, label="BTC/USDC")
    bands(a, xmin=z0, xmax=z1)
    a.set_xlim(z0, z1)
    a.set_ylim(19000, 23500)
    a.set_ylabel("BTC price (USD)")
    a.set_title("B  Crisis window, one-minute mid-prices")
    a.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
    dates(a, 1)
    a = ax[2]
    bands(a)
    a.plot(h.index, h.x_usdc, color=RED, lw=1.5, label="BTC/USDC vs BTC/USD")
    a.plot(h.index, h.x_usdt, color=GOLD, lw=1.2, label="BTC/USDT vs BTC/USD")
    a.axhline(0, color="#333", lw=0.8)
    pk = p.x_usdc.idxmax()
    a.annotate(f"peak {p.x_usdc.max():,.0f} bps\n{pk:%b %d %H:%M} UTC", xy=(pk, h.x_usdc.max()),
               xytext=(pk + pd.Timedelta(days=2.2), h.x_usdc.max() * 0.9), fontsize=8.5,
               arrowprops=dict(arrowstyle="-", color=GREY, lw=0.8), color=RED)
    a.set_ylabel("Log deviation from BTC/USD (bps)")
    a.set_title("C  Law-of-one-price deviation (hourly mean)")
    a.legend(loc="upper right")
    for q in ax[[0, 2]]:
        dates(q, 2)
    fig.tight_layout(h_pad=1.6)
    save(fig, "master/master_fig1_price_lop_overview.png")


# ── Figure 2 ──────────────────────────────────────────────────────────────
def fig2(p):
    rows = {}
    for r, g in list(p.groupby("regime")) + [("full", p)]:
        x, y = g.x_usdt, g.y_usdt
        b = x - y
        rows[r] = (x.var() / b.var(), y.var() / b.var(), -2 * x.cov(y) / b.var())
    order = REG + ["full"]
    names = [REG_NAME.get(r, "Full sample") for r in order]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    cols = [LIGHT, RED, GOLD]
    labs = [r"$S_x$ cross-venue leg", r"$S_y$ stablecoin FX leg", r"$S_{xy}$ interaction"]
    left = np.zeros(len(order))
    for k in range(3):
        v = np.array([rows[r][k] * 100 for r in order])
        ax.barh(names, v, left=left, color=cols[k], edgecolor="white", height=0.62, label=labs[k])
        for i, (l, w) in enumerate(zip(left, v)):
            ax.text(l + w / 2, i, f"{w:.0f}%", ha="center", va="center", fontsize=9,
                    color="white" if k == 1 else "#111")
        left += v
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel(r"Share of $\mathrm{Var}(b)$ (%)")
    ax.set_title("Variance attribution of the basis by regime", pad=26)
    ax.grid(axis="y", visible=False)
    ax.legend(ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0))
    fig.tight_layout()
    save(fig, "br/br_fig2_variance_shares.png")


# ── Figure 3 ──────────────────────────────────────────────────────────────
def fig3(p):
    h = p.resample("30min").mean(numeric_only=True)
    fig, ax = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    spec = [("x_usdt", BLUE, r"A  Cross-venue leg  $x_t=\ln$ BTC/USDT $-\ln$ BTC/USD"),
            ("y_usdt", RED, r"B  Stablecoin FX leg  $y_t=\ln$ USDT/USD"),
            ("b_usdt", NAVY, r"C  Residual basis  $b_t=x_t-y_t$")]
    for a, (c, col, t) in zip(ax, spec):
        bands(a, labels=(c == "x_usdt"))
        a.plot(h.index, h[c], color=col, lw=1.1)
        a.axhline(0, color="#333", lw=0.8)
        a.set_ylabel("bps")
        a.set_title(t, pad=20 if c == "x_usdt" else 6)
    ax[2].fill_between(h.index, h.b_usdt, 0, where=h.b_usdt < 0, color=RED, alpha=0.25, lw=0)
    dates(ax[2], 2)
    fig.suptitle("Basis risk decomposition, BTC/USDT vs BTC/USD (Binance.US, 30-minute means)",
                 x=0.01, ha="left", fontsize=11.5, fontweight="bold", y=1.0)
    fig.tight_layout()
    save(fig, "br/br_fig1_basis_timeseries.png")


# ── Figure 4 ──────────────────────────────────────────────────────────────
def fig4(p):
    t = np.arange(0, 241)
    cols = {"pre_crisis": BLUE, "crisis": RED, "recovery": GOLD, "post": "#3C8D5A"}
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
    res = {}
    for r in REG:
        b = (p.loc[p.regime == r, "lop_bnus_usdt_vs_usd"] - p.loc[p.regime == r, "log_usdt_usd_dev"]).dropna()
        phi = np.polyfit(b.values[:-1], b.values[1:], 1)[0]
        sig = (b.values[1:] - np.polyval(np.polyfit(b.values[:-1], b.values[1:], 1), b.values[:-1])).std()
        res[r] = (phi, sig, np.log(2) / -np.log(phi))
    for r in REG:
        phi, sig, hl = res[r]
        for a in ax:
            a.plot(t, sig * phi ** t, color=cols[r], lw=2,
                   label=f"{REG_NAME[r]}  (half-life {hl:,.1f} min)")
    ax[0].set_title("A  First 4 hours")
    ax[0].set_xlabel("Minutes after a one-sigma shock")
    ax[0].set_ylabel("Response of the basis (bps)")
    ax[0].legend(loc="upper right")
    z = np.arange(0, 61)
    ax[1].cla()
    for r in REG:
        phi, sig, hl = res[r]
        ax[1].plot(z, sig * phi ** z, color=cols[r], lw=2)
    ax[1].set_title("B  First hour")
    ax[1].set_xlabel("Minutes after a one-sigma shock")
    fig.suptitle("OU impulse response to a one-sigma shock, by regime", x=0.01, ha="left",
                 fontsize=11.5, fontweight="bold")
    fig.tight_layout()
    save(fig, "ou/ou_fig2_impulse_response.png")


# ── Figure 5 ──────────────────────────────────────────────────────────────
def fig5(p):
    z0, z1 = pd.Timestamp("2023-03-09", tz="UTC"), pd.Timestamp("2023-03-16", tz="UTC")
    h = p.resample("1h").mean(numeric_only=True)
    fig, ax = plt.subplots(2, 2, figsize=(11.5, 7.6))
    a = ax[0, 0]
    m = p.loc[z0:z1]
    bands(a, xmin=z0, xmax=z1)
    a.plot(m.index, m.mid_bnus_usdcusd.rolling(5, min_periods=1).median(), color=RED, lw=1)
    a.axhline(1, color="#333", lw=0.8, ls="--")
    lo = m.mid_bnus_usdcusd.min()
    a.text(z1, 0.865, f"single one-minute low: {lo:.2f} (below axis)", ha="right", fontsize=8.5, color=RED)
    a.set_ylim(0.86, 1.01)
    a.set_xlim(z0, z1)
    a.set_title("A  USDC/USD, crisis window")
    a.set_ylabel("USDC / USD")
    dates(a, 1)
    a = ax[0, 1]
    bands(a)
    a.plot(h.index, h.log_usdc_usd_dev, color=RED, lw=1.3, label="USDC")
    a.plot(h.index, h.log_usdt_usd_dev, color=GOLD, lw=1.3, label="USDT")
    a.axhline(0, color="#333", lw=0.8)
    a.set_title("B  Deviation from parity (hourly)")
    a.set_ylabel("bps")
    a.legend(loc="lower right")
    dates(a, 4)
    a = ax[1, 0]
    d = p[["vol_share_usd_bnus", "vol_share_usdt_bnus", "vol_share_usdc_bnus", "vol_share_busd_bnus"]]
    d = d.resample("1D").mean() * 100
    w = 0.8
    bot = np.zeros(len(d))
    for c, col, lab in [("vol_share_usd_bnus", NAVY, "USD"), ("vol_share_usdt_bnus", GOLD, "USDT"),
                        ("vol_share_usdc_bnus", RED, "USDC"), ("vol_share_busd_bnus", "#9AA3AE", "BUSD")]:
        a.bar(d.index, d[c], bottom=bot, width=w, color=col, label=lab, edgecolor="white", lw=0.4)
        bot += d[c].values
    a.set_ylim(0, 100)
    a.set_title("C  BTC volume share by quote currency (daily)")
    a.set_ylabel("%")
    a.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.5, -0.24))
    dates(a, 4)
    a.grid(axis="x", visible=False)
    a = ax[1, 1]
    hh = p.loc[z0:z1].resample("1h").mean(numeric_only=True)
    bands(a, xmin=z0, xmax=z1)
    a.plot(hh.index, hh.x_usdc, color=NAVY, lw=1.6, label=r"Raw gap $x_t$ (BTC/USDC vs BTC/USD)")
    a.plot(hh.index, hh.fx_usdc, color=GOLD, lw=1.3, label=r"Stablecoin FX leg $y_t$")
    a.plot(hh.index, hh.res_usdc, color=RED, lw=1.3, label=r"Residual basis $b_t=x_t-y_t$")
    a.axhline(0, color="#333", lw=0.8)
    a.set_xlim(z0, z1)
    a.set_title("D  LOP decomposition for the USDC wedge")
    a.set_ylabel("bps")
    a.legend(loc="upper right")
    dates(a, 1)
    fig.tight_layout(h_pad=2.4, w_pad=2)
    save(fig, "master/master_fig3_stablecoin_depeg.png")


# ── Figure 6 ──────────────────────────────────────────────────────────────
def fig6(p):
    z0, z1 = pd.Timestamp("2023-03-09", tz="UTC"), pd.Timestamp("2023-03-16", tz="UTC")
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.4), sharey=False)
    for a, (pair, name) in zip(ax, [("usdc", "USDC"), ("usdt", "USDT")]):
        k = pd.read_parquet(CROSS / f"kraken_{pair}usd_1min.parquet")["close"]
        k.index = pd.to_datetime(k.index, utc=True)
        kb = np.log(k.resample("1h").median()) * 1e4
        bb = p[f"log_{pair}_usd_dev"].resample("1h").mean()
        bands(a, xmin=z0, xmax=z1)
        a.plot(bb.index, bb, color=NAVY, lw=1.6, label="Binance.US")
        a.plot(kb.index, kb, color=GOLD, lw=1.4, label="Kraken")
        a.axhline(0, color="#333", lw=0.8)
        a.set_xlim(z0, z1)
        a.set_title(f"{name}/USD deviation from parity (hourly)")
        a.set_ylabel("bps")
        a.legend(loc="lower right" if pair == "usdc" else "upper right")
        dates(a, 1)
    fig.suptitle("Stablecoin FX deviations across venues, Binance.US vs Kraken, March 2023",
                 x=0.01, ha="left", fontsize=11.5, fontweight="bold")
    fig.tight_layout()
    save(fig, "kraken/kraken_fig2_stablecoin_fx.png")


# ── Figures 8 and 9 ───────────────────────────────────────────────────────
def fig89():
    d = pd.read_csv(ROOT / "results" / "table_sensitivity_genius.csv")
    lab = [s.split(" (")[0] for s in d.Scenario]
    cols = [NAVY, "#2E5C8A", BLUE, LIGHT, GOLD, RED]
    fig = plt.figure(figsize=(11.5, 7.4))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.05, 1], hspace=0.05, wspace=0.3)
    panels = [("eht_hrs", "A  Expected holding time (h)", "{:.1f}"),
              ("hit_rate", "B  Hit rate, > 20 bps (%)", "{:.1f}"),
              ("mae", "C  Max adverse excursion P99 (bps)", "{:,.0f}")]
    for i, (c, t, f) in enumerate(panels):
        a = fig.add_subplot(gs[0, i])
        v = d[c] * (100 if c == "hit_rate" and d[c].max() <= 1 else 1)
        a.barh(lab, v, color=cols, height=0.62)
        for j, x in enumerate(v):
            a.text(x, j, " " + f.format(x), va="center", fontsize=8.5)
        a.invert_yaxis()
        a.set_title(t, fontsize=10)
        a.set_xlim(0, v.max() * 1.22)
        a.grid(axis="y", visible=False)
        if i:
            a.set_yticklabels([])
    ta = fig.add_subplot(gs[1, :])
    ta.axis("off")
    cells = [[s, f"{h:.1f}", f"{k:.5f}", f"{s2:.1f}", f"{e:.2f}",
              f"{(r * 100 if r <= 1 else r):.1f}%", f"{m:,.0f}"]
             for s, h, k, s2, e, r, m in zip(d.Scenario, d.HL_hrs, d.kappa, d.sigma_ss,
                                              d.eht_hrs, d.hit_rate, d.mae)]
    tb = ta.table(cellText=cells, colLabels=["Scenario", "Half-life (h)", "kappa (1/min)",
                  "sigma_ss (bps)", "E[hold] (h)", "Hit rate > 20 bps", "MAE P99 (bps)"],
                  loc="center", cellLoc="center")
    tb.auto_set_font_size(False)
    tb.set_fontsize(9)
    tb.scale(1, 1.75)
    tb.auto_set_column_width(list(range(7)))
    for (r, c), cell in tb.get_celld().items():
        cell.set_edgecolor("#D5DAE0")
        if r == 0:
            cell.set_facecolor(NAVY)
            cell.set_text_props(color="white", fontweight="bold")
        elif r == len(cells):
            cell.set_facecolor("#FBE6E6")
            cell.set_text_props(fontweight="bold", color=RED)
        else:
            cell.set_facecolor("#F5F8FC" if r % 2 else "white")
    fig.suptitle("GENIUS Act what-if: shorter half-lives under stronger redemption credibility",
                 x=0.01, ha="left", fontsize=12, fontweight="bold", y=0.97)
    save(fig, "lop/fig_r1_genius_sensitivity.png")


# ── Figure S2 ─────────────────────────────────────────────────────────────
def figS2():
    d = pd.read_csv(ROOT / "results" / "table_x_spread_depth_vol.csv")
    cols = {"BTC/USDT": GOLD, "BTC/USD": NAVY, "BTC/USDC": RED}
    sp = d[d.spread_p50_bps > 0]
    pairs = [q for q in cols if q in set(sp.pair)]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    a = ax[0]
    w = 0.8 / len(pairs)
    for i, pr in enumerate(pairs):
        g = sp[sp.pair == pr].set_index("regime").reindex(REG)
        xs = np.arange(4) + (i - (len(pairs) - 1) / 2) * w
        a.bar(xs, g.spread_p50_bps, w * 0.92, color=cols[pr], label=pr)
        for x0, v in zip(xs, g.spread_p50_bps):
            a.text(x0, v, f"{v:.1f}", ha="center", va="bottom", fontsize=8)
    a.set_xticks(range(4))
    a.set_xticklabels([REG_NAME[r] for r in REG])
    a.set_title("A  Median spread proxy (bps)")
    a.legend()
    a.grid(axis="x", visible=False)
    a = ax[1]
    v = d.drop_duplicates("regime").set_index("regime").reindex(REG).rv_vol_p50_bps
    a.bar(range(4), v, 0.55, color=BLUE)
    for i, y in enumerate(v):
        a.text(i, y, f"{y:,.0f}", ha="center", va="bottom", fontsize=8)
    a.set_xticks(range(4))
    a.set_xticklabels([REG_NAME[r] for r in REG])
    a.set_title("B  Median realized volatility (bps, 60-min Parkinson)")
    a.grid(axis="x", visible=False)
    fig.suptitle("Spread and volatility proxies by regime", x=0.01, ha="left",
                 fontsize=11.5, fontweight="bold")
    fig.tight_layout()
    save(fig, "lop/fig_x_spread_depth_vol.png")


if __name__ == "__main__":
    panel = load_panel()
    fig1(panel)
    fig2(panel)
    fig3(panel)
    fig4(panel)
    fig5(panel)
    fig6(panel)
    fig89()
    figS2()
