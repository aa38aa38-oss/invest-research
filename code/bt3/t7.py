exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t3.py').read().split("for xk in ['跌破季線'")[0])
XF=XS['基本面轉弱(不看線)']; XQ=XS['跌破季線或基本面轉弱']
starts=[i for i,l in enumerate(wl) if l[:4]>='2018' and l<'20240101' and l[4:6] in ('01','04','07','10') and (i==0 or wl[i-1][4:6]!=l[4:6])]
print('起點數',len(starts))
for xn,X in [('基本面轉弱才賣',XF),('基本面轉弱或跌破季線',XQ)]:
    for K in (3,5,10,20):
        ex=[];md=[]
        for s0 in starts:
            cg,ig,mdd,_,_,_,_=sim(E1,X,sR,K=K,start=s0); ex.append((cg-ig)*100); md.append(mdd*100)
        ex=np.array(ex); md=np.array(md)
        print('%-12s K=%2d 超額中位%+5.1f 贏大盤起點%3.0f%% 最好%+5.1f 最差%+5.1f｜最大回撤中位%4.0f%% 最差%4.0f%%'%(xn,K,np.median(ex),(ex>0).mean()*100,ex.max(),ex.min(),np.median(md),md.min()))
