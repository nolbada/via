# -*- coding: utf-8 -*-
import re,json,sys
sys.path.insert(0,'/home/claude/w')
import importlib.util
src=open('explain2.py',encoding='utf8').read()
CSS=re.search(r"CSS='''(.*?)'''",src,re.S).group(1)
CSS+='''
.pass{background:#fff;border-radius:12px;padding:12px 16px;margin:10px 0;font-family:Gelasio,Georgia,serif;font-size:17px;line-height:1.9}
.pass u{text-decoration:underline;text-underline-offset:3px}.pass .cn{font-size:15px;margin-right:1px}.pass .bl{color:#3b5bdb}
.ptr{margin:6px 0 10px;padding:10px 14px;background:#f7f9fc;border-radius:10px;color:#444;font-size:15.5px}
.toc{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.toc a{padding:5px 10px;border-radius:14px;background:#fff;border:1px solid #cfd8ff;text-decoration:none;color:#2b3a8c;font-weight:700;font-size:14px}
.yr{margin:18px 0 4px;font-weight:800;color:#1f2d5c}
.hd .src{font-size:14px;opacity:.85;margin-top:2px}
.nt2{font-size:14px;color:#667}
'''
def h(s):
    s=s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
    return re.sub(r'\{\{(.+?)\}\}',r'<mark>\1</mark>',s)
def fill(en,ko):
    m=re.search(r'\{\{(.+?)\}\}',ko)
    if not m: return h(en)
    return h(re.sub(r'\[[^\]]*\]','{{'+m.group(1)+'}}',en,count=1))
def strat(S):
    o='<h3>풀이 전략</h3>'
    for i,s in enumerate(S,1):
        t,r,ea,eak,eb,ebk,tr=s
        parts=re.split(r'\s{2}B\. ',tr)
        pa=re.sub(r'^A\. ','',parts[0]);pb=parts[1] if len(parts)>1 else ''
        o+=f'<div class="st"><div class="t">전략 {i}. {h(t)}</div><div class="rule">{h(r)}</div>'
        o+=f'<div class="ex"><div class="l">예시</div><div class="e">{fill(ea,eak)}</div><div class="k">{h(pa)}</div><div class="k">{h(eak)}</div></div>'
        o+=f'<details><summary>이럴 땐 달라져요 (비교해 보기)</summary><div class="ex"><div class="e">{fill(eb,ebk)}</div><div class="k">{h(pb)}</div><div class="k">{h(ebk)}</div></div></details></div>'
    return o
def card(cls,w,ko,rs,badge=''):
    b=f'<span class="bg">{badge}</span>' if badge else ''
    return f'<div class="cd {cls}">{b}<span class="w1">{h(w)}</span><span class="ko">{h(ko)}</span><div class="rs">{h(rs)}</div></div>'
def passage(it):
    t=it['text']
    if it['kind']=='abc':
        t=re.sub(r'\((A|B|C)\)\s*\[([^\]]+)\]',lambda m:'<b class="bl">(%s)</b> [%s]'%(m.group(1),m.group(2)),t)
    else:
        t=re.sub(r'([①②③④⑤])\s*<u>(.*?)</u>',lambda m:'<span class="cn">%s</span><u>%s</u>'%(m.group(1),m.group(2)),t)
    return t
def src(tag):
    m=re.match(r'(\d{4})_(\d+)월_고(\d)_(\S+?)_(\d+)',tag)
    o={'부산교육청':'부산광역시교육청','인천교육청':'인천광역시교육청'}.get(m.group(4),m.group(4))
    if m.group(1)=='2010' and m.group(2)=='6':return f'2010학년도 6월 고{m.group(3)} 전국연합학력평가 · {m.group(5)}번',2010,6
    return f'{m.group(1)}년 {m.group(2)}월 · {o} · {m.group(5)}번',int(m.group(1)),int(m.group(2))
CIR='①②③④⑤'
def sec(n,it,d):
    s,y,mo=src(it['tag']);a=CIR[it['ans']-1]
    o=f'<section id="p{n}"><div class="hd"><h2>문항 {n}</h2><div class="src">{s}</div><span class="ans">정답 {a}</span></div>'
    o+=f'<div class="pass">{passage(it)}</div><div class="ptr">{h(it["tr"])}</div>'
    o+=f'<div class="pt">출제 포인트: {h(d["point"])}</div>'+strat(d['strat'])
    o+='<h3>선택지 확인</h3>'
    if it['kind']=='abc':
        for lab,cs in d['blanks']:
            o+=f'<div class="lab">{h(lab)}</div>'
            for w,ko,rs,ok in cs: o+=card('ok' if ok else 'bad',w,ko,rs,'정답' if ok else '오답')
        o+='<div class="lab">번호별 오답 정리</div>'
        for num,combo,rs in d['wrong']: o+=card('nm',f'{num} {combo}','',rs)
    else:
        for num,w,ko,rs,ok in d['opts']: o+=card('ok' if ok else 'nm',f'{num} {w}',ko,rs,'정답' if ok else '')
    o+='<h3>더 알아두기</h3>'
    for t,r,e,k in d['more']:
        o+=f'<div class="mo"><div class="t">{h(t)}</div><div>{h(r)}</div><div class="x"><div class="e">{h(e)}</div><div class="k">{h(k)}</div></div></div>'
    o+='<h3>출제 가능 문장 2</h3>'
    for i,p in enumerate(d['pred'],1):
        o+=f'<div class="pr"><div class="e">{i}. {h(p["en"])}</div><div class="k">{h(p["ko"])}</div><ul>'+''.join(f'<li>{h(x)}</li>' for x in p['pts'])+'</ul>'
        lab='변형 문제 (틀린 곳 찾기)' if p['kind']=='fix' else '변형 문제 (어법 고르기)'
        o+=f'<div class="lab">{lab}</div><div class="q">{h(p["q"])}</div><div class="qa"><b>정답 {h(p["ans"])}</b> - {h(p["exp"])}</div></div>'
    return o+'</section>'
def build(L,E,title,out):
    toc='';body=''
    last=None
    for n,it in enumerate(L,1):
        s,y,mo=src(it['tag'])
        if y!=last: toc+=f'<div class="yr">{y}년</div><div class="toc">';last=y
        toc+=f'<a href="#p{n}">{n}</a>'
        body+=sec(n,it,E[it['tag']])
        nxt=L[n]['tag'] if n<len(L) else None
        if nxt is None or src(nxt)[1]!=y: toc+='</div>'
    html=f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{CSS}</style></head><body><div class="w"><h1 style="color:#1f2d5c">{title}</h1>{toc}{body}</div></body></html>'
    open(out,'w',encoding='utf8').write(html)
if __name__=='__main__':
    E={}
    for k in range(1,10): E.update(json.load(open(f'edata/qa/e_s{k}.json')))
    g1=json.load(open('final_g1.json'));g2=json.load(open('final_g2.json'))
    build(g1,E,'어법 뽀개기 고1 정답·해설 (2010~2026)','out/261130_어법뽀개기_고1_정답해설_초안.html')
    build(g2,E,'어법 뽀개기 고2 정답·해설 (2010~2026)','out/261130_어법뽀개기_고2_정답해설_초안.html')
    print('ok')
