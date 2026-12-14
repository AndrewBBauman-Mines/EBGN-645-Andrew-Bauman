* =========================================================================
* params.gms  -  calibration inputs for the dynamic bourbon aging model
* Values marked (M2) carry over from Milestone 2. Values marked (ASSUMED)
* are illustrative placeholders: replace them as calibration improves.
* =========================================================================

* Last model year and oldest age tracked. The defaults (2055, 15 ages) keep
* the model at 931 columns, inside the GAMS demo license limit of 1,000 for
* nonlinear models. Results are reported for 2026-2045, leaving a 10-year
* buffer before the horizon. Override on the command line, e.g.
*   gams run_all --lastyr=2065        (needs a full license)
$if not set lastyr $set lastyr 2055
$if not set maxage $set maxage 15

Set
   y  'calendar year (start of year)'           / 2026*%lastyr% /
   aall 'all ages with price and inventory data (yr)' / 1*15 /
   a(aall) 'barrel age at start of year, ages tracked (yr)' / 1*%maxage% /;

* Years shown in the paper. The extra years after 2045 keep end-of-
* horizon effects out of the reported window.
Set yrep(y) 'years reported' / 2026*2045 /
    yref(y) 'last reported year, used to set the terminal value' / 2045 /;

Alias (a, s, s2);

* Year whose marginal-revenue ratio sets the terminal prices (see
* solve_scen.gms). Default: the last reported year, 2045.
Set ymu(y) 'year used to measure mu for the terminal value';
ymu(y) = yref(y);

Scalars
   Q0     'proof gallons at fill (PG per barrel)                     (M2)'      / 66.25 /
   delta  'angel share lost per year (fraction per yr)               (M2)'      / 0.04  /
   C      'cost to fill a new barrel ($ per barrel)                  (M2)'      / 585   /
   r      'real discount rate (fraction per yr)                      (M2)'      / 0.08  /
   h      'holding cost: tax, insurance, storage ($ per barrel-yr)   (ASSUMED)' / 10    /
   K      'warehouse capacity (barrel positions)                     (ASSUMED)' / 20000 /
   tilt   'change in aging premium per extra year (fraction per yr); 0 = M2 curve' / 0 /
   g      'demand decline, all ages (fraction per yr)'                          / 0     /
   gam    'extra demand decline per year of age (fraction per yr per yr)'       / 0     /
   Tdecl  'number of years the decline lasts (yr)                    (ASSUMED)' / 10    /
   slope  'price drop, as a share of base price, if K barrels of one age are sold in one year; 0 = price taker (ASSUMED)' / 0.25 /;

* Base price curve by age ($ per PG).
* Ages 4-15: age premium of 12.01% per year, anchored at $16.50 per PG at
* age 4. The premium is the common within-family slope ("ladder" model) from
* a regression of log retail price per proof gallon on age with brand-family
* fixed effects: 34 age-stated 750 ml bourbons aged 12 years or less in 14
* families, North Carolina ABC price list, November 2026 (s.e. 0.025).
* The pooled cross-brand ("aggregated") estimate is 9.12% per year; see
* pAgg below. Ages 1-3: no age-stated retail products, so the Milestone 2
* values are kept.
Parameter pM2(aall) 'base value of bourbon aged a years ($ per PG)'
   /  1 10.00,  2 11.50,  3 13.50,  4 16.50,  5 18.48
      6 20.70,  7 23.19,  8 25.97,  9 29.09,  10 32.59
      11 36.50,  12 40.88,  13 45.79,  14 51.29,  15 57.45 /;

* Aggregated alternative: pooled slope across 100 bottles aged 12 or less.
Parameter pAgg(aall) 'aggregated price curve ($ per PG)'
   /  1 10.00,  2 11.50,  3 13.50,  4 16.50,  5 18.00
      6 19.65,  7 21.44,  8 23.39,  9 25.53,  10 27.86
      11 30.40,  12 33.17,  13 36.19,  14 39.49,  15 43.10 /;

* Scarcity alternative: baseline to age 9, then the Knob Creek 9Y -> 18Y
* premium of 19.2% per year, which reflects limited-edition pricing.
Parameter pScar(aall) 'scarcity price curve ($ per PG)'
   /  1 10.00,  2 11.50,  3 13.50,  4 16.50,  5 18.48
      6 20.70,  7 23.19,  8 25.97,  9 29.09,  10 34.68
      11 41.34,  12 49.27,  13 58.73,  14 70.01,  15 83.45 /;
* Bulk-market alternative (April 2025 broker quotes, Barrel Hub via VinePair):
* new fill ~$450 per barrel, 4-year as little as $1,200, 8-year $2,200-2,500
* (midpoint $2,350), converted to $ per PG with Q(a); log-linear between
* those points, then the 12.0% retail ladder slope after age 8.
Parameter pBulk(aall) 'bulk-market price curve, April 2025 ($ per PG)'
   /  1 9.04,  2 12.04,  3 16.02,  4 21.33,  5 26.28
      6 32.38,  7 39.90,  8 49.17,  9 55.08,  10 61.69
      11 69.10,  12 77.40,  13 86.70,  14 97.11,  15 108.77 /;
Scalar usbulk 'use the bulk-market curve (1) instead of the baseline (0)' / 0 /;

Scalar pmult 'multiplier on the whole price curve (1 = calibrated level)' / 1 /
       sig   'cross-age substitution: price drop on age a from selling one barrel of another age, relative to one of age a (0 = separate markets)' / 0 /
       termw 'weight on the terminal value (1 = Faustmann ending value, 0 = none)' / 1 /
       scar 'use the scarcity price curve (1) instead of the baseline (0)' / 0 /
       usagg 'use the aggregated price curve (1) instead of the baseline (0)' / 0 /;

* Starting inventory: full warehouse, with the age mix a distiller needs to
* supply a Buffalo Trace-style premium product line in steady state. Each
* brand bottled at age T needs the same number of barrels at every age
* 1..T, so the warehouse holds (barrels sold per year) x T barrels per brand.
*   brand          2025 US cases (Impact Databank)  bottling age (assumed)  proof
*   Buffalo Trace        930,000                    8 (NAS, est. ~8)         90
*   W.L. Weller          325,000                    7 (line average)         95
*   Eagle Rare 10        144,000                   10 (age stated)           90
*   Eagle Rare 12         36,000                   12 (age stated)           95
*     (Eagle Rare's 180,000 cases split 80/20 between the 10- and 12-year;
*      the split is assumed: Eagle Rare 12 joined the range in June 2025)
*   Blanton's            155,000                    7 (6-8 years)            93
*   E.H. Taylor          150,000                    7 (bottled in bond, 4+)  100
* Barrels per year = cases x PG per case / Q(T). Result: 12.6% at each age
* 1-6, 12.9% at 7, 8.1% at 8, 1.4% at 9 and 10, 0.3% at 11 and 12,
* average age 4.5 years.
Parameter I0share(aall) 'share of warehouse holding barrels of age a in 2026'
   /  1 0.126,  2 0.126,  3 0.126,  4 0.126,  5 0.126
      6 0.126,  7 0.129,  8 0.081,  9 0.014, 10 0.014
     11 0.003, 12 0.003, 13 0,     14 0,     15 0 /;
Scalar usekda 'start from the Kentucky-wide age mix (1) instead of the product-line mix (0)' / 0 /;

* Starting inventory: full warehouse, with the age mix of all Kentucky
* bourbon on Jan. 1, 2026, rebuilt from KDA barrel reports:
*   - fills by year: KDA (2013-2024); 2025 fill of 2.2M is an estimate
*     (about 28% below 2024, Venture First), as KDA has not reported it
*   - Jan. 1, 2025 inventory 16.1M, of which 11.4M filled in 2021-2024
*     (KDA 2026 economic impact report): 98.7% of young barrels survive
*   - barrels over age 4 are withdrawn at a constant rate, calibrated so
*     the vintages add up to 16.1M (29% per yr), then rolled forward one
*     year with 2025 withdrawals of 1.25M (2024: 1.23M); 17.05M in 2026
* Shares of K by age, sum to 1. Age 15 includes the few older barrels.
Parameter I0kda(aall) 'Kentucky-wide age mix in 2026 (sensitivity)'
   /  1 0.129,  2 0.175,  3 0.185,  4 0.156,  5 0.126
      6 0.083,  7 0.051,  8 0.036,  9 0.021, 10 0.013
     11 0.011, 12 0.006, 13 0.004, 14 0.002, 15 0.002 /;

* Default values, so each scenario starts from the same baseline
Scalars r_def, delta_def, C_def, h_def, tilt_def, g_def, gam_def, slope_def;
r_def = r;  C_def = C;  delta_def = delta;  h_def = h;  tilt_def = tilt;
g_def = g;  gam_def = gam;      slope_def = slope;
