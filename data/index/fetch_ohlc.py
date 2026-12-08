import json,time,urllib.request,os,sys
fn=sys.argv[1]; out=json.load(open(fn)) if os.path.exists(fn) else {}
for y in range(2016,2027):
    for m in range(1,13):
        k='%d%02d'%(y,m)
        if k in out and out[k] or k>'202612': continue
        url='https://www.twse.com.tw/rwd/zh/TAIEX/MI_5MINS_HIST?date=%s01&response=json'%k
        for a in range(4):
            try:
                d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20))
                out[k]=[[r[0]]+[float(x.replace(',','')) for x in r[1:5]] for r in d.get('data',[])] if d.get('stat')=='OK' else []
                break
            except Exception as e: print(k,'err',e,flush=True); time.sleep(8)
        json.dump(out,open(fn,'w')); time.sleep(2.5)
print(len(out),'months',sum(len(v) for v in out.values()),'days')
