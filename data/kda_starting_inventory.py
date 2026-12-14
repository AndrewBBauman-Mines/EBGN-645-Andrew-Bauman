import numpy as np
from scipy.optimize import brentq
# KDA calendar-year bourbon fills (million barrels)
F={2009:0.9,2010:0.95,2011:1.0,2012:1.1,2013:1.2,2014:1.306375,2015:1.886821,2016:1.586541,2017:1.715541,
   2018:2.1,2019:2.122954,2020:2.437603,2021:2.619633,2022:2.7,2023:3.2,2024:3.03}
F2025=2.2   # not reported by KDA; ~28% cut (Venture First estimate)
inv2025=16.1; young=11.4   # KDA: Jan 1 2025 inventory, and barrels from past 4 years
s14=young/sum(F[y] for y in range(2021,2025))
def prof(h):
    return {a: F[2025-a]*s14*((1-h)**max(a-4,0) if a>4 else 1) for a in range(1,17)}
h=brentq(lambda h: sum(prof(h).values())-inv2025,0.01,0.99)
p25=prof(h)
# roll forward to Jan 1 2026
p26={1:F2025*s14**0.25}
for a,v in p25.items():
    na=a+1
    if na>16: continue
    p26[na]=v*((1-h) if na>4 else s14**0.25)
tot=sum(p26.values()); W2025=inv2025+F2025-tot
print(f"survival ages1-4 {s14:.3f}  hazard after 4 {h:.3f}  inv2026 {tot:.2f}M  implied 2025 withdrawals {W2025:.2f}M")
# lump 15+ into 15
sh={a:p26[a] for a in range(1,15)}; sh[15]=sum(v for a,v in p26.items() if a>=15)
for a in sh: sh[a]/=tot
r={a:round(v,3) for a,v in sh.items()}
r[5]+= round(1-sum(r.values()),3)
for a in r: print(a, 2026-a, f"{p26.get(a,0):.3f}M", r[a])
print(sum(r.values()))
print("---- 2025 withdrawals held at 1.25M (2024: 1.23M)")
def roll(h2):
    q={1:F2025*s14**0.25}
    for a,v in p25.items():
        na=a+1
        if na<=16: q[na]=v*((1-h2) if na>4 else s14**0.25)
    return q
h2=brentq(lambda x: inv2025+F2025-sum(roll(x).values())-1.25,0.0,0.99)
q=roll(h2); tot=sum(q.values())
print(f"2025 hazard {h2:.3f}  inv2026 {tot:.2f}M")
sh={a:q[a] for a in range(1,15)}; sh[15]=sum(v for a,v in q.items() if a>=15)
r={a:round(v/tot,3) for a,v in sh.items()}
r[5]=round(r[5]+1-sum(r.values()),3)
import json
for a in r: print(a, 2026-a, f"{sh[a]:.3f}M", r[a])
print(round(sum(r.values()),3)); json.dump({"shares":r,"hazard_stock":h,"hazard_2025":h2,"inv2026":tot,"s14":s14,"mbarrels":sh},open("i0.json","w"))
