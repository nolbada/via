import json,re,sys,subprocess,os
LH,RW,LW='2.2','46mm','119mm'
CIRC='①②③④⑤'
CSS=open('style.css',encoding='utf8').read()
def fix(t): return t.replace('mostspoken','most-spoken').strip()
def blanks(t): return re.sub(r'\((A|B|C)\)\s*\[([^\]]+)\]',lambda m:'<b class="bl">(%s)</b> [%s]'%(m.group(1),m.group(2)),t)
def under(t): return re.sub(r'([①②③④⑤])\s*<u>(.*?)</u>',lambda m:'<span class="cn">%s</span><u>%s</u>'%(m.group(1),m.group(2)),t)
def src(tag):
    m=re.match(r'(\d{4})_(\d+)월_고(\d)_(\S+?)_(\d+)',tag)
    o={'부산교육청':'부산광역시교육청','인천교육청':'인천광역시교육청'}.get(m.group(4),m.group(4))
    if m.group(1)=='2010' and m.group(2)=='6':o=f'2010학년도 6월 고{m.group(3)} 전국연합학력평가'; return f'{o} · {m.group(5)}번'
    return f'{m.group(1)}년 {m.group(2)}월 · {o} · {m.group(5)}번'
def qblock(n,it):
    instr=it['instr'] or ('(A), (B), (C)의 각 네모 안에서 어법에 맞는 표현으로 가장 적절한 것은?' if it['kind']=='abc' else '다음 글의 밑줄 친 부분 중, 어법상 틀린 것은?')
    h=f'<div class="qh"><span class="no">{n}</span><span class="qi">{instr}</span></div><div class="src">{src(it["tag"])}</div>'
    txt=fix(it['text'])
    if it['kind']=='abc':
        txt=blanks(txt)
        rows=''.join(f'<div class="cr"><span class="cc">{CIRC[i]}</span><span>{a}</span><span class="dash"></span><span>{b}</span><span class="dash"></span><span>{c}</span></div>' for i,(a,b,c) in enumerate(it['ch']))
        ch=f'<div class="ch"><div class="cr chh"><span class="cc"></span><span>(A)</span><span class="dash0"></span><span>(B)</span><span class="dash0"></span><span>(C)</span></div>{rows}</div>'
    else:
        txt=under(txt);ch=''
    nt=''.join(f'<div class="nt">{x}</div>' for x in it['notes'])
    return f'<div class="lq">{h}<div class="pass">{txt}</div>{nt}{ch}</div>'
def rblock(it):
    v=''.join(f'<div class="vw"><b>{a}</b> {b}</div>' for a,b in it['voc'])
    return f'<div class="rq"><div class="lab">한글 해석</div><div class="tr">{it["tr"]}</div><div class="lab l2">단어 · 숙어</div><div class="voc">{v}</div></div>'
def row(n,it): return f'<div class="row" data-n="{n}">{qblock(n,it)}<div class="rcol">{rblock(it)}</div></div>'
def head(title): return f'<div class="hd"><div class="hl"><span class="logo">어법 뽀개기</span><span class="hs">{title}</span></div><div class="hr">비타민 영어클리닉</div></div>'
EXTRA='.nt{font-size:7pt;color:#6b7686;margin-top:1mm}.vw b{font-weight:400}'
def doc(body,dbg=''): return f'<!doctype html><html><head><meta charset="utf-8"><style>:root{{--lh:{LH};--rw:{RW};--lw:{LW}}}{CSS}{EXTRA}</style></head><body>{body}<script>{dbg}</script></body></html>'
CHROME='google-chrome --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer'
LHS=('2.2','2.0','1.9','1.8','1.7','1.6','1.5')
COMBOS=[('10.5',l) for l in ('2.3','2.1','1.9')]+[('10',l) for l in ('2.3','2.1','1.9')]+[('9.5',l) for l in ('2.2','2.0','1.9','1.8','1.7','1.6','1.5','1.4','1.3')]
def build(items,title,out):
    rows=[row(i+1,it) for i,it in enumerate(items)]
    js="window.addEventListener('load',function(){document.querySelectorAll('.row').forEach(function(r){r.style.flex='none'});var h=[].map.call(document.querySelectorAll('.row'),function(r){return r.getBoundingClientRect().height});var p=document.createElement('pre');p.id='m';p.textContent=JSON.stringify(h);document.body.appendChild(p)});"
    HS={}
    for pf,lh in COMBOS:
        meas=f'<section class="pg" style="height:auto;--lh:{lh};--pf:{pf}pt"><div class="rows" style="height:auto">'+''.join(rows)+'</div></section>'
        open('m.html','w',encoding='utf8').write(doc(meas,js))
        dom=subprocess.run(CHROME.split()+['--dump-dom','m.html'],capture_output=True,text=True).stdout
        HS[(pf,lh)]=json.loads(re.search(r'<pre id="m">(.*?)</pre>',dom,re.S).group(1))
    LIM=952-10
    def fits(idxs,c): return sum(HS[c][i]+11 for i in idxs)<=LIM
    def best(idxs):
        for c in COMBOS:
            if fits(idxs,c): return c
        return None
    pages=[];cur=[]
    for i in range(len(rows)):
        if cur and (len(cur)>=2 or best(cur+[i]) is None):
            pages.append(cur);cur=[]
        cur.append(i)
    if cur: pages.append(cur)
    over=[i+1 for i in range(len(rows)) if best([i]) is None]
    body='';used=[]
    for pn,idxs in enumerate(pages,1):
        pf,lh=best(idxs) or COMBOS[-1]; used.append((pf,lh))
        body+=f'<section class="pg" style="--lh:{lh};--pf:{pf}pt">{head(title)}<div class="badgebar"><span class="badge">해설 및 단어 숙어</span></div><div class="rows">'+''.join(rows[i] for i in idxs)+f'</div><div class="ft">- {pn} -</div></section>'
    open(out+'.html','w',encoding='utf8').write(doc(body))
    subprocess.run(CHROME.split()+[f'--print-to-pdf={out}.pdf',out+'.html'],capture_output=True)
    return len(pages),over,[len(p) for p in pages],used
def key(it):
    m=re.match(r'(\d{4})_(\d+)월_고\d_\S+?_(\d+)',it['tag']);return (int(m.group(1)),int(m.group(2)),int(m.group(3)))
if __name__=='__main__':
    d=json.load(open('items3.json'))
    g1=d['g1a']+d['g1b']+[i for k in ('g1_24','g1_25') for i in d[k] if i['tag'].endswith('_29')]
    g1.sort(key=key)
    print(len(g1),[i['tag'] for i in g1 if i['kind']=='abc' and not i.get('ch')])
    print(build(g1,'고1 교육청 모의고사 어법 · 2010~2025','out/g1'))
