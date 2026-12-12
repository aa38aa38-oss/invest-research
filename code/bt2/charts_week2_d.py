import sys
B='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/'
sys.path.insert(0,B+'bt2')
from lib import *
NAVY,GOLD,GOLDD,TEAL,RED,SOFT,LINE='#13233A','#E0AE52','#8A5A10','#276C67','#A8322B','#4A5568','#CFC6B2'
FONT="font-family=\"'Noto Sans TC','Microsoft JhengHei',Arial,sans-serif\""
def T_(x,y,s,size=24,fill=SOFT,anchor='start',weight=400): return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {FONT}>{s}</text>'
j=codes.index('2454')
ttm=np.full(T,np.nan)
for t in range(T):
    q=QIDX[t]
    if q>=3: ttm[t]=QE[q-3:q+1,j].sum()
tpe=PU[:,j]/ttm; fpe=PU[:,j]/N[:,j]
ts=[t for t in range(T) if ym[t]>=(2021,1)]
hist=[t for t in ts if ym[t]<=(2025,12)]
lo,md,hi=np.nanpercentile(fpe[hist],[10,50,90])
tl=T-1; price=PU[tl,j]; e26=C[tl,j]; e27=N[tl,j]; g=(e27/e26-1)*100; f=fpe[tl]; peg=f/g; tp=tpe[tl]
W,H=1664,340; L,R,TOP,BOT=80,1420,14,290; vmax=70
X=lambda k:L+(R-L)*k/(len(ts)-1); Y=lambda v:BOT-(BOT-TOP)*min(v,vmax)/vmax
b=[]
for v in range(0,71,10):
    b.append(f'<line x1="{L}" y1="{Y(v):.0f}" x2="{R}" y2="{Y(v):.0f}" stroke="{LINE}" stroke-width="1.5"/>'); b.append(T_(L-12,Y(v)+8,f'{v}',24,SOFT,'end'))
b.append(f'<rect x="{L}" y="{Y(hi):.0f}" width="{R-L}" height="{Y(lo)-Y(hi):.0f}" fill="{GOLD}" opacity=".22"/>')
b.append(f'<line x1="{L}" y1="{Y(md):.0f}" x2="{R}" y2="{Y(md):.0f}" stroke="{GOLDD}" stroke-width="3" stroke-dasharray="10 8"/>')
for k,t in enumerate(ts):
    if ym[t][1]==1: b.append(T_(X(k),BOT+36,str(ym[t][0]),24,SOFT,'middle'))
b.append(f'<line x1="{L}" y1="{BOT}" x2="{R}" y2="{BOT}" stroke="{NAVY}" stroke-width="3"/>')
pl=lambda arr,col,w,extra='':'<polyline points="'+' '.join(f'{X(k):.0f},{Y(arr[t]):.0f}' for k,t in enumerate(ts) if np.isfinite(arr[t]))+f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" {extra}/>'
b.append(pl(tpe,'#9AA3AF',4)); b.append(pl(fpe,NAVY,6))
b.append(T_(R+14,Y(tp)+8,f'近 4 季 {tp:.0f} 倍',26,SOFT,'start',700))
b.append(T_(R+14,Y(f)+8,f'明年預估 {f:.1f} 倍',26,NAVY,'start',700))
b.append(f'<rect x="{L+20}" y="{TOP+8}" width="28" height="20" fill="{GOLD}" opacity=".45"/>'+T_(L+58,TOP+26,f'金色帶：明年預估本益比的歷史區間 {lo:.0f}～{hi:.0f} 倍（虛線＝中位數 {md:.0f} 倍）',24,GOLDD,'start',700))
svg=f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">{"".join(b)}</svg>'
html=f'''<section id="v-river" style="--f:0.91">
<p class="eye">估值 ｜ 聯發科用三把尺</p>
<h2>用預估 EPS 算：聯發科沒有看起來那麼貴</h2>
{svg}
<div class="grid3" style="margin-top:8px">
<div class="card" style="padding:18px 26px"><p class="tag">用過去 4 季 EPS</p><p class="txt">{price:,.0f} ÷ {ttm[tl]:.1f} ＝ <b>{tp:.0f} 倍</b>，看起來很貴：股價已經在反映明年。</p></div>
<div class="card hl" style="padding:18px 26px"><p class="tag">尺 1：用明年預估 EPS</p><p class="txt">{price:,.0f} ÷ {e27:.1f}（2027）＝ <b>{f:.1f} 倍</b>；自己 2021～2025 年在 {lo:.0f}～{hi:.0f} 倍，仍偏高檔。</p></div>
<div class="card hl" style="padding:18px 26px"><p class="tag">尺 3：PEG</p><p class="txt">2027 預估成長 {e27:.0f} ÷ {e26:.1f} − 1 ＝ {g:.0f}%；PEG ＝ {f:.1f} ÷ {g:.0f} ＝ <b>{peg:.2f}</b>，小於 1。</p></div>
</div>
<p class="src">股價為 2026/12/07 收盤；EPS 預估為 FactSet 分析師共識中位數（提示詞 6 查的同一種數字），2026 年 {e26:.2f} 元、2027 年 {e27:.2f} 元。金色帶＝2021～2025 年每月「股價 ÷ 明年預估 EPS」的 10%～90% 位置。尺 2（同業）請用提示詞 6 查。</p>
<aside>約 3 分鐘。這一頁把前一頁的三把尺用在聯發科。如果用過去 4 季的 EPS，本益比約 {tp:.0f} 倍，看起來非常貴，但股價在反映的是明年的獲利，所以要用預估 EPS。用提示詞 6 查到的 2027 年預估 EPS 約 {e27:.0f} 元，本益比降到 {f:.1f} 倍，這叫預估本益比。跟自己比：過去 5 年預估本益比大約在 {lo:.0f} 到 {hi:.0f} 倍，中位數 {md:.0f} 倍，現在仍在高檔，但不是 60 倍那種離譜。再看 PEG：2027 年預估比 2026 年成長約 {g:.0f}%，PEG 只有 {peg:.2f}，用成長來看並不貴。所以結論取決於一件事：2027 年 EPS 翻倍的預估可不可靠。下一頁會看到，便宜只有在公司真的變好時才有用；如果預估落空，EPS 和本益比會一起往下，就是雙殺。</aside>
</section>
'''
open(B+'w2new/project/slides/v-river.html','w').write(html)
print(tp,f,lo,md,hi,g,peg,e26,e27,ttm[tl])
