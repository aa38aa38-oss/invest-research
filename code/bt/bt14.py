import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('bt13.py').read())
import numpy as np
np.seterr(all='ignore')
def ifr(t,h): return I[t+h]/I[t]-1 if t+h<T else np.nan
def hold(title,evs,how=lambda te,s:True,last=None):
    print('\n##',title)
    for H_ in (6,12,24,36,48):
        xs=[];rr=[];ii=[];ys=[]
        for t,s in evs:
            te=entry(t,s,how)
            if te is None or te+H_>=T: continue
            if last and te>last: continue
            r=Pv[te+H_,s]/Pv[te,s]-1; ir=ifr(te,H_)
            if np.isnan(r) or np.isnan(ir): continue
            xs.append(r-ir); rr.append(r); ii.append(ir); ys.append(ym[te][0])
        if len(xs)<20: print('  持有%2d月 樣本少(%d)'%(H_,len(xs)));continue
        xs=np.array(xs);rr=np.array(rr);ii=np.array(ii)
        ann=lambda x:(1+x)**(12/H_)-1
        print('  持有%2d月 n=%4d｜個股中位%+7.1f%%(年化%+5.1f%%) 大盤中位%+7.1f%%(年化%+5.1f%%)｜贏大盤%3.0f%%｜超額中位%+6.1f'%(H_,len(xs),np.median(rr)*100,ann(np.median(rr))*100,np.median(ii)*100,ann(np.median(ii))*100,(xs>0).mean()*100,np.median(xs)*100))
LAST=None
# fixed cohort: events up to 2022/12 so every horizon up to 48m uses the same events
cut=[i for i,(y,m) in enumerate(ym) if (y,m)==(2022,12)][0]
EVc=[e for e in EV if e[0]<=cut]
print('事件起點限定 2017~2022/12（讓各持有期間用同一批事件，48個月只到2022/12前可算）')
hold('全部，立刻買',EVc,last=None)
hold('恐慌時',[e for e in EVc if PANIC[e[0]]>=0.4])
hold('個股自己跌',[e for e in EVc if PANIC[e[0]]<0.4])
hold('成長股',[e for e in EVc if GROW[e]])
hold('恐慌＋成長股',[e for e in EVc if PANIC[e[0]]>=0.4 and GROW[e]])
hold('個股自己跌＋下修>10%',[e for e in EVc if PANIC[e[0]]<0.4 and R6[e]<=-0.10])
hold('全部，等反彈>=10%才買',EVc,ways['4 股價從近3月低點反彈>=10%'])
# same-cohort check: only events with full 48m available
cut2=[i for i,(y,m) in enumerate(ym) if (y,m)==(2021,12)][0]
EVd=[e for e in EV if e[0]<=cut2 and e[0]+48<T]
print('\n\n=== 固定同一批（2017~2021/12，事件都有完整48個月）')
hold('全部，立刻買（固定同批）',EVd)
hold('恐慌時（固定同批）',[e for e in EVd if PANIC[e[0]]>=0.4])
hold('成長股（固定同批）',[e for e in EVd if GROW[e]])
# path: when does cumulative excess turn positive? median path for all EVd
print('\n=== 每月累計：個股 vs 大盤，贏大盤的比例（同批 2017~2021）')
for H_ in (3,6,9,12,18,24,30,36,42,48):
    xs=[Pv[t+H_,s]/Pv[t,s]-I[t+H_]/I[t] for t,s in EVd if not np.isnan(Pv[t+H_,s])]
    print('  %2d月 贏大盤 %.0f%%  超額中位 %+.1f'%(H_,np.mean(np.array(xs)>0)*100,np.median(xs)*100))
