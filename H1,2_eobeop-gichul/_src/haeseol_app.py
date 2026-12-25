# 해설 HTML(한 줄로 길게 이어진 것)을 '목록 → 문항 해설 → 이전/다음/목록' 방식으로 바꾼다.
# 사용: python3 -I haeseol_nav.py 입력.html 출력.html
import re,sys,html as H
src,out=sys.argv[1],sys.argv[2]
import json,glob
DATA=json.load(open(sys.argv[3],encoding='utf8')) if len(sys.argv)>3 else None
EDATA={}
for f in glob.glob('edata_qa/e_s*.json'): EDATA.update(json.load(open(f,encoding='utf8')))
def mk(t): return re.sub(r'\{\{(.*?)\}\}',r'<mark>\1</mark>',t)
def card(kind,badge,word,ko,reason,note='',extra=''):
    return f'<div class="cd {kind}"><span class="bg">{badge}</span><span class="w1">{word}</span><span class="ko">{ko}</span>{("<div class=nt>"+note+"</div>") if note else ""}<div class="rs">{mk(reason)}</div>{extra}</div>'
PROT=lambda x: re.sub(r'\b(?:[A-Za-z]\.){2,}|\b(?:Mr|Mrs|Ms|Dr|St|Jr|Sr|Prof|vs|etc|No)\.|\b[A-Z]\.(?=\s[A-Z])',lambda m:m.group(0).replace('.','\x01'),x)
import sys as _sy;_sy.path.insert(0,'an')
from frag import ablock as _ablock
from fixes import FIX as _FIX
_GG=_sy.argv[4] if len(_sy.argv)>4 else '1'
import wm as _wm
_WMD=_wm.load(_GG)
def _AB(n,G,lb,wrong,isul):
    return _wm.block(_WMD[n][lb])
def _wmpanel(n,f):
    # 문장 분석 패널의 조각 줄을 어법제대로식 표시로 바꿈(라벨 순서대로)
    from frag import _items
    for j,se in enumerate(_items(_GG)[n]['sents']):
        ls=re.findall(r'[①-⑤]|\([ABC]\)',se['lb']) or [se['lb']]
        h=''.join(_wm.row(_WMD[n][l]) for l in ls if l in _WMD[n])
        a=f.index(f'data-an="{j}"');x=f.index('<div class="a_cks">',a);y=f.index('<div class="a_tr">',x)
        f=f[:x]+f'<div class="wa">{h}</div>'+f[y:]
    return f
def interactive(n,body,it,e):
    m=re.match(r'^(<div class="hd">.*?</span></div>)<div class="pass">(.*?)</div>(<div class="ptr">.*?</div>)(.*)$',body,re.S)
    if not m: raise SystemExit('구조 불일치 '+n)
    hd,ps,ptr,rest=m.groups(); cards={}  # key->html
    if it['kind']=='ul':
        for num,word,ko,reason,wrong in e['opts']:
            k='①②③④⑤'.index(num)+1
            cards[f'{n}-{k}']=(card('ok','정답',word,ko,reason,'어법상 틀린 표현이에요',_AB(int(n),_GG,num,word,True)) if wrong else card('bad','내가 고름',word,ko,reason,'이 표현은 어법에 맞아요'))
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
                cards[key]=(card('ok','정답',o[0],o[1],o[2],'',_AB(int(n),_GG,'('+lab+')',None,False)) if o[3] else card('bad','내가 고름',o[0],o[1],o[2])+card('ok','정답',right[0],right[1],right[2],'',_AB(int(n),_GG,'('+lab+')',None,False)))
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

# ---------- 여기부터 '답 입력 → 채점 → 해설' 앱 조립 ----------
import math
G=sys.argv[4] if len(sys.argv)>4 else '1'
for ix,it in enumerate(items):
    d=DATA[ix]; e=EDATA[d['tag']]
    it['kind']=d['kind']; it['ans']=d['ans']; it['ch']=d.get('ch') or []
    # 정답 데이터 점검
    if d['kind']=='ul':
        w=[i+1 for i,o in enumerate(e['opts']) if o[4]]
        assert w==[d['ans']],(it['n'],w,d['ans'])
    else:
        bl=[[x for x in b[1] if x[3]][0][0].lower() for b in e['blanks']]
        assert [c.lower() for c in d['ch'][d['ans']-1]]==bl,(it['n'],d['ch'][d['ans']-1],bl)
    it['body']=it['body'].replace('정답 번호 · 전체 해설','전체 해설 보기').replace('밑줄 친 번호를 눌러 틀린 것을 찾아보세요','다른 번호를 눌러도 해설이 열려요').replace('네모 안의 표현을 눌러 골라보세요','다른 표현을 눌러도 해설이 열려요')
# 문항 순서대로 4문항씩 묶음 (마지막 세트만 남는 문항 수)
sets=[dict(y=items[i]['y'],idx=list(range(i,min(i+4,len(items))))) for i in range(0,len(items),4)]
META=[dict(n=int(it['n']),lab=f"{it['y']}년 {it['m']}월 · {it['q']}번",y=it['y'],kind=it['kind'],ans=it['ans'],ch=it['ch']) for it in items]
import sys as _s;_s.path.insert(0,'an');from frag import frag as _frag,CSS as _ACSS
def _with_an(it):
    b=it['body']
    if True:
        f=_frag(int(it['n']),G)
        if f: f=_wmpanel(int(it['n']),f)
        if f:
            b=b.replace('<a class="tg" data-t="full">','<a class="tg" data-t="an">문장 분석 보기</a><a class="tg" data-t="full">',1).replace('<div class="full" hidden>',f+'<div class="full" hidden>',1)
            assert 'data-t="an"' in b and 'class="a_wrap"' in b
    return b
secs_html=''.join(f'<section class="it" id="p{it["n"]}">{_with_an(it)}<div class="bt"><a class="b1" href="#">세트로</a><a class="b2 pv" href="#">‹ 이전</a><a class="b3 nx" href="#">다음 ›</a></div></section>' for it in items)
css_all=open('nav/css_source.html',encoding='utf8').read()
css_all=re.search(r'<style>(.*?)</style>',css_all,re.S).group(1)
EXTRA=_ACSS+_wm.CSS+'''
body,button,input,summary,.ex .k,.ex .l,.st,.st .t,.st .rule,.pt,.cd .ko,.cd .rs,.cd .nt,.cd .bg,.rvb a,.qi,.ptr,.full{font-family:"Malgun Gothic","Apple SD Gothic Neo","Noto Sans CJK KR",sans-serif}
.ex .k{font-size:inherit;color:#444}
.sets a.lk{opacity:.55;background:#eceff4;border-color:#d5dae3;color:#7a8499;cursor:default}.sets a.lk small{display:block;font-size:12px;font-weight:400}

.home h1{font-size:22px;color:#1f2d5c;margin:16px 0 4px}.home .sub{color:#556;font-size:15px;margin-bottom:6px}
.sets{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 4px}.sets a{padding:11px 14px;border-radius:12px;background:#fff;border:1px solid #cfd8ff;font-weight:800;color:#2b3a8c;font-size:15px;text-decoration:none;cursor:pointer}
.sets a.done{background:#eaf7ec;border-color:#9fd6a6;color:#2e7d32}.sets a small{font-weight:700;margin-left:6px;opacity:.85}
#setv{display:none}.sv h2{font-size:20px;color:#1f2d5c;margin:16px 0 4px}.sv .sub{color:#556;font-size:14px;margin-bottom:10px}
.ir{background:#fff;border-radius:14px;padding:12px 14px;margin:10px 0;box-shadow:0 1px 3px #0001}.ir .t{font-weight:800;color:#1f2d5c}.ir .s{color:#667;font-size:13px;margin-bottom:8px}
.nb{display:flex;gap:8px}.nb a{flex:1;text-align:center;padding:12px 0;border-radius:12px;border:1px solid #cfd8ff;background:#f4f6ff;font-size:19px;font-weight:800;color:#2b3a8c;cursor:pointer}.nb a.on{background:#1f2d5c;border-color:#1f2d5c;color:#fff}
.go{display:block;text-align:center;margin:16px 0;padding:14px;border-radius:14px;background:#ffd84d;color:#222;font-weight:800;font-size:17px;cursor:pointer}.go.off{opacity:.35;pointer-events:none}
.sm{background:#fff;border-radius:14px;padding:12px 16px;margin:10px 0;font-weight:800;font-size:18px;color:#1f2d5c}
.rr{display:flex;align-items:center;gap:10px;background:#fff;border-radius:14px;padding:12px 14px;margin:8px 0;box-shadow:0 1px 3px #0001;cursor:pointer}
.rr .m{width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800}.rr.ok .m{background:#2e9d3a}.rr.bad .m{background:#d64545}
.rr .tx{flex:1}.rr .tx b{color:#1f2d5c}.rr .tx span{display:block;color:#667;font-size:13px}.rr .go2{font-weight:800;color:#3b5bdb}
.rt{display:block;text-align:center;margin:8px 0 20px;color:#667;font-size:14px;cursor:pointer;text-decoration:underline}
.mine{display:inline-block;margin:6px 0 0 6px;background:#fff;color:#1f2d5c;font-weight:800;padding:2px 12px;border-radius:14px;font-size:14px}
'''
JS='''
(function(){
var M=__META__,S=__SETS__,G="__G__",K="eobeop-gichul-app-g"+G,ST={a:{},g:{},t:{}};
try{ST=JSON.parse(localStorage.getItem(K)||"null")||ST}catch(e){}
if(!ST.t)ST.t={};
function save(k){try{localStorage.setItem(K,JSON.stringify(ST))}catch(e){}if(k>=0&&k!=null){ST.t[k]=Date.now();try{localStorage.setItem(K,JSON.stringify(ST))}catch(e){}push(k)}}
var RID="",QUE={},BUSY=0;
function who(){try{var u=window.__egUser;var m=/^n([0-9a-f]+)@vita[.]local$/.exec(u&&u.email||"");if(!m)return "";var h=m[1],b=[];for(var i=0;i<h.length;i+=2)b.push(parseInt(h.substr(i,2),16));return new TextDecoder().decode(new Uint8Array(b)).split(" ").join("").toLowerCase()}catch(e){return ""}}
function pack(k){var a={};S[k].idx.forEach(function(i){if(ST.a[M[i].n])a[M[i].n]=ST.a[M[i].n]});return {a:a,g:ST.g[k]?1:0}}
function push(k){if(!RID)return;QUE[k]=1;if(BUSY)return;BUSY=1;var d={};Object.keys(QUE).forEach(function(q){d["eg"+G+".q"+q]={v:pack(+q),t:ST.t[q]||Date.now()}});QUE={};EGFS.write(RID,d).then(function(ok){BUSY=0;if(!ok){Object.keys(d).forEach(function(x){QUE[x.split(".s")[1]]=1})}if(Object.keys(QUE).length)setTimeout(function(){BUSY=0;var q=Object.keys(QUE)[0];push(+q)},ok?0:8000)})}
function pull(){var n=who();if(!n)return;RID="VIA|"+n;EGFS.read(RID).then(function(r){if(!r)return;var ch=0;
 for(var k=0;k<S.length;k++){var e=r["eg"+G+".q"+k];if(e&&e.t>(ST.t[k]||0)){S[k].idx.forEach(function(i){delete ST.a[M[i].n]});for(var q in e.v.a)ST.a[q]=e.v.a[q];if(e.v.g)ST.g[k]=1;else delete ST.g[k];ST.t[k]=e.t;ch=1}
  else if(ST.t[k]&&(!e||ST.t[k]>e.t)){QUE[k]=1}}
 if(ch){try{localStorage.setItem(K,JSON.stringify(ST))}catch(e){}route()}
 var ks=Object.keys(QUE);if(ks.length){var q=ks[0];delete QUE[q];push(+q);ks.slice(1).forEach(function(x){QUE[x]=1})}})}
function boot(){if(!window.__egUser){import("https://www.gstatic.com/firebasejs/10.14.1/firebase-app.js").then(function(F){return import("https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js").then(function(A){var au=A.getAuth(F.getApp());return au.authStateReady?au.authStateReady().then(function(){return au.currentUser}):au.currentUser})}).then(function(u){window.__egUser=u;pull()}).catch(function(){})}else pull()}
var $=function(i){return document.getElementById(i)},CN="①②③④⑤";
function idxOf(n){for(var i=0;i<M.length;i++)if(M[i].n===n)return i;return -1}
function setOf(n){for(var k=0;k<S.length;k++)if(S[k].idx.indexOf(idxOf(n))>=0)return k;return -1}
function rng(k){var a=S[k].idx;return "문항 "+M[a[0]].n+(a.length>1?"~"+M[a[a.length-1]].n:"")}
function hideAll(){$("home").style.display="none";$("setv").style.display="none";$("bar").style.display="none";var s=document.querySelectorAll("section.it");for(var i=0;i<s.length;i++)s[i].className="it"}
function home(){hideAll();$("home").style.display="block";var h="",y="";
 h='<div class="sets">';for(var k=0;k<S.length;k++){
  var sc=ST.g[k]?score(k):null;if(!isOpen(k)){h+='<a class="lk" data-lock="1">'+rng(k)+"<small>잠김</small></a>";continue}h+='<a href="#s'+k+'" class="'+(sc?"done":"")+'">'+rng(k)+(sc?"<small>"+sc+"/"+S[k].idx.length+"</small>":"")+"</a>"}
 var anyOpen=false;for(var q9=0;q9<S.length;q9++)if(isOpen(q9))anyOpen=true;$("hl").innerHTML=(anyOpen?"":'<div class="sub" style="margin:14px 0">선생님이 열어 주는 문항부터 풀 수 있어요</div>')+h+"</div>";window.scrollTo(0,0)}
function score(k){var c=0;S[k].idx.forEach(function(i){if(ST.a[M[i].n]===M[i].ans)c++});return c}
function setv(k){hideAll();var v=$("setv");v.style.display="block";var a=S[k].idx,h='<div class="sv"><a href="#" class="rt" style="text-align:left;margin:10px 0 0">‹ 목록</a><h2>'+rng(k)+"</h2>";
 if(!ST.g[k]){h+='<div class="sub">종이로 푼 답을 눌러 주세요</div>';
  a.forEach(function(i){var m=M[i];h+='<div class="ir"><div class="t">문항 '+m.n+'</div><div class="s">'+m.lab+'</div><div class="nb">';
   for(var c=1;c<=5;c++)h+='<a data-n="'+m.n+'" data-c="'+c+'" class="'+(ST.a[m.n]===c?"on":"")+'">'+CN[c-1]+"</a>";h+="</div></div>"});
  var ok=a.every(function(i){return ST.a[M[i].n]});h+='<a class="go'+(ok?"":" off")+'" data-go="'+k+'">채점하기</a>'}
 else{var sc=score(k);h+='<div class="sm">'+sc+" / "+a.length+" 정답</div>";
  var o=a.slice().sort(function(x,y){return (ST.a[M[x].n]===M[x].ans)-(ST.a[M[y].n]===M[y].ans)});
  o.forEach(function(i){var m=M[i],r=ST.a[m.n]===m.ans;h+='<div class="rr '+(r?"ok":"bad")+'" data-p="'+m.n+'"><div class="m">'+(r?"○":"×")+'</div><div class="tx"><b>문항 '+m.n+"</b><span>"+m.lab+" · 내 답 "+CN[ST.a[m.n]-1]+" · 정답 "+CN[m.ans-1]+'</span></div><div class="go2">해설 ›</div></div>'});
  h+='<a class="rt" data-re="'+k+'">답 다시 입력</a>'}
 v.innerHTML=h+"</div>";window.scrollTo(0,0)}
function order(k){var a=S[k].idx.slice();return a.filter(function(i){return ST.a[M[i].n]!==M[i].ans}).concat(a.filter(function(i){return ST.a[M[i].n]===M[i].ans}))}
function item(n){var i=idxOf(n),k=setOf(n);if(i<0||k<0)return home();if(!ST.g[k])return setv(k);
 hideAll();var s=$("p"+n);s.className="it on rv";var m=M[i],ch=ST.a[n],ok=ch===m.ans;
 // 초기화
 var cs=s.querySelectorAll(".cdw");for(var q=0;q<cs.length;q++)cs[q].hidden=true;
 var ts=s.querySelectorAll(".op,.tp.ul");for(q=0;q<ts.length;q++)ts[q].classList.remove("ok","bad");
 s.querySelector(".ptr").hidden=true;s.querySelector(".full").hidden=true;
 var tg=s.querySelectorAll(".tg");for(q=0;q<tg.length;q++){var dt=tg[q].getAttribute("data-t");tg[q].textContent=dt==="tr"?"해석 보기":dt==="an"?"문장 분석 보기":"전체 해설 보기"}var an0=s.querySelectorAll(".a_wrap,.a_sd");for(q=0;q<an0.length;q++)an0[q].hidden=true;an0=s.querySelectorAll(".a_sb");for(q=0;q<an0.length;q++)an0[q].classList.remove("on");
 var old=s.querySelector(".mine");if(old)old.remove();var sp=document.createElement("span");sp.className="mine";sp.textContent="내 답 "+CN[ch-1];s.querySelector(".hd").appendChild(sp);
 // 내가 고른 것과 정답을 자동으로 열기
 if(m.kind==="ul"){var u=s.querySelectorAll(".tp.ul");[ch,m.ans].filter(function(x,j,a){return a.indexOf(x)===j}).forEach(function(c){u[c-1].click()})}
 else{var w=m.ch[ch-1];["A","B","C"].forEach(function(l,j){var bs=s.querySelectorAll('.op[data-g="'+n+"-"+l+'"]');for(var b=0;b<bs.length;b++){if(bs[b].textContent.trim().toLowerCase()===String(w[j]).toLowerCase()){bs[b].click();break}}})}
 // 위쪽 막대와 이전/다음
 var o=order(k),p=o.indexOf(i),pv=p>0?"#p"+M[o[p-1]].n:"",nx=p<o.length-1?"#p"+M[o[p+1]].n:"";
 var B=$("bar");B.style.display="block";B.querySelector(".tt").innerHTML="문항 "+n+" · "+m.lab+"<span>"+(ok?"맞음":"틀림")+" · "+(p+1)+" / "+o.length+"</span>";
 var P=document.querySelectorAll("#bar .pv,#p"+n+" .pv"),N=document.querySelectorAll("#bar .nx,#p"+n+" .nx"),O=document.querySelectorAll("#bar .b1,#p"+n+" .b1"),q2;
 for(q2=0;q2<P.length;q2++){P[q2].href=pv||"#p"+n;P[q2].className="b2 pv"+(pv?"":" off")}
 for(q2=0;q2<N.length;q2++){N[q2].href=nx||"#p"+n;N[q2].className="b3 nx"+(nx?"":" off");N[q2].textContent=nx?"다음 ›":"마지막"}
 for(q2=0;q2<O.length;q2++)O[q2].href="#s"+k;
 window.scrollTo(0,0)}
var OPEN=null,CK=K+".ctl";try{OPEN=JSON.parse(localStorage.getItem(CK)||"null")}catch(e){OPEN=null}
function isOpen(k){return !!OPEN&&OPEN.indexOf(k)>=0}
function loadCtl(){EGFS.read("VIA|어법뽀개기|ctl").then(function(r){if(!r)return;var e=r["open.g"+G],o=(e&&e.v&&e.v.o)||[];if(JSON.stringify(o)===JSON.stringify(OPEN||[])&&OPEN!==null)return;OPEN=o;try{localStorage.setItem(CK,JSON.stringify(o))}catch(x){}route()})}
function route(){var h=location.hash||"";if(/^#s\\d+$/.test(h)){var k=+h.slice(2);if(S[k]){if(!isOpen(k))return home();return setv(k)}}else if(/^#p\\d+$/.test(h)){var k4=setOf(+h.slice(2));if(k4>=0&&!isOpen(k4))return home();return item(+h.slice(2))}home()}
document.addEventListener("click",function(ev){var t=ev.target,x;
 if(!t.closest)return;
 if(x=t.closest(".nb a")){var n=+x.getAttribute("data-n");ST.a[n]=+x.getAttribute("data-c");save(setOf(n));var k=setOf(n);setv(k);return}
 if(x=t.closest("[data-go]")){var k2=+x.getAttribute("data-go");ST.g[k2]=1;save(k2);setv(k2);return}
 if(x=t.closest("[data-re]")){var k3=+x.getAttribute("data-re");S[k3].idx.forEach(function(i){delete ST.a[M[i].n]});delete ST.g[k3];save(k3);setv(k3);return}
 if(x=t.closest(".rr")){location.hash="#p"+x.getAttribute("data-p");return}
 var sb=t.closest(".a_sb");if(sb){var sd=sb.nextElementSibling;sd.hidden=!sd.hidden;sb.classList.toggle("on",!sd.hidden);return}
 var c=t.closest(".op,.tp.ul,.tg");if(!c)return;var sec=c.closest("section.it");
 if(c.classList.contains("tg")){var d=c.getAttribute("data-t"),el=sec.querySelector(d==="tr"?".ptr":d==="an"?".a_wrap":".full");el.hidden=!el.hidden;c.textContent=d==="tr"?(el.hidden?"해석 보기":"해석 닫기"):d==="an"?(el.hidden?"문장 분석 보기":"문장 분석 닫기"):(el.hidden?"전체 해설 보기":"해설 닫기");return}
 if(c.classList.contains("op")){var g=c.getAttribute("data-g"),bs=sec.querySelectorAll('.op[data-g="'+g+'"]'),on=c.classList.contains("ok")||c.classList.contains("bad");
  for(var i=0;i<bs.length;i++){bs[i].classList.remove("ok","bad");var cd=sec.querySelector('.cdw[data-k="'+bs[i].getAttribute("data-k")+'"]');if(cd)cd.hidden=true}
  if(!on){c.classList.add(c.getAttribute("data-w")==="1"?"ok":"bad");var cc=sec.querySelector('.cdw[data-k="'+c.getAttribute("data-k")+'"]');if(cc)cc.hidden=false}}
 else{var kk=c.getAttribute("data-g"),cw=sec.querySelector('.cdw[data-k="'+kk+'"]'),on2=c.classList.contains("ok")||c.classList.contains("bad");
  c.classList.remove("ok","bad");if(on2){cw.hidden=true}else{c.classList.add(c.getAttribute("data-w")==="1"?"ok":"bad");cw.hidden=false}}
});
window.addEventListener("hashchange",route);route();loadCtl();setInterval(loadCtl,30000);document.addEventListener("visibilitychange",function(){if(!document.hidden)loadCtl()});boot()
})();
'''
LIB=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'egfs','egfs.js'),encoding='utf8').read()
JS=JS.replace('__META__',json.dumps(META,ensure_ascii=False)).replace('__SETS__',json.dumps(sets)).replace('__G__',G)
page=f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{css_all}{EXTRA}</style></head><body>
<div id="bar"><div class="tt"></div><div class="bt"><a class="b1" href="#">세트로</a><a class="b2 pv" href="#">‹ 이전</a><a class="b3 nx" href="#">다음 ›</a></div></div>
<div class="w"><div id="home" class="home"><h1>{title}</h1><div class="sub">종이로 푼 답을 입력하면 채점하고 해설을 보여 줘요</div><div id="hl"></div></div><div id="setv"></div>{secs_html}</div>
<script>{LIB}</script><script>{JS}</script></body></html>'''
open(out,'w',encoding='utf8').write(page)
print(out,len(items),len(sets),len(page))
