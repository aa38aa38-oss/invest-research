import sys; sys.path.insert(0,"/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3")
from wfac import *
rw=CA[1:]/CA[:-1]-1
big=np.argwhere(np.isfinite(rw)&((rw>1.0)|(rw<-0.6)))
print('極端週報酬筆數',len(big))
for w,s in big[:40]:
    print(wl[w+1],codes[s],name_of[codes[s]],'未還原',CU[w,s],'->',CU[w+1,s],'還原',round(CA[w,s],2),'->',round(CA[w+1,s],2),'因子',round(FW[w,s],3),round(FW[w+1,s],3))
