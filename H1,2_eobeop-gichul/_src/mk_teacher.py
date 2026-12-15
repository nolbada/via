import re,json
def meta(g):
    s=open(f'nav/a{g}.html',encoding='utf8').read()
    m=re.search(r'var M=(\[.*?\]),S=(\[.*?\]),G="',s,re.S)
    M=json.loads(m.group(1));S=json.loads(m.group(2))
    return {'M':[{'n':x['n'],'lab':x['lab'],'y':x['y'],'ans':x['ans']} for x in M],'S':[x['idx'] for x in S]}
D={'1':meta(1),'2':meta(2)}
lib=open('egfs/egfs.js',encoding='utf8').read()
html='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>어법 뽀개기 학생 결과 (선생님용)</title>
<style>body{font-family:system-ui,"Malgun Gothic",sans-serif;background:#f3f4f8;margin:0;padding:14px;color:#222}.w{max-width:860px;margin:0 auto}h1{font-size:20px;margin:4px 0 10px}button,select{font-size:15px;padding:8px 14px;border-radius:8px;border:1px solid #2b5cab;background:#2b5cab;color:#fff;cursor:pointer}button.s{background:#fff;color:#2b5cab}
.c{background:#fff;border-radius:12px;padding:12px 14px;margin:8px 0;box-shadow:0 1px 3px #0001}.nm{font-weight:800;cursor:pointer}.nm small{color:#778;font-weight:400;margin-left:6px}.bad{color:#c62828;font-weight:700}.ok{color:#2e7d32}.sm{color:#667;font-size:13px}
table{border-collapse:collapse;width:100%;font-size:14px}td,th{border-bottom:1px solid #eee;padding:5px 6px;text-align:left}.cg{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}.cg button{min-width:0;padding:7px 11px;font-size:14px;border:1px solid #c8d0e8;background:#fff;color:#556;border-radius:9px}.cg button.on{background:#2e7d32;border-color:#2e7d32;color:#fff;font-weight:700}.yl{font-weight:800;color:#1f2d5c;margin-top:8px}.tabs button{margin-right:6px}.tabs button.sel{background:#1f2d5c;color:#fff}.tag{display:inline-block;background:#fdecea;color:#b71c1c;border-radius:10px;padding:1px 8px;margin:2px 3px 2px 0;font-size:13px}#msg{color:#667;margin:8px 0}</style></head><body><div class="w">
<h1>어법 뽀개기 학생 결과</h1><div id="top"></div><div id="ctl"></div><div id="msg">준비 중...</div><div id="list"></div></div>
<script>__LIB__</script>
<script type="module">
import {initializeApp,getApps,getApp} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-app.js";
import {getAuth,GoogleAuthProvider,signInWithPopup,signInWithRedirect,signOut,onAuthStateChanged} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js";
const OK=["nolbada727@gmail.com","ysbada@gmail.com"];
const cfg={apiKey:"AIzaSyC88G-OjMJOqVqnIVqunzh7fvk91wtKKnA",authDomain:"nolbada.github.io",projectId:"h-roadmap",appId:"1:575520405083:web:b9f40b64cb0ae3d1a9317e"};
const au=getAuth(getApps().length?getApp():initializeApp(cfg));
const D=__DATA__,CN="①②③④⑤",$=i=>document.getElementById(i);
let ROS=[],CACHE={},tok="";
const CID="VIA|어법뽀개기|ctl";let CT={"1":[],"2":[]},CG="1",CMSG="";
function rngS(g,k){const d=D[g],a=d.S[k];return "문항 "+d.M[a[0]].n+(a.length>1?"~"+d.M[a[a.length-1]].n:"")}
function drawCtl(){const d=D[CG];let h='<div class="c"><b>학생 화면 열기/닫기</b> <span class="sm">(눌러서 열린 문항만 학생이 풀 수 있어요 · 학생 화면에는 30초 안에 반영)</span><div class="tabs" style="margin:8px 0">'+["1","2"].map(g=>'<button data-cg="'+g+'" class="'+(g===CG?"sel":"")+'">고'+g+' ('+CT[g].length+'/'+D[g].S.length+' 열림)</button>').join("")+'<button data-call="1">전체 열기</button><button data-call="0">전체 닫기</button></div>';
 let y="";d.S.forEach((idx,k)=>{const yy=d.M[idx[0]].y;if(yy!==y){if(y)h+='</div>';h+='<div class="yl">'+yy+'년</div><div class="cg">';y=yy}h+='<button data-ck="'+k+'" class="'+(CT[CG].includes(k)?"on":"")+'">'+rngS(CG,k)+'</button>'});
 h+='</div><div class="sm" id="cm">'+CMSG+'</div></div>';$("ctl").innerHTML=h}
async function ctlInit(){CMSG="";try{const r=await EGFS.read(CID);if(r)["1","2"].forEach(g=>{const e=r["open."+"g"+g];CT[g]=(e&&e.v&&e.v.o)||[]});else CMSG="현재 상태를 불러오지 못했어요. 저장하면 지금 화면 기준으로 덮어써요."}catch(e){}drawCtl()}
async function ctlSave(g){CMSG="저장 중...";drawCtl();const ok=await EGFS.write(CID,{["open.g"+g]:{v:{o:CT[g]},t:Date.now()}});CMSG=ok?"저장됨 ("+new Date().toLocaleTimeString("ko-KR")+")":"저장하지 못했어요. 다시 눌러 주세요.";drawCtl()}
document.addEventListener("click",ev=>{const t=ev.target.closest&&ev.target.closest("[data-cg],[data-ck],[data-call]");if(!t)return;
 if(t.dataset.cg){CG=t.dataset.cg;drawCtl();return}
 if(t.dataset.call!==undefined){CT[CG]=t.dataset.call==="1"?D[CG].S.map((_,i)=>i):[];ctlSave(CG);return}
 const k=+t.dataset.ck,a=CT[CG],p=a.indexOf(k);if(p>=0)a.splice(p,1);else{a.push(k);a.sort((x,y)=>x-y)}ctlSave(CG)});
function say(t){$("msg").textContent=t}
function esc(s){return String(s).replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]))}
async function roster(){const r=await fetch("https://firestore.googleapis.com/v1/projects/h-roadmap/databases/(default)/documents/ros?pageSize=50",{headers:{Authorization:"Bearer "+tok}});if(!r.ok)throw new Error("명단 "+r.status);const j=await r.json();const out=[];
 (j.documents||[]).forEach(d=>{try{const o=JSON.parse(d.fields.j.stringValue);(o.rows||[]).forEach(x=>{if(x[0])out.push({n:String(x[0]).replace(/\\s+/g,""),sc:x[1]||"",grp:d.name.split("/").pop()})})}catch(e){}});
 const seen={};return out.filter(x=>seen[x.n]?0:(seen[x.n]=1))}
async function load(n){if(CACHE[n])return CACHE[n];const r=await EGFS.read("VIA|"+n.toLowerCase());CACHE[n]=r||{};return CACHE[n]}
function summ(rec,g){const d=D[g],out={sets:0,done:0,right:0,wrong:[]};d.S.forEach((idx,k)=>{const e=rec["eg"+g+".s"+k];if(!e||!e.v||!e.v.g)return;out.done++;idx.forEach(i=>{const m=d.M[i],c=e.v.a[m.n];out.right+=(c===m.ans)?1:0;if(c!==m.ans)out.wrong.push({m,c})})});out.sets=d.S.length;return out}
function detail(rec){let h="";["1","2"].forEach(g=>{const s=summ(rec,g);if(!s.done)return;const tot=s.right+s.wrong.length;
 h+='<div style="margin-top:8px"><b>고'+g+'</b> <span class="sm">'+s.done+'/'+s.sets+'세트 채점 · 정답 '+s.right+'/'+tot+'</span>';
 if(s.wrong.length){h+='<div>'+s.wrong.map(w=>'<span class="tag">'+w.m.y+' '+esc(w.m.lab)+' (문항 '+w.m.n+') 내 답 '+(w.c?CN[w.c-1]:"-")+' → 정답 '+CN[w.m.ans-1]+'</span>').join("")+'</div>'}else h+=' <span class="ok">틀린 문항 없음</span>';h+='</div>'});return h||'<span class="sm">아직 채점한 세트가 없어요</span>'}
async function row(x,el){const rec=await load(x.n);let t="",any=0;["1","2"].forEach(g=>{const s=summ(rec,g);if(s.done){any=1;t+=" 고"+g+" "+s.done+"세트·오답 "+s.wrong.length+"개"}});el.querySelector(".sm2").textContent=any?t:" 기록 없음";el.dataset.done=any?1:0}
async function show(){const q=$("q").value.trim(),L=$("list");L.innerHTML="";const xs=ROS.filter(x=>!q||x.n.includes(q)||x.sc.includes(q));
 xs.forEach(x=>{const d=document.createElement("div");d.className="c";d.innerHTML='<div class="nm" data-n="'+esc(x.n)+'">'+esc(x.n)+'<small>'+esc(x.sc)+'</small><small class="sm2"></small></div><div class="dt"></div>';L.appendChild(d)});
 say(xs.length+"명 · 이름을 누르면 틀린 문항을 볼 수 있어요");}
async function all(){const els=[...document.querySelectorAll("#list .c")];say("전체 불러오는 중...");let i=0;await Promise.all([0,1,2,3,4,5].map(async()=>{while(i<els.length){const e=els[i++],n=e.querySelector(".nm").dataset.n;await row(ROS.find(x=>x.n===n),e)}}));say("완료 · 기록 있는 학생만 보려면 '기록 있는 학생만'을 누르세요")}
document.addEventListener("click",async ev=>{const t=ev.target;
 const nm=t.closest&&t.closest(".nm");if(nm){const c=nm.parentNode,dt=c.querySelector(".dt");if(dt.innerHTML){dt.innerHTML="";return}dt.textContent="불러오는 중...";const rec=await load(nm.dataset.n);dt.innerHTML=detail(rec);await row(ROS.find(x=>x.n===nm.dataset.n),c)}});
function ui(u){$("top").innerHTML='<div class="c">'+esc(u.email)+' <button class="s" id="out">로그아웃</button> <input id="q" placeholder="이름·학교 검색" style="font-size:15px;padding:8px;border:1px solid #ccc;border-radius:8px"> <button id="ld">전체 불러오기</button> <button class="s" id="only">기록 있는 학생만</button></div>';
 $("out").onclick=()=>signOut(au);$("q").oninput=show;$("ld").onclick=all;$("only").onclick=()=>{document.querySelectorAll("#list .c").forEach(e=>{e.style.display=e.dataset.done==="1"?"":"none"})}}
onAuthStateChanged(au,async u=>{
 if(!u||!OK.includes((u.email||"").toLowerCase())||!u.emailVerified){$("list").innerHTML="";$("top").innerHTML='<button id="in">선생님 구글 계정으로 로그인</button>';say(u?"이 계정은 선생님 계정이 아닙니다 ("+u.email+")":"로그인해 주세요");
  $("in").onclick=async()=>{const p=new GoogleAuthProvider();p.setCustomParameters({prompt:"select_account"});try{await signInWithPopup(au,p)}catch(e){const c=e&&e.code||"";if(c==="auth/popup-blocked"||c==="auth/operation-not-supported-in-this-environment")signInWithRedirect(au,p);else say("로그인 실패: "+c)}};if(u&&!OK.includes((u.email||"").toLowerCase()))signOut(au);return}
 ui(u);ctlInit();tok=await u.getIdToken();try{ROS=await roster();await show()}catch(e){say("명단을 불러오지 못했어요: "+e.message)}});
</script></body></html>'''
html=html.replace('__LIB__',lib).replace('__DATA__',json.dumps(D,ensure_ascii=False,separators=(',',':')))
import os;os.makedirs('t',exist_ok=True);open('t/index.html','w',encoding='utf8').write(html);print(len(html))
