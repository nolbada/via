import json,sys,re
LV,VOL=sys.argv[1],sys.argv[2]   # 심화 1
PER={'심화':6,'기본':8}[LV]
U=json.load(open(f'/home/claude/sl/{LV}.json',encoding='utf8'))
O=json.load(open(f'/home/claude/mix/{LV}V{VOL}_order.json'))
A={}
import glob
tag={'심화':'s','기본':'b'}[LV]+VOL
for f in glob.glob(f'out/{tag}_u*.json'):
    u=int(re.search(r'_u(\d+)',f).group(1))
    for x in json.load(open(f,encoding='utf8')): A[(u,x['n'])]=x
CNM=json.load(open(f'cn_{LV}{VOL}.json'))
items=[]
for i,(u,n) in enumerate(O):
    it=U[u-1]['items'][n-1];a=A[(u,n)]
    items.append(dict(no=i+1,unit=u,unitTitle=U[u-1]['title'],pre=it['pre'],post=it['post'],opts=it['opts'],ans=it['ans'],rs=it['rs'],ko=it['ko'],chunks=a['chunks'],why=a['why'],wrong=a['wrong'],easy=a.get('easy','')))
import html as H
def un(x):
    if isinstance(x,str): return H.unescape(x)
    if isinstance(x,list): return [un(y) for y in x]
    if isinstance(x,dict): return {k:un(v) for k,v in x.items()}
    return x
items=un(items)
for it in items:
    for c in it['chunks']:
        c[1]=c[1].rstrip().rstrip('.')

P=[items[k:k+PER] for k in range(0,len(items),PER)]
M=dict(key=f'{LV}V{VOL}',title=f'어법 2480제 · {LV} Vol.{VOL}')
lib=open('/tmp/via/H1,2_eobeop-gichul/_src/egfs/egfs.js',encoding='utf8').read()
t=open('tpl_app.html',encoding='utf8').read()
t=t.replace('/*EGFS*/',lib).replace('/*META*/',json.dumps(M,ensure_ascii=False)).replace('/*DATA*/',json.dumps(P,ensure_ascii=False,separators=(',',':'))).replace('/*CN*/',json.dumps({str(k):v for k,v in CNM.items()}))
t=t.replace('../../common/base.js','../common/base.js')
open(f'app/{LV}V{VOL}.html','w',encoding='utf8').write(t);print(len(P),'pages',len(t))
