exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t8.py').read().split("starts=")[0])
starts=[i for i,l in enumerate(wl) if l[:4]>='2018' and l<'20240101' and l[4:6] in ('01','04','07','10') and (i==0 or wl[i-1][4:6]!=l[4:6])]
def run(nm,e,X,sc,K):
    ex=[];md=[]
    for s0 in starts:
        cg,ig,mdd,*_=sim(e,X,sc,K=K,start=s0); ex.append((cg-ig)*100); md.append(mdd*100)
    ex=np.array(ex);md=np.array(md)
    print('%-40s K=%2d 超額中位%+5.1f 贏大盤起點%3.0f%% 最好%+5.1f 最差%+5.1f｜回撤中位%4.0f%% 最差%4.0f%%'%(nm,K,np.median(ex),(ex>0).mean()*100,ex.max(),ex.min(),np.median(md),md.min()))
m=nz(P26)
for K in (3,5,10):
    run('營收版(覆蓋)按半年漲幅→營收減速賣',COVw&NH&ACCp&up,XR,m,K)
run('營收版(不限覆蓋)按半年漲幅→營收減速賣',NH&ACCp&up,XR,m,5)
run('營收版(覆蓋)按半年漲幅→營收減速或破季線',COVw&NH&ACCp&up,XR|(CA<M60),m,5)
run('營收版(覆蓋)按半年漲幅→營收減速或從高點回落30%',COVw&NH&ACCp&up,XR,m,5) if False else None
