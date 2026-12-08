import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt5.py').read())
import numpy as np
P6=np.full(Pv.shape,np.nan)
for t in range(6,T): P6[t]=Pv[t]/Pv[t-6]-1
def cell(cond,u,h=1,start=24):
    Fh=fwd(h); xs=[]
    for t in range(start,T-h,h):
        ok=u[t]&~np.isnan(Fh[t])&~np.isnan(R6[t])&~np.isnan(P6[t])
        if ok.sum()<100: continue
        c=cond(t)&ok
        if c.sum()<5: continue
        xs.append(np.mean(Fh[t][c])-np.mean(Fh[t][ok]))
    x=np.array(xs);return '%+.2f%%/月 t=%.1f 月數%d'%(x.mean()*100,x.mean()/x.std()*np.sqrt(len(x)),len(x))
for nm,u in (('全市場',U),('前300檔',LG)):
    print('\n==',nm,'（每月重新挑，持有1個月，相對同月平均）')
    print('上修≥10% 且 近6月股價漲  ',cell(lambda t:(R6[t]>=0.10)&(P6[t]>0),u))
    print('上修≥10% 但 近6月股價跌  ',cell(lambda t:(R6[t]>=0.10)&(P6[t]<=0),u))
    print('上修≥10% 但 股價跌≥20%    ',cell(lambda t:(R6[t]>=0.10)&(P6[t]<=-0.2),u))
    print('下修≥10% 且 近6月股價漲  ',cell(lambda t:(R6[t]<=-0.10)&(P6[t]>0),u))
    print('下修≥10% 且 近6月股價跌  ',cell(lambda t:(R6[t]<=-0.10)&(P6[t]<=0),u))
    print('成長股 且 上修≥3%         ',cell(lambda t:GROW[t]&(R6[t]>=0.03),u))
    print('成長股 且 下修≥3%         ',cell(lambda t:GROW[t]&(R6[t]<=-0.03),u))
# quarterly holding check for R6 top quintile (lower turnover)
for h in (3,6):
    Fh=fwd(h);xs=[]
    for t in range(24,T-h,h):
        ok=U[t]&~np.isnan(Fh[t])&~np.isnan(R6[t])
        s=R6[t][ok];r=Fh[t][ok];c=np.percentile(s,[20,80])
        xs.append(np.mean(r[s>=c[1]])-np.mean(r[s<=c[0]]))
    x=np.array(xs);print('\nR6 高20%%-低20%%，每%d個月換一次：每期 %+.1f%%，正的比例 %.0f%%，期數 %d'%(h,x.mean()*100,(x>0).mean()*100,len(x)))
