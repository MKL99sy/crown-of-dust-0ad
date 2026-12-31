import json, re, sys
base='/home/hatch/workspace/crown-of-dust-0ad/l10n-ar'
un=json.load(open(f'{base}/scratch-gui-other/un.json'))
lines=[]
for b in range(9):
    ls=open(f'{base}/scratch-gui-other/batch{b}.txt',encoding='utf-8').read().split('\n')
    if ls and ls[-1]=='': ls.pop()
    print(f'batch{b}: {len(ls)}')
    lines+=ls
print('total lines',len(lines),'un',len(un))
assert len(lines)==len(un), (len(lines),len(un))
def unesc(s):
    s=s.replace('\\\\','\x00').replace('\\n','\n').replace('\\t','\t').replace('\x00','\\')
    return s
trans=[unesc(s) for s in lines]
# fixups
trans=[t.replace('0 A.D.','0\u00a0A.D.').replace('المگیرين','المغيرين') for t in trans]
ph=lambda s: sorted(re.findall(r'%\([^)]+\)[#0\- +]*\d*(?:\.\d+)?[a-zA-Z%]|%[a-zA-Z%]',s))
bad=0
for i,(a,b) in enumerate(zip(un,trans)):
    if ph(a)!=ph(b):
        bad+=1; print('PH MISMATCH',i,repr(a),'=>',repr(b),ph(a),ph(b))
    if not b.strip() and a.strip(): print('EMPTY',i,repr(a)); bad+=1
    if a.count('\n')!=b.count('\n'): print('NL DIFF',i,repr(a),'=>',repr(b))
print('placeholder mismatches:',bad)
d={}
for a,b in zip(un,trans):
    if a in d and d[a]!=b: print('DUPE DIFF',repr(a),repr(d[a]),repr(b))
    d[a]=b
print('dict entries',len(d))
json.dump(d,open(f'{base}/dicts/gui-other-ar.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
