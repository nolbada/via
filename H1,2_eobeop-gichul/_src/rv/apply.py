import json,glob,sys,re,importlib.util,pprint
sys.path.insert(0,'an'); from fixes import FIX
FIX=dict(FIX)
OUT=sys.argv[1]; SKIP=eval(open(sys.argv[2]).read()) if len(sys.argv)>2 else {'skip':set(),'sub':{}}
Ef={f:json.load(open(f,encoding='utf8')) for f in sorted(glob.glob('edata_qa/e_s*.json'))}
fin={g:json.load(open(f'final_g{g}.json')) for g in '12'}
P={}
for f in ['an/data.py']+sorted(glob.glob('an/parts/g*.py')):
    sp=importlib.util.spec_from_file_location('m',f);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);P[f]=m.ITEMS
def anitem(g,n):
    for f,L in P.items():
        gg='2' if f.endswith('data.py') else f.split('/g')[-1][0]
        if gg==g:
            for it in L:
                if it['no']==n:return it
def walk(o,fn):
    if isinstance(o,str):return fn(o)
    if isinstance(o,(list,tuple)):return type(o)(walk(x,fn) for x in o)
    if isinstance(o,dict):return {k:walk(v,fn) for k,v in o.items()}
    return o
bad=0;ok=0
for f in sorted(glob.glob(OUT+'/*.json')):
    base=f.split('/')[-1][:-5];g=base[1]
    for i,x in enumerate(json.load(open(f,encoding='utf8'))):
        if (base,i) in SKIP['skip']:continue
        x=dict(x);n=x['no'];x['new']=SKIP['sub'].get((base,i),x['new'])
        if x['part']=='역할':
            hit=0
            for s in anitem(g,n)['sents']:
                if s['lb']==x['lb']:
                    s['ch']=[(c[0],c[1],x['new'],c[3]) if c[0]==x['en'] and not hit and [hit:=hit+1] else tuple(c) for c in s['ch']]
            if hit!=1:print('BAD역할',base,i,hit);bad+=1
            else:ok+=1
            continue
        if x['part']=='고침줄':
            a=list(FIX[(g,n)]);c=[k for k in(0,1) if x['old'] in a[k]]
            if len(c)!=1:print('BAD고침',base,i,a,x['old']);bad+=1;continue
            a[c[0]]=a[c[0]].replace(x['old'],x['new']);FIX[(g,n)]=tuple(a);ok+=1;continue
        cnt=[0];old=x['old'];new=x['new']
        def fn(s):
            if x.get('exact'):
                if s==old:cnt[0]+=1;return new
                return s
            k=s.count(old)
            if k:cnt[0]+=k;return s.replace(old,new)
            return s
        if x['part']=='해설':
            tag=fin[g][n-1]['tag'];ef=[e for e in Ef.values() if tag in e][0];v=walk(ef[tag],fn)
            if cnt[0]==1 or(x.get('all') and cnt[0]):ef[tag]=v;ok+=1
            else:print('BAD해설',base,i,cnt[0],old[:60]);bad+=1
        else:
            it=anitem(g,n);v=walk(it['sents'],fn)
            if cnt[0]==1 or(x.get('all') and cnt[0]):it['sents']=v;ok+=1
            else:print('BAD분석',base,i,cnt[0],old[:60]);bad+=1
def lab(g,n,lb,en,role=None,tag=None):
    global ok
    h=0
    for s in anitem(g,n)['sents']:
        if s['lb']==lb:
            L=[]
            for c in s['ch']:
                c=tuple(c)
                if c[0].startswith(en):h+=1;c=(c[0],c[1],c[2] if role is None else role,c[3] if tag is None else tag)
                L.append(c)
            s['ch']=L
    assert h==1,(g,n,lb,en,h);ok+=1
if len(sys.argv)>3: exec(open(sys.argv[3]).read())
print('ok',ok,'bad',bad)
if bad and '--force' not in sys.argv: sys.exit(1)
for f,e in Ef.items():open(f,'w',encoding='utf8').write(json.dumps(e,ensure_ascii=False,indent=1))
for f,L in P.items():open(f,'w',encoding='utf8').write('# -*- coding: utf-8 -*-\nITEMS='+pprint.pformat(L,width=160,sort_dicts=False)+'\n')
open('an/fixes.py','w',encoding='utf8').write("# (G, 문항번호) -> (바른 형태, 근거 한 줄)\nFIX="+pprint.pformat(FIX,width=140,sort_dicts=False)+"\n")
