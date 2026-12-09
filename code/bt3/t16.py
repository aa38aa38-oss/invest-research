exec(open('/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/bt3/t13.py').read().split("\nfor exact in")[0])
E1_,REVE_,XF_,XR_,accs=build(True)
for nm,e,X,sc in [('EPS版 10檔（按半年漲幅）',E1_,XF_,nz(P26)),('營收版 10檔（按半年漲幅）',REVE_,XR_,nz(P26))]:
    cv=run(nm,entry=e,X=X,score=sc,K=10)
    for w in (0.3,0.5,0.7,1.0): mix(cv,w)
