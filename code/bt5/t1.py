exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt5/sig.py').read())
H=4
F=np.full((NW,S),np.nan); F[:-H]=CA[H:]/CA[:-H]-1
IF=np.full(NW,np.nan); IF[:-H]=IW[H:]/IW[:-H]-1
yrw=np.array([int(l[:4]) for l in wl])
st=60; samp=range(st,NW-H,H)
def binary(name,X,U):
    d=[];ex=[];ys=[];n=[]
    for w in samp:
        ok=U[w]&np.isfinite(F[w])
        a=ok&X[w]
        if a.sum()<5: continue
        f=np.clip(F[w],-0.9,5)
        d.append(f[a].mean()-f[ok].mean()); ex.append(f[a].mean()-IF[w]); ys.append(yrw[w]); n.append(a.sum())
    d=np.array(d);ex=np.array(ex);ys=np.array(ys)
    t=d.mean()/d.std()*np.sqrt(len(d)); k=52/H
    yy=' '.join('%d:%+.0f'%(y%100,d[ys==y].mean()*k*100) for y in sorted(set(ys)))
    print('%-34s 比平均%+5.2f%%/4週(年化%+5.1f) t=%4.1f 正%3.0f%%｜比大盤 年化%+5.1f｜檔數%4.0f｜%s'%(name,d.mean()*100,d.mean()*k*100,t,(d>0).mean()*100,ex.mean()*k*100,np.mean(n),yy))
def quint(name,X,U,hi=True):
    for q,lab in ((80,'高20%'),(20,'低20%')):
        d=[];ys=[]
        for w in samp:
            ok=U[w]&np.isfinite(F[w])&np.isfinite(X[w])
            if ok.sum()<50: continue
            v=X[w][ok]; f=np.clip(F[w][ok],-0.9,5); c=np.percentile(v,q)
            m=v>=c if q==80 else v<=c
            d.append(f[m].mean()-f.mean()); ys.append(yrw[w])
        d=np.array(d);ys=np.array(ys);k=52/H
        yy=' '.join('%d:%+.0f'%(y%100,d[ys==y].mean()*k*100) for y in sorted(set(ys)))
        print('%-28s %s 比平均%+5.2f%%/4週(年化%+5.1f) t=%4.1f 正%3.0f%%｜%s'%(name,lab,d.mean()*100,d.mean()*k*100,d.mean()/d.std()*np.sqrt(len(d)),(d>0).mean()*100,yy))
for un,U in (('有分析師追蹤',COVw&V),('全市場(股價≥10)',V)):
    print('\n######',un,'｜每4週取樣，下4週報酬；2018/02~2026/11')
    print('-- A 創新高')
    binary('A1 創52週新高(週最高價)',NH52,U)
    binary('A2 創新高時 大盤距高點≥5%',LEAD5,U)
    binary('A3 大盤26週內曾跌≥10%且未回高點，個股先創新高',LEAD10,U)
    binary('A4 相對強弱線(個股÷大盤)創52週新高',RSNH,U)
    print('-- B/C 跌得少、漲得多（過去52週）')
    quint('B 大盤下跌週，個股平均比大盤多',DC,U)
    quint('C 大盤上漲週，個股平均比大盤多',UC,U)
    S_=lambda w:None
    BC=np.zeros((NW,S),bool)
    for w in range(52,NW):
        ok=U[w]&np.isfinite(DC[w])&np.isfinite(UC[w])
        if ok.sum()<50: continue
        BC[w]=ok&(DC[w]>=np.percentile(DC[w][ok],60))&(UC[w]>=np.percentile(UC[w][ok],60))
    binary('B+C 兩者都在前40%',BC,U)
    print('-- D 一底比一底高（週最低價波段低點）')
    for k in (2,4):
        D1,D2,D3=SW[k]
        binary('D1 低點墊高(左右%d週)'%k,D1,U)
        binary('D2 低點墊高＋高點墊高(%d週)'%k,D2,U)
        binary('D3 連續3個低點墊高(%d週)'%k,D3,U)
    binary('對照：收盤價版低點墊高(舊D)',D,U)
