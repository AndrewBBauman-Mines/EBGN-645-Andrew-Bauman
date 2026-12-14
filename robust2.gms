$title Pricing and fill-cost checks against bulk-market evidence
* =========================================================================
* robust2.gms  -  (1) price level x fill cost grid over the full range of
* observed bulk prices (48% to 140% of the calibrated curve); (2) the
* April 2025 bulk-market price curve (pBulk) at several fill costs.
*   gams robust2
* Writes results/robust_margin_wide.csv and results/robust_bulk.csv
* =========================================================================
$include model.gms
$if not dexist results $call mkdir results
$macro SALEAGE(yy) ((sum(a, age(a)*Q(a)*SELL.l(a,yy)) / max(1e-9, sum(a, Q(a)*SELL.l(a,yy))))$(sum(a, SELL.l(a,yy)) >= 1))
Set cc / base, exp /;

Set pk / p01*p14 /, ck / c01*c10 /;
Parameter pv(pk) / p01 0.50, p02 0.60, p03 0.70, p04 0.80, p05 0.85, p06 0.90, p07 0.95,
                   p08 1.00, p09 1.05, p10 1.10, p11 1.15, p12 1.20, p13 1.30, p14 1.40 /
          cv(ck) / c01 350, c02 400, c03 450, c04 500, c05 550, c06 585, c07 650, c08 700, c09 750, c10 800 /
          marg(pk,ck,cc,*);
loop((pk,ck,cc),
   pmult = pv(pk);  C = cv(ck);  gam = 0;  if(sameas(cc,'exp'), gam = 0.001);
$  include solve_scen.gms
   marg(pk,ck,cc,'util45') = sum(yref, sum(a, INV.l(a,yref) - SELL.l(a,yref)) + FILL.l(yref))/K;
   marg(pk,ck,cc,'fills')  = sum(yrep, FILL.l(yrep));
   marg(pk,ck,cc,'age45')  = sum(yref, SALEAGE(yref));
   marg(pk,ck,cc,'npv')    = NPV.l/1e6;
   marg(pk,ck,cc,'mstat')  = bourbon_dyn.modelstat;
);
pmult = 1;  C = C_def;  gam = 0;
File fm / 'results/robust_margin_wide.csv' /;  fm.pc = 5;  fm.nd = 4;
put fm 'pmult','C','case','util45','fills','age45','npv_musd','mstat' /;
loop((pk,ck,cc), put pv(pk), cv(ck), cc.tl, marg(pk,ck,cc,'util45'), marg(pk,ck,cc,'fills'),
     marg(pk,ck,cc,'age45'), marg(pk,ck,cc,'npv'), marg(pk,ck,cc,'mstat') /;);
putclose fm;

Set bk / c450, c525, c585 /;
Parameter bc(bk) / c450 450, c525 525, c585 585 /, bulk(bk,cc,*), bmix(bk,cc,a);
loop((bk,cc),
   usbulk = 1;  C = bc(bk);  gam = 0;  if(sameas(cc,'exp'), gam = 0.001);
$  include solve_scen.gms
   bulk(bk,cc,'util45') = sum(yref, sum(a, INV.l(a,yref) - SELL.l(a,yref)) + FILL.l(yref))/K;
   bulk(bk,cc,'age45')  = sum(yref, SALEAGE(yref));
   bulk(bk,cc,'age26')  = sum(y$(ord(y) = 1), SALEAGE(y));
   bulk(bk,cc,'fills')  = sum(yrep, FILL.l(yrep));
   bulk(bk,cc,'npv')    = NPV.l/1e6;
   bulk(bk,cc,'tfaust') = Tfaust;
   bulk(bk,cc,'cap45')  = sum(yref, eq_cap.m(yref)/disc(yref));
   bulk(bk,cc,'mstat')  = bourbon_dyn.modelstat;
   bmix(bk,cc,a)        = sum(yref, SELL.l(a,yref));
);
usbulk = 0;  C = C_def;  gam = 0;
File fb / 'results/robust_bulk.csv' /;  fb.pc = 5;  fb.nd = 4;
put fb 'C','case','util45','age26','age45','fills','npv_musd','tfaust','cap45','mstat';
loop(a, put a.tl);
put /;
loop((bk,cc), put bc(bk), cc.tl, bulk(bk,cc,'util45'), bulk(bk,cc,'age26'), bulk(bk,cc,'age45'), bulk(bk,cc,'fills'),
     bulk(bk,cc,'npv'), bulk(bk,cc,'tfaust'), bulk(bk,cc,'cap45'), bulk(bk,cc,'mstat');
     loop(a, put bmix(bk,cc,a)); put /;);
putclose fb;
