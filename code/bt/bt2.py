import io,contextlib,sys
sys.path.insert(0,'/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt')
with contextlib.redirect_stdout(io.StringIO()):
    import bt
from bt import *
import numpy as np
def stat(sel,Rm,h,tag,cols=None,tsl=None):
    out=[]
    S=sel.copy()
    if cols is not None:
        mk=np.zeros(S.shape[1],bool); mk[:cols]=True; S=S&mk[None,:]
    if tsl is not None:
        tm=np.zeros(S.shape[0],bool); tm[tsl]=True; S=S&tm[:,None]
    for i,l in enumerate(labs):
        m=S&(Rm>bins[i])&(Rm<=bins[i+1])&~np.isnan(F[h])&~np.isnan(EX[h])
        n=m.sum()
        if n<30: out.append((l,n)+(None,)*6); continue
        x=F[h][m]; e=EX[h][m]
        out.append((l,n,round(np.median(x)*100,1),round(np.median(e)*100,1),round(np.percentile(x,10)*100,1),round(np.percentile(x,25)*100,1),round((x>0).mean()*100),round((e>0).mean()*100)))
    print('\n==',tag,'| 未來',h,'月')
    print('%-10s %6s %7s %8s %7s %7s %6s %8s'%('分組','N','中位%','超額中位%','p10%','p25%','勝率%','贏大盤%'))
    for r in out: print('%-10s %6s %7s %8s %7s %7s %6s %8s'%r)
# R6 with base filter: need base est >=1 : recompute mask from R6 where est(t-6)>=1
base_ok=np.ones(R6.shape,bool)
for t in range(6,T):
    Ty=target(t); b=est(t-6,Ty); base_ok[t]=(b>=1)
dip=mask&(DD<=-0.2)&~np.isnan(R6)
print('### 左側：回落>=20%（12M高點），加入 EPS 基期>=1 元')
stat(dip&base_ok,R6,12,'全樣本(基期>=1)')
stat(dip&base_ok,R6,12,'大型股代理(前150檔)',cols=150)
stat(dip&base_ok,R6,12,'2017-2021 發生',tsl=list(range(0,60)))
stat(dip&base_ok,R6,12,'2022-2026 發生',tsl=list(range(60,108)))
stat(dip&base_ok,R6,6,'全樣本(基期>=1) 6個月')
print('\n### 全市場基準(無條件) 12M')
allm=mask&base_ok&~np.isnan(R6)
stat(allm,R6,12,'全市場 基期>=1')
stat(allm,R6,12,'大型股前150',cols=150)
# 2-way: dip x revision groups simplified for rule comparison
def rule(name,m,h=12):
    m=m&~np.isnan(F[h])&~np.isnan(EX[h]); x=F[h][m]; e=EX[h][m]
    print('%-28s N=%6d 中位%5.1f 超額中位%5.1f p10 %6.1f 勝率%3d%% 贏大盤%3d%%'%(name,m.sum(),np.median(x)*100,np.median(e)*100,np.percentile(x,10)*100,(x>0).mean()*100,(e>0).mean()*100))
print('\n### 規則比較（回落>=20%，未來12個月）')
d=dip&base_ok
rule('A 越跌就買(不檢查)',d)
rule('B 下修未超過10%才買',d&(R6>-0.10))
rule('C 下修未超過3%才買',d&(R6>-0.03))
rule('D 只買下修>10%的(反向)',d&(R6<=-0.10))
rule('E 上修>10%才買',d&(R6>0.10))
print('\n大型股前150:')
mk=np.zeros(R6.shape[1],bool); mk[:150]=True
dd=d&mk[None,:]
rule('A 越跌就買',dd); rule('B 下修未超過10%',dd&(R6>-0.10)); rule('C 下修未超過3%',dd&(R6>-0.03)); rule('D 下修>10%',dd&(R6<=-0.10)); rule('E 上修>10%',dd&(R6>0.10))
# 右側
print('\n### 右側：低點墊高 vs 非，未來6個月')
hlm=mask&base_ok&~np.isnan(R6)
for nm,sel in (('低點墊高',hlm&HL),('非低點墊高',hlm&~HL)):
    for lab,cond in (('全部',np.ones_like(R6,bool)),('R6>=+3%',R6>=0.03),('R6<=-10%',R6<=-0.10)):
        m=sel&cond&~np.isnan(F[6])&~np.isnan(EX[6]); x=F[6][m]; e=EX[6][m]
        print('%-8s %-9s N=%6d 中位%5.1f 超額中位%5.1f p10 %6.1f 勝率%3d%% 贏大盤%3d%%'%(nm,lab,m.sum(),np.median(x)*100,np.median(e)*100,np.percentile(x,10)*100,(x>0).mean()*100,(e>0).mean()*100))
print('\n### 兩檔個案：2330、2454 每年年底的 預估修正(R6) 與 後12月報酬')
for code in ('2330','2454'):
    j=codes.index(code); print(code,name_of.get(code))
    for t in range(12,T-12,6):
        r=R6[t,j]; print('  ',pdate[t],'價',round(Pv[t,j],0),'R6',None if np.isnan(r) else round(r*100,1),'DD',None if np.isnan(DD[t,j]) else round(DD[t,j]*100),'後12月',round(F[12][t,j]*100,0))
