# Optimal Aging and Refill Decisions in a Declining Whiskey Market

EBGN 645 (Computational Economics) course project, Andrew Bauman, Colorado School of Mines.

A mid-size bourbon distiller has a full warehouse of fixed size. Every year it decides
how many barrels of each age to sell and how many new barrels to fill. Zero fills is
allowed, so "sell down and stop refilling" can come out of the model. Each age has its
own downward-sloping demand, so selling several ages at once can be optimal. The
Milestone 2 Faustmann model is kept as a benchmark and supplies the terminal value.

## Files

| File | What it does |
|---|---|
| `params.gms` | Calibration inputs (Table 1). Values marked `(ASSUMED)` are illustrative |
| `calc.gms` | Derived parameters: gallons by age, price curve, demand decline, Faustmann LEV, terminal values |
| `model.gms` | Sets, variables, equations of the dynamic model |
| `solve_scen.gms` | Solves one scenario twice so the terminal value matches the demand slope |
| `run_all.gms` | Runs the baseline, experiments, sensitivities, grid and checks; writes `results/*.csv` |
| `beta_sweep.gms` | Solves the baseline and experiment across demand slopes; writes `results/beta_sweep.csv` |
| `robust.gms` | Robustness: price level x fill cost (80-120%), seven terminal-value treatments, substitution between ages (`sig`) |
| `robust2.gms` | Wide price level x fill cost map (50-140%, $350-800) and the bulk-market price curve |
| `horizon.gms` | Horizon check: `--maxage` and `--lastyr` (e.g. 11 ages to 2065) |
| `make_figures.py` | Builds the nine-figure suite, `figure_suite.pdf` and Tables 2-3 from the CSVs |
| `paper_figures.py` | Builds the report's two-panel strategy map (`paper_fig4_strategy_maps.png`) |
| `data/nc_abc_bourbon_750ml.csv` | 107 age-stated 750 ml bourbons from the North Carolina ABC price list (Nov 2026) |
| `data/kda_starting_inventory.py` | Rebuilds the Kentucky-wide starting age mix (alternative start, `usekda = 1`) |
| `bourbon_faustmann_simple.gms` | Milestone 2 toy model (single rotation age), kept for reference |

## How to run

```
gams run_all                 # horizon 2026-2055, all 15 ages (511 rows, 931 columns)
gams beta_sweep              # demand-slope sweep for Figure 6
gams robust                  # price/cost grid, terminal-value variants, substitution
gams robust2                 # wide price/cost map and bulk-market price curve
gams horizon --maxage=11 --lastyr=2065   # horizon check (also 15/2050, 15/2055, 11/2055)
python make_figures.py       # figure suite and tables (needs pandas, matplotlib)
python paper_figures.py      # report Figure 4
```

The defaults fit the GAMS demo license (1,000 rows or columns for nonlinear models).
All 15 ages must be tracked: under the retail-calibrated prices some scenarios hold
barrels to age 13-15. `--lastyr=2065` gives a longer horizon but needs a full license;
shortening to 2050 changes NPV by at most $0.22M.

Results are reported for 2026-2045 in every case. The extra years after 2045 keep the
end of the horizon from distorting the reported window. The QCP solver is CPLEX; any
convex QCP solver works (change `option qcp` in `model.gms`).

## Price curve

`pM2(a)` in `params.gms` is the base price by age ($ per proof gallon). Ages 4-15 grow
12.01% a year from $16.50 at age 4: the common within-family age slope ("ladder" model)
from a regression of log retail price per proof gallon on age with brand-family fixed
effects, using 34 bourbons aged 12 years or less in 14 families (`data/`). Ages 1-3 keep
the Milestone 2 values. Two sensitivities: `pAgg` (pooled cross-brand slope, 9.12% a year;
`usagg = 1`) and `pScar` (Knob Creek 9Y -> 18Y premium of 19.2% a year after age 9; `scar = 1`).

## Starting inventory

The warehouse starts full, with the age mix a Buffalo Trace-style product line needs
(`I0share` in `params.gms`). A brand bottled at age T draws the same number of barrels at
every age from 1 to T, so each brand's 2025 U.S. cases are converted to barrels per year
with the proof gallons left at its bottling age:

| Brand | Cases | Bottling age | Proof | Barrels/yr |
|---|---|---|---|---|
| Buffalo Trace | 930,000 | 8 | 90 | 41,600 |
| W.L. Weller | 325,000 | 7 | 95 | 14,700 |
| Eagle Rare 10 | 144,000 | 10 | 90 | 7,000 |
| Eagle Rare 12 | 36,000 | 12 | 95 | 2,000 |
| Blanton's | 155,000 | 7 | 93 | 6,900 |
| E.H. Taylor | 150,000 | 7 | 100 | 7,200 |

The 80/20 split of Eagle Rare between the 10- and 12-year is assumed. Shares: 12.6% at ages
1-6, 12.9% at 7, 8.1% at 8, 1.4% at 9-10, 0.3% at 11-12. Setting `usekda = 1` instead
starts from the Kentucky-wide mix (`I0kda`) rebuilt by `data/kda_starting_inventory.py`
from KDA barrel reports; it lowers NPV by $0.7M and leaves the 2045 results unchanged.

## Outputs (`results/`)

| File | Contents |
|---|---|
| `summary.csv` | One row per sensitivity x demand case: NPV, sale ages, fills, utilization, shadow prices, Faustmann age |
| `paths.csv` | Yearly fills, sales, utilization, sale age, capacity shadow price, revenue |
| `inventory.csv` | Barrels on hand, sold, and price by age and year (calibrated values) |
| `sales_by_age_year.csv` | Barrels sold by year and age for the three demand cases |
| `grid.csv` | Aging premium (tilt) x demand decline (g) grid with refill regime and sale age |
| `beta_sweep.csv` | Warehouse utilization and NPV across demand slopes |
| `checks.csv` | Model checks |
| `robust_margin*.csv`, `robust_bulk.csv` | Price level x fill cost maps; bulk-market price curve |
| `robust_terminal*.csv` | Terminal-value variants (summary and yearly paths) |
| `robust_subst.csv` | Substitution between ages (`sig` = 0, 0.25, 0.5) |
| `horizon_<ages>_<lastyr>.csv` | Horizon checks |
| `paper_fig4_strategy_maps.png` | Report Figure 4 |
| `table2_*.csv`, `table3_*.csv` | Formatted results tables |
| `fig01`-`fig09_*.png`, `figure_suite.pdf` | Figure suite: price evidence, price curves, inventory, sales by age, fills and utilization, Faustmann vs. model and demand slope, strategy map, sensitivity, price-curve comparison |

## Model in brief

Indices: year `y` (2026-2055 by default), barrel age `a` (1-15).
Decisions: barrels on hand `INV(a,y)`, barrels sold `SELL(a,y)`, barrels filled `FILL(y)`.

- Price paid for age `a` in year `y` ($ per proof gallon):
  `pInt(a,y) - pBase(a)*slope*SELL(a,y)/K`, where
  `pBase(a) = pM2(a)*(1+tilt)^(a-1)` and
  `pInt(a,y) = pBase(a)*(1 - g - gam*a)^min(t,Tdecl)`
- Objective: discounted revenue minus fill costs `C*FILL` and holding costs `h` per occupied
  position, plus a terminal value for barrels and positions left after the horizon
- Constraints: new fills become age-1 barrels next year; unsold barrels age one year;
  barrels at the oldest age tracked must be sold; occupied positions plus new fills <= `K`
- `slope = 0`, `h = 0`, flat demand reproduces the Milestone 2 Faustmann answer (sell at age 4)

## Scenarios

- **Demand cases:** `base` (flat), `decl_old` (experiment: demand for older bourbon falls,
  `gam = 0.001` for 10 years), `decl_all` (all ages fall, `g = 0.005` for 10 years)
- **Sensitivities** (each run on all three cases): `r` 0.04/0.12, `delta` 0.03/0.05,
  `C` 450/700, `h` 0/25, `slope` 0/0.10/0.50, `tilt` -0.02/+0.02, aggregated and scarcity price curves
- **Grid:** `tilt` from -0.02 to +0.04 by `g` from 0 to 0.03
- **Robustness:** price level x `C`; terminal value (`mu` from 2040-2055, `mu = 1`, iterated, none via `termw = 0`);
  horizon; substitution between ages (`sig`); bulk-market price curve (`usbulk = 1`)
