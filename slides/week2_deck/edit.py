import re,json
D='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/w2/project/'
S=D+'slides/'
def rep(f,a,b_):
    p=S+f+'.html'; t=open(p).read()
    assert a in t,(f,a[:40]); open(p,'w').write(t.replace(a,b_))
# w2-flow
rep('w2-flow','<li style="margin:6px 0">從產業趨勢與題材</li><li style="margin:6px 0">找出值得研究的候選名單</li></ul><p style="font-size:28px;font-weight:700;color:#8A5A10;margin-top:14px">第 1 章</p>',
 '<li style="margin:6px 0">由上而下：產業趨勢</li><li style="margin:6px 0">由下而上：四個條件</li></ul><p style="font-size:28px;font-weight:700;color:#8A5A10;margin-top:14px">第 1 章</p>')
rep('w2-flow','<h3 style="font-size:46px;margin:6px 0 12px">買賣決策</h3><ul style="margin:0;padding-left:34px;font-size:31px;line-height:1.45;color:#44546A"><li style="margin:6px 0">左側：逢低加碼</li><li style="margin:6px 0">右側：有題材、趨勢向上才進</li></ul><p style="font-size:28px;font-weight:700;color:#8A5A10;margin-top:14px">第 6 章</p>',
 '<h3 style="font-size:46px;margin:6px 0 12px">買進決策</h3><ul style="margin:0;padding-left:34px;font-size:31px;line-height:1.45;color:#44546A"><li style="margin:6px 0">基本面的買進條件</li><li style="margin:6px 0">技術面、賣出：第 3 週</li></ul><p style="font-size:28px;font-weight:700;color:#8A5A10;margin-top:14px">第 5 章</p>')
rep('w2-flow','主動投資的決策流程：選股 → 分析 → 估值 → 買賣','主動投資的決策流程：選股 → 分析 → 估值 → 買進')
rep('w2-flow','<aside>約 2 分鐘。主動投資的決策流程四步：選股、分析、估值評估、買賣決策。本週前三章對應前三步，第六章對應買賣決策。第四章用聯發科，示範我自己平常的分析流程。</aside>',
 '<aside>約 2 分鐘。主動投資的決策流程四步：選股、分析、估值評估、買進決策。選股有由上而下、由下而上兩條路，第 1 章同時說明。第 2、3 章是分析與估值，第 5 章是基本面的買進條件。第 4 章用聯發科示範我自己平常的分析流程。技術面買點、賣出與投資組合在第 3 週。</aside>')
# w2-goals
rep('w2-goals','<h3 style="font-size:44px;margin-bottom:12px">買進的方式有哪幾種？</h3><ul style="margin:0;padding-left:40px;font-size:36px;line-height:1.5;color:#44546A"><li style="margin:6px 0">左側：產業與財報撐得住，逢低加碼</li><li style="margin:6px 0">右側：有題材、趨勢向上才進</li><li style="margin:6px 0">各自的條件與風險</li></ul>',
 '<h3 style="font-size:44px;margin-bottom:12px">基本面出現什麼訊號，才可以買？</h3><ul style="margin:0;padding-left:40px;font-size:36px;line-height:1.5;color:#44546A"><li style="margin:6px 0">營收在長、預估上修</li><li style="margin:6px 0">市場開始認同</li><li style="margin:6px 0">2019 年以來的回測證據</li></ul>')
rep('w2-goals','<span style="color:#8A5A10;font-weight:700">本週不教：</span>總經預測與技術面細節。技術面是第 3 週的重點。',
 '<span style="color:#8A5A10;font-weight:700">第 3 週再教：</span>技術面買點、什麼時候賣、投資組合（幾檔、怎麼配）。總經只當背景。')
rep('w2-goals','買進方式有哪幾種。總經只當風險背景；右側交易依賴的技術面放第 3 週。','基本面出現什麼訊號才可以買。總經只當風險背景；技術面買點、賣出、投資組合放第 3 週。')
# w2-structure
rep('w2-structure','怎麼買：報價轉折進場，主升段改看趨勢','怎麼確認：報價回升，且營收真的轉強')
rep('w2-structure','進場看報價止跌回升，進入主升段後改看趨勢與技術面停利（第 3 週）。','但用財報數字「猜底部」的回測不理想（後面有一頁證據），要等報價回升、營收真的轉強再研究。')
# TOC
names=[('產業與選股路線','5–15 分'),('個股質化與財報體檢','15–32 分'),('估值','32–48 分'),('完整範例：聯發科','48–66 分'),('基本面的買進決策','66–80 分'),('研究 SOP 與練習','80–88 分')]
def toc(on):
    return ''.join(f'<div class="item{" on" if i==on else ""}"><p class="no">{i+1}</p><div><h3>{n}</h3><p class="tm">{t}</p></div></div>' for i,(n,t) in enumerate(names))
panels={
1:('產業與選股路線',['<span>兩條路</span>：由上而下、由下而上','<span>四個條件</span>：篩出正在變好的公司','<span>兩種公司</span>：結構性成長與景氣循環','<span>三種型態</span>：快速成長、穩健、成熟']),
2:('個股質化與財報體檢',['<span>EPS 從哪來</span>：損益表、量 × 價','<span>優先順序</span>：月營收最先看','<span>實例</span>：奇鋐、日月光','<span>過濾</span>：先排除，再挑選']),
3:('估值',['<span>股價 ＝ EPS × PE</span>：雙擊與雙殺','<span>三把尺</span>：歷史、同業、未來，加 PEG','<span>陷阱</span>：低 PE 的價值陷阱','<span>證據</span>：便宜不等於會漲']),
4:('用我的流程，分析聯發科',['<span>由上而下</span>：產業、營收結構、財報','<span>質化</span>：問 AI，AI ASIC 成長','<span>估值</span>：預估 EPS 與 PE','<span>由下而上</span>：四條件怎麼看聯發科']),
5:('基本面的買進決策',['<span>三個條件</span>：營收、上修、股價','<span>證據</span>：每個條件的貢獻','<span>逐年</span>：好策略也會輸','<span>三個不要</span>：便宜、跌深、猜底部']),
6:('研究 SOP 與練習',['<span>SOP</span>：個股研究一頁流程','<span>一頁研究表</span>：把假設寫下來','<span>回顧</span>：本週帶走的事']),
}
for n,(title,pts) in panels.items():
    p=S+f'sec{n}.html'; t=open(p).read()
    t=re.sub(r'<div class="toc">.*?</div>\n</div>\n<div class="panel">','<div class="toc">\n'+toc(n-1)+'\n</div>\n<div class="panel">',t,flags=re.S)
    t=re.sub(r'<p class="eyebrow">第 \d 章 ｜ [^<]*</p>',f'<p class="eyebrow">第 {n} 章 ｜ {names[n-1][1]}</p>',t)
    t=re.sub(r'<h2>[^<]*</h2>',f'<h2>{title}</h2>',t,count=1)
    t=re.sub(r'<ul class="pts">.*?</ul>','<ul class="pts">'+''.join(f'<li>{x}</li>' for x in pts)+'</ul>',t,flags=re.S)
    if n==5: t=re.sub(r'<aside>.*?</aside>','<aside>章節首頁（約 30 秒）。前四章是分析；這一章把分析接到買進：基本面出現哪些訊號才買，以及回測證據。技術面買點、賣出與投資組合是第 3 週。</aside>',t,flags=re.S)
    if n==6: t=re.sub(r'<aside>.*?</aside>','<aside>章節首頁（約 30 秒）。把本週內容整合成一頁流程與一頁研究表。</aside>',t,flags=re.S)
    open(p,'w').write(t)
# w2-wrap
rep('w2-wrap','<li>先分左側或右側：左側看產業、越跌越買；右側順勢、守紀律</li>','<li>選股兩條路：由上而下看故事，由下而上看數字</li>')
rep('w2-wrap','<li>跌時重質：EPS 還在長是機會，財報轉差是警訊</li>','<li>買「正在變好」的公司：營收新高 ＋ 上修 ＋ 股價在漲</li>')
rep('w2-wrap','<li>股價 ＝ EPS × PE，便宜不等於跌完</li>','<li>股價 ＝ EPS × PE，便宜不等於會漲</li>')
rep('w2-wrap','<h3>漲時重勢，跌時重質</h3><p>右側交易的技術面細節、群眾心理、期望值、3M（資金、方法、心態）、出場條件、一頁式投資憲法</p>',
 '<h3>完整的買進與賣出</h3><p>技術面買點、什麼時候賣（理由消失、趨勢消失）、投資組合 8～10 檔、大盤下跌怎麼處理、一頁式投資憲法</p>')
rep('w2-wrap','本週回答「衛星部位買什麼、怎麼判斷貴不貴」；下週回答「什麼時候買、什麼時候賣、怎麼把整套規則寫成一頁憲法」。3M、永遠不大賠、出場條件與交易心理，統一放在第 3 週。',
 '本週回答「選什麼、怎麼分析、貴不貴、基本面何時可以買」；下週回答「技術面何時買、什麼時候賣、投資組合怎麼配、怎麼把整套規則寫成一頁憲法」。')
# s-sop step 7 note fine. app-lr divider
open(S+'app-lr.html','w').write('''<section id="app-lr" class="dark">
<p class="eyebrow">附錄 C</p>
<h2 style="font-size:88px;margin-top:180px">左側與右側交易、跌時重質</h2>
<p class="lead" style="margin-top:32px">舊版第 6 章與「跌時重質」案例，保留備查；第 3 週講完整買賣策略時再使用。</p>
<aside>附錄分隔頁。本週不講左側交易；第 3 週講完整策略時，只把「大盤下跌時加碼」的部分拿出來說明。</aside>
</section>
''')
# deck.json
dj=json.load(open(D+'deck.json'))
o=dj['order']
def rm(x): o.remove(x)
def ins_after(a,new):
    i=o.index(a)
    for k,x in enumerate(new): o.insert(i+1+k,x)
ins_after('w2-why',['n-routes','n-screen','n-evidence'])
ins_after('st-judge',['n-cycle'])
ins_after('f-flow',['n-priority'])
ins_after('v-trap',['n-cheap'])
ins_after('m-actual',['n-mtk1','n-mtk2'])
moved=['w2-dog','f-gm2','d-yh','d-check','w2-satrule']+[x for x in o if x.startswith('lr-')]
for x in moved: rm(x)
# reorder: sec5 = buy decision, sec6 = sop
for x in ['sec5','s-sop','s-hw','sec6','w2-wrap']: rm(x)
i=o.index('app-div')
o[i:i]=['sec5','n-buy','n-each','n-years','n-dont','sec6','s-sop','s-hw','w2-wrap']
o+=['app-lr']+[x for x in moved if x.startswith('lr-')]+['w2-dog','f-gm2','d-yh','d-check','w2-satrule']
dj['sections']={'intro':{'description':'開場與本週主題','start':'cover'},
'industry':{'description':'第 1 章：產業與選股路線','start':'sec1'},
'stock':{'description':'第 2 章：個股質化與財報體檢','start':'sec2'},
'value':{'description':'第 3 章：估值','start':'sec3'},
'mtk':{'description':'第 4 章：完整範例，聯發科','start':'sec4'},
'buy':{'description':'第 5 章：基本面的買進決策','start':'sec5'},
'wrap':{'description':'第 6 章：研究 SOP 與練習','start':'sec6'},
'appendix':{'description':'附錄：補充資料','start':'app-div'},
'appendix_old':{'description':'附錄 B：舊資料案例','start':'app-old'},
'appendix_lr':{'description':'附錄 C：左右側交易與跌時重質（第 3 週用）','start':'app-lr'}}
json.dump(dj,open(D+'deck.json','w'),ensure_ascii=False)
print(len(o),len(set(o)))
