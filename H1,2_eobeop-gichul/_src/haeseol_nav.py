# 해설 HTML(한 줄로 길게 이어진 것)을 '목록 → 문항 해설 → 이전/다음/목록' 방식으로 바꾼다.
# 사용: python3 -I haeseol_nav.py 입력.html 출력.html
import re,sys,html as H
src,out=sys.argv[1],sys.argv[2]
import json,glob
DATA=json.load(open(sys.argv[3],encoding='utf8')) if len(sys.argv)>3 else None
EDATA={}
for f in glob.glob('edata_qa/e_s*.json'): EDATA.update(json.load(open(f,encoding='utf8')))
def mk(t): return re.sub(r'\{\{(.*?)\}\}',r'<mark>\1</mark>',t)
def card(kind,badge,word,ko,reason,note=''):
    return f'<div class="cd {kind}"><span class="bg">{badge}</span><span class="w1">{word}</span><span class="ko">{ko}</span>{("<div class=nt>"+note+"</div>") if note else ""}<div class="rs">{mk(reason)}</div></div>'
PROT=lambda x: re.sub(r'\b(?:[A-Za-z]\.){2,}|\b(?:Mr|Mrs|Ms|Dr|St|Jr|Sr|Prof|vs|etc|No)\.|\b[A-Z]\.(?=\s[A-Z])',lambda m:m.group(0).replace('.','\x01'),x)
def interactive(n,body,it,e):
    m=re.match(r'^(<div class="hd">.*?</span></div>)<div class="pass">(.*?)</div>(<div class="ptr">.*?</div>)(.*)$',body,re.S)
    if not m: raise SystemExit('구조 불일치 '+n)
    hd,ps,ptr,rest=m.groups(); cards={}  # key->html
    if it['kind']=='ul':
        for num,word,ko,reason,wrong in e['opts']:
            k='①②③④⑤'.index(num)+1
            cards[f'{n}-{k}']=(card('ok','정답',word,ko,reason,'어법상 틀린 표현이에요') if wrong else card('bad','내가 고름',word,ko,reason,'이 표현은 어법에 맞아요'))
        ps,c=re.subn(r'<span class="cn">([①-⑤])</span><u>(.*?)</u>',lambda m:f'<span class="tp ul" data-g="{n}-{"①②③④⑤".index(m.group(1))+1}" data-w="{1 if [o for o in e["opts"] if o[0]==m.group(1)][0][4] else 0}"><span class="cn">{m.group(1)}</span><u>{m.group(2)}</u></span>',ps)
        assert c==5,(n,c)
    else:
        bl={b[0]:b[1] for b in e['blanks']}
        def rb(m):
            lab=m.group(1); words=[w.strip() for w in m.group(2).split('/')]; opts=bl['('+lab+')']; out=f'<b class="bl">({lab})</b> '
            for i,w in enumerate(words):
                o=[x for x in opts if x[0].lower()==w.lower()] or [opts[i]]; o=o[0]
                key=f'{n}-{lab}-{i}'
                right=[x for x in opts if x[3]][0]
                cards[key]=(card('ok','정답',o[0],o[1],o[2]) if o[3] else card('bad','내가 고름',o[0],o[1],o[2])+card('ok','정답',right[0],right[1],right[2]))
                out+=f'<button class="op" data-g="{n}-{lab}" data-k="{key}" data-w="{1 if o[3] else 0}">{w}</button>'+(' / ' if i<len(words)-1 else '')
            return out
        ps,c=re.subn(r'<b class="bl">\(([ABC])\)</b>\s*\[([^\]]*)\]',rb,ps)
        assert c==3,(n,c)
    # 문장 단위로 끊어 해당 문장 아래에 해설 칸 만들기
    parts=re.split(r'(?<=[.?!])(?:”|")?\s+(?=[“"A-Z(<])',PROT(ps)) if False else re.split(r'(?<=[.?!”"])\s+(?=[“"A-Z(<])',PROT(ps))
    html=''
    for p in parts:
        p=p.replace('\x01','.'); ks=re.findall(r'data-(?:k|g)="([^"]+)"',p)
        html+=f'<span class="sn">{p}</span> '
        if ks:
            seen=[];
            for kk in ks:
                for key in cards:
                    if (key==kk or (it['kind']!='ul' and key.rsplit('-',1)[0]==kk)) and key not in seen: seen.append(key)
            html+='<div class="slot">'+''.join(f'<div class="cdw" data-k="{k}" hidden>{cards[k]}</div>' for k in seen)+'</div>'
    ins=(it.get('instr') or '').strip()
    tip='밑줄 친 번호를 눌러 틀린 것을 찾아보세요' if it['kind']=='ul' else '네모 안의 표현을 눌러 골라보세요'
    pin=ptr[len('<div class="ptr">'):-6]
    return f'{hd}<div class="qi">{ins}<span>{tip}</span></div><div class="pass">{html}</div><div class="rvb"><a class="tg" data-t="tr">해석 보기</a><a class="tg" data-t="full">정답 번호 · 전체 해설</a></div><div class="ptr" hidden>{pin}</div><div class="full" hidden>{rest}</div>'
s=open(src,encoding='utf8').read()
css=re.search(r'<style>(.*?)</style>',s,re.S).group(1)
title=re.search(r'<title>(.*?)</title>',s).group(1)
secs=re.findall(r'<section id="p(\d+)">(.*?)</section>',s,re.S)
items=[]
for ix,(n,b) in enumerate(secs):
    if DATA:
        it0=DATA[ix]; tg=it0['tag'].split('_'); 
        _s=re.search(r'<div class="src">([^<]*)</div>',b).group(1)
        assert f"{tg[0]}년 {tg[1]}" in _s.replace('학년도','년') or tg[0] in _s, (n,tg,_s)
        assert _s.rstrip().endswith(tg[-1]+'번'),(n,tg,_s)
        b=interactive(n,b,it0,EDATA[it0['tag']])
    t=re.search(r'<div class="src">([^<]*)</div>',b).group(1)
    y=re.search(r'(\d{4})',t).group(1); m=re.search(r'(\d+)월',t); q=re.search(r'(\d+)번\s*$',t)
    items.append(dict(n=n,y=y,m=m.group(1),q=q.group(1),body=b))
lst='';last=None
for i,it in enumerate(items):
    if it['y']!=last:
        if last: lst+='</div>'
        lst+=f'<div class="yr">{it["y"]}년</div><div class="toc">';last=it['y']
    lst+=f'<a href="#p{it["n"]}" data-n="{it["n"]}">{it["m"]}월 {it["q"]}번</a>'
lst+='</div>'
secs_html=''.join(f'<section class="it" id="p{it["n"]}">{it["body"]}<div class="bt"><a class="b1" href="#">목록</a><a class="b2 pv" href="#">‹ 이전</a><a class="b3 nx" href="#">다음 문제 ›</a></div></section>' for it in items)
data=','.join(f'["{it["n"]}","{it["y"]}년 {it["m"]}월 · {it["q"]}번"]' for it in items)
extra='''
.toc a{padding:9px 14px;font-size:15px}.toc a.seen{background:#e8f5e9;border-color:#a5d6a7;color:#2e7d32}
.sub{color:#556;margin:2px 0 6px;font-size:15px}
.it{display:none}.it.on{display:block}
#bar{position:sticky;top:0;z-index:20;background:#1f2d5c;color:#fff;padding:8px 12px 10px;display:none;box-shadow:0 2px 6px #0003}
#bar .tt{font-weight:800;font-size:16px;text-align:center;margin-bottom:6px}#bar .tt span{font-weight:400;opacity:.75;font-size:13px;margin-left:6px}
.bt{display:flex;gap:8px}.bt a{flex:1;text-align:center;padding:11px 6px;border-radius:12px;font-weight:800;font-size:15px;text-decoration:none;background:#eef2ff;color:#1f2d5c}
#bar .bt a{background:#ffffff22;color:#fff}.bt a.b3{flex:1.6;background:#ffd84d;color:#222}#bar .bt a.b3{background:#ffd84d;color:#222}
.bt a.off{opacity:.35;pointer-events:none}
section.it .bt{margin:26px 0 10px}
.hd{margin-top:14px!important}
.hd .ans{display:none}section.rv .hd .ans{display:inline-block}
.qi{margin:12px 0 8px;padding:10px 14px;background:#e9eefb;border-radius:10px;font-weight:800;color:#1f2d5c;font-size:15px}.qi span{display:block;margin-top:2px;font-weight:500;color:#556;font-size:13px}
.pass .sn{display:inline}.slot{margin:6px 0 10px}.slot .cdw{margin:6px 0}
.op{font:inherit;font-size:.95em;border:1px solid #bcc8f5;background:#fff;color:#1f2d5c;border-radius:9px;padding:1px 10px;margin:0 2px;cursor:pointer}
.op.ok{background:#2e9d3a;border-color:#2e9d3a;color:#fff;font-weight:700}.op.ok::before{content:"\\25CB  "}
.op.bad{background:#ffe3e3;border-color:#d64545;color:#b02a2a}
.tp.ul{cursor:pointer;border-radius:6px;padding:0 3px;background:#fff6d6}.tp.ul.ok{background:#bfeac4;outline:2px solid #2e9d3a}.tp.ul.bad{background:#ffd5d5;outline:2px solid #d64545}
.cd .nt{font-weight:700;margin-top:2px;font-size:14px}.cd.ok .nt{color:#2e7d32}.cd.bad .nt{color:#b02a2a}
.rvb{display:flex;gap:8px;margin:14px 0}.rvb .tg{flex:1;text-align:center;padding:11px 6px;border-radius:12px;font-weight:800;font-size:15px;background:#eef2ff;color:#1f2d5c;cursor:pointer}.rvb .tg:last-child{background:#1f2d5c;color:#fff}
[hidden]{display:none!important}
'''
page=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{css}{extra}</style></head><body>
<div id="bar"><div class="tt"></div><div class="bt"><a class="b1" href="#">목록</a><a class="b2 pv" href="#">‹ 이전</a><a class="b3 nx" href="#">다음 문제 ›</a></div></div>
<div class="w"><div id="lst"><h1 style="color:#1f2d5c;font-size:22px">{title}</h1><div class="sub">번호를 누르면 해설이 열려요</div>{lst}</div>{secs_html}</div>
<script>
(function(){{
var D=[{data}],K="eobeop-seen-"+document.title,seen={{}};
try{{seen=JSON.parse(localStorage.getItem(K)||"{{}}")}}catch(e){{}}
function mark(){{var a=document.querySelectorAll("#lst .toc a");for(var i=0;i<a.length;i++){{a[i].className=seen[a[i].getAttribute("data-n")]?"seen":""}}}}
function idx(n){{for(var i=0;i<D.length;i++)if(D[i][0]===n)return i;return -1}}
function show(){{
var h=(location.hash||"").replace("#p",""),i=idx(h),L=document.getElementById("lst"),B=document.getElementById("bar"),S=document.querySelectorAll("section.it");
for(var k=0;k<S.length;k++)S[k].className="it";
if(i<0){{L.style.display="block";B.style.display="none";mark();window.scrollTo(0,0);return}}
L.style.display="none";B.style.display="block";
var sec=document.getElementById("p"+h);sec.className="it on";
B.querySelector(".tt").innerHTML=D[i][1]+"<span>"+(i+1)+" / "+D.length+"</span>";
var p=i>0?"#p"+D[i-1][0]:"",n=i<D.length-1?"#p"+D[i+1][0]:"";
var P=document.querySelectorAll(".pv"),N=document.querySelectorAll(".nx"),O=document.querySelectorAll(".b1");
for(k=0;k<P.length;k++){{P[k].href=p||"#";P[k].className="b2 pv"+(p?"":" off")}}
for(k=0;k<N.length;k++){{N[k].href=n||"#";N[k].className="b3 nx"+(n?"":" off");N[k].textContent=n?"다음 문제 ›":"마지막 문제"}}
for(k=0;k<O.length;k++)O[k].href="#";
seen[h]=1;try{{localStorage.setItem(K,JSON.stringify(seen))}}catch(e){{}}
window.scrollTo(0,0)}}
document.addEventListener("click",function(ev){{
var t=ev.target.closest&&ev.target.closest(".op,.tp.ul,.tg");if(!t)return;var sec=t.closest("section.it");
if(t.classList.contains("tg")){{var x=t.getAttribute("data-t"),el=sec.querySelector(x==="tr"?".ptr":".full");el.hidden=!el.hidden;if(x==="full")sec.classList.toggle("rv",!el.hidden);t.textContent=x==="tr"?(el.hidden?"해석 보기":"해석 닫기"):(el.hidden?"정답 번호 · 전체 해설":"해설 닫기");return}}
if(t.classList.contains("op")){{var g=t.getAttribute("data-g"),bs=sec.querySelectorAll('.op[data-g="'+g+'"]'),on=t.classList.contains("ok")||t.classList.contains("bad");
for(var i=0;i<bs.length;i++){{bs[i].classList.remove("ok","bad");var c=sec.querySelector('.cdw[data-k="'+bs[i].getAttribute("data-k")+'"]');if(c)c.hidden=true}}
if(!on){{t.classList.add(t.getAttribute("data-w")==="1"?"ok":"bad");var cc=sec.querySelector('.cdw[data-k="'+t.getAttribute("data-k")+'"]');if(cc)cc.hidden=false}}}}
else{{var k=t.getAttribute("data-g"),cd=sec.querySelector('.cdw[data-k="'+k+'"]'),on2=t.classList.contains("ok")||t.classList.contains("bad");
t.classList.remove("ok","bad");if(on2){{cd.hidden=true}}else{{t.classList.add(t.getAttribute("data-w")==="1"?"ok":"bad");cd.hidden=false}}}}
}});
window.addEventListener("hashchange",show);show()
}})();
</script></body></html>'''
open(out,'w',encoding='utf8').write(page)
print(out,len(items),len(page))
