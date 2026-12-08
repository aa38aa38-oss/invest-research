src=open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t11.py').read().split("\nstarts=[i")[0]
src=src.replace("    return c[-1]**(1/yrs)-1, ic[-1]**(1/yrs)-1, (c/np.maximum.accumulate(c)-1).min()","    return c,ic")
exec(src)
starts=[i for i,l in enumerate(wl) if l[:4]>='2018' and l<'20240101' and l[4:6] in ('01','04','07','10') and (i==0 or wl[i-1][4:6]!=l[4:6])]
m=nz(P26); REVE=COVw&NH&ACCp&up
for lab,e,X,sc in [('EPS版',E1,XF,sR),('營收版',REVE,XR,m)]:
    curves=[sim2(entry=e,X=X,score=sc,start=s0) for s0 in starts]
    print('==',lab,'衛星5檔、每週檢查；核心=大盤；每年初再平衡回目標比例')
    for wsat in (0,0.3,0.5,0.7,1.0):
        ex=[];md=[];worst_year=[]
        for s0,(c,ic) in zip(starts,curves):
            rs=c[1:]/c[:-1]-1; ri=ic[1:]/ic[:-1]-1; v=1.0; a=wsat; b=1-wsat; eq=[1.0]
            ys=[wl[i][:4] for i in range(s0,s0+len(rs))]
            for j in range(len(rs)):
                if j>0 and ys[j]!=ys[j-1]: tot=a+b; a,b=tot*wsat,tot*(1-wsat)
                a*=1+rs[j]; b*=1+ri[j]; eq.append(a+b)
            eq=np.array(eq); yrs=len(rs)/52.18
            ex.append(((eq[-1]**(1/yrs))-(ic[-1]**(1/yrs)))*100); md.append((eq/np.maximum.accumulate(eq)-1).min()*100)
        ex=np.array(ex);md=np.array(md)
        print('  衛星%3d%%：每年贏大盤（中位）%+5.1f  贏大盤起點%3.0f%%｜最大回撤 中位%4.0f%% 最差%4.0f%%'%(wsat*100,np.median(ex),(ex>0).mean()*100,np.median(md),md.min()))
