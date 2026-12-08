import json,time,urllib.request,os
out={}
if os.path.exists('tri.json'): out=json.load(open('tri.json'))
for y in range(2016,2027):
    for m in range(1,13):
        k='%d%02d'%(y,m)
        if k in out or k>'202612' : continue
        if k<'201612': continue
        url='https://www.twse.com.tw/rwd/zh/TAIEX/MFI94U?date=%s01&response=json'%k
        for a in range(4):
            try:
                req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
                d=json.load(urllib.request.urlopen(req,timeout=20))
                if d.get('stat')=='OK':
                    out[k]=[[r[0],float(r[1].replace(',',''))] for r in d['data']]
                else: out[k]=[]
                break
            except Exception as e:
                print(k,'err',e); time.sleep(8)
        json.dump(out,open('tri.json','w'))
        time.sleep(2.5)
print(len(out),'months', sum(1 for v in out.values() if v))
