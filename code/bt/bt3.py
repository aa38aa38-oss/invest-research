import io,contextlib,sys
buf=io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(open('bt.py').read())
import numpy as np
with np.errstate(all='ignore'):
    g_now=Cv/np.vstack([np.full((12,Cv.shape[1]),np.nan),Cv[:-12]])-1      # est(cur yr) vs 12m ago (prev yr est)
    g_prev=np.vstack([np.full((12,Cv.shape[1]),np.nan),g_now[:-12]])
    g_fwd=Nv/Cv-1
ok=(Cv>0)&(Nv>0)
GROW=ok&(g_now>=0.10)&(g_prev>=0.10)&(g_fwd>=0.10)&(Pv>=10)
# cyclical/unstable: any of last 3 yoy declines
print('成長股定義：連續兩年預估EPS年增>=10% 且 明年預估再增>=10%')
print('成長股 股·月數',int(GROW.sum()),' 佔可判定',round(GROW.sum()/ (ok&(g_prev==g_prev)&(Pv>=10)).sum()*100,1),'%')
yrs=np.array([y for y,m in ym])
for y in range(2019,2027): print(y,'成長股檔數(年中)',int(GROW[[i for i,(yy,mm) in enumerate(ym) if yy==y and mm==6][0]].sum()))
NON=mask&ok&~np.isnan(g_prev)&~GROW
def run(sel,title,h):
    print('\n==',title,'未來',h,'個月')
    print('%-10s %6s %8s %9s %8s %7s'%('修正','樣本','中位報酬','超額中位','最差10%','勝率'))
    for i,l in enumerate(labs):
        m=sel&(R6>bins[i])&(R6<=bins[i+1])&~np.isnan(F[h])&~np.isnan(EX[h])
        n=m.sum()
        if n<30: print(l,n,'樣本太少');continue
        x=F[h][m];e=EX[h][m]
        print('%-10s %6d %7.1f%% %8.1f %7.1f%% %6.0f%%'%(l,n,np.median(x)*100,np.median(e)*100,np.percentile(x,10)*100,(x>0).mean()*100))
    m=sel&~np.isnan(R6)&~np.isnan(F[h])&~np.isnan(EX[h])
    x=F[h][m];e=EX[h][m]
    print('%-10s %6d %7.1f%% %8.1f %7.1f%% %6.0f%%'%('全部',m.sum(),np.median(x)*100,np.median(e)*100,np.percentile(x,10)*100,(x>0).mean()*100))
for dd in (-0.2,):
    run(GROW&(DD<=dd),'【成長股】回落>=20%',12)
    run(NON&(DD<=dd),'【非成長股】回落>=20%',12)
run(GROW&(DD<=-0.3),'【成長股】回落>=30%',12)
run(GROW&(DD<=-0.2)&(yrs<=2021)[:,None],'【成長股】回落>=20% 2017-2021',12)
run(GROW&(DD<=-0.2)&(yrs>=2022)[:,None],'【成長股】回落>=20% 2022-2026',12)
run(GROW&HL,'【成長股】低點墊高',6)
run(NON&HL,'【非成長股】低點墊高',6)
# plain dip vs not dip for growth
print('\n== 成長股 回落程度 → 未來12個月')
for lo,hi in ((-0.1,0.01),(-0.2,-0.1),(-0.3,-0.2),(-0.4,-0.3),(-1,-0.4)):
    for nm,S in (('成長',GROW),('非成長',NON)):
        m=S&(DD>lo)&(DD<=hi)&~np.isnan(F[12])&~np.isnan(EX[12])
        if m.sum()<30: continue
        print('%s 回落%d~%d%% n=%d 中位%.1f%% 超額%.1f 最差10%% %.1f%% 勝率%.0f%%'%(nm,-hi*100,-lo*100,m.sum(),np.median(F[12][m])*100,np.median(EX[12][m])*100,np.percentile(F[12][m],10)*100,(F[12][m]>0).mean()*100))
# add-on rule: grow, dip20, then add only if R6>-10% vs not
print('\n== 規則：成長股回落>=20%')
base=GROW&(DD<=-0.2)&~np.isnan(R6)&~np.isnan(F[12])&~np.isnan(EX[12])
for nm,m in (('不檢查',base),('下修未超過10%才買',base&(R6>-0.10)),('下修>10%',base&(R6<=-0.10)),('預估上修才買(>0)',base&(R6>0)),('上修>10%',base&(R6>0.10))):
    print('%-14s n=%d 超額%.1f 中位%.1f%% 最差10%% %.1f%% 勝率%.0f%%'%(nm,m.sum(),np.median(EX[12][m])*100,np.median(F[12][m])*100,np.percentile(F[12][m],10)*100,(F[12][m]>0).mean()*100))
# cases
for code in ('2330','2454','3711','2382','3231'):
    pass
