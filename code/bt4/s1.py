exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt4/ix.py').read())
print('資料',dates[0],'~',dates[-1],n,'天')
st=60
def dedupe(sig,cool=20):
    ev=[];last=-999
    for t in range(st,n):
        if sig[t] and t-last>cool: ev.append(t); last=t
    return np.array(ev,int)
base={h:np.nanmean(FW[h][st:]) for h in HS}; bwin={h:np.nanmean(FW[h][st:]>0) for h in HS}
def rep(name,ev):
    s='%-38s 次數%3d｜'%(name,len(ev))
    for h in HS:
        x=FW[h][ev]; x=x[np.isfinite(x)]
        s+=' %d天後 平均%+5.1f%%(多%+5.1f) 勝率%3.0f%% |'%(h,x.mean()*100,(x.mean()-base[h])*100,(x>0).mean()*100) if len(x) else ''
    print(s)
print('%-38s       ｜'%'【任何一天買（基準）】'+''.join(' %d天後 平均%+5.1f%%           勝率%3.0f%% |'%(h,base[h]*100,bwin[h]*100) for h in HS))
low=lambda k:np.array([C[t]<C[t-k:t].min() if t>=k else False for t in range(n)])
body=(O-C)/np.r_[np.nan,C[:-1]]
S={}
S['A1 破前低：創20日新低']=low(20)
S['A2 破前低：創60日新低']=low(60)
S['A3 破前低：創120日新低']=low(120)
for th in (0.02,0.03):
    bk=(C<O)&(body>=th)
    S['B1 大黑K(實體≥%d%%)當天收盤買'%(th*100)]=bk
    S['B2 大黑K(實體≥%d%%)隔天收盤買'%(th*100)]=np.r_[False,bk[:-1]]
    S['B3 大黑K(實體≥%d%%)後隔天再跌才買'%(th*100)]=np.r_[False,bk[:-1]]&(ret<0)
for th in (0.03,0.05):
    S['B4 單日跌≥%d%%隔天收盤買'%(th*100)]=np.r_[False,(ret<=-th)[:-1]]
below=C<MA60
S['C1 跌破季線當天']=below&np.r_[False,~below[:-1]]
rec=np.zeros(n,bool)
for t in range(st,n):
    if C[t]>MA60[t] and C[t-1]<=MA60[t-1]:
        # had been below within last 20 days
        rec[t]=below[t-20:t].any()
S['C2 跌破季線後20日內收回']=rec
rec2=np.zeros(n,bool)
for t in range(st,n):
    if C[t]>MA60[t] and C[t-1]<=MA60[t-1]:
        k=t-1
        while k>0 and below[k]: k-=1
        mn=C[k+1:t].min(); rec2[t]=(mn<=MA60[k+1]*0.95)   # 跌破後最深曾低於季線5%以上
S['C3 收回季線(先前曾跌破季線5%以上)']=rec2
dd=C/np.maximum.accumulate(C)-1
S['D1 破60日新低＋大黑K(≥2%)']=low(60)&(C<O)&(body>=0.02)
S['D2 破60日新低 且 距高點≥10%']=low(60)&(dd<=-0.10)
S['D3 大黑K(≥2%) 且 距高點≥10%']=(C<O)&(body>=0.02)&(dd<=-0.10)
S['D4 收回季線＋距高點曾≥10%']=rec&(np.array([dd[max(0,t-40):t+1].min() for t in range(n)])<=-0.10)
for k,v in S.items(): rep(k,dedupe(v))
print('\n事件日期：')
for k in ['B2 大黑K(實體≥3%)隔天收盤買','C3 收回季線(先前曾跌破季線5%以上)','D2 破60日新低 且 距高點≥10%']:
    ev=dedupe(S[k]); print(k,' '.join('%s(%+.0f%%)'%(dates[t][2:],FW[120][t]*100) if np.isfinite(FW[120][t]) else dates[t][2:] for t in ev))
