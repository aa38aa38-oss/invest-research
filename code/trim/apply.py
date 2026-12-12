import sys,json
P='/tmp/claude-0/-home-user/becc7bb4-7eef-5785-9e07-b41c18ca0d6a/scratchpad/w2new/project/slides/'
E=json.load(open(sys.argv[1]))
for sid,pairs in E.items():
    h=open(P+sid+'.html').read()
    for o,n in pairs:
        c=h.count(o)
        if c!=1: print('!!',sid,c,o[:60]); continue
        h=h.replace(o,n)
    open(P+sid+'.html','w').write(h)
print('ok')
