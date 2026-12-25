import sys,re,json,glob,html
sys.path.insert(0,'an');g=sys.argv[1]
import frag as F
from fixes import FIX
s=open(f'nav/a{g}.html',encoding='utf8').read()
open(f'/tmp/t{g}.html','w',encoding='utf8').write(s.replace('function isOpen(k){','function isOpen(k){return true;',1))
nz=lambda t:re.sub(r'\s+','',re.sub(r'\{\{|\}\}','',html.unescape(re.sub(r'<[^>]+>','',t)))).replace('→','')
E={}
for f in glob.glob('edata_qa/e_s*.json'):E.update(json.load(open(f)))
miss=0;tot=0
for n,it in enumerate(json.load(open(f'final_g{g}.json')),1):
    i=s.find(f'id="p{n}"');j=s.find('<section',i);t=nz(s[i:j if j>0 else None]);e=E[it['tag']]
    L=[e['point']]+[x[k] for x in e['strat'] for k in(0,1,3,5)]+[x for m in e['more'] for x in m]+[p[k] for p in e['pred'] for k in('en','ko','q','ans','exp')]+[x for p in e['pred'] for x in p['pts']]
    L+=[o[3] for o in e['opts']] if 'opts' in e else [c[2] for b in e['blanks'] for c in b[1]]+[w[2] for w in e['wrong']]
    for x in F._items(g)[n]['sents']: L+=[x['tr'],x['note'][1]]
    for x in L:
        tot+=1
        if nz(x) not in t:
            miss+=1
            if miss<9: print('MISS',n,x[:100])
print('g',g,'문장',tot,'누락',miss)
import wm as _wm
s2=nz(s);mw=0;tw=0
for n,v in _wm.load(g).items():
    for lb,d in v.items():
        for x in [c[3] for c in d['ch']]+([d['fix'][1],d['study'][0]]+d['study'][1]+[d['must'][0]]+d['must'][1] if d.get('must') else []):
            tw+=1
            if nz(x) not in s2: mw+=1
print('g',g,'새 분석',tw,'누락',mw)
