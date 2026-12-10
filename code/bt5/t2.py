exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt5/sig.py').read())
yrw=np.array([int(l[:4]) for l in wl])
D1_2,D2_2,D3_2=SW[2]; D1_4,D2_4,D3_4=SW[4]
U=COVw&V
CQ=np.zeros((NW,S),bool)
for w in range(52,NW):
    ok=U[w]&np.isfinite(UC[w])
    if ok.sum()>=50: CQ[w]=ok&(UC[w]>=np.percentile(UC[w][ok],80))
LAG=np.zeros((NW,S),bool)
for w in range(52,NW):
    ok=U[w]&np.isfinite(UC[w])
    if ok.sum()>=50: LAG[w]=ok&(UC[w]<=np.percentile(UC[w][ok],20))
N4=U&NHr&(R6w>=0.03)&(nz(P26)>0)
REVV=U&NHr&ACCp&(nz(P26)>0)
NHnear=NH52&(IDD[:,None]>-0.05)
def port(name,X,H=4,start='20180201',cost=0.006):
    ws=[w for w in range(60,NW-1,H) if wl[w]>=start]
    eq=[1.0];ie=[1.0];prev=set();n=[];per=[];ys=[]
    for a in ws:
        b=min(a+H,NW-1)
        ok=X[a]&np.isfinite(CA[a])&np.isfinite(CA[b])
        cur=set(np.where(ok)[0]); turn=1 if not prev else len(cur-prev)/max(len(cur),1)
        ir=IW[b]/IW[a]-1
        rr=(np.clip(CA[b][ok]/CA[a][ok]-1,-0.9,5).mean()-cost*turn) if ok.sum()>=3 else ir
        eq.append(eq[-1]*(1+rr)); ie.append(ie[-1]*(1+ir)); prev=cur; n.append(len(cur)); per.append(rr-ir); ys.append(yrw[a])
    eq=np.array(eq);ie=np.array(ie);yrs=(ws[-1]+H-ws[0])/52.18
    a=eq[-1]**(1/yrs)-1;b=ie[-1]**(1/yrs)-1;mdd=(eq/np.maximum.accumulate(eq)-1).min()
    per=np.array(per);ys=np.array(ys)
    yy=' '.join('%d:%+.0f'%(y%100,(np.prod(1+per[ys==y])-1)*100) for y in sorted(set(ys)))
    print('%-40s 年化%+6.1f%% 超額%+5.1f 回撤%4.0f%% 平均檔數%4.0f｜%s'%(name,a*100,(a-b)*100,mdd*100,np.mean(n),yy))
for H in (4,13):
    print('\n#### 持有全部符合者、每 %d 週重新檢查（扣0.6%%×換手）；有分析師追蹤；2018/02 起；大盤含息'%H)
    for nm,X in [('全部有分析師追蹤（對照）',U),('A1 創52週新高',U&NH52),('A1 但大盤也在高點附近(距高點<5%)',U&NHnear),('A2 創新高時大盤距高點≥5%',U&LEAD5),('A4 相對強弱線創新高',U&RSNH),
                 ('C 上漲週漲得多 前20%',CQ),('C 上漲週漲得多 後20%',LAG),('D3 連續3低點墊高(4週)',U&D3_4),('D2 低高點都墊高(2週)',U&D2_2),
                 ('N4 營收新高＋上修≥3%＋股價半年漲',N4),('N4 ＋ 創52週新高',N4&NH52),('N4 ＋ 相對強弱線創新高',N4&RSNH),('N4 ＋ 連續3低點墊高',N4&D3_4),('N4 ＋ 上漲週漲得多前20%',N4&CQ),
                 ('營收版(新高＋加速＋半年漲)',REVV),('營收版 ＋ 創52週新高',REVV&NH52),('營收版 ＋ 連續3低點墊高',REVV&D3_4)]:
        port(nm,X,H=H)
