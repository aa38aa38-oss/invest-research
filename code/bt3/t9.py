exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t8.py').read().split("starts=")[0])
starts=[i for i,l in enumerate(wl) if l[:4]>='2018' and l<'20240101' and l[4:6] in ('01','04') and (i==0 or wl[i-1][4:6]!=l[4:6])]
e=COVw&NH&ACCp&up
rng=np.random.default_rng(1)
for nm,sc in [('按營收加速排序',nz(WF['ACC'])),('按EPS上修排序',sR),('按半年漲幅排序(高)',nz(P26)),('按半年漲幅排序(低)',-nz(P26)),('隨機',None)]:
    for K in (5,20):
        ex=[]
        for s0 in starts:
            if sc is None:
                v=[]; 
                for r_ in range(5):
                    cg,ig,*_=sim(e,XR,rng.random((NW,S)),K=K,start=s0); v.append(cg-ig)
                ex.append(np.mean(v)*100)
            else:
                cg,ig,*_=sim(e,XR,sc,K=K,start=s0); ex.append((cg-ig)*100)
        ex=np.array(ex); print('營收版(覆蓋) %-14s K=%2d 超額中位%+5.1f 贏大盤起點%3.0f%%'%(nm,K,np.median(ex),(ex>0).mean()*100))
for nm,X in [('E1進場＋營收出場',XR)]:
    for K in (5,20):
        ex=[]
        for s0 in starts:
            cg,ig,*_=sim(E1,X,sR,K=K,start=s0); ex.append((cg-ig)*100)
        ex=np.array(ex); print('%-24s K=%2d 超額中位%+5.1f 贏大盤起點%3.0f%%'%(nm,K,np.median(ex),(ex>0).mean()*100))
