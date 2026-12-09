exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t13.py').read().split("\nfor exact in")[0])
E1_,REVE_,XF_,XR_,accs=build(True)
for K in (3,5,8,10,15,20,30):
    run('精確｜EPS版 %2d檔'%K,entry=E1_,X=XF_,score=sR,K=K)
for K in (3,5,8,10,15,20,30):
    run('精確｜營收版 %2d檔（按半年漲幅）'%K,entry=REVE_,X=XR_,score=nz(P26),K=K)
print('排序方式敏感度（精確、5檔與20檔）')
for nm,e,X,sc in [('EPS版 按半年漲幅',E1_,XF_,nz(P26)),('營收版 按EPS上修',REVE_,XR_,sR)]:
    for K in (5,20): run('%s %d檔'%(nm,K),entry=e,X=X,score=sc,K=K)
