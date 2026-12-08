exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt4/s1.py').read().split("for k,v in S.items()")[0])
r=np.r_[0,R[1:]/R[:-1]-1]; cash=0.01/250
def sim(sig,base=0.7,hold=120,lev=1.0):
    w=np.full(n,base); until=-1
    for t in range(st,n):
        if sig[t]: until=t+hold
        w[t]=base+(1-base)*lev if t<=until else base
    eq=np.cumprod(1+w[st-1:-1]*r[st:]+(1-np.minimum(w[st-1:-1],1))*cash - np.maximum(w[st-1:-1]-1,0)*0.02/250)
    yrs=(n-st)/250; cg=eq[-1]**(1/yrs)-1; mdd=(eq/np.maximum.accumulate(eq)-1).min()
    return cg,mdd,w[st:].mean()
print('平常7成持股、3成現金；訊號出現就補到10成，抱120個交易日（約半年）再回到7成。現金年息1%')
for name,sg in [('永遠10成（基準）',np.ones(n,bool)),('永遠7成',np.zeros(n,bool)),('大黑K≥3%隔天買',S['B2 大黑K(實體≥3%)隔天收盤買']),
                ('大黑K≥2%後隔天再跌',S['B3 大黑K(實體≥2%)後隔天再跌才買']),('單日跌≥3%隔天買',S['B4 單日跌≥3%隔天收盤買']),
                ('破60日低且距高點≥10%',S['D2 破60日新低 且 距高點≥10%']),('收回季線＋曾距高點≥10%',S['D4 收回季線＋距高點曾≥10%']),
                ('三者任一（大黑K3%/破低-10%/收回季線）',S['B2 大黑K(實體≥3%)隔天收盤買']|S['D2 破60日新低 且 距高點≥10%']|S['D4 收回季線＋距高點曾≥10%'])]:
    cg,mdd,avg=sim(sg); print('%-36s 年化%+5.1f%% 最大回撤%4.0f%% 平均持股%3.0f%%'%(name,cg*100,mdd*100,avg*100))
# random-timing control: same number of signal days placed randomly
rng=np.random.default_rng(0); sg=S['B2 大黑K(實體≥3%)隔天收盤買']|S['D2 破60日新低 且 距高點≥10%']|S['D4 收回季線＋距高點曾≥10%']
k=len(dedupe(sg)); rs=[]
for i in range(300):
    z=np.zeros(n,bool); z[rng.choice(np.arange(st,n),k,replace=False)]=True; rs.append(sim(z)[0])
print('對照：同樣次數但隨機挑日子加碼 年化中位%+.1f%%（90%%區間 %+.1f ~ %+.1f）'%(np.median(rs)*100,np.percentile(rs,5)*100,np.percentile(rs,95)*100))
print('\n用正二加碼：平常10成0050，訊號出現改成13成曝險（多3成用正二/台指期），120天')
for name,sg in [('永遠10成',np.zeros(n,bool)),('三者任一→加到13成',sg)]:
    cg,mdd,avg=sim(sg,base=1.0,lev=0); 
    if name!='永遠10成':
        w=np.ones(n);until=-1
        for t in range(st,n):
            if sg[t]: until=t+120
            w[t]=1.3 if t<=until else 1.0
        eq=np.cumprod(1+w[st-1:-1]*r[st:]-np.maximum(w[st-1:-1]-1,0)*0.02/250); yrs=(n-st)/250
        cg=eq[-1]**(1/yrs)-1; mdd=(eq/np.maximum.accumulate(eq)-1).min(); avg=w[st:].mean()
    print('%-36s 年化%+5.1f%% 最大回撤%4.0f%% 平均曝險%3.0f%%'%(name,cg*100,mdd*100,avg*100))
