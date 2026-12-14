$title Demand-slope sweep: warehouse utilization in 2045 across beta
* =========================================================================
* beta_sweep.gms  -  solves the baseline and the experiment (gam = 0.001)
* for a range of demand slopes and writes results/beta_sweep.csv.
*   gams beta_sweep
* =========================================================================
$include model.gms
$if not dexist results $call mkdir results
Set bk / b01*b12 /, cc / base, exp /;
Parameter bv(bk) / b01 0, b02 0.05, b03 0.10, b04 0.15, b05 0.20, b06 0.225, b07 0.25,
                   b08 0.275, b09 0.30, b10 0.40, b11 0.50, b12 0.60 /
          out(bk,cc,*);
loop((bk,cc),
   slope = bv(bk);  gam = 0;
   if(sameas(cc,'exp'), gam = 0.001);
$  include solve_scen.gms
   out(bk,cc,'util45') = sum(yref, sum(a, INV.l(a,yref) - SELL.l(a,yref)) + FILL.l(yref))/K;
   out(bk,cc,'npv')    = NPV.l/1e6;
   out(bk,cc,'mstat')  = bourbon_dyn.modelstat;
);
File fb / 'results/beta_sweep.csv' /;  fb.pc = 5;  fb.nd = 4;
put fb 'beta','case','util45','npv_musd','mstat' /;
loop((bk,cc), put bv(bk), cc.tl, out(bk,cc,'util45'), out(bk,cc,'npv'), out(bk,cc,'mstat') /;);
putclose fb;
