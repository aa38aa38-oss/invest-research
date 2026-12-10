import pandas as pd,numpy as np,pickle,sys
f=sys.argv[1]; out={}
for sh in ('HH','LL'):
    df=pd.read_excel(f,sheet_name=sh,header=None)
    codes=[str(x) for x in df.iloc[0,5:]]
    lab=[str(x)[:8] for x in df.iloc[2:,2]]
    M=df.iloc[2:,5:].apply(pd.to_numeric,errors='coerce').values.astype(float)
    out[sh]=dict(codes=codes,labels=lab,M=M); print(sh,M.shape,lab[:2],lab[-2:],np.isfinite(M).mean())
W=pickle.load(open('../bt3/W.pkl','rb'))
print('codes same:',out['HH']['codes']==W['CW']['codes'], 'labels same:',out['HH']['labels']==W['CW']['labels'], len(W['CW']['labels']))
print(W['CW']['labels'][:2],W['CW']['labels'][-2:])
pickle.dump(out,open('HL.pkl','wb'))
