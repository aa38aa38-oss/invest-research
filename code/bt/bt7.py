import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt6.py').read())
import numpy as np
print('回落>=20% 的股票，依預估修正，不同持有期間的「平均超額」（每月同權，避免大月份主導）')
for nm,cond in (('下修>10%',lambda t:R6[t]<=-0.10),('持平±3%',lambda t:np.abs(R6[t])<0.03),('上修>10%',lambda t:R6[t]>=0.10)):
    out=[]
    for h in (1,3,6,12):
        Fh=fwd(h);xs=[]
        for t in range(24,T-h):
            ok=U[t]&~np.isnan(Fh[t])
            c=ok&(DD[t]<=-0.2)&~np.isnan(R6[t])&cond(t)
            if c.sum()<5: continue
            xs.append(np.median(Fh[t][c])-np.median(Fh[t][ok]))
        out.append('%d月:%+.1f'%(h,np.mean(xs)*100))
    print(nm,' '.join(out))
