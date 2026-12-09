src=open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t12.py').read()
exec(src.split("\nstarts=[i")[0])
# exact revenue timing: week dated day>=11 in month m -> revenue through month m-1 (fac row t_m); else through m-2 (row t_m-1)
day=np.array([int(l[6:8]) for l in wl])
def wk_exact(Mo):
    idx=np.where(day>=11,WT,WT-1); out=np.full((NW,S),np.nan); ok=idx>=0; out[ok]=Mo[idx[ok]]; return out
fa=pickle.load(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt2/fac.pkl','rb'))
starts=[i for i,l in enumerate(wl) if l[:4]>='2018' and l<'20240101' and l[4:6] in ('01','04','07','10') and (i==0 or wl[i-1][4:6]!=l[4:6])]
def build(exact):
    f=wk_exact if exact else wk
    NH_=nz(f(fa['NH']))==1; ACC_=nz(f(fa['ACC']))>0
    b=np.zeros((T,S),bool); b[1:]=(fa['ACC'][1:]<0)&(fa['ACC'][:-1]<0); XR_=f(b.astype(float))>0
    XF_=XR_|(wk((R6<=-0.10).astype(float))>0)
    E1_=WF['COV']&NH_&UP&(nz(P26)>0)
    REVE_=WF['COV']&NH_&ACC_&(nz(P26)>0)
    return E1_,REVE_,XF_,XR_,nz(f(fa['ACC']))
def run(nm,**kw):
    ex=[];md=[];cv=[]
    for s0 in starts:
        c,ic=sim2(start=s0,**kw); yrs=(len(c)-1)/52.18
        ex.append((c[-1]**(1/yrs)-ic[-1]**(1/yrs))*100); md.append((c/np.maximum.accumulate(c)-1).min()*100); cv.append((c,ic,s0))
    ex=np.array(ex);md=np.array(md)
    print('%-40s 超額中位%+5.1f 贏大盤起點%3.0f%% 最差%+5.1f｜回撤中位%4.0f%% 最差%4.0f%%'%(nm,np.median(ex),(ex>0).mean()*100,ex.min(),np.median(md),md.min()),flush=True)
    return cv
def mix(cv,wsat):
    ex=[];md=[]
    for c,ic,s0 in cv:
        rs=c[1:]/c[:-1]-1; ri=ic[1:]/ic[:-1]-1; a=wsat; b=1-wsat; eq=[1.0]
        ys=[wl[i][:4] for i in range(s0,s0+len(rs))]
        for j in range(len(rs)):
            if j>0 and ys[j]!=ys[j-1]: tot=a+b; a,b=tot*wsat,tot*(1-wsat)
            a*=1+rs[j]; b*=1+ri[j]; eq.append(a+b)
        eq=np.array(eq); yrs=len(rs)/52.18
        ex.append((eq[-1]**(1/yrs)-ic[-1]**(1/yrs))*100); md.append((eq/np.maximum.accumulate(eq)-1).min()*100)
    ex=np.array(ex);md=np.array(md)
    print('     衛星%d%%＋大盤%d%%：超額中位%+5.1f 贏大盤起點%3.0f%%｜回撤中位%4.0f%% 最差%4.0f%%'%(wsat*100,100-wsat*100,np.median(ex),(ex>0).mean()*100,np.median(md),md.min()))
for exact in (False,True):
    E1_,REVE_,XF_,XR_,accs=build(exact)
    print('\n#### 月營收時間：','每月10日後即可用（精確）' if exact else '舊版：晚一個月才用（保守）')
    for K in (5,20):
        cv=run('EPS版 %d檔 每週檢查'%K,entry=E1_,X=XF_,score=sR,K=K)
        if K==5: mix(cv,0.3); mix(cv,0.5)
    cv=run('營收版 5檔 每週檢查（按半年漲幅）',entry=REVE_,X=XR_,score=nz(P26),K=5); mix(cv,0.3); mix(cv,0.5)
    run('EPS版 5檔 每月檢查',entry=E1_,X=XF_,score=sR,K=5,monthly=True)
