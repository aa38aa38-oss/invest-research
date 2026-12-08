import pandas as pd,numpy as np,pickle
U='/root/.claude/uploads/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/'
fs={'MA20':'3854e219-____-____-3.xlsx','MA60':'d2831d1a-____-____-2.xlsx','CW':'b8616aee-____-____-4.xlsx'}
W={}
for k,f in fs.items():
    df=pd.read_excel(U+f,header=None)
    codes=[str(x) for x in df.iloc[0,5:]]; names=list(df.iloc[1,5:])
    lab=list(df.iloc[2:,2]); M=df.iloc[2:,5:].apply(pd.to_numeric,errors='coerce').values.astype(float)
    W[k]=dict(codes=codes,names=names,labels=[str(x)[:8] for x in lab],M=M)
    print(k,M.shape,W[k]['labels'][:2],W[k]['labels'][-2:],np.isfinite(M).mean())
assert W['MA20']['codes']==W['CW']['codes']==W['MA60']['codes']
assert W['MA20']['labels']==W['CW']['labels']
pickle.dump(W,open('W.pkl','wb'))
