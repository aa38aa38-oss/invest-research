import pickle,numpy as np,sys
sys.path.insert(0,'/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt2')
from lib import *
W=pickle.load(open('W.pkl','rb'))
print(W['CW']['codes']==list(codes), pdate[-3:], days[-1][0])
j=list(codes).index('2330'); wl=W['CW']['labels']
f=PA[:,j]/PU[:,j]; print('factor 2330 first/last',f[0],f[-1])
for w in [0,1,2,3,4,100,101,300,511]:
    print(wl[w],W['CW']['M'][w,j],W['MA20']['M'][w,j],W['MA60']['M'][w,j])
