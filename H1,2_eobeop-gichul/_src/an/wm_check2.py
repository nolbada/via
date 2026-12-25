import json,re,sys,glob
sys.path.insert(0,'an'); import wm
CN='①②③④⑤'
T=json.load(open('an/wm_in/all.json'))
def nz(s): return re.sub(r'[\s_|【】\[\]()“”"\'’‘]|</?t>|</?u>|[①-⑤]','',s)
def plain(e): return re.sub(r'</?t>|[_|【】]','',re.sub(r'\(\((.+?)\)\)','',e))
cnt=0;mt=[];part=[];miss=[]
for G in (1,2):
    W=wm.load(G);D=json.load(open(f'final_g{G}.json'))
    for no,it in enumerate(D,1):
        if no not in W: miss.append((G,no));continue
        txt=it['text']
        ul={m[0]:m[1] for m in re.findall(r'([①-⑤])<u>(.*?)</u>',txt)}
        task=[t for t in T if t['G']==G and t['no']==no][0]
        for e in task['entries']:
            d=W[no].get(e['lb'])
            if not d: miss.append((G,no,e['lb']));continue
            cnt+=1
            j=' '.join(c[2] for c in d['ch'])
            ts=' '.join(plain(x) for x in re.findall(r'<t>(.*?)</t>',j))
            if task['kind']=='ul':
                want=ul.get(e['lb'],'')
                if nz(ts).lower()!=nz(want).lower(): mt.append((G,no,e['lb'],want,ts))
            else:
                if nz(e['correct']).lower() not in nz(ts).lower(): mt.append((G,no,e['lb'],e['correct'],ts))
            # 원문의 온전한 문장인지
            full=re.sub(r'\([ABC]\)\s*\[([^\]/]*)/([^\]]*)\]',lambda m:'§',txt)
            s=nz(re.sub(r'</?u>|[①-⑤]','',txt))
            sn=nz(e['sentence']).rstrip('.?!')
            raw=re.sub(r'</?u>|[①-⑤]','',txt)
            raw=re.sub(r'\([ABC]\)\s*\[\s*([^\]]*?)\s*/\s*([^\]]*?)\s*\]',lambda m:e['correct'] if task['kind']=='abc' and m.group(1)==e.get('correct') or task['kind']=='abc' and m.group(1) in e.get('wrong',[])+[e.get('correct')] and e['lb'] else m.group(0),raw)
            if task['kind']=='ul':
                i=s.find(sn)
                if i<0: part.append((G,no,e['lb'],'원문에 없음',e['sentence']))
                else:
                    sents=[nz(x).rstrip('.?!') for x in re.split(r'(?<=[.?!])["”]?\s+',re.sub(r'</?u>|[①-⑤]','',txt))]
                    if not any(sn==x for x in sents) and not (sn[0:1] and any(x and x in sn for x in sents) and s[i-1:i] in ('','.','?','!')):
                        part.append((G,no,e['lb'],'일부',e['sentence']))
print('entries',cnt,'missing',miss)
print('밑줄 불일치',len(mt));[print(x) for x in mt]
print('부분 문장',len(part));[print(x) for x in part]
