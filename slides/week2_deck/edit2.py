S='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/w2/project/slides/'
def rep(f,a,b_):
    p=S+f+'.html'; t=open(p).read()
    assert a in t,(f,a[:40]); open(p,'w').write(t.replace(a,b_))
rep('cover','用聯發科走完一次完整研究；最後接到左側與右側交易','用聯發科走完一次完整研究；最後整理基本面的買進條件')
rep('cover','最後一章把分析接到左側與右側兩種交易，銜接第 3 週的完整交易體系。','第 5 章整理基本面出現什麼訊號才買，並附上 2019 年以來的回測證據；技術面買點、賣出與投資組合在第 3 週。')
rep('ind-cmp','<td style="padding:10px 12px;font-weight:700">買法</td><td style="padding:10px 12px">競爭力不變，估值合理就分批</td><td style="padding:10px 12px">不追價，等價格回到區間</td><td style="padding:10px 12px">不追價，確認轉折再進</td>',
 '<td style="padding:10px 12px;font-weight:700">買進訊號</td><td style="padding:10px 12px">營收創新高、預估上修</td><td style="padding:10px 12px">核心成長加速、估值回到區間</td><td style="padding:10px 12px">本業獲利確認轉強</td>')
rep('ind-cmp','教學整理，不是投資建議；實際買法請搭配第 6 章的左側與右側。','教學整理，不是投資建議；買進條件見第 5 章。')
rep('ind-cmp','買法欄位為教學整理。','買進訊號欄位為教學整理，第 5 章有回測證據。')
rep('st-impact','<li style="margin:6px 0">適合：左側，逢低分批</li>','<li style="margin:6px 0">買進訊號：營收創新高、預估上修</li>')
rep('st-impact','<li style="margin:6px 0">適合：右側，順勢，並先寫停損</li>','<li style="margin:6px 0">買進訊號：營收真的轉強，不猜底部</li>')
rep('st-impact','分類之後，才決定怎麼評估公司，以及用左側還是右側。','分類之後，才決定看哪些指標、怎麼評估公司。')
rep('st-impact','第 6 章會把這個分類接到左側與右側交易。','第 5 章會用回測說明基本面的買進條件。')
rep('st-impact','<h2 style="margin-bottom:24px;">分類決定估值方法與買法</h2>','<h2 style="margin-bottom:24px;">分類決定估值方法與買進訊號</h2>')
rep('st-cycle','<li style="margin:6px 0">進場看報價止跌回升</li>','<li style="margin:6px 0">等報價回升、營收轉強再研究</li>')
rep('st-judge','<td style="font-weight:700">進場時機</td><td>競爭力不變，估值合理</td><td>報價止跌回升，景氣轉折</td>','<td style="font-weight:700">買進訊號</td><td>營收創新高、預估上修</td><td>報價回升，營收真的轉強</td>')
rep('st-judge','PE 的意義、進場時機。','PE 的意義、買進訊號。')
rep('s-sop','<p class="eyebrow">衛星部位 ｜ 研究 SOP</p>','<p class="eyebrow">研究 SOP</p>')
rep('s-sop','<h3 style="font-size:38px;margin:0 0 4px">風控</h3><p style="font-size:29px;line-height:1.4;color:#44546A">部位上限、出場條件（第 3 週）</p>',
 '<h3 style="font-size:38px;margin:0 0 4px">買進條件</h3><p style="font-size:29px;line-height:1.4;color:#44546A">營收新高、上修 ≥3%、股價在漲（第 5 章）</p>')
rep('s-sop','下週會把第 7 步的出場條件、部位上限與整個決策流程，寫成一頁式投資憲法。','第 7 步是第 5 章的基本面買進條件。下週再加上技術面買點、出場條件與部位上限，寫成一頁式投資憲法。')
rep('s-hw','<p class="tag" style="font-size:28px">它在產業鏈的位置</p><p style="font-size:34px;color:#8FA0B8;margin-top:6px">＿＿＿＿＿＿＿＿</p>',
 '<p class="tag" style="font-size:28px">營收新高？上修？股價在漲？</p><p style="font-size:34px;color:#8FA0B8;margin-top:6px">是／否 ＿ ＿ ＿</p>')
print('ok')
