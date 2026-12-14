* =========================================================================
* solve_scen.gms  -  solve one scenario with the current scalar values.
* Two solves: the first sets the terminal value with price-taker prices;
* the second rescales terminal prices by the model's own marginal-revenue
* ratio in the last reported year, so the end of the horizon is consistent
* with the demand slope.
* =========================================================================
mrf = 1;
$include calc.gms
solve bourbon_dyn using qcp maximizing NPV;

* mu = (sum over ages of marginal revenue x sales) / (sum of price x sales)
* in the year(s) ymu (2045 by default). With sig = 0 the marginal revenue
* of age a is (pInt - 2*pBase*slope*SELL/K)*Q.
mrfden = sum((a,y)$ymu(y), pInt(a,y)*Q(a)*SELL.l(a,y));
mrf$(mrfden > 0) = sum((a,y)$ymu(y),
      (pInt(a,y) - pBase(a)*slope*(SELL.l(a,y) + sig*sum(s2$(not sameas(s2,a)), SELL.l(s2,y)))/K)*Q(a)*SELL.l(a,y)
    - slope/K*(pBase(a)*Q(a)*SELL.l(a,y) + sig*sum(s2$(not sameas(s2,a)), pBase(s2)*Q(s2)*SELL.l(s2,y)))*SELL.l(a,y)
                  ) / mrfden;
$include calc.gms
solve bourbon_dyn using qcp maximizing NPV;
