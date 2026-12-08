exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t3.py').read().split("for xk in ['跌破季線'")[0])
XF=XS['基本面轉弱(不看線)']
XT=XF|(CA<0.7*np.fmax.accumulate(np.where(np.isfinite(CA),CA,0),axis=0))  # placeholder not used
print('== 進場用技術確認、出場只看基本面')
for k in ['A+B+C+營收新高NH','A+B+C+NH+上修≥3%','A+B+C+NH+外資買','A+B+C+NH+ACC>0','E1 基本面(NH+上修+半年漲)']:
    rep(k+'→基本面轉弱',EN[k][0],XF,EN[k][1])
E1T=E1&B
rep('E1+站上月季線→基本面轉弱',E1T,XF,sR)
rep('E1+A+B+C→基本面轉弱',E1&ABC,XF,sR)
print('== 基本面出場＋寬鬆技術停損（跌破季線且月線死叉）')
XW=XF|((CA<M60)&(M20<M60))
for k in ['E1 基本面(NH+上修+半年漲)','A+B+C+NH+上修≥3%','A+B+C+NH+ACC>0']:
    rep(k+'→基本面或(破季線+死叉)',EN[k][0],XW,EN[k][1])
