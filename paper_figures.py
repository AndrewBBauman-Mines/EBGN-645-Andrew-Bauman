"""Figure 4 of the final report: two strategy maps.

Run after `gams run_all` and `gams robust`:
    python paper_figures.py
Writes results/paper_fig4_strategy_maps.png
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import ListedColormap
from matplotlib.patches import Rectangle

RES = Path(__file__).resolve().parent / "results"
INK, INK2 = "#0b0b0b", "#52514e"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "figure.facecolor": "white", "savefig.dpi": 200, "savefig.bbox": "tight"})
# long aging, full, fast turn, partial, stop
CMAP = ListedColormap(["#0d366b", "#3987e5", "#7fb7ee", "#cde2fb", "#f0efec"])
DARK = {0, 1}


def classify(util, age):
    if util <= 0.02:
        return 4, "Stop"
    if util < 0.98:
        return 3, "Partial"
    if age >= 7:
        return 0, "Long aging"
    if age < 3:
        return 2, "Fast turn"
    return 1, "Full"


fig, (axa, axb) = plt.subplots(2, 1, figsize=(10, 13.5), gridspec_kw={"hspace": 0.25, "height_ratios": [7, 10]})

# ---------------- panel A: premium tilt x demand decline
grid = pd.read_csv(RES / "grid.csv")
util = grid.pivot(index="tilt", columns="g", values="util_ss")
age = grid.pivot(index="tilt", columns="g", values="age_ss")
code = util.to_numpy(copy=True)
for i in range(util.shape[0]):
    for j in range(util.shape[1]):
        k, name = classify(util.values[i, j], age.values[i, j])
        code[i, j] = k
        lab = f"{name}\n{util.values[i, j]:.0%}"
        if k != 4:
            lab += f"\n{age.values[i, j]:.1f} yr"
        axa.text(j, i, lab, ha="center", va="center", fontsize=7, color="white" if k in DARK else INK)
axa.imshow(code, cmap=CMAP, vmin=-.5, vmax=4.5, origin="lower", aspect="auto")
axa.add_patch(Rectangle((-.5, 1.5), 1, 1, fill=False, ec=INK, lw=2))
axa.set_xticks(range(util.shape[1]), [f"{g:.2%}" for g in util.columns])
axa.set_yticks(range(util.shape[0]), [f"{t:+.0%}" for t in util.index])
axa.set_xlabel("Annual demand decline for 10 years, all ages (g)")
axa.set_ylabel("Change in age premium per year (tilt)")
axa.set_title("A. Age premium and demand decline (calibrated price level and fill cost)", loc="left",
              fontweight="bold", fontsize=11, color=INK)
for s in axa.spines.values():
    s.set_visible(False)
axa.tick_params(length=0)

# ---------------- panel B: price level x fill cost
m = pd.read_csv(RES / "robust_margin_wide.csv")
b = m[m.case == "base"]
e = m[m.case == "exp"]
ub = b.pivot(index="pmult", columns="C", values="util45")
ab = b.pivot(index="pmult", columns="C", values="age45")
ue = e.pivot(index="pmult", columns="C", values="util45")
codeb = ub.to_numpy(copy=True)
for i in range(ub.shape[0]):
    for j in range(ub.shape[1]):
        k, name = classify(ub.values[i, j], ab.values[i, j])
        codeb[i, j] = k
        lab = f"{name}\nexp {ue.values[i, j]:.0%}"
        if k != 4:
            lab = f"{name}\n{ab.values[i, j]:.1f} yr\nexp {ue.values[i, j]:.0%}"
        if k == 3:
            lab = f"Partial {ub.values[i, j]:.0%}\n{ab.values[i, j]:.1f} yr\nexp {ue.values[i, j]:.0%}"
        axb.text(j, i, lab, ha="center", va="center", fontsize=6.6, color="white" if k in DARK else INK)
axb.imshow(codeb, cmap=CMAP, vmin=-.5, vmax=4.5, origin="lower", aspect="auto")
cols = list(ub.columns)
rows = list(ub.index)
# calibrated point and defensible range
ci, ri = cols.index(585), rows.index(1.0)
axb.add_patch(Rectangle((ci - .5, ri - .5), 1, 1, fill=False, ec=INK, lw=2))
# observed bulk-market snapshots (see Section 4.4)
x0, x1 = cols.index(450) - .5, cols.index(585) + .5
y0, y1 = rows.index(0.50) - .5, rows.index(0.60) + .5
axb.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec="#eb6834", lw=2.2, ls="--"))
nc = len(cols)
axb.annotate("◀ Oct 2026 (box):\n4-yr barrel\n$450-600,\nabout the\ncost to fill", xy=(x1, (y0 + y1) / 2), xytext=(nc + .1, (y0 + y1) / 2),
             fontsize=8, color="#b8461b", fontweight="bold", va="center", ha="left", annotation_clip=False)
ri2 = rows.index(1.30)
axb.add_patch(Rectangle((ci - .5, ri2 - .5), 1, 1, fill=False, ec="#eb6834", lw=2.2, ls="--"))
axb.annotate("◀ Apr 2025 (box):\n4-yr barrel\n$1,200", xy=(ci + .5, ri2), xytext=(nc + .1, ri2),
             fontsize=8, color="#b8461b", fontweight="bold", va="center", ha="left", annotation_clip=False)
axb.set_xticks(range(len(cols)), [f"${c:,.0f}" for c in cols])
axb.set_yticks(range(len(rows)), [f"{p:.0%}" for p in rows])
axb.set_xlabel("Fill cost per new barrel (C)")
axb.set_ylabel("Price level (share of calibrated curve)")
axb.set_title("B. Price level and fill cost (flat demand; 'exp' = share refilled in the experiment)", loc="left",
              fontweight="bold", fontsize=11, color=INK)
for s in axb.spines.values():
    s.set_visible(False)
axb.tick_params(length=0)

fig.text(0.01, 0.05,
         "Cell: strategy in 2045 (A: average of 2038-2045), share of warehouse positions in use and average sale age. "
         "Black outline: calibrated case. Orange dashed: bulk-market snapshots (2022 average, about 430% of the calibrated level, is off the chart).\n"
         "Full: warehouse full, sale age 3-7 years. Fast turn: full, sale age under 3 years. Long aging: sale age 7 years or more. "
         "Partial: some positions left empty. Stop: no refilling.",
         fontsize=8.5, color=INK2, va="top")
fig.savefig(RES / "paper_fig4_strategy_maps.png")
print("wrote", RES / "paper_fig4_strategy_maps.png")
