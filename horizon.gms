$title Horizon test: do 2026-2045 decisions change with the model's end year?
* =========================================================================
* horizon.gms  -  solves the baseline and the experiment for one horizon
* and writes results/horizon_<maxage>_<lastyr>.csv (yearly fills, sales,
* utilization, 2026-2045). Run, for example:
*   gams horizon --maxage=15 --lastyr=2050
*   gams horizon --maxage=15 --lastyr=2055
*   gams horizon --maxage=11 --lastyr=2055
*   gams horizon --maxage=11 --lastyr=2065
* (11 ages to 2065 stays inside the demo license limit of 1,000 columns.)
* =========================================================================
$include model.gms
$if not dexist results $call mkdir results
$macro SALEAGE(yy) ((sum(a, age(a)*Q(a)*SELL.l(a,yy)) / max(1e-9, sum(a, Q(a)*SELL.l(a,yy))))$(sum(a, SELL.l(a,yy)) >= 1))
Set cc / base, exp /;
Parameter hp(cc,y,*);
loop(cc,
   gam = 0;  if(sameas(cc,'exp'), gam = 0.001);
$  include solve_scen.gms
   hp(cc,yrep,'fill')    = FILL.l(yrep);
   hp(cc,yrep,'sold')    = sum(a, SELL.l(a,yrep));
   hp(cc,yrep,'util')    = (sum(a, INV.l(a,yrep) - SELL.l(a,yrep)) + FILL.l(yrep))/K;
   hp(cc,yrep,'saleage') = SALEAGE(yrep);
   hp(cc,yrep,'mu')      = mrf;
   hp(cc,yrep,'npv')     = NPV.l/1e6;
   hp(cc,yrep,'mstat')   = bourbon_dyn.modelstat;
);
File fh / 'results/horizon_%maxage%_%lastyr%.csv' /;  fh.pc = 5;  fh.nd = 4;
put fh 'maxage','lastyr','case','year','fill','sold','util','saleage','mu','npv_musd','mstat' /;
loop((cc,yrep), put '%maxage%', '%lastyr%', cc.tl, yrep.tl, hp(cc,yrep,'fill'), hp(cc,yrep,'sold'),
     hp(cc,yrep,'util'), hp(cc,yrep,'saleage'), hp(cc,yrep,'mu'), hp(cc,yrep,'npv'), hp(cc,yrep,'mstat') /;);
putclose fh;
