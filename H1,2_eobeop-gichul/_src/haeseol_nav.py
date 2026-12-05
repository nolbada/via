# 해설 HTML(한 줄로 길게 이어진 것)을 '목록 → 문항 해설 → 이전/다음/목록' 방식으로 바꾼다.
# 사용: python3 -I haeseol_nav.py 입력.html 출력.html
import re,sys,html as H
src,out=sys.argv[1],sys.argv[2]
s=open(src,encoding='utf8').read()
css=re.search(r'<style>(.*?)</style>',s,re.S).group(1)
title=re.search(r'<title>(.*?)</title>',s).group(1)
secs=re.findall(r'<section id="p(\d+)">(.*?)</section>',s,re.S)
items=[]
for n,b in secs:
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
window.addEventListener("hashchange",show);show()
}})();
</script></body></html>'''
open(out,'w',encoding='utf8').write(page)
print(out,len(items),len(page))
