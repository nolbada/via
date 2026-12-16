lib=open('/tmp/via/H1,2_eobeop-gichul/_src/egfs/egfs.js',encoding='utf8').read()
html='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>어법 2480제 열기/닫기 (선생님용)</title>
<style>body{font-family:"Malgun Gothic",system-ui,sans-serif;background:#f3f4f8;margin:0;padding:14px;color:#222}.w{max-width:760px;margin:0 auto}h1{font-size:20px}button{font:inherit;font-size:15px;padding:8px 14px;border-radius:8px;border:1px solid #2b5cab;background:#2b5cab;color:#fff;cursor:pointer}button.s{background:#fff;color:#2b5cab}.c{background:#fff;border-radius:12px;padding:12px 14px;margin:8px 0}.tabs button{margin:0 6px 6px 0}.tabs button.sel{background:#1f2d5c;border-color:#1f2d5c}.pg{display:grid;grid-template-columns:repeat(10,1fr);gap:5px;margin-top:8px}.pg button{padding:8px 0;font-size:14px;background:#fff;color:#556;border-color:#c8d0e8}.pg button.on{background:#2e7d32;border-color:#2e7d32;color:#fff;font-weight:700}.sm{color:#667;font-size:13px}.rg{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.rg input{width:64px;font-size:15px;padding:7px;border:1px solid #ccc;border-radius:8px}</style></head><body><div class="w"><h1>어법 2480제 열기/닫기</h1><div id="top"></div><div id="ctl"></div></div>
<script>__LIB__</script>
<script type="module">
import {initializeApp,getApps,getApp} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-app.js";
import {getAuth,GoogleAuthProvider,signInWithPopup,signInWithRedirect,signOut,onAuthStateChanged} from "https://www.gstatic.com/firebasejs/10.14.1/firebase-auth.js";
const OK=["nolbada727@gmail.com","ysbada@gmail.com"];
const cfg={apiKey:"AIzaSyC88G-OjMJOqVqnIVqunzh7fvk91wtKKnA",authDomain:"nolbada.github.io",projectId:"h-roadmap",appId:"1:575520405083:web:b9f40b64cb0ae3d1a9317e"};
const au=getAuth(getApps().length?getApp():initializeApp(cfg));
const $=i=>document.getElementById(i);
const VOLS=[["심화V1","심화 Vol.1",100],["기본V1","기본 Vol.1",75],["심화V2","심화 Vol.2",107],["기본V2","기본 Vol.2",80]];
const CID="VIA|어법2480제|ctl";let CT={},CG="심화V1",MSG="";VOLS.forEach(v=>CT[v[0]]=[]);
function draw(){const v=VOLS.find(x=>x[0]===CG);let h='<div class="c"><div class="tabs">'+VOLS.map(x=>'<button data-g="'+x[0]+'" class="'+(x[0]===CG?"sel":"")+'">'+x[1]+' ('+CT[x[0]].length+'/'+x[2]+')</button>').join("")+'</div>'+
 '<div class="sm">눌러서 열린 쪽만 학생이 풀 수 있어요 (학생 화면에는 앱을 다시 열거나 화면에 돌아올 때 반영)</div><div class="rg"><input id="a" type="number" min="1" max="'+v[2]+'" placeholder="시작"> ~ <input id="b" type="number" min="1" max="'+v[2]+'" placeholder="끝"><button data-r="1">이 범위 열기</button><button class="s" data-r="0">이 범위 닫기</button><button class="s" data-all="1">전체 열기</button><button class="s" data-all="0">전체 닫기</button></div><div class="pg">';
 for(let p=0;p<v[2];p++)h+='<button data-k="'+p+'" class="'+(CT[CG].includes(p)?"on":"")+'">'+(p+1)+'</button>';
 $("ctl").innerHTML=h+'</div><div class="sm" style="margin-top:8px">'+MSG+'</div></div>'}
async function init(){try{const r=await EGFS.read(CID);if(r)VOLS.forEach(v=>{const e=r["open."+v[0]];CT[v[0]]=(e&&e.v&&e.v.o)||[]});else MSG="현재 상태를 불러오지 못했어요. 저장하면 지금 화면 기준으로 덮어써요."}catch(e){}draw()}
async function save(){MSG="저장 중...";draw();const ok=await EGFS.write(CID,{["open."+CG]:{v:{o:CT[CG]},t:Date.now()}});MSG=ok?"저장됨 ("+new Date().toLocaleTimeString("ko-KR")+")":"저장하지 못했어요. 다시 눌러 주세요.";draw()}
document.addEventListener("click",ev=>{const t=ev.target.closest&&ev.target.closest("[data-g],[data-k],[data-all],[data-r]");if(!t)return;const v=VOLS.find(x=>x[0]===CG);
 if(t.dataset.g){CG=t.dataset.g;MSG="";draw();return}
 if(t.dataset.all!==undefined){CT[CG]=t.dataset.all==="1"?Array.from({length:v[2]},(_,i)=>i):[];save();return}
 if(t.dataset.r!==undefined){const a=+$("a").value,b=+$("b").value;if(!a||!b||a>b||b>v[2]){MSG="시작·끝 쪽 번호를 확인해 주세요.";draw();return}const s=new Set(CT[CG]);for(let p=a-1;p<b;p++){t.dataset.r==="1"?s.add(p):s.delete(p)}CT[CG]=[...s].sort((x,y)=>x-y);save();return}
 const k=+t.dataset.k,A=CT[CG],i=A.indexOf(k);if(i>=0)A.splice(i,1);else{A.push(k);A.sort((x,y)=>x-y)}save()});
onAuthStateChanged(au,u=>{if(!u||!OK.includes((u.email||"").toLowerCase())||!u.emailVerified){$("ctl").innerHTML="";$("top").innerHTML='<button id="in">선생님 구글 계정으로 로그인</button>';$("in").onclick=async()=>{const p=new GoogleAuthProvider();p.setCustomParameters({prompt:"select_account"});try{await signInWithPopup(au,p)}catch(e){const c=e&&e.code||"";if(c==="auth/popup-blocked"||c==="auth/operation-not-supported-in-this-environment")signInWithRedirect(au,p)}};if(u&&!OK.includes((u.email||"").toLowerCase()))signOut(au);return}
 $("top").innerHTML='<div class="c">'+u.email+' <button class="s" id="out">로그아웃</button></div>';$("out").onclick=()=>signOut(au);init()});
</script></body></html>'''
open('app/teacher.html','w',encoding='utf8').write(html.replace('__LIB__',lib))
