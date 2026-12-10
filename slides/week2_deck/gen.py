import os
D='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/w2/project/slides/'
G='#8A5A10'
def card(html,extra=''):
    return f'<div class="card" style="padding:20px 32px;{extra}">{html}</div>'
def table(head,rows,widths=None,fs=30,hl=()):
    th=''.join(f'<th style="text-align:{"left" if i==0 else "right"};padding:10px 18px;font-size:{fs-2}px;color:#44546A;border-bottom:3px solid #13233A">{h}</th>' for i,h in enumerate(head))
    trs=''
    for ri,r in enumerate(rows):
        bg='background:#F3E6C8;' if ri in hl else ''
        tds=''.join(f'<td style="text-align:{"left" if i==0 else "right"};padding:10px 18px;font-size:{fs}px;border-bottom:2px solid #CFC6B2;{bg}{"font-weight:700;" if ri in hl else ""}">{c}</td>' for i,c in enumerate(r))
        trs+=f'<tr>{tds}</tr>'
    return f'<table style="width:100%;border-collapse:collapse;background:#FBF9F3;border-radius:12px"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'
def sec(id,eyebrow,title,body,aside,cls='',h2=''):
    c=f' class="{cls}"' if cls else ''
    return f'<section id="{id}"{c}>\n<p class="eyebrow">{eyebrow}</p>\n<h2 style="margin-bottom:24px;{h2}">{title}</h2>\n{body}\n<aside>{aside}</aside>\n</section>\n'
def src(t): return f'<p class="note" style="font-size:24px;margin-top:14px;line-height:1.35">{t}</p>'
def b(t): return f'<span style="color:{G};font-weight:700">{t}</span>'
S={}
DISC='教學舉例，非買賣建議；歷史數據不代表未來報酬。'

# ---- Ch1
S['n-routes']=sec('n-routes','選股 ｜ 兩條路線','選股的兩條路：由上而下、由下而上',
'''<div class="cards">
<div class="card" style="padding:32px 40px"><p class="tag">由上而下</p><h3 style="font-size:44px;margin-bottom:12px">先看故事，再找公司</h3>
<ul style="margin:0;padding-left:40px;font-size:34px;line-height:1.5;color:#44546A">
<li style="margin:6px 0">產業趨勢 → 產業鏈 → 受惠公司 → 用財報驗證</li>
<li style="margin:6px 0">優點：能比數字更早看到機會</li>
<li style="margin:6px 0">缺點：故事不一定會變成獲利</li>
<li style="margin:6px 0">本週：第 1 章產業、第 4 章聯發科</li></ul></div>
<div class="card" style="padding:32px 40px"><p class="tag">由下而上</p><h3 style="font-size:44px;margin-bottom:12px">先看數字，再回頭看故事</h3>
<ul style="margin:0;padding-left:40px;font-size:34px;line-height:1.5;color:#44546A">
<li style="margin:6px 0">用條件篩出「正在變好」的公司 → 再研究產業與題材</li>
<li style="margin:6px 0">優點：客觀，有 2019 年以來的回測支持</li>
<li style="margin:6px 0">缺點：比較慢，股價常已先漲一段</li>
<li style="margin:6px 0">本週：下一頁的四個條件</li></ul></div>
</div>
<div class="card" style="margin-top:24px;padding:24px 44px;border-left:8px solid #E0AE52"><p style="font-size:38px;color:#13233A;font-weight:500">兩條路一起用：故事找方向，數字做確認。</p></div>''',
'約 3 分鐘。由上而下：從產業趨勢找受惠公司，例如 AI 帶動 ASIC，再找到聯發科。由下而上：先用數字篩出營收、獲利預估正在變好的公司，再回頭研究它的產業和題材。兩條路各有缺點，所以本週同時教，第 4 章會用聯發科示範兩條路的結果有什麼不同。')

S['n-screen']=sec('n-screen','選股 ｜ 由下而上','四個條件，篩出「正在變好」的公司',
table(['條件','精確定義'],[
 ['① 有分析師追蹤','過去 12 個月內，至少有一次「明年 EPS 預估」，且股價 ≥ 10 元'],
 ['② 營收創 2 年新高','最近 3 個月營收合計 ≥ 過去 24 個月內任何連續 3 個月的合計（不是歷史新高）'],
 ['③ 分析師上修 ≥ 3%','同一年度的 EPS 預估：本月底 ÷ 6 個月前月底 − 1 ≥ 3%。1～6 月看今年，7～12 月看明年'],
 ['④ 股價比 6 個月前高','還原月底收盤價 ＞ 6 個月前月底收盤價，漲多少都算'],
],fs=29)+
'<div class="card" style="margin-top:20px;padding:20px 36px;border-left:8px solid #E0AE52"><p style="font-size:32px;line-height:1.45;color:#13233A">'+b('一句話：')+'營收在長、分析師調高獲利預估、市場也開始認同。附錄稱為「N4」。</p></div>'+
src('資料時點：月營收在次月 10 日後才使用（例如 3 月營收，4/10 後才算）；分析師預估、股價都用月底資料。'),
'約 4 分鐘。每個條件都要講清楚：①是篩掉沒人研究的小股票；②是近 3 個月營收合計，創 2 年新高，不是歷史新高；③上修是同一年度的預估，跟 6 個月前比，至少調高 3%；④股價只要比 6 個月前高就算。四個同時成立才入選。月營收要等次月 10 日公布後才能用，回測也照這個時點，避免偷看未來。')

S['n-evidence']=sec('n-evidence','選股 ｜ 證據','哪些「正在變好」的指標，真的有用？',
table(['指標（精確定義）','最高 20% 每月多賺','t 值'],[
 ['營收創新高：近 3 月營收合計創 24 個月新高','+1.41%','4.7'],
 ['營收加速：近 3 月營收年增率 − 近 12 月年增率','+0.79%','4.9'],
 ['分析師上修：同年度 EPS 預估 vs 6 個月前','+0.99%','3.5'],
 ['外資買超：近 3 月合計 ÷ 過去 12 月平均','+0.76%','4.2'],
 ['毛利率年增：本季 − 去年同季（百分點）','+0.45%','2.3'],
 ['營益率年增：本季 − 去年同季','+0.33%','1.9'],
 ['投信買超：算法同外資','+0.23%','1.1'],
 ['存貨天數年減','−0.01%','−0.1'],
],hl=(0,1,2),fs=28)+
src('做法：有分析師追蹤的股票，2019～2026，每月底依指標排序，取最高 20%，下個月報酬減全體平均（營收創新高為「有創新高」那組）。t 值 ≥ 2 通常代表不太像運氣。'+DISC),
'約 3 分鐘。這是 2019 年以來的回測。月營收的兩個指標和分析師上修最有用，t 值都在 3.5 以上；季報的毛利率、營益率有用但較弱，因為季報晚 45 天才公布；投信與存貨幾乎沒有效果。所以四條件用的是營收和分析師上修。每月多賺 1% 看起來不多，一年累積約 12%。')

S['n-cycle']=sec('n-cycle','景氣循環 ｜ 證據','用財報數字猜「景氣底部」，回測不理想',
table(['規則（精確條件）','每年超額'],[
 ['毛利率在近 12 季區間的最低 25%，且比上一季高','−11.9'],
 ['存貨天數在近 12 季區間的最高 25%，且比上一季低','−14.7'],
 ['第一列 ＋ 存貨天數下降 ＋ 近 3 月營收年增率比 3 個月前高','−14.9'],
],fs=30)+
'<div class="card" style="margin-top:20px;padding:20px 36px;border-left:8px solid #E0AE52"><p style="font-size:32px;line-height:1.45;color:#13233A">'+b('結論：')+'常常回升一季又往下。循環股要靠產業經驗看報價；只看財報，等營收真的轉強（創 2 年新高、分析師上修）再研究。</p></div>'+
src('區間位置 = (本季 − 近 12 季最低) ÷ (近 12 季最高 − 最低)。有分析師追蹤的股票，2020/04 起，財報截止日後第一週買、每季換股，扣成本。'+DISC),
'約 2 分鐘。理論上，景氣循環股在毛利率低檔回升、存貨下降時買最好。但把這個想法寫成規則回測，三個版本都大輸大盤，因為很難判斷是不是真的底部。這不代表循環股不能買，而是要等數字真的轉強，或有足夠的產業經驗判斷報價。')

# ---- Ch2
S['n-priority']=sec('n-priority','財報體檢 ｜ 先看什麼','指標的優先順序：越快公布、越有效的先看',
table(['順序','指標','多久更新','何時可用','回測效果'],[
 ['1','月營收（創新高、加速）','每月','次月 10 日前','強'],
 ['2','分析師 EPS 預估（上修）','不定期','隨時','強'],
 ['3','外資買賣超','每天','隔天','中'],
 ['4','毛利率、營益率','每季','5/15、8/14、11/14、3/31','弱，要搭配營收'],
 ['5','存貨','每季','同上','幾乎沒有'],
],hl=(0,1),fs=28)+
'<div class="card" style="margin-top:20px;padding:20px 36px;border-left:8px solid #E0AE52"><p style="font-size:32px;line-height:1.45;color:#13233A">'+b('季報怎麼用：')+'單獨用效果有限；越早用越好（截止日後第一週），並搭配營收加速、股價在漲。</p></div>'+
src('季報截止日為一般上市櫃公司法定期限：Q1 5/15、Q2 8/14、Q3 11/14、年報 3/31。回測細節見附錄「財報」各頁。'+DISC),
'約 3 分鐘。財報體檢不是每個數字都一樣重要。月營收每月公布，最快，回測也最有效；分析師預估反映專業研究員對獲利的看法；季報的毛利率、營益率很重要，但公布時間晚，單獨用效果有限。附錄的回測：季報公布後當月月底才買，大多輸大盤；截止日後第一週就買，並搭配營收加速，才有超額。')

# ---- Ch3
S['n-cheap']=sec('n-cheap','估值 ｜ 證據','便宜，不等於會漲',
table(['策略','每年超額'],[
 ['本益比（PE）最低的 20%','−7.2'],
 ['PE 比自己過去 36 個月中位數低 20% 以上','−3.8～−5.3'],
 ['PEG 最低的 20%','−4.9'],
 ['PE 比自己低 20% ＋ 預估沒有下修（6 個月變化 ≥ 0）','+1.0'],
 ['成長股 ＋ PEG &lt; 1 ＋ 上修 ≥ 3%','+5.3'],
],hl=(4,),fs=29)+
'<div class="card" style="margin-top:20px;padding:20px 36px;border-left:8px solid #E0AE52"><p style="font-size:32px;line-height:1.45;color:#13233A">'+b('估值的角色：')+'先確認公司正在變好，再用估值判斷「貴不貴、還能漲多少」。估值是過濾，不是買進理由。</p></div>'+
src('PE = 月底股價 ÷ 明年預估 EPS。PEG = PE ÷ 明年 EPS 成長率（%）。成長股 = 今年預估成長 ≥10%、一年前也 ≥10%、明年再 ≥10%。有分析師追蹤的股票，2020/01 起每季檢查、等金額持有、扣成本。'+DISC),
'約 3 分鐘。這頁接在價值陷阱後面。單純買便宜的股票，不管用哪一種便宜的定義，都輸大盤，因為便宜常有原因：獲利要衰退了。只有在公司正在變好時，便宜才加分：成長股、PEG 小於 1、分析師上修，才有正的超額。')

# ---- Ch4
S['n-mtk1']=sec('n-mtk1','由下而上 ｜ 聯發科（一）','用四條件看聯發科：2020 年的一段',
table(['月份','還原股價','營收 2 年新高','上修（vs 6 月前）','股價 vs 6 月前','結果'],[
 ['2020/07','494','否','+17.5%','+84%','不符（營收未新高）'],
 ['2020/08','392','是','+27.9%','+57%','第一次符合 → 買'],
 ['2021/09','664','是','+38.4%','−3%','營收加速 −8.8（第 1 個月）'],
 ['2021/10','670','是','+12.7%','−20%','營收加速連 2 月 ＜ 0 → 賣'],
],hl=(1,3),fs=27)+
'<div style="display:flex;gap:20px;margin-top:20px">'+card('<p style="font-size:32px;line-height:1.45;color:#13233A">'+b('這一段：')+'392 → 670 元，<b>+71%</b>；同期含息大盤 +39%。</p>','flex:1;border-left:8px solid #E0AE52')+card('<p style="font-size:32px;line-height:1.45;color:#13233A">'+b('賣了之後：')+'2021/12 漲到 873，2022/06 跌到 525。</p>','flex:1')+'</div>'+
src('還原股價為月底還原收盤價。營收加速 = 近 3 月營收年增率 − 近 12 月年增率（百分點）。賣出規則第 3 週詳細說明。'+DISC),
'約 3 分鐘。由下而上的結果：2020/08 四個條件第一次同時成立，當時還原股價 392 元；一直到 2021/10，營收加速連續兩個月轉負，基本面不再變好，賣在 670 元，報酬 71%，同期大盤 39%。賣了之後還漲到 873，但後來跌到 525。規則不會賣在最高點，但能抓到大段，也能避開之後的下跌。賣出規則下週再講，這裡只是看完整的一段。')

S['n-mtk2']=sec('n-mtk2','由下而上 ｜ 聯發科（二）','2026 年：股價先跑，數字後到',
table(['月份','股價','營收 2 年新高','上修（vs 6 月前）','股價 vs 6 月前','四條件'],[
 ['2026/03','1,490','否','−12.5%','+16%','不符'],
 ['2026/05','4,310','否','−10.5%','+215%','不符'],
 ['2026/09','4,920','是','+42.9%','+232%','符合'],
 ['2026/11','3,995','是','+31.8%','−7%','不符（股價轉弱）'],
],hl=(2,),fs=28)+
'<div style="display:flex;gap:20px;margin-top:20px">'+card('<p style="font-size:31px;line-height:1.45;color:#13233A">'+b('由下而上：')+'股價從 1,490 漲到 4,310 時，營收、預估都還沒轉好，四條件完全沒選到；等到 9 月符合時，股價已漲 3 倍。</p>','flex:1')+card('<p style="font-size:31px;line-height:1.45;color:#13233A">'+b('由上而下：')+'第 4 章的 ASIC 分析，在法說會就看到故事。兩條路互補：故事早，數字穩。</p>','flex:1;border-left:8px solid #E0AE52')+'</div>'+
src('股價為月底收盤價（未還原）。7 月起「上修」改看明年（2027）預估，所以 2026/07 後上修大幅轉正。'+DISC),
'約 3 分鐘。同一檔股票，2026 年是相反的例子：股價跟著 ASIC 的故事先跑，營收加速是負的、今年的 EPS 預估還在下修，四條件一直到 9 月才符合，那時股價已經漲了 3 倍；11 月股價比 6 個月前低，又不符合。這就是由下而上的缺點：數字落後故事。所以本週兩條路一起教。')

# ---- Ch5 buy decision
S['n-buy']=sec('n-buy','基本面的買進決策','基本面的買進條件：三件事同時成立',
'''<div class="cards">
<div class="card" style="padding:28px 36px"><p class="tag">條件 1</p><h3 style="font-size:42px;margin-bottom:10px">營收在長</h3><p style="font-size:32px">近 3 月營收合計創 2 年新高</p></div>
<div class="card" style="padding:28px 36px"><p class="tag">條件 2</p><h3 style="font-size:42px;margin-bottom:10px">預估在上修</h3><p style="font-size:32px">同年度 EPS 預估比 6 個月前高 ≥ 3%</p></div>
<div class="card" style="padding:28px 36px"><p class="tag">條件 3</p><h3 style="font-size:42px;margin-bottom:10px">市場在認同</h3><p style="font-size:32px">還原股價比 6 個月前高</p></div>
</div>
<div style="display:flex;gap:20px;margin-top:24px">'''+card('<p style="font-size:32px;line-height:1.45;color:#13233A">'+b('再加上質化：')+'產業趨勢向上（第 1 章）、有護城河、沒有財務警訊（第 2 章）。</p>','flex:1')+card('<p style="font-size:32px;line-height:1.45;color:#13233A">'+b('估值當上限：')+'預估 EPS × 合理 PE，還有上漲空間（第 3 章）。</p>','flex:1;border-left:8px solid #E0AE52')+'</div>'+
src('買點的技術面細節、何時賣出、投資組合要幾檔，第 3 週說明。'+DISC),
'約 3 分鐘。本週的買進決策只看基本面：營收、分析師預估、股價是否已經被市場認同。三個量化條件之外，加上前三章的質化分析與估值。技術面的買點、賣出和投資組合放到下週。')

S['n-each']=sec('n-each','基本面的買進決策 ｜ 證據','每個條件都有貢獻：拿掉任何一個，效果都變差',
table(['版本','每年超額','同時持有'],[
 ['三個條件都要（營收新高＋上修 ≥3%＋股價在漲）','+24.8','約 27 檔'],
 ['拿掉「股價在漲」','+18.7','約 33 檔'],
 ['拿掉「分析師上修」','+14.4','約 79 檔'],
 ['把「營收創新高」改成「營收加速 ＞ 0」','+13.5','約 59 檔'],
],hl=(0,),fs=29)+
'<div class="card" style="margin-top:20px;padding:20px 36px;border-left:8px solid #E0AE52"><p style="font-size:32px;line-height:1.45;color:#13233A">'+b('為什麼要股價條件：')+'基本面變好、市場也開始認同時最強；只看基本面，會買到「市場還不信」或「已經反映完」的股票。</p></div>'+
src('有分析師追蹤的股票，2020/01 起每季（1/4/7/10 月底）檢查、等金額持有、扣 0.6% 換股成本；超額 = 策略年化報酬 − 含息大盤年化報酬。'+DISC),
'約 3 分鐘。這頁回答：三個條件是不是都需要？2020 年起，三個都要的版本每年贏大盤約 25 個百分點；拿掉股價條件剩 19，拿掉上修剩 14，而且持股從 27 檔變成 79 檔，篩選力變差。數字是回測，未來不一定一樣，但方向很清楚。')

S['n-years']=sec('n-years','基本面的買進決策 ｜ 證據','逐年看：8 年裡有 2 年輸大盤',
'<div style="display:flex;gap:16px;align-items:flex-end;height:330px;margin:10px 0 0;padding:0 20px;border-bottom:3px solid #13233A">'+
''.join(f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%"><p style="font-size:30px;font-weight:700;color:{"#8A5A10" if v>=0 else "#B23B3B"}">{v:+d}</p><div style="width:80%;height:{max(abs(v)*3.6,6):.0f}px;background:{"#276C67" if v>=0 else "#B23B3B"}"></div></div>' for v in [-10,68,12,2,41,-9,54,16])+
'</div><div style="display:flex;gap:16px;padding:0 20px">'+''.join(f'<p style="flex:1;text-align:center;font-size:28px;margin-top:8px">{y}</p>' for y in range(2019,2027))+'</div>'+
'<div style="display:flex;gap:20px;margin-top:18px">'+card('<p style="font-size:30px;line-height:1.45;color:#13233A">'+b('好策略也會輸：')+'2019、2024 年輸大盤。要有心理準備，不能輸一年就放棄。</p>','flex:1;border-left:8px solid #E0AE52')+card('<p style="font-size:30px;line-height:1.45;color:#13233A">'+b('靠少數大贏家：')+'拿掉貢獻最大的 10 檔，超額從 +24.8 降到 +8.5。</p>','flex:1')+'</div>'+
src('單位：百分點（當年策略報酬 − 含息大盤報酬）。2019/04 起每季檢查（2019 為 4～12 月）。「拿掉 10 檔」為 2020/01 起版本。負值長條往下的部分以紅色表示，高度僅示意。'+DISC),
'約 2 分鐘。逐年看，8 年裡有 2 年輸大盤，2024 年輸 9 個百分點。而且獲利很集中：拿掉貢獻最大的 10 檔股票，例如南亞科、世芯、祥碩，超額就從 25 降到 8.5。這代表要讓贏家跑，也代表要分散持有，這部分下週的投資組合會講。',h2='')

S['n-dont']=sec('n-dont','基本面的買進決策','三個「不要」：回測都輸大盤',
'''<div class="cards">
<div class="card" style="padding:30px 36px"><p class="tag">不要 1</p><h3 style="font-size:42px;margin-bottom:10px">便宜就買</h3><p style="font-size:31px">PE 最低 20%：每年超額 −7.2</p></div>
<div class="card" style="padding:30px 36px"><p class="tag">不要 2</p><h3 style="font-size:42px;margin-bottom:10px">跌深就買</h3><p style="font-size:31px">個股從 12 個月高點跌 20% 買進，持有 12 個月：只有 31% 贏大盤，超額中位數 −17.1</p></div>
<div class="card" style="padding:30px 36px"><p class="tag">不要 3</p><h3 style="font-size:42px;margin-bottom:10px">猜景氣底部</h3><p style="font-size:31px">毛利率低檔回升就買：每年超額 −11.9</p></div>
</div>
<div class="card" style="margin-top:24px;padding:24px 44px;border-left:8px solid #E0AE52"><p style="font-size:38px;color:#13233A;font-weight:500">買「正在變好」的公司，不是買「看起來便宜」的公司。</p></div>'''+
src('「跌深」= 月底還原收盤 ÷ 過去 12 個月最高月收盤 − 1，第一次跌破 −20%；有分析師追蹤的股票，2018～2025，共 2,945 次。其餘定義見前頁與附錄。'+DISC),
'約 2 分鐘。把本週的反面證據整理成三個不要：便宜就買、跌深就買、猜景氣底部，回測都輸大盤。這不是說永遠不能在下跌時買，而是對個股來說，要先確認公司正在變好。大盤的下跌怎麼處理，第 3 週再談。')

for k,v in S.items():
    open(D+k+'.html','w').write(v)
print('ok',len(S))
