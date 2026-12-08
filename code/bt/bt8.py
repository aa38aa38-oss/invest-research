import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt6.py').read())
import numpy as np
def ew(cond,h=12,u=None):
    u=U if u is None else u
    Fh=fwd(h);xs=[];ys=[]
    for t in range(24,T-h):
        ok=u[t]&~np.isnan(Fh[t]); c=ok&cond(t)
        if c.sum()<5: continue
        xs.append(np.median(Fh[t][c])-np.median(Fh[t][ok]));ys.append(ym[t][0])
    xs=np.array(xs);ys=np.array(ys)
    return '%+.1f (月數%d, 正的月份%.0f%%) 17-21:%+.1f 22-26:%+.1f'%(xs.mean()*100,len(xs),(xs>0).mean()*100,xs[ys<=2021].mean()*100,xs[ys>=2022].mean()*100)
d=lambda t:(DD[t]<=-0.2)&~np.isnan(R6[t])
print('每個月份權重相同，回落>=20%，未來12個月超額中位的平均')
print('不檢查           ',ew(d))
print('排除下修>10%     ',ew(lambda t:d(t)&(R6[t]>-0.10)))
print('只看下修>10%     ',ew(lambda t:d(t)&(R6[t]<=-0.10)))
print('排除下修>3%      ',ew(lambda t:d(t)&(R6[t]>-0.03)))
print('成長股 不檢查    ',ew(lambda t:d(t)&GROW[t]))
print('成長股 排除下修>10%',ew(lambda t:d(t)&GROW[t]&(R6[t]>-0.10)))
print('成長股 只看下修>10%',ew(lambda t:d(t)&GROW[t]&(R6[t]<=-0.10)))
print('前300 不檢查     ',ew(d,u=LG))
print('前300 排除下修>10%',ew(lambda t:d(t)&(R6[t]>-0.10),u=LG))
print('前300 只看下修>10%',ew(lambda t:d(t)&(R6[t]<=-0.10),u=LG))
