import pickle,numpy as np,openpyxl,pandas as pd
D=pickle.load(open('bt2/D.pkl','rb'))
def oldsheet(n):
    wb=openpyxl.load_workbook('xl/eps120.xlsx',read_only=True,data_only=True)
    rows=list(wb[n].iter_rows(values_only=True)); codes=[str(c) for c in rows[0][5:]]
    M=pd.DataFrame([r[5:] for r in rows[2:] if r[4] is not None],columns=codes).apply(pd.to_numeric,errors='coerce')
    return M[D['收盤價']['codes']].values if len(set(codes))==len(codes) else M.loc[:,~M.columns.duplicated()][D['收盤價']['codes']].values
for n in ():
    o=oldsheet(n); m=D[n]['M']
    both=np.isfinite(o)&np.isfinite(m)
    print(n,'舊非空',np.isfinite(o).sum(),'新非空',np.isfinite(m).sum(),'相同比例',np.mean(np.isclose(o[both],m[both])))
C=D['預估當年EPS']['M'];N=D['預估下一年EPS']['M'];Q=D['實際EPS(季)']['M']
print('\n每年12月 有今年預估檔數 / 有明年預估檔數')
lab=D['預估當年EPS']['labels']
for i,l in enumerate(lab):
    if l[4:6]=='12' or l[4:6]=='06': print(l[:6],np.isfinite(C[i]).sum(),np.isfinite(N[i]).sum())
# Is current-year "estimate" for uncovered stocks just = actual? check 2025: Dec-2025 cur est vs sum of 2025 Q1..Q4 actual
ql=D['實際EPS(季)']['labels']
qi=[ql.index('2025Q%d公告基本每股盈餘(元)'%k) for k in (1,2,3,4)]
act=Q[qi].sum(axis=0)
i=lab.index('202512機構估稅後EPS(元)')
cov=np.isfinite(N[i]); unc=~cov&np.isfinite(C[i])
for nm,m in (('有明年預估',cov),('沒有明年預估',unc)):
    d=np.abs(C[i][m]-act[m]); print(nm,'2025/12今年預估 vs 2025全年實際EPS：差<0.05元比例 %.0f%%, 中位差 %.2f'%(np.nanmean(d<0.05)*100,np.nanmedian(d)))
# does cur estimate for uncovered stocks change month to month within year?
j=lab.index('202506機構估稅後EPS(元)')
for nm,m in (('有明年預估',np.isfinite(N[j])),('沒有明年預估',~np.isfinite(N[j])&np.isfinite(C[j]))):
    ch=np.isclose(C[j][m],C[j-1][m]); print(nm,'2025/06 vs 05 今年預估不變比例 %.0f%%'%(np.nanmean(ch)*100))
# examples
codes=D['收盤價']['codes'];names=D['收盤價']['names']
ex=np.where(unc)[0][:5]
for s in ex: print(codes[s],names[s],'今年預估序列2025:',[C[lab.index('2025%02d機構估稅後EPS(元)'%m)][s] for m in range(1,13)],'2025實際',round(act[s],2))
