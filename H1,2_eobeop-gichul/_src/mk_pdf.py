# 어법 뽀개기 PDF 해설서.  python3 -I mk_pdf.py <1|2> <out.html>   (이후 chromium으로 PDF 변환)
import sys
G=sys.argv[1];OUTF=sys.argv[2]
src=open('mk_slide.py',encoding='utf8').read().split('SECS=[];META=[]')[0]
sys.argv=['x',G,'/dev/null'];exec(src)
P=[];QA=[]
for ix,it in enumerate(D):
    e=ED[it['tag']];tg=it['tag'].split('_');y,mo,q=tg[0],tg[1],tg[-1]
    en=split_en(it['text']);ko=split_ko(it['tr']);ge,gk,_=align(en,ko)
    rows=''
    for a,b in zip(ge,gk):
        h=E(' '.join(a))
        if it['kind']=='ul':
            def f(m):
                n=CN.index(m.group(1))+1;c='ans' if n==it['ans'] else ''
                return f'<span class="u {c}">{m.group(1)}<u>{m.group(2)}</u></span>'
            h=re.sub(r'([①-⑤])&lt;u&gt;(.*?)&lt;/u&gt;',f,h)
        else:
            def f(m):
                L=m.group(1);ch=it['ch'][it['ans']-1]['ABC'.index(L)];x,yv=m.group(2).strip(),m.group(3).strip()
                return f'<span class="ab"><b>({L})</b> '+' / '.join(f'<span class="{"r" if w.lower()==ch.lower() else "w"}">{w}</span>' for w in (x,yv))+'</span>'
            h=re.sub(r'\(([ABC])\)\[(.*?)\s*/\s*(.*?)\]',f,h)
        rows+=f'<div class="sn"><div class="en">{h}</div><div class="ko">{E(" ".join(b))}</div></div>'
    ans=(CN[it['ans']-1]+' '+E(e['opts'][it['ans']-1][1])) if it['kind']=='ul' else CN[it['ans']-1]+' '+' / '.join(it['ch'][it['ans']-1])
    QA.append((f'{y} {mo} {q}번',CN[it['ans']-1]))
    cards=''
    if it['kind']=='ul':
        for num,word,kw,reason,wrong in e['opts']:
            cards+=f'<div class="ex {"ok" if wrong else "no"}"><span class="bgx">{"정답" if wrong else "오답"}</span><b>{E(num)} {E(word)}</b> <span class="k">{E(kw)}</span><div class="nn">{"어법상 틀린 표현" if wrong else "어법에 맞는 표현"}</div><p>{hl(reason)}</p></div>'
    else:
        for lab,opts in e['blanks']:
            cards+=f'<h4>{E(lab)}</h4>'+''.join(f'<div class="ex {"ok" if o[3] else "no"}"><span class="bgx">{"정답" if o[3] else "오답"}</span><b>{E(o[0])}</b> <span class="k">{E(o[1])}</span><p>{hl(o[2])}</p></div>' for o in opts)
    notes=f'<div class="pt">{E(e["point"])}</div>'
    for s in e['strat']: notes+=f'<div class="nt"><h4>{E(s[0])}</h4><p>{hl(s[1])}</p><div class="eg"><div>{E(s[2])}<br><small>{hl(s[3])}</small></div><div>{E(s[4])}<br><small>{hl(s[5])}</small></div></div></div>'
    voc=' · '.join(f'<b>{E(a)}</b> {E(b)}' for a,b in it['voc'])
    P.append(f'<section class="it"><div class="hd"><small>{y}년 {mo} 고{G} · {q}번</small><h2>{E(it["instr"])}</h2><div class="an">정답 {ans}</div></div><div class="ps">{rows}</div><div class="cds">{cards}</div><div class="nts"><h3>핵심 정리</h3>{notes}<div class="vc"><b>어휘</b> {voc}</div></div></section>')
qa=''.join(f'<span><i>{E(a)}</i><b>{b}</b></span>' for a,b in QA)
css='''@page{size:A4;margin:14mm 13mm}*{box-sizing:border-box}body{font-family:"Noto Sans CJK KR","Malgun Gothic",sans-serif;font-size:10.5pt;line-height:1.65;color:#222;margin:0}
.cv{page-break-after:always}.cv h1{font-size:24pt;color:#1f2d5c;margin:6mm 0 2mm}.cv p{color:#556}.qa{display:grid;grid-template-columns:repeat(4,1fr);gap:3px 10px;font-size:9.5pt}.qa span{display:flex;justify-content:space-between;border-bottom:1px dotted #bbc;padding:1px 2px}.qa b{color:#c62828}
.it{page-break-before:always}.hd{background:#1f2d5c;color:#fff;border-radius:8px;padding:8px 12px}.hd small{opacity:.85}.hd h2{font-size:12pt;margin:2px 0 4px}.an{display:inline-block;background:#fff;color:#c62828;font-weight:800;border-radius:6px;padding:1px 10px}
.ps{margin:8px 0}.sn{break-inside:avoid;margin:0 0 5px}.en{font-size:11pt}.ko{color:#2b6cb0;font-size:10pt}
.u u{text-decoration:underline}.u.ans{background:#ffe0e0;border-radius:4px;color:#c62828;font-weight:800;padding:0 2px}.ab b{color:#3b5bdb}.r{background:#e1f5e5;font-weight:800;border-radius:4px;padding:0 3px}.w{color:#999;text-decoration:line-through}
h3{font-size:11.5pt;color:#1f2d5c;margin:8px 0 4px;border-bottom:2px solid #1f2d5c}h4{margin:6px 0 3px;color:#1f2d5c;font-size:10.5pt}
.ex{position:relative;break-inside:avoid;border-left:4px solid #bbb;border-radius:6px;padding:4px 9px;margin:4px 0;background:#fafafa}.ex.ok{border-color:#2e9d3a;background:linear-gradient(90deg,#e8f7ea,#fff)}.ex.no{border-color:#d64545;background:linear-gradient(90deg,#fdecec,#fff)}.ex p{margin:2px 0 0;font-size:9.8pt}.k{color:#778}.nn{font-size:9pt;color:#667}.bgx{position:absolute;right:6px;top:4px;font-size:8.5pt;font-weight:800;border-radius:5px;padding:0 6px}.ex.ok .bgx{background:#2e9d3a;color:#fff}.ex.no .bgx{background:#fde8e8;color:#b71c1c}
mark{background:#fff3a0;padding:0 1px;border-radius:2px}.pt{background:#fff8e1;border-radius:6px;padding:4px 9px;font-weight:700}.nt{break-inside:avoid;margin:5px 0}.nt h4{margin:0}.nt p{margin:1px 0}.eg{display:grid;grid-template-columns:1fr 1fr;gap:6px}.eg div{background:#f4f6ff;border-radius:6px;padding:3px 7px;font-size:9.5pt}.vc{font-size:9.5pt;color:#445;margin-top:5px}'''
open(OUTF,'w',encoding='utf8').write(f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>어법 뽀개기 고{G} 정답·해설서</title><style>{css}</style></head><body><div class="cv"><h1>어법 뽀개기 고{G}<br>교육청 기출 정답·해설서</h1><p>비타민 영어클리닉 · 2010~2026 · 총 {len(D)}문항</p><h3>빠른 정답</h3><div class="qa">{qa}</div></div>{"".join(P)}</body></html>')
print(G,len(D))
