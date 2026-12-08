exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t3.py').read().split("for xk in ['跌破季線'")[0])
ACCw=WF['ACC']; acc2=np.zeros((NW,S),bool)
# revenue-only exit: ACC<0 two consecutive months (monthly mapped)
ACCm=pickle.load(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt2/fac.pkl','rb'))['ACC']
b=np.zeros((T,S),bool); b[1:]=(ACCm[1:]<0)&(ACCm[:-1]<0); XR=wk(b.astype(float))>0
XF=XS['基本面轉弱(不看線)']
COVw=WF['COV']; up=nz(P26)>0
ENs={'E1 營收新高＋EPS上修＋股價漲（原版）':(E1,sR,XF),
     '營收版：營收新高＋營收加速＋股價漲（限分析師覆蓋股）':(COVw&NH&ACCp&up,nz(WF['ACC']),XR),
     '營收版：同上，不限覆蓋（股價≥10）':(NH&ACCp&up,nz(WF['ACC']),XR),
     '營收＋外資版：營收新高＋外資買＋股價漲（限覆蓋）':(COVw&NH&FOR&up,nz(WF['ACC']),XR)}
starts=[i for i,l in enumerate(wl) if l[:4]>='2018' and l<'20240101' and l[4:6] in ('01','04','07','10') and (i==0 or wl[i-1][4:6]!=l[4:6])]
for k,(e,sc,X) in ENs.items():
    for K in (5,):
        ex=[];md=[]
        for s0 in starts:
            cg,ig,mdd,_,_,_,_=sim(e,X,sc,K=K,start=s0); ex.append((cg-ig)*100); md.append(mdd*100)
        ex=np.array(ex);md=np.array(md)
        print('%-44s K=%d 超額中位%+5.1f 贏大盤起點%3.0f%% 最好%+5.1f 最差%+5.1f｜回撤中位%4.0f%% 最差%4.0f%%'%(k,K,np.median(ex),(ex>0).mean()*100,ex.max(),ex.min(),np.median(md),md.min()))
