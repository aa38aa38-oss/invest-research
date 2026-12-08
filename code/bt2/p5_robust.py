import sys;sys.path.insert(0,sys.argv[1])
from lib import *
import pickle,collections
FAC=pickle.load(open(sys.argv[1]+'/fac.pkl','rb')); globals().update(FAC)
U=COV
print('== N4 變化版（分析師覆蓋股，每季換）')
report('N4 原版',lambda t:(NH[t]==1)&(R6[t]>=0.03)&(P6[t]>0),U)
report('不要股價條件',lambda t:(NH[t]==1)&(R6[t]>=0.03),U)
report('不要上修條件',lambda t:(NH[t]==1)&(P6[t]>0),U)
report('上修≥0',lambda t:(NH[t]==1)&(R6[t]>=0)&(P6[t]>0),U)
report('上修≥10%',lambda t:(NH[t]==1)&(R6[t]>=0.1)&(P6[t]>0),U)
report('單月營收創12月新高版',lambda t:(REVNEW[t]==1)&(R6[t]>=0.03)&(P6[t]>0),U)
report('營收加速>0版',lambda t:(ACC[t]>0)&(R6[t]>=0.03)&(P6[t]>0),U)
report('從2018起算',lambda t:(NH[t]==1)&(R6[t]>=0.03)&(P6[t]>0),U,start=27)
# yearly excess & contribution
sel=lambda t:(NH[t]==1)&(R6[t]>=0.03)&(P6[t]>0)
contrib=collections.Counter(); cnt=collections.Counter(); yr=collections.defaultdict(list)
for t in range(36,T-3,3):
    ok=U[t]&np.isfinite(F[3][t])&sel(t); n=ok.sum()
    if n<3: continue
    r=np.clip(F[3][t][ok],-1,5)
    yr[ym[t][0]].append((r.mean(),IF[3][t]))
    for s,x in zip(np.where(ok)[0],r): contrib[s]+=x/n; cnt[s]+=1
print('\n逐年：策略 vs 大盤（每季報酬連乘）')
for y,v in sorted(yr.items()):
    a=np.prod([1+x for x,_ in v])-1;b=np.prod([1+z for _,z in v])-1
    print(' %d 策略%+6.1f%% 大盤%+6.1f%% 差%+6.1f'%(y,a*100,b*100,(a-b)*100))
print('\n貢獻最大的10檔（各季報酬/持股數 加總）:',[(name_of[codes[s]],round(c*100,1),cnt[s]) for s,c in contrib.most_common(10)])
print('入選過的不同股票數',len(cnt))
top5=set(s for s,_ in contrib.most_common(5))
report('排除貢獻前5檔',lambda t:sel(t)&~np.isin(np.arange(S),list(top5)),U)
top10=set(s for s,_ in contrib.most_common(10))
report('排除貢獻前10檔',lambda t:sel(t)&~np.isin(np.arange(S),list(top10)),U)
# hold 6m / 12m versions
for h in (6,12):
    per=[];idx=[]
    for t in range(36,T-h,h):
        ok=U[t]&np.isfinite(F[h][t])&sel(t)
        if ok.sum()<3: continue
        per.append(np.clip(F[h][t][ok],-1,5).mean()-0.006);idx.append(IF[h][t])
    per=np.array(per);idx=np.array(idx); yrs=len(per)*h/12
    print('每%d個月換：年化 %+.1f%% vs 大盤 %+.1f%% 贏的期數 %.0f%%'%(h,(np.prod(1+per)**(1/yrs)-1)*100,(np.prod(1+idx)**(1/yrs)-1)*100,(per>idx).mean()*100))
