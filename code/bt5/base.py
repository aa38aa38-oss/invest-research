import sys; sys.path.insert(0,"/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3")
from wfac import *
nz=lambda a:np.where(np.isfinite(a),a,-9)
HL=pickle.load(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt5/HL.pkl','rb'))
HU=HL['HH']['M']; LU=HL['LL']['M']
fac=CA/CU
HA=HU*fac; LA=LU*fac
# sanity: high>=close>=low
ok=np.isfinite(HU)&np.isfinite(CU)&np.isfinite(LU)
viol=ok&((CU>HU*1.001)|(CU<LU*0.999))
day=np.array([int(l[6:8]) for l in wl])
def wk_exact(Mo):
    idx=np.where(day>=11,WT,WT-1); o=np.full((NW,S),np.nan); ok_=idx>=0; o[ok_]=Mo[idx[ok_]]; return o
fa=pickle.load(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt2/fac.pkl','rb'))
NHr=nz(wk_exact(fa['NH']))==1; ACCp=nz(wk_exact(fa['ACC']))>0
COVw=WF['COV']; R6w=nz(WF['R6'])
P26=np.full((NW,S),np.nan); P26[26:]=CA[26:]/CA[:-26]-1
r=np.full((NW,S),np.nan); r[1:]=CA[1:]/CA[:-1]-1
ri=np.r_[np.nan,IW[1:]/IW[:-1]-1]
