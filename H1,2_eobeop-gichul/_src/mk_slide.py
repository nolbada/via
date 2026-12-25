# 어법 뽀개기 해설 슬라이드(선생님 수업용) 전체 생성.  python3 -I mk_slide.py <학년 1|2> <출력.html>
import json,re,html,glob,sys
G=sys.argv[1];OUT=sys.argv[2]
D=json.load(open(f'final_g{G}.json',encoding='utf8'))
for _x in D: _x['tr']=re.sub(r'</?u>','',_x['tr'])
ED={}
for f in sorted(glob.glob('edata_qa/e_s*.json')): ED.update(json.load(open(f,encoding='utf8')))
CN="①②③④⑤"
E=html.escape
def hl(s): return re.sub(r'\{\{(.*?)\}\}',r'<mark>\1</mark>',E(s))
PROT=lambda x: re.sub(r'\b(?:[A-Za-z]\.){2,}|\b(?:Mr|Mrs|Ms|Dr|St|Jr|Sr|Prof|vs|etc|No|U\.S|a\.m|p\.m)\.|\b[A-Z]\.(?=\s[A-Z])',lambda m:m.group(0).replace('.','\x01'),x)
def split_en(t): return [p.replace('\x01','.') for p in re.split(r'(?<=[.?!])["”]?\s+(?=[“"A-Z(①])',PROT(t.strip()))]
def split_ko(t): return [p.replace('\x01','.') for p in re.split(r'(?<=[.?!])["”]?\s+',PROT(t.strip())) if p]
def align(en,ko):
    """영어 문장 n개에 한글 조각을 길이 비례로 이어 붙여 n개로 맞춘다(짧은 쪽이 영어면 영어를 묶음)."""
    if len(en)==len(ko): return [[x] for x in en],[[x] for x in ko],0
    import itertools
    A,B=(en,ko)
    # 둘 중 많은 쪽을 적은 쪽 개수의 연속 묶음으로 나눔(비율 제곱오차 최소 DP)
    many,few=(ko,en) if len(ko)>len(en) else (en,ko)
    n=len(few);m=len(many)
    lf=[len(x) for x in few];lm=[len(x) for x in many]
    r=sum(lm)/sum(lf) if len(ko)>len(en) else sum(lm)/sum(lf)
    INF=1e18;dp=[[INF]*(m+1) for _ in range(n+1)];bk=[[0]*(m+1) for _ in range(n+1)];dp[0][0]=0
    pre=[0]
    for x in lm: pre.append(pre[-1]+x)
    for i in range(1,n+1):
        for j in range(i,m+1):
            for k in range(i-1,j):
                if dp[i-1][k]>=INF: continue
                c=dp[i-1][k]+((pre[j]-pre[k])-r*lf[i-1])**2/(1+lf[i-1])
                if c<dp[i][j]: dp[i][j]=c;bk[i][j]=k
    cuts=[];j=m
    for i in range(n,0,-1): k=bk[i][j];cuts.append((k,j));j=k
    cuts.reverse();grp=[many[a:b] for a,b in cuts]
    if len(ko)>len(en): return [[x] for x in en],grp,1
    return grp,[[x] for x in ko],1
sys.path.insert(0,'an');import wm as _wm
_WM=_wm.load(G)
def _wa(n,lb): return _wm.block(_WM[n][lb]) if lb in _WM.get(n,{}) else ''
SECS=[];META=[];REPORT=[]
for ix,it in enumerate(D):
    e=ED[it['tag']];tg=it['tag'].split('_');y,mo,q=tg[0],tg[1],tg[-1]
    en=split_en(it['text']);ko=split_ko(it['tr'])
    ge,gk,mis=align(en,ko)
    if mis: REPORT.append((it['tag'],len(en),len(ko),[(a[0][:22],b[0][:14]) for a,b in zip(ge,gk)]))
    # 정답 검증
    if it['kind']=='ul':
        w=[i+1 for i,o in enumerate(e['opts']) if o[4]];assert w==[it['ans']],it['tag']
    else:
        bl=[[x for x in b[1] if x[3]][0][0].lower() for b in e['blanks']];assert [c.lower() for c in it['ch'][it['ans']-1]]==bl,it['tag']
    # 요약 박스(strat)와 칸 연결 확인: 해당 칸 단어가 더 많이 나오는 설명을 연결
    smap={}
    if it['kind']=='abc':
        words=[{o[0].lower() for o in b[1]} for b in e['blanks']]
        for i,b in enumerate(e['blanks']):
            L=b[0].strip('()')
            sc=[sum(1 for w in words[i] if re.search(r'\b'+re.escape(w)+r'\b',' '.join(map(str,s)).lower())) for s in e['strat']]
            best=max(range(len(sc)),key=lambda k:(sc[k],k==i))
            smap[L]=best if sc[best]>0 else (i if i<len(e['strat']) else None)
    rows='';cards=''
    for r,(ge_i,gk_i) in enumerate(zip(ge,gk)):
        sen=' '.join(ge_i);kos=' '.join(gk_i)
        h=E(sen)
        if it['kind']=='ul':
            lbl=re.findall(r'[①-⑤]',sen)
            h=re.sub(r'([①-⑤])&lt;u&gt;(.*?)&lt;/u&gt;',lambda m:f'<span class="tp" data-n="{CN.index(m.group(1))+1}"><b>{m.group(1)}</b><u>{m.group(2)}</u></span>',h)
            ls=','.join(str(CN.index(c)+1) for c in lbl)
        else:
            lbl=re.findall(r'\(([ABC])\)\[',sen)
            h=re.sub(r'\(([ABC])\)\[(.*?)\s*/\s*(.*?)\]',lambda m:f'<span class="ab" data-l="{m.group(1)}"><b>({m.group(1)})</b><i class="o" data-w="{m.group(2).strip()}">{m.group(2).strip()}</i><i class="o" data-w="{m.group(3).strip()}">{m.group(3).strip()}</i></span>',h)
            ls=','.join(lbl)
        rows+=f'<div class="ln" data-ls="{ls}" data-ko="{E(kos)}">{h}<div class="slot"></div></div>'
    if it['kind']=='ul':
        for num,word,kw,reason,wrong in e['opts']:
            k=CN.index(num)+1
            note='어법상 틀린 표현이에요' if wrong else '이 표현은 어법에 맞아요'
            cards+=f'<div class="cdw" data-n="{k}"><div class="ex {"ok" if wrong else "no"}"><span class="bgx">{"정답" if wrong else "오답"}</span><b>{E(num)} {E(word)}</b> <span>{E(kw)}</span><div class="nn">{note}</div><p>{hl(reason)}</p></div>{_wa(ix+1,num)}</div>'
    else:
        for i,(lab,opts) in enumerate(e['blanks']):
            L=lab.strip('()')
            exs=''.join(f'<div class="ex {"ok" if o[3] else "no"}"><span class="bgx">{"정답" if o[3] else "오답"}</span><b>{E(o[0])}</b> <span>{E(o[1])}</span><p>{hl(o[2])}</p></div>' for o in opts)
            chips=''.join(f'<span class="cp {"ok" if o[3] else "no"}">{"정답" if o[3] else "오답"} {E(o[0])}</span>' for o in opts)
            si=smap.get(L);stt=e['strat'][si] if si is not None and si<len(e['strat']) else None
            sm=f'<div class="pt2"><b>{hl(stt[0])}</b><br>{hl(stt[1])}</div>' if stt else ''
            cards+=f'<div class="cdw" data-l="{L}"><h4>{E(lab)}</h4>{exs}<div class="chips">{chips}</div>{sm}{_wa(ix+1,"("+L+")")}</div>'
    notes=f'<div class="pt">{E(e["point"])}</div>'
    for s in e['strat']:
        notes+=f'<div class="nt"><h4>{E(s[0])}</h4><p>{hl(s[1])}</p><div class="eg"><div>{E(s[2])}<br><small>{hl(s[3])}</small></div><div>{E(s[4])}<br><small>{hl(s[5])}</small></div></div><small>{E(s[6])}</small></div>'
    for mm in e.get('more',[]): notes+=f'<div class="nt"><h4>{E(mm[0])}</h4><p>{hl(mm[1])}</p><small>{E(mm[2])} — {E(mm[3])}</small></div>'
    notes+='<div class="nt"><h4>어휘</h4><small>'+' · '.join(f'<b>{E(a)}</b> {E(b)}' for a,b in it['voc'])+'</small></div>'
    ans=(CN[it['ans']-1]+' '+E(e['opts'][it['ans']-1][1])) if it['kind']=='ul' else CN[it['ans']-1]+' '+' / '.join(it['ch'][it['ans']-1])
    META.append([y,mo,q])
    SECS.append(f'<section class="it" id="s{ix}" hidden><div class="hd"><small>{y}년 {mo} 고{G} · {q}번</small><h1>{E(it["instr"])}</h1></div><div class="card"><div class="q">{rows}</div><div class="bar"><button class="bA">정답 한눈에 보기</button><button class="s bK">해석 보기</button><button class="s bN">수업 노트 펼치기</button><button class="s bR">처음부터 다시</button></div><div class="ans">정답 {ans}</div></div><div class="store" hidden>{cards}</div><div class="card tr" hidden><h4>해석</h4>{E(it["tr"])}</div><div class="card notes" hidden>{notes}</div></section>')
NAV='<div class="nv"><a class="pv">‹ 이전</a><span class="cnt"></span><a class="nx">다음 ›</a></div>'
CSS=open('mk_slide_css.txt',encoding='utf8').read()+_wm.CSS
JS=open('mk_slide_js.txt',encoding='utf8').read()
page=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>어법 뽀개기 고{G} 해설 슬라이드</title><style>{CSS}</style></head><body><a class="back" href="g{G}-haeseol.html">목록</a><main><div class="yr" id="yr"></div><div class="yr mr" id="mr"></div>{NAV}{''.join(SECS)}<div class="nv bot">{NAV[len('<div class="nv">'):-6]}</div></main><script>var M={json.dumps(META,ensure_ascii=False)};{JS}</script></body></html>'''
open(OUT,'w',encoding='utf8').write(page)
print(G,len(D),'items',len(page),'chars; row-mismatch items',len(REPORT))
json.dump(REPORT,open(f'rep_g{G}.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
