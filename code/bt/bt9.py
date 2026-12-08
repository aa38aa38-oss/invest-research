import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt6.py').read())
import numpy as np
tri=json.load(open('../idx/tri.json'))
days=[]
for k,v in tri.items():
    for d,x in v:
        yy,mm,dd=d.split('/'); days.append(('%d%s%s'%(int(yy)+1911,mm,dd),x))
days.sort()
I=np.full(T,np.nan)
for t,pd_ in enumerate(pdate):
    c=[x for d,x in days if d<=pd_]
    I[t]=c[-1] if c else np.nan
print('指數對齊檢查', pdate[0],I[0], pdate[-1],I[-1], '缺', int(np.isnan(I).sum()))
def ifwd(h):
    r=np.full(T,np.nan)
    for t in range(T-h): r[t]=I[t+h]/I[t]-1
    return r
IF={h:ifwd(h) for h in (1,3,6,12)}
print('\n== 每年：加權報酬指數 vs 「一般股票」(中位數) 12月報酬（1月底買到隔年1月底）')
for t in range(T-12):
    if ym[t][1]==12:
        ok=mask[t]&~np.isnan(F[12][t])
        print(ym[t][0]+1,'年  指數 %+.1f%%   一般股票中位 %+.1f%%   等權平均 %+.1f%%'%(IF[12][t]*100,np.median(F[12][t][ok])*100,np.mean(np.clip(F[12][t][ok],-1,5))*100))
F[1]=fwd(1)
XI={h:F[h]-IF[h][:,None] for h in IF}
def tab(sel,h,title):
    print('\n==',title,'未來',h,'個月（超額＝個股報酬−加權報酬指數）')
    print('%-10s %6s %9s %9s %7s | %s'%('修正','樣本','舊超額','對指數超額','贏指數','每月一票'))
    for i,l in enumerate(labs+['全部']):
        def c(t):
            base=sel[t]&~np.isnan(F[h][t])&~np.isnan(R6[t])&~np.isnan(XI[h][t])
            return base if l=='全部' else base&(R6[t]>bins[i])&(R6[t]<=bins[i+1])
        m=np.array([c(t) for t in range(T)])
        n=m.sum()
        if n<30: print(l,n,'樣本少');continue
        mt=[np.median(XI[h][t][m[t]]) for t in range(T) if m[t].sum()>=5]
        print('%-10s %6d %8.1f %9.1f %6.0f%% | %+.1f (%d月, 贏的月份%.0f%%)'%(l,n,np.median(EX[h][m])*100,np.median(XI[h][m])*100,(XI[h][m]>0).mean()*100,np.mean(mt)*100,len(mt),(np.array(mt)>0).mean()*100))
tab(mask&(DD<=-0.2),12,'左側：回落>=20%')
tab(GROW&(DD<=-0.2),12,'左側：成長股 回落>=20%')
tab(GROW&(DD<=-0.3),12,'左側：成長股 回落>=30%')
tab(mask&HL,6,'右側：低點墊高')
# long-only strategies vs index, rebalance every 3 months, cost 0.6% per rebalance (round trip, assume full turnover)
print('\n== 只做多組合，每3個月換股，等權，2019/01 起；成本：每次換股扣 0.6%（假設全部換掉）')
def strat(cond,u=U,h=3,cost=0.006,start=24):
    eq=1;ie=1;n=[];per=[]
    for t in range(start,T-h,h):
        Fh=F.get(h) if h in F else fwd(h)
        ok=u[t]&~np.isnan(Fh[t])&cond(t)
        if ok.sum()<5: r=0
        else: r=np.mean(np.clip(Fh[t][ok],-1,5))-cost
        eq*=1+r; ie*=1+IF[h][t]; n.append(ok.sum()); per.append(r-IF[h][t])
    yrs=len(n)*h/12
    per=np.array(per)
    return '年化 %+.1f%% vs 指數 %+.1f%%｜贏指數的季度 %.0f%%｜平均持股 %d 檔'%((eq**(1/yrs)-1)*100,(ie**(1/yrs)-1)*100,(per>0).mean()*100,np.mean(n))
print('全部股票等權(基準)        ',strat(lambda t:np.ones(Pv.shape[1],bool),cost=0))
print('上修>=10% 且 6月股價漲     ',strat(lambda t:(R6[t]>=0.10)&(P6[t]>0)))
print('R6 前20% 且 6月股價漲      ',strat(lambda t:(R6[t]>=np.nanpercentile(R6[t][U[t]],80))&(P6[t]>0)))
print('前300檔：上修>=10% 且 股價漲',strat(lambda t:(R6[t]>=0.10)&(P6[t]>0),u=LG))
print('前300檔：R6 前20%且股價漲   ',strat(lambda t:(R6[t]>=np.nanpercentile(R6[t][LG[t]],80))&(P6[t]>0),u=LG))
print('成長股 且 預估上修>=3%      ',strat(lambda t:GROW[t]&(R6[t]>=0.03)))
print('回落>=20% 不檢查(左側對照)  ',strat(lambda t:DD[t]<=-0.2))
