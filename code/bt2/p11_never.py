import sys;sys.path.insert(0,sys.argv[1])
exec(open(sys.argv[1]+'/p10_hold.py').read().split("if __name__=='__main__':")[0])
print('「買了不賣」：換不同起始月份，每次選20檔，抱到2026/12，對大盤年化超額')
for en in ('E1 右側：營收創新高＋上修＋股價漲','E3 左側：跌破-20%立刻買','E5 左側：跌後等營收創新高＋反彈10%'):
    ef,sf=ENTRY[en]; xs=[]; lab=[]
    for y in range(2019,2024):
        for m in (1,4,7,10):
            if (y,m) not in ym: continue
            st=ym.index((y,m))
            if st<ym.index((2019,4)) and en.startswith('E1'): continue
            r=sim(ef,sf,'NEVER',start=st); xs.append((r['cagr']-r['icagr'])*100); lab.append('%d/%02d'%(y,m))
    xs=np.array(xs)
    print('\n',en,'：起點數',len(xs),'贏大盤的起點 %.0f%%'%((xs>0).mean()*100),'超額中位 %+.1f'%np.median(xs),'最好 %+.1f 最差 %+.1f'%(xs.max(),xs.min()))
    print('  ',' '.join('%s:%+.0f'%(l,x) for l,x in zip(lab,xs)))
