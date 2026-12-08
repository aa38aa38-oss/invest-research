import openpyxl,numpy as np,pandas as pd,pickle
wb=openpyxl.load_workbook('xl2/v11.xlsx',read_only=True,data_only=True)
D={}
for ws in wb.worksheets:
    rows=[r for r in ws.iter_rows(values_only=True)]
    codes=[str(c) for c in rows[0][5:]]; names=[str(c) for c in rows[1][5:]]
    data=[r for r in rows[2:] if r[4] is not None]
    labels=[str(r[4]) for r in data]
    M=pd.DataFrame([r[5:] for r in data],columns=codes).apply(pd.to_numeric,errors='coerce').values
    D[ws.title]=dict(codes=codes,names=names,labels=labels,M=M)
    nn=np.isfinite(M).sum(axis=1)
    print('==',ws.title,M.shape,'| first',labels[0],'last',labels[-1],'| 非空檔數 first/mid/last',nn[0],nn[len(nn)//2],nn[-1])
pickle.dump(D,open('bt2/D.pkl','wb'))
c0=D['收盤價']['codes']
print('各表代號順序相同:',all(D[k]['codes']==c0 for k in D))
old=openpyxl.load_workbook('xl/eps120.xlsx',read_only=True)
oc=[str(c) for c in next(old['收盤價'].iter_rows(values_only=True))][5:]
print('舊檔檔數',len(oc),'新檔',len(c0),'交集',len(set(oc)&set(c0)),'新增',list(set(c0)-set(oc))[:10])
print('前20檔',list(zip(c0[:20],D['收盤價']['names'][:20])))
