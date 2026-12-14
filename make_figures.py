"""Figure suite for the bourbon aging and refill model.

Run after `gams run_all` and `gams beta_sweep`:
    python make_figures.py

Writes results/fig01_*.png ... results/fig09_*.png, results/figure_suite.pdf,
results/sales_by_age_year.csv and the Table 2/3 CSVs. Needs pandas and matplotlib.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.ticker import FuncFormatter

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
DATA = HERE / "data" / "nc_abc_bourbon_750ml.csv"

# ---------------------------------------------------------------- style
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
BLUE, ORANGE, AQUA, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#8a8984"
CASE = {"base": ("Baseline (flat demand)", BLUE),
        "decl_old": ("Experiment: older bourbon declines", ORANGE),
        "decl_all": ("All ages decline", AQUA)}
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
    "axes.spines.right": False, "figure.facecolor": "white",
    "savefig.dpi": 200, "savefig.bbox": "tight"})
DOLLAR = FuncFormatter(lambda v, _: f"${v:,.0f}")
COMMA = FuncFormatter(lambda v, _: f"{v:,.0f}")
PCT = FuncFormatter(lambda v, _: f"{v:.0%}")

summary = pd.read_csv(RES / "summary.csv")
paths = pd.read_csv(RES / "paths.csv")
inv = pd.read_csv(RES / "inventory.csv")
grid = pd.read_csv(RES / "grid.csv")
beta = pd.read_csv(RES / "beta_sweep.csv")
bottles = pd.read_csv(DATA)
bottles["ppg"] = bottles.retail / (0.75 / 3.78541 * bottles.proof / 100)

FIGS = []   # (file, caption) in order, for the PDF


def title(fig, n, text, sub=None):
    h = fig.get_figheight()
    fig.text(0.01, 1.0 + (0.42 if sub else 0.12) / h, f"Figure {n}. {text}", ha="left", va="bottom",
             fontweight="bold", color=INK, fontsize=12)
    if sub:
        fig.text(0.01, 1.0 + 0.10 / h, sub, ha="left", va="bottom", color=INK2, fontsize=9.5)


def save(fig, name, caption):
    fig.savefig(RES / name)
    plt.close(fig)
    FIGS.append((name, caption))


def gridlines(ax, axis="y"):
    ax.grid(axis=axis, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def s(sens, case, col):
    return summary[(summary.sens == sens) & (summary.case == case)][col].iloc[0]


def ladder_fit(d):
    fams = sorted(d.family.unique())
    X = np.column_stack([d.age.values] + [(d.family == f).astype(float).values for f in fams])
    return np.linalg.lstsq(X, np.log(d.ppg.values), rcond=None)[0], fams


# ---------------------------------------------------------------- 1
def fig_price_evidence():
    d = bottles[bottles.age <= 12]
    lad = d[d.family.notna()]
    lad = lad[lad.groupby("family").age.transform("nunique") >= 2]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    rng = np.random.default_rng(2)
    ax = axes[0]
    ax.scatter(d.age + rng.uniform(-.15, .15, len(d)), d.ppg, s=30, c=BLUE, alpha=.75,
               edgecolors="white", linewidths=.7, zorder=3)
    X = np.column_stack([np.ones(len(d)), d.age])
    b = np.linalg.lstsq(X, np.log(d.ppg), rcond=None)[0]
    xs = np.linspace(1, 12, 50)
    ax.plot(xs, np.exp(b[0] + b[1] * xs), color=INK, lw=2.2, zorder=4)
    ax.text(12, np.exp(b[0] + b[1] * 12) * 1.12, f"{np.exp(b[1]) - 1:.1%}/yr", ha="right", color=INK)
    ax.set_title(f"Aggregated: one pooled fit across {len(d)} bottles", loc="left", color=INK)
    ax = axes[1]
    bb, fams = ladder_fit(lad)
    nudge = {"WhistlePig": 1.10, "Four Roses": 0.90}
    for f in fams:
        g = lad[lad.family == f]
        m = g.groupby("age").ppg.apply(lambda v: np.exp(np.log(v).mean()))
        ax.plot(m.index, m.values, color="#86b6ef", lw=1.3, zorder=2)
        ax.scatter(g.age, g.ppg, s=24, c="#1c5cab", edgecolors="white", linewidths=.7, zorder=3)
        ax.text(m.index[-1] + .2, m.values[-1] * nudge.get(f, 1), f, fontsize=7, color=INK2, va="center")
    a = np.linspace(1, 12, 50)
    ax.plot(a, np.exp(np.mean(bb[1:]) + bb[0] * a), color=INK, lw=2.2, ls="--", zorder=4)
    ax.text(13.8, 62, f"Common within-family slope: {np.exp(bb[0]) - 1:.1%}/yr\n"
            "(dashed; family lines join average price at each age)", ha="right", fontsize=9, color=INK)
    ax.set_title(f"Ladder: {len(fams)} brand families, {len(lad)} bottles", loc="left", color=INK)
    for ax in axes:
        ax.set_yscale("log"); ax.yaxis.set_major_formatter(DOLLAR); ax.set_yticks([50, 100, 200, 500, 1000])
        ax.set_xticks(range(1, 13)); ax.set_xlim(.5, 14); ax.set_xlabel("Age statement (years)"); gridlines(ax)
    axes[0].set_ylabel("Retail price per proof gallon (log scale)")
    title(fig, 1, "How much more is older bourbon worth?",
          "750 ml age-stated bourbons aged 12 years or less, North Carolina ABC price list, November 2026")
    fig.tight_layout(rect=(0, 0, 1, 1))
    save(fig, "fig01_age_premium_evidence.png",
         "Across brands, a year of age adds 9.1% to price per proof gallon, but the fit is loose because "
         "brand tier varies. Within brand families, which hold brand and mash bill fixed, each year adds "
         "12.0%. The model uses the ladder estimate; 12.0% is close to the 12.5% that Faustmann arbitrage "
         "predicts, (1 + r)/(1 - delta) - 1.")


# ---------------------------------------------------------------- 2
def fig_price_curve():
    age = np.arange(1, 16)
    base = [10, 11.5, 13.5] + [16.5 * 1.1201 ** (a - 4) for a in range(4, 16)]
    agg = [10, 11.5, 13.5] + [16.5 * 1.0912 ** (a - 4) for a in range(4, 16)]
    scar = base[:9] + [base[8] * 1.192 ** (a - 9) for a in range(10, 16)]
    m2 = [10, 11.5, 13.5, 16.5, 18.5, 20.25, 21.75, 23, 24, 24.75, 25.4, 26, 26.5, 27, 27.4]
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    ax.plot(age, scar, color=ORANGE, lw=1.8, ls="--")
    ax.plot(age, agg, color=AQUA, lw=1.8)
    ax.plot(age, m2, color=GRAY, lw=1.6)
    ax.plot(age[3:], base[3:], color=BLUE, lw=2.8)
    ax.plot(age[:4], base[:4], color=INK2, lw=2.0, ls=":")
    lab = [(scar, ORANGE, "Scarcity: 19.2%/yr after age 9"), (base, BLUE, "Baseline (ladder): 12.0%/yr"),
           (agg, AQUA, "Aggregated: 9.1%/yr"), (m2, GRAY, "Milestone 2 curve")]
    for y, c, t in lab:
        ax.text(15.2, y[-1], t, color=c, va="center", fontsize=9)
    ax.annotate("Ages 1-3: Milestone 2 values\n(no age-stated retail product)", xy=(2, 11.5), xytext=(1.3, 32),
                fontsize=8.5, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=.8))
    ax.set_xticks(age); ax.set_xlim(.6, 15.2); ax.set_ylim(0, 90)
    ax.set_xlabel("Barrel age (years)"); ax.set_ylabel("Base price p(a), $ per proof gallon"); gridlines(ax)
    ax.yaxis.set_major_formatter(DOLLAR)
    title(fig, 2, "Price curves fed into the model", "All curves are anchored at $16.50 per proof gallon at age 4")
    fig.tight_layout(rect=(0, 0, .82, 1))
    save(fig, "fig02_price_curves.png",
         "The baseline applies the ladder premium from age 4 to 15. The aggregated and scarcity curves are "
         "sensitivities. The Milestone 2 curve, which flattened after age 7, is shown for comparison. After "
         "4% evaporation a barrel on the baseline gains about 7.5% a year from age 4 on, just under the 8% "
         "discount rate, so selling young is optimal but only narrowly.")


# ---------------------------------------------------------------- 3
def fig_inventory():
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3), sharey=True)
    cmap = LinearSegmentedColormap.from_list("b", ["#f0efec", "#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"])
    d0 = inv[inv.case.isin(["base", "decl_old"])]
    vmax = d0.onhand.max()
    for ax, case in zip(axes, ["base", "decl_old"]):
        d = inv[(inv.case == case) & (inv.age <= 15)].pivot(index="age", columns="year", values="onhand")
        im = ax.imshow(d.values, aspect="auto", origin="lower", cmap=cmap, vmin=0, vmax=vmax,
                       extent=[d.columns.min() - .5, d.columns.max() + .5, d.index.min() - .5, d.index.max() + .5])
        ax.set_title(CASE[case][0], loc="left", color=INK); ax.set_xlabel("Year")
        ax.spines[["left", "bottom"]].set_visible(False)
        ax.set_xticks(range(2026, 2046, 3))
    axes[0].set_ylabel("Barrel age (years)"); axes[0].set_yticks(range(1, 16, 2))
    cb = fig.colorbar(im, ax=axes, shrink=.9, pad=.02); cb.set_label("Barrels on hand"); cb.outline.set_visible(False)
    title(fig, 3, "What is in the warehouse, by age and year")
    save(fig, "fig03_inventory_by_age.png",
         "The warehouse starts full, with the age mix of all Kentucky bourbon on Jan. 1, 2026 rebuilt from KDA "
         "barrel reports: 64% of barrels are 1-4 years old (2022-2025 fills). Barrels 7 years and older are sold "
         "by 2028 and the warehouse settles into a 4-6 year rotation. When demand for older bourbon falls, fewer "
         "young barrels enter each year and the top of the age profile thins out.")


# ---------------------------------------------------------------- 4
def fig_sales_by_age():
    present = sorted(inv[inv.sold > .5].age.unique())
    ramp = LinearSegmentedColormap.from_list("ages", ["#d6e7fd", "#5fa0eb", "#1c5cab", "#0d366b", "#03101f"])
    cols = [ramp(i / max(1, len(present) - 1)) for i in range(len(present))]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6), sharey=True)
    for ax, case in zip(axes, ["base", "decl_old"]):
        d = inv[inv.case == case]; years = sorted(d.year.unique()); bottom = np.zeros(len(years))
        for a, c in zip(present, cols):
            v = np.array([d[(d.year == y) & (d.age == a)].sold.sum() for y in years])
            ax.bar(years, v, bottom=bottom, color=c, width=.8, edgecolor="white", linewidth=.6, label=f"{a} yr")
            bottom += v
        ax.set_title(CASE[case][0], loc="left", color=INK); ax.set_xlabel("Year")
        ax.set_xticks(years); ax.tick_params(axis="x", rotation=90, labelsize=8.5); gridlines(ax)
    axes[0].set_ylabel("Barrels sold"); axes[0].yaxis.set_major_formatter(COMMA)
    h, l = axes[0].get_legend_handles_labels()
    axes[1].legend(h[::-1], l[::-1], title="Age at sale", frameon=False, fontsize=8.5, title_fontsize=9,
                   loc="upper left", bbox_to_anchor=(1.01, 1))
    title(fig, 4, "Barrels sold each year, by age at sale")
    fig.tight_layout(rect=(0, 0, 1, 1))
    save(fig, "fig04_sales_by_age.png",
         "2026-2028 sell down the old stock, including every barrel aged 9 or more in 2026. In 2029-2030 the distiller bridges the gap with some 3-year "
         "barrels while new fills mature. From about 2036 it sells three ages at once (4, 5 and 6 years) "
         "because each age has its own downward-sloping demand. Under the experiment, 6-year sales shrink to a sliver "
         "and total sales settle about a quarter lower.")
    tab = (inv[inv.case.isin(list(CASE))].pivot_table(index=["case", "year"], columns="age",
                                                       values="sold", aggfunc="sum").round(0))
    tab = tab.loc[:, (tab > .5).any()]
    tab["total"] = tab.sum(axis=1)
    tab.to_csv(RES / "sales_by_age_year.csv")


# ---------------------------------------------------------------- 5
def fig_fills_util():
    p = paths[paths.sens == "none"]
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for case, (lab, c) in CASE.items():
        d = p[p.case == case]
        axes[0].plot(d.year, d.fill, color=c, lw=2.2, label=lab)
        axes[1].plot(d.year, d.util, color=c, lw=2.2)
    axes[0].set_title("New barrels filled per year", loc="left", color=INK); axes[0].yaxis.set_major_formatter(COMMA)
    axes[1].set_title("Warehouse utilization", loc="left", color=INK); axes[1].set_ylim(0, 1.05)
    axes[1].yaxis.set_major_formatter(PCT)
    for ax in axes:
        ax.set_xlabel("Year"); gridlines(ax); ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    axes[0].legend(frameon=False, fontsize=9, loc="upper right")
    title(fig, 5, "Refill decisions under each demand case")
    fig.tight_layout(rect=(0, 0, 1, 1))
    b, x, u = (s("none", c, "util45") for c in ("base", "decl_old", "decl_all"))
    save(fig, "fig05_fills_and_utilization.png",
         f"With flat demand the warehouse is full every year. When demand falls, fills drop after 2030 and the "
         f"warehouse settles at {x:.0%} full (older bourbon declines) or {u:.0%} (all ages decline), leaving "
         f"positions empty even though the warehouse would still be profitable to fill on average.")


# ---------------------------------------------------------------- 6
def fig_faustmann():
    cases = ["base", "decl_old", "decl_all"]
    model = [s("none", c, "util45") for c in cases]
    faust = [1.0 if s("none", c, "levstar") > 0 else 0.0 for c in cases]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.3), gridspec_kw={"width_ratios": [1, 1.3]})
    ax = axes[0]; x = np.arange(3); w = .36
    ax.bar(x - w / 2 - .01, faust, w, color=GRAY, label="Faustmann (price taker)")
    ax.bar(x + w / 2 + .01, model, w, color=BLUE, label="Multi-year model")
    for i, v in enumerate(model):
        ax.text(x[i] + w / 2 + .01, v + .02, f"{v:.0%}", ha="center", fontsize=9, color=INK)
    ax.set_xticks(x, ["Flat demand", "Older bourbon\ndeclines", "All ages\ndecline"])
    ax.set_ylim(0, 1.25); ax.set_yticks(np.arange(0, 1.01, .2)); ax.yaxis.set_major_formatter(PCT)
    ax.set_ylabel("Warehouse refilled, 2045")
    ax.legend(frameon=False, fontsize=9, loc="upper center", ncol=2); gridlines(ax)
    ax.set_title("Faustmann refills everything; the model does not", loc="left", color=INK)
    ax = axes[1]
    e = beta[beta.case == "exp"]
    ax.axvspan(.20, .29, color="#cde2fb", zorder=0)
    ax.text(.245, .08, "Calibrated\nrange", ha="center", fontsize=8.5, color="#1c5cab")
    ax.plot(e.beta, e.util45, color=ORANGE, lw=2.2, marker="o", ms=5, zorder=3)
    ax.axvline(.25, color=INK2, lw=.8, ls=":")
    v = e[np.isclose(e.beta, .25)].util45.iloc[0]
    ax.annotate(f"beta = 0.25: {v:.0%}", xy=(.25, v), xytext=(.33, v + .12), fontsize=9,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=.8))
    ax.set_xlabel("Demand slope beta (price drop if a full warehouse of one age is sold)")
    ax.set_ylabel("Warehouse refilled, 2045"); ax.set_ylim(0, 1.08); ax.yaxis.set_major_formatter(PCT); gridlines(ax)
    ax.set_title("Experiment: refilling depends on the demand slope", loc="left", color=INK)
    title(fig, 6, "Why partial refilling happens")
    fig.tight_layout(rect=(0, 0, 1, 1))
    save(fig, "fig06_faustmann_and_beta.png",
         "Faustmann values a position at the average margin, so it refills every position as long as one is "
         "profitable. In the multi-year model each extra barrel lowers the price of all barrels of its age, so "
         "the last positions are left empty first. With a price taker (beta = 0) the warehouse stays full; "
         "partial refilling starts once beta passes about 0.2, inside the calibrated range of 0.20-0.29.")


# ---------------------------------------------------------------- 7
def fig_regimes():
    util = grid.pivot(index="tilt", columns="g", values="util_ss")
    reg = grid.pivot(index="tilt", columns="g", values="regime")
    age = grid.pivot(index="tilt", columns="g", values="age_ss")
    long_ = (age >= 7) & (reg != 3)
    code = reg.copy().astype(float); code[long_] = 0
    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    cmap = ListedColormap(["#0d366b", "#3987e5", "#cde2fb", "#f0efec"])   # long aging, full, partial, stop
    ax.imshow(code.values, cmap=cmap, vmin=-.5, vmax=3.5, origin="lower", aspect="auto")
    names = {1: "Full", 2: "Partial", 3: "Stop"}
    for i in range(reg.shape[0]):
        for j in range(reg.shape[1]):
            rg = int(reg.values[i, j]); lg = bool(long_.values[i, j])
            lab = ("Long aging" if lg else names[rg]) + f"\n{util.values[i, j]:.0%}"
            if rg != 3:
                lab += f"\n{age.values[i, j]:.1f} yr"
            ax.text(j, i, lab, ha="center", va="center", fontsize=7,
                    color="white" if (lg or rg == 1) else INK)
    ax.set_xticks(range(reg.shape[1]), [f"{g:.2%}" for g in reg.columns])
    ax.set_yticks(range(reg.shape[0]), [f"{t:+.0%}" for t in reg.index])
    ax.set_xlabel("Annual demand decline for 10 years, all ages (g)")
    ax.set_ylabel("Change in aging premium per year (tilt)")
    ax.spines[["left", "bottom"]].set_visible(False); ax.tick_params(length=0)
    title(fig, 7, "Four strategies, depending on the aging premium and the decline",
          "Cell: strategy, average warehouse utilization and average sale age, 2038-2045. Long aging = average sale age of 7 years or more")
    fig.tight_layout(rect=(0, 0, 1, 1))
    save(fig, "fig07_strategy_map.png",
         "With the baseline premium (tilt 0) the distiller keeps the warehouse full for small declines, refills "
         "part of it for declines of 0.5-0.75% a year, and stops at 1% or more. A larger premium raises the "
         "value of each position and moves every boundary to the right. Once a barrel gains more than the "
         "discount rate (tilt about +2-3 points), the distiller switches to long aging, and a falling market "
         "pushes it there sooner because it lowers the rent on a warehouse position.")


# ---------------------------------------------------------------- 8
def fig_sensitivity():
    rows = [("none", "Calibrated values"), ("r04", "r = 4%"), ("r12", "r = 12%"), ("d03", "Evaporation 3%"),
            ("d05", "Evaporation 5%"), ("c450", "Fill cost $450"), ("c700", "Fill cost $700"),
            ("h0", "Holding cost $0"), ("h25", "Holding cost $25"), ("b0", "beta = 0 (price taker)"),
            ("b10", "beta = 0.10"), ("b50", "beta = 0.50"), ("tm02", "Aging premium -2 pts"),
            ("tp02", "Aging premium +2 pts"), ("agg", "Aggregated price curve"), ("scar", "Scarcity price curve")]
    lab = [r[1] for r in rows]; y = np.arange(len(rows))[::-1]
    ub = [s(r[0], "base", "util45") for r in rows]; ue = [s(r[0], "decl_old", "util45") for r in rows]
    loss = [s(r[0], "base", "npv_musd") - s(r[0], "decl_old", "npv_musd") for r in rows]
    fig, axes = plt.subplots(1, 2, figsize=(12, 6.2), sharey=True, gridspec_kw={"width_ratios": [1.2, 1]})
    ax = axes[0]
    for yi, a, b in zip(y, ub, ue):
        ax.plot([a, b], [yi, yi], color=GRID, lw=2.5, zorder=1)
    ax.scatter(ub, y, s=55, color=BLUE, zorder=3, label="Flat demand")
    ax.scatter(ue, y, s=55, color=ORANGE, zorder=3, label="Older bourbon declines")
    ax.set_xlim(-.03, 1.05); ax.xaxis.set_major_formatter(PCT); ax.set_xlabel("Warehouse refilled, 2045")
    ax.set_yticks(y, lab); ax.legend(frameon=False, fontsize=9, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    gridlines(ax, "x")
    ax = axes[1]
    ax.barh(y, loss, color=ORANGE, height=.6)
    for yi, v in zip(y, loss):
        ax.text(v + .05, yi, f"${v:.2f}M", va="center", fontsize=8.5, color=INK)
    ax.set_xlabel("NPV lost to the decline ($ million, 2026)"); ax.set_xlim(0, max(loss) * 1.25); gridlines(ax, "x")
    ax.axhline(y[0] - .5, color=INK2, lw=.6)
    title(fig, 8, "Which assumptions matter")
    fig.tight_layout(rect=(0, 0, 1, 1))
    save(fig, "fig08_sensitivity.png",
         "The refill business is close to break-even. A 12% discount rate or a $700 fill cost make stopping "
         "optimal even with flat demand, and a $25 holding cost, 5% evaporation or a smaller aging premium leave "
         "much of the warehouse empty without any decline. Cheaper capital, slower "
         "evaporation, no holding cost, a larger premium or a flatter demand curve keep the warehouse full "
         "despite the decline. The scarcity curve changes the whole strategy to long aging and triples the loss.")


# ---------------------------------------------------------------- 9
def fig_curve_compare():
    sens = [("none", "Ladder (baseline)", BLUE), ("agg", "Aggregated", AQUA), ("scar", "Scarcity", ORANGE)]
    cases = [("base", "Flat demand"), ("decl_old", "Older bourbon\ndeclines"), ("decl_all", "All ages\ndecline")]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.2))
    x = np.arange(3); w = .26
    for k, (sv, lab, c) in enumerate(sens):
        u = [s(sv, cs, "util45") for cs, _ in cases]
        a = [s(sv, cs, "age45") if s(sv, cs, "age45") > 0 else np.nan for cs, _ in cases]
        n = [s(sv, cs, "npv_musd") for cs, _ in cases]
        off = (k - 1) * (w + .02)
        axes[0].bar(x + off, u, w, color=c, label=lab)
        axes[1].bar(x + off, a, w, color=c)
        axes[2].bar(x + off, n, w, color=c)
    axes[0].set_title("Warehouse refilled, 2045", loc="left", color=INK); axes[0].yaxis.set_major_formatter(PCT)
    axes[0].set_ylim(0, 1.12)
    axes[1].set_title("Average sale age, 2045 (years)", loc="left", color=INK)
    axes[2].set_title("NPV ($ million, 2026)", loc="left", color=INK); axes[2].set_ylim(15, 31)
    for ax in axes:
        ax.set_xticks(x, [c[1] for c in cases], fontsize=8.5); gridlines(ax)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, fontsize=9, loc="lower center", ncol=3, bbox_to_anchor=(.5, -.06))
    for j, (cs, _) in enumerate(cases):
        if s("scar", cs, "age45") == 0:
            axes[1].text(x[j] + (w + .02), .3, "none\nsold", ha="center", fontsize=7, color=ORANGE)
    title(fig, 9, "How the price curve changes the answer")
    fig.tight_layout(rect=(0, 0, 1, 1))
    save(fig, "fig09_price_curve_comparison.png",
         "The direction of the result holds under all three price curves: a falling market costs value and, "
         "with the ladder or aggregated curve, leaves positions empty. A flatter (aggregated) premium makes the "
         "decline cut refilling much harder. The scarcity premium turns the business into one that holds every "
         "barrel to the maximum age; under flat demand and a uniform decline it sells nothing in 2045 because "
         "every barrel is still aging toward 15 years.")


# ---------------------------------------------------------------- tables
def tables():
    items = {"npv_musd": "NPV ($M, 2026)", "age26": "Avg sale age 2026 (yr)", "age45": "Avg sale age 2045 (yr)",
             "fills": "Barrels filled 2026-45", "util45": "Utilization 2045", "empty45": "Empty positions 2045",
             "cap45": "Position shadow price 2045 ($)", "tfaust": "Faustmann age at final prices (yr)"}
    t = summary.set_index(["sens", "case"])
    t2 = t.loc["none", list(items)].T.rename(index=items)[list(CASE)]
    t2.columns = [CASE[c][0] for c in t2.columns]
    t2.round(2).to_csv(RES / "table2_baseline_vs_experiment.csv")
    t3 = (t.xs("decl_old", level="case")[["npv_musd", "age45", "fills", "util45", "tfaust"]]
          .join(t.xs("base", level="case")[["npv_musd", "util45"]], rsuffix="_base"))
    t3["npv_loss_musd"] = t3["npv_musd_base"] - t3["npv_musd"]
    t3.round(2).to_csv(RES / "table3_sensitivity.csv")


def suite_pdf():
    import textwrap
    with PdfPages(RES / "figure_suite.pdf") as pdf:
        fig = plt.figure(figsize=(11, 8.5))
        fig.text(.08, .62, "Optimal Aging and Refill Decisions\nin a Declining Whiskey Market", fontsize=26,
                 fontweight="bold", color=INK, va="bottom")
        fig.text(.08, .55, "Figure suite: price evidence, model calibration and results", fontsize=14, color=INK2)
        fig.text(.08, .42, textwrap.fill(
            "Baseline: 20,000-barrel warehouse, 8% discount rate, 4% evaporation, $585 fill cost, demand slope "
            "beta = 0.25, and a 12.0%-per-year age premium from within-brand price ladders (North Carolina ABC, "
            "bourbons aged 12 years or less). Starting inventory: the age mix of Kentucky bourbon on Jan. 1, 2026, "
            "rebuilt from KDA barrel reports. Experiment: demand for older bourbon falls (gamma = 0.001 per year of "
            "age) for 10 years. Horizon 2026-2055, results reported for 2026-2045.", 95), fontsize=11, color=INK, va="top")
        pdf.savefig(fig); plt.close(fig)
        for name, cap in FIGS:
            img = plt.imread(RES / name)
            fig = plt.figure(figsize=(11, 8.5))
            ax = fig.add_axes([.05, .26, .9, .7]); ax.imshow(img); ax.axis("off"); ax.set_anchor("S")
            fig.text(.07, .22, textwrap.fill(cap, 120), fontsize=10.5, color=INK, va="top", ha="left",
                     linespacing=1.4)
            pdf.savefig(fig); plt.close(fig)


if __name__ == "__main__":
    for f in (fig_price_evidence, fig_price_curve, fig_inventory, fig_sales_by_age, fig_fills_util,
              fig_faustmann, fig_regimes, fig_sensitivity, fig_curve_compare):
        f()
    tables()
    suite_pdf()
    print("Wrote", len(FIGS), "figures and figure_suite.pdf to", RES)
