import sys; sys.path.insert(0,"/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3")
from wfac import *
ABC=A&B&C; ABCD=ABC&D
X={'X1 條件任一消失':~ABC,'X2 收盤跌破月線':CA<M20,'X3 收盤跌破季線':CA<M60,
   'X4 連2週跌破季線':np.r_[np.zeros((1,S),bool),(CA[1:]<M60[1:])&(CA[:-1]<M60[:-1])],
   'X5 月線跌破季線(死叉)':M20<M60,'X6 跌破季線或基本面轉弱':(CA<M60)|WF['FUNDBAD']}
print('== 進場 A+B+C 同時成立，扣0.6%成本；不同出場')
for k,v in X.items(): summ('ABC→'+k,episodes(ABC,v))
print('\n== 進場 A+B+C+D')
for k in ['X1 條件任一消失','X3 收盤跌破季線','X5 月線跌破季線(死叉)']: summ('ABCD→'+k,episodes(ABCD,X[k]))
nz=lambda a:np.where(np.isfinite(a),a,-9)
FF={'無基本面':np.ones((NW,S),bool),'營收創24月新高NH':nz(WF['NH'])==1,'營收加速ACC>0':nz(WF['ACC'])>0,
    '預估6月上修≥3%':(nz(WF['R6'])>=0.03)&WF['COV'],'3月營收YoY>20%':nz(WF['Y3'])>0.2,'毛利率YoY升':nz(WF['GMy'])>0,
    '外資3月買超':nz(WF['FOR3'])>0,'投信3月買超':nz(WF['TRU3'])>0,'NH+上修≥3%':(nz(WF['NH'])==1)&(nz(WF['R6'])>=0.03)&WF['COV'],
    'NH+ACC>0':(nz(WF['NH'])==1)&(nz(WF['ACC'])>0),'NH+ACC+毛利升':(nz(WF['NH'])==1)&(nz(WF['ACC'])>0)&(nz(WF['GMy'])>0),
    'NH+外資買':(nz(WF['NH'])==1)&(nz(WF['FOR3'])>0),'只限分析師覆蓋COV':WF['COV']}
for xk in ['X3 收盤跌破季線','X5 月線跌破季線(死叉)','X6 跌破季線或基本面轉弱']:
    print('\n== 進場 A+B+C ＋基本面；出場',xk)
    for k,f in FF.items(): summ(k,episodes(ABC&f,X[xk]))
