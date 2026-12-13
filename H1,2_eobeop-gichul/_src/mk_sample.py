import json,re,html
d=json.load(open('final_g1.json',encoding='utf8'));it=d[0]
import glob
for f in sorted(glob.glob('edata_qa/e_s*.json')):
    e=json.load(open(f,encoding='utf8'))
    if it['tag'] in e: ed=e[it['tag']];break
def hl(s):return re.sub(r'\{\{(.*?)\}\}',r'<mark>\1</mark>',html.escape(s).replace('{{','{{'))
def hl(s):
    s=html.escape(s);return re.sub(r'\{\{(.*?)\}\}',r'<mark>\1</mark>',s)
CN="①②③④⑤"
txt=html.escape(it['text'])
ans=it['choices'][it['ans']-1][1].split()
# replace (A)[x / y] with inline choice buttons
def rep(m):
    lab,a,b=m.group(1),m.group(2),m.group(3);return f'<span class="ab" data-l="{lab}"><b>({lab})</b><i class="o" data-w="{a.strip()}">{a.strip()}</i><i class="o" data-w="{b.strip()}">{b.strip()}</i></span>'
raw=txt
KO=re.split(r'(?<=[.?!])\s+',it['tr'])
sents=re.split(r'(?<=[.?!])\s+(?=[A-Z(])',raw)
def sent_html(x,k=0):
    lbl=re.findall(r'\(([ABC])\)\[',x)
    h=re.sub(r'\(([ABC])\)\[(.*?) / (.*?)\]',rep,x)
    return '<div class="ln" data-ls="'+','.join(lbl)+'" data-ko="'+html.escape(KO[k] if k<len(KO) else '')+'">'+h+'<div class="slot"></div></div>'
body=''.join(sent_html(x,k) for k,x in enumerate(sents))
assert len(KO)==len(sents)
blk=''
for lab,opts in ed['blanks']:
    L=lab.strip('()')
    rows=''.join(f'<div class="ex {"ok" if o[3] else "no"}"><b>{html.escape(o[0])}</b> <span>{html.escape(o[1])}</span><p>{hl(o[2])}</p></div>' for o in opts)
    si={'A':0,'B':1,'C':2}.get(L,0);stt=ed['strat'][si] if si<len(ed['strat']) else None
    chips=''.join(f'<span class="cp {"ok" if o[3] else "no"}">{"정답" if o[3] else "오답"} {html.escape(o[0])}</span>' for o in opts)
    sumy=f'<div class="pt2"><b>{hl(stt[0])}</b><br>{hl(stt[1])}</div>' if stt else ''
    blk+=f'<div class="bk" data-l="{L}"><h4>{lab}</h4>{rows}<div class="chips">{chips}</div>{sumy}</div>'
st=''
for s in ed['strat']:
    st+=f'<div class="nt"><h4>{html.escape(s[0])}</h4><p>{hl(s[1])}</p><div class="eg"><div>{html.escape(s[2])}<br><small>{hl(s[3])}</small></div><div>{html.escape(s[4])}<br><small>{hl(s[5])}</small></div></div><small>{html.escape(s[6])}</small></div>'
vo=' · '.join(f'<b>{html.escape(a)}</b> {html.escape(b)}' for a,b in it['voc'])
page=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>어법 뽀개기 해설 슬라이드 (시안 1문항)</title><style>
body{{margin:0;background:#eef0f6;font-family:system-ui,"Malgun Gothic",sans-serif;color:#222}}main{{max-width:760px;margin:0 auto;padding:14px}}
.hd{{background:#1f2d5c;color:#fff;border-radius:14px;padding:12px 16px}}.hd small{{opacity:.8}}.hd h1{{font-size:19px;margin:2px 0 0}}
.card{{background:#fff;border-radius:14px;padding:14px 16px;margin:10px 0;box-shadow:0 1px 3px #0001}}.q{{font-size:17px;line-height:2.1}}
.ab{{display:inline-block;background:#f4f6ff;border:1px solid #cfd6f5;border-radius:10px;padding:0 6px;margin:0 2px;line-height:1.7}}.ab b{{color:#3b5bdb;margin-right:4px;font-size:13px}}
.o{{font-style:normal;display:inline-block;padding:1px 9px;margin:0 2px;border-radius:8px;cursor:pointer;background:#fff;border:1px solid #ccd}}.o.ok{{background:#e1f5e5;border-color:#2e9d3a;font-weight:800}}.o.no{{background:#fde8e8;border-color:#d64545;text-decoration:line-through}}
button{{font-size:15px;padding:9px 14px;border-radius:10px;border:1px solid #3b5bdb;background:#3b5bdb;color:#fff;cursor:pointer;margin:4px 6px 4px 0}}button.s{{background:#fff;color:#3b5bdb}}
.ans{{display:none;font-weight:800;font-size:18px;color:#2e7d32}}.show .ans{{display:block}}
.bk{{display:none;margin:8px 0}}.show .bk{{display:block}}.ex{{border-left:4px solid #bbb;background:#fafafa;border-radius:8px;padding:6px 10px;margin:6px 0}}.ex.ok{{border-color:#2e9d3a;background:linear-gradient(90deg,#e8f7ea,#fff)}}.ex.no{{border-color:#d64545;background:linear-gradient(90deg,#fdecec,#fff)}}.ex p{{margin:3px 0 0;font-size:14px;color:#445}}.ex span{{color:#778}}
mark{{background:#fff3a0;padding:0 2px;border-radius:3px}}.tr,.notes{{display:none}}.open{{display:block}}.nt{{border-top:1px dashed #ccd;padding-top:8px;margin-top:8px}}.nt h4{{margin:0 0 4px;color:#1f2d5c}}.eg{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:6px 0}}.eg div{{background:#f4f6ff;border-radius:8px;padding:6px 8px;font-size:14px}}h4{{margin:0 0 4px}}
.ln{{border-left:3px solid #e1e5f5;padding:2px 0 2px 10px;margin:2px 0}}.ln.on{{background:#fffdf3;border-color:#f0a020}}.slot .bk{{display:block}}.slot{{margin-top:4px}}.back{{display:inline-block;margin:0 0 8px;background:rgba(15,118,110,.92);color:#fff;font:700 14px/1 system-ui;padding:9px 13px;border-radius:18px;text-decoration:none}}.yr{{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}}.yr span{{padding:5px 12px;border-radius:16px;border:1px solid #1f2d5c;color:#1f2d5c;background:#fff;font-size:14px}}.yr span.on{{background:#1f2d5c;color:#fff}}.cp{{display:inline-block;border-radius:6px;padding:2px 9px;margin:4px 6px 0 0;font-size:13px;font-weight:700}}.cp.ok{{background:#2e9d3a;color:#fff}}.cp.no{{background:#fde8e8;color:#b71c1c}}.pt2{{background:#fff8e1;border-radius:8px;padding:7px 11px;margin-top:8px;font-size:14px;line-height:1.6}}.kot{{color:#2b6cb0;font-size:15px;margin:4px 0}}.ln{{cursor:pointer}}.pt{{background:#fff8e1;border-radius:10px;padding:8px 12px;margin-top:8px;font-weight:700}}</style></head><body><a class="back" href="../H1,2_eobeop-gichul/g1-haeseol.html">목록</a><main>
<div class="yr"><span class="on">2010 3월 21</span><span>2010 3월 22</span><span>2010 3월 23</span><span>2010 3월 24</span></div>
<div class="hd"><small>{it['tag'].replace('_',' · ')} · 1 / 81 (시안)</small><h1>{html.escape(it['instr'])}</h1></div>
<div class="card" id="c"><div class="q">{body}</div>
<div style="margin-top:10px"><button id="b1">정답 한눈에 보기</button><button class="s" id="b2">해석 보기</button><button class="s" id="b3">수업 노트 펼치기</button><button class="s" id="b0">처음부터 다시</button></div>
<div class="ans" id="an">정답 {CN[it['ans']-1]} {' / '.join(ans)}</div>
</div><div id="bks" style="display:none">{blk}</div>
<div class="card tr" id="tr"><h4>해석</h4>{html.escape(it['tr'])}</div>
<div class="card notes" id="nt"><div class="pt">{html.escape(ed['point'])}</div>{st}<div class="nt"><h4>어휘</h4><small>{vo}</small></div></div>
</main><script>
var c=document.getElementById("c"),t=function(i){{return document.getElementById(i)}};
var BK={{}};document.querySelectorAll("#bks .bk").forEach(function(b){{BK[b.dataset.l]=b}});
function koDiv(ln){{var d=document.createElement("div");d.className="kot";d.textContent=ln.dataset.ko;return d}}
function openL(l,w){{var a=document.querySelector('.ab[data-l="'+l+'"]'),ln=a.closest(".ln"),sl=ln.querySelector(".slot");ln.classList.add("on");sl.innerHTML="";sl.appendChild(koDiv(ln));var b=BK[l].cloneNode(true);b.style.display="block";sl.appendChild(b);
 var ok=BK[l].querySelector(".ex.ok b").textContent;a.querySelectorAll(".o").forEach(function(o){{o.classList.remove("ok","no");if(o.dataset.w===ok)o.classList.add("ok");else if(o.dataset.w===w)o.classList.add("no")}})}}
document.querySelectorAll(".ln").forEach(function(ln){{ln.addEventListener("click",function(e){{if(e.target.closest(".ab")||e.target.closest(".slot"))return;if(ln.dataset.ls)return;var sl=ln.querySelector(".slot");if(sl.firstChild){{sl.innerHTML="";ln.classList.remove("on")}}else{{sl.appendChild(koDiv(ln));ln.classList.add("on")}}}})}});
document.querySelectorAll(".o").forEach(function(o){{o.onclick=function(){{openL(o.closest(".ab").dataset.l,o.dataset.w)}}}});
t("b1").onclick=function(){{document.querySelectorAll(".ab").forEach(function(a){{openL(a.dataset.l,"")}})}};
t("b2").onclick=function(){{t("tr").classList.toggle("open")}};t("b3").onclick=function(){{t("nt").classList.toggle("open")}};
t("b0").onclick=function(){{document.querySelectorAll(".slot").forEach(function(x){{x.innerHTML=""}});document.querySelectorAll(".ln").forEach(function(x){{x.classList.remove("on")}});document.querySelectorAll(".o").forEach(function(o){{o.classList.remove("ok","no")}});t("tr").classList.remove("open");t("nt").classList.remove("open")}};
</script></body></html>'''
open('sample_slide.html','w',encoding='utf8').write(page);print(len(page))
