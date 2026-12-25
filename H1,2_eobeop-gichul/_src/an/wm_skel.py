# 작업자에게 줄 문항별 뼈대 만들기
import sys,json,glob,re
sys.path.insert(0,'an')
from frag import _items
from fixes import FIX
ED={}
for f in glob.glob('edata_qa/e_s*.json'): ED.update(json.load(open(f)))
CN='①②③④⑤'
def clean(s):
    s=re.sub(r'</?t>','',s).strip()
    s=re.sub(r'^/\s*','',s)
    s=re.sub(r'^\[\s*(.*?)\s*\]([.,;:?!]?)$',r'\1\2',s)
    return s
TASKS=[]
for G in '12':
    D=json.load(open(f'final_g{G}.json')); it_=_items(G)
    for no,it in enumerate(D,1):
        e=ED[it['tag']]; a=it_[no]
        S=[dict(lb=s['lb'],ch=[(clean(c[0]),c[1]) for c in s['ch']],tr=s['tr'],note=s['note'][1]) for s in a['sents']]
        ent=[]
        if it['kind']=='ul':
            for num,word,kw,reason,wrong in e['opts']:
                s=[x for x in S if num in x['lb']]; assert len(s)>=1,(G,no,num)
                d=dict(lb=num,word=word,point=kw,reason=reason,is_answer=bool(wrong),sentence=' '.join(c[0] for x in s for c in x['ch']),chunks=[c for x in s for c in x['ch']],tr=' '.join(x['tr'] for x in s))
                if wrong: d['correct_form'],d['why']=FIX[(G,no)]
                ent.append(d)
        else:
            for lab,opts in e['blanks']:
                s=[x for x in S if lab in x['lb'] or lab.strip('()') in re.findall('[ABC]',x['lb'])]; assert s,(G,no,lab,[x['lb'] for x in S])
                ent.append(dict(lb=lab,correct=[o[0] for o in opts if o[3]][0],wrong=[o[0] for o in opts if not o[3]],point=[o[1] for o in opts if o[3]][0],reason=[o[2] for o in opts if o[3]][0],is_answer=True,sentence=' '.join(c[0] for x in s for c in x['ch']),chunks=[c for x in s for c in x['ch']],tr=' '.join(x['tr'] for x in s)))
        TASKS.append(dict(G=int(G),no=no,tag=it['tag'],kind=it['kind'],entries=ent))
json.dump(TASKS,open('an/wm_in/all.json','w'),ensure_ascii=False)
todo=[t for t in TASKS if not (t['G']==2 and t['no']==2)]
N=12
tot=sum(len(t['entries']) for t in todo);print(len(todo),tot)
b=[[]];c=0
for t in todo:
    if c>=tot/N*len(b) and len(b)<N: b.append([])
    b[-1].append(t);c+=len(t['entries'])
for i,x in enumerate(b,1):
    json.dump(x,open(f'an/wm_in/batch{i:02d}.json','w'),ensure_ascii=False,indent=0)
    print(i,len(x),sum(len(t['entries']) for t in x),(x[0]['G'],x[0]['no']),(x[-1]['G'],x[-1]['no']))
