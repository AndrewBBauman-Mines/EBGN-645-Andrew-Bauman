$title Robustness checks for the final report
* =========================================================================
* robust.gms  -  three sets of robustness runs requested at Milestone 3:
*   A. price level x fill cost grid: when does the distiller keep filling?
*   B. terminal-value assumptions: does the ending value drive 2026-2045?
*   C. cross-age substitution: does selling young bourbon lower old prices?
* (The horizon test needs separate runs: see horizon.gms.)
*   gams robust
* Writes results/robust_margin.csv, robust_terminal.csv, robust_terminal_paths.csv,
*        robust_subst.csv
* =========================================================================
$include model.gms
$if not dexist results $call mkdir results

$macro SALEAGE(yy) ((sum(a, age(a)*Q(a)*SELL.l(a,yy)) / max(1e-9, sum(a, Q(a)*SELL.l(a,yy))))$(sum(a, SELL.l(a,yy)) >= 1))

Set cc 'demand case' / base, exp /;

* -------------------------------------------------------------------------
* A. Price level x fill cost
* -------------------------------------------------------------------------
Set pk / p1*p9 /, ck / c01*c10 /;
Parameter pv(pk) / p1 0.80, p2 0.85, p3 0.90, p4 0.95, p5 1.00, p6 1.05, p7 1.10, p8 1.15, p9 1.20 /
          cv(ck) / c01 350, c02 400, c03 450, c04 500, c05 550, c06 585, c07 650, c08 700, c09 750, c10 800 /
          marg(pk,ck,cc,*);
loop((pk,ck,cc),
   pmult = pv(pk);  C = cv(ck);  gam = 0;
   if(sameas(cc,'exp'), gam = 0.001);
$  include solve_scen.gms
   marg(pk,ck,cc,'util45') = sum(yref, sum(a, INV.l(a,yref) - SELL.l(a,yref)) + FILL.l(yref))/K;
   marg(pk,ck,cc,'fills')  = sum(yrep, FILL.l(yrep));
   marg(pk,ck,cc,'age45')  = sum(yref, SALEAGE(yref));
   marg(pk,ck,cc,'npv')    = NPV.l/1e6;
   marg(pk,ck,cc,'tfaust') = Tfaust;
   marg(pk,ck,cc,'mstat')  = bourbon_dyn.modelstat;
);
pmult = 1;  C = C_def;  gam = 0;

File fm / 'results/robust_margin.csv' /;  fm.pc = 5;  fm.nd = 4;
put fm 'pmult','C','case','util45','fills','age45','npv_musd','tfaust','mstat' /;
loop((pk,ck,cc), put pv(pk), cv(ck), cc.tl, marg(pk,ck,cc,'util45'), marg(pk,ck,cc,'fills'),
     marg(pk,ck,cc,'age45'), marg(pk,ck,cc,'npv'), marg(pk,ck,cc,'tfaust'), marg(pk,ck,cc,'mstat') /;);
putclose fm;

* -------------------------------------------------------------------------
* B. Terminal-value assumptions (15 ages, horizon 2055)
*   mu45   baseline: mu measured in 2045 (two passes)
*   mu40   mu measured in 2040
*   mu50   mu measured in 2050
*   mu55   mu measured in 2055, the last model year
*   mu1    price-taker ending value (mu = 1, one pass)
*   muit   mu iterated from 2045 until it stops changing
*   none   no ending value at all
* -------------------------------------------------------------------------
Set tv / mu45, mu40, mu50, mu55, mu1, muit, none /;
Parameter term(tv,cc,*), tpath(tv,cc,y,*), mrfold;
Scalar it;
loop((tv,cc),
   gam = 0;  if(sameas(cc,'exp'), gam = 0.001);
   termw = 1;  ymu(y) = yref(y);
   if(sameas(tv,'mu40'), ymu(y) = no; ymu('2040') = yes;);
   if(sameas(tv,'mu50'), ymu(y) = no; ymu('2050') = yes;);
   if(sameas(tv,'mu55'), ymu(y) = no; ymu('2055') = yes;);
   if(sameas(tv,'none'), termw = 0;);
   if(sameas(tv,'mu1') or sameas(tv,'none'),
      mrf = 1;
$     include calc.gms
      solve bourbon_dyn using qcp maximizing NPV;
   else
$     include solve_scen.gms
   );
   if(sameas(tv,'muit'),
      it = 0;
      repeat(
         mrfold = mrf;
         mrfden = sum((a,y)$ymu(y), pInt(a,y)*Q(a)*SELL.l(a,y));
         mrf$(mrfden > 0) = sum((a,y)$ymu(y), (pInt(a,y) - 2*pBase(a)*slope*SELL.l(a,y)/K)*Q(a)*SELL.l(a,y))/mrfden;
$        include calc.gms
         solve bourbon_dyn using qcp maximizing NPV;
         it = it + 1;
      until (abs(mrf - mrfold) < 1e-6 or it >= 20));
      term(tv,cc,'iters') = it;
   );
   term(tv,cc,'mu')      = mrf;
   term(tv,cc,'pv2045')  = sum(yrep, disc(yrep)*(
                              sum(a, (pInt(a,yrep) - pBase(a)*slope*SELL.l(a,yrep)/K)*Q(a)*SELL.l(a,yrep))
                            - C*FILL.l(yrep) - h*(sum(a, INV.l(a,yrep) - SELL.l(a,yrep)) + FILL.l(yrep))))/1e6;
   term(tv,cc,'npv')     = NPV.l/1e6;
   term(tv,cc,'fills')   = sum(yrep, FILL.l(yrep));
   term(tv,cc,'sold2630')= sum((a,y)$(ord(y) <= 5), SELL.l(a,y));
   term(tv,cc,'util45')  = sum(yref, sum(a, INV.l(a,yref) - SELL.l(a,yref)) + FILL.l(yref))/K;
   term(tv,cc,'age45')   = sum(yref, SALEAGE(yref));
   term(tv,cc,'levstar') = LEVstar;
   term(tv,cc,'mstat')   = bourbon_dyn.modelstat;
   tpath(tv,cc,y,'fill') = FILL.l(y);
   tpath(tv,cc,y,'sold') = sum(a, SELL.l(a,y));
   tpath(tv,cc,y,'util') = (sum(a, INV.l(a,y) - SELL.l(a,y)) + FILL.l(y))/K;
);
termw = 1;  ymu(y) = yref(y);  gam = 0;

File ft / 'results/robust_terminal.csv' /;  ft.pc = 5;  ft.nd = 4;
put ft 'variant','case','mu','iters','pv2026_45_musd','npv_musd','fills2026_45','sold2026_30','util45','age45','levstar','mstat' /;
loop((tv,cc), put tv.tl, cc.tl, term(tv,cc,'mu'), term(tv,cc,'iters'), term(tv,cc,'pv2045'), term(tv,cc,'npv'),
     term(tv,cc,'fills'), term(tv,cc,'sold2630'), term(tv,cc,'util45'), term(tv,cc,'age45'),
     term(tv,cc,'levstar'), term(tv,cc,'mstat') /;);
putclose ft;
File ftp / 'results/robust_terminal_paths.csv' /;  ftp.pc = 5;  ftp.nd = 4;
put ftp 'variant','case','year','fill','sold','util' /;
loop((tv,cc,y), put tv.tl, cc.tl, y.tl, tpath(tv,cc,y,'fill'), tpath(tv,cc,y,'sold'), tpath(tv,cc,y,'util') /;);
putclose ftp;

* -------------------------------------------------------------------------
* C. Cross-age substitution: price of age a falls by
*    beta*pBase(a)*(S(a) + sig*sum of other ages' sales)/K
* -------------------------------------------------------------------------
Set sk / s0, s25, s50 /;
Parameter sv(sk) / s0 0, s25 0.25, s50 0.5 /, sub(sk,cc,*), submix(sk,cc,a);
loop((sk,cc),
   sig = sv(sk);  gam = 0;  if(sameas(cc,'exp'), gam = 0.001);
$  include solve_scen.gms
   sub(sk,cc,'util45') = sum(yref, sum(a, INV.l(a,yref) - SELL.l(a,yref)) + FILL.l(yref))/K;
   sub(sk,cc,'sold45') = sum((a,yref), SELL.l(a,yref));
   sub(sk,cc,'age45')  = sum(yref, SALEAGE(yref));
   sub(sk,cc,'fills')  = sum(yrep, FILL.l(yrep));
   sub(sk,cc,'npv')    = NPV.l/1e6;
   sub(sk,cc,'mu')     = mrf;
   sub(sk,cc,'mstat')  = bourbon_dyn.modelstat;
   submix(sk,cc,a)     = sum(yref, SELL.l(a,yref));
);
sig = 0;  gam = 0;
File fs / 'results/robust_subst.csv' /;  fs.pc = 5;  fs.nd = 4;
put fs 'sigma','case','util45','sold45','age45','fills','npv_musd','mu','mstat';
loop(a, put a.tl);
put /;
loop((sk,cc), put sv(sk), cc.tl, sub(sk,cc,'util45'), sub(sk,cc,'sold45'), sub(sk,cc,'age45'), sub(sk,cc,'fills'),
     sub(sk,cc,'npv'), sub(sk,cc,'mu'), sub(sk,cc,'mstat');
     loop(a, put submix(sk,cc,a)); put /;);
putclose fs;
