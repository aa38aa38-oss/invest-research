import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt3.py').read())
import collections
m=GROW&(DD<=-0.2)&~np.isnan(F[12])
ts,ss=np.where(m)
print('成長股回落>=20% 樣本',len(ts),'不同股票',len(set(ss)),'不同月份',len(set(ts)))
c=collections.Counter(ym[t][0] for t in ts);print('年度分布',sorted(c.items()))
cs=collections.Counter(ss);print('出現最多的股票',[(name_of.get(codes[s],codes[s]),n) for s,n in cs.most_common(8)])
# per-year median excess
for y in range(2018,2026):
    mm=[i for i,t in enumerate(ts) if ym[t][0]==y]
    if len(mm)>=15: print(y,len(mm),'超額中位%.1f'%(np.median(EX[12][ts[mm],ss[mm]])*100))
# cross-check: growth stock unconditional 12m excess
mg=GROW&~np.isnan(EX[12]);print('成長股不論回落 超額12M中位 %.1f n=%d'%(np.median(EX[12][mg])*100,mg.sum()))
