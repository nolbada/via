/* wnfs 261117a — REC H(선생님 화면)의 "보는" 요청 4가지를 오답노트 서버 대신 Firebase 에서 바로 읽는다.
   t_students / t_list / t_hw / t_rev. 계산 방식은 서버(route_)와 같다. 선생님 구글 로그인이 되어 있을 때만 쓰고,
   안 되거나 실패하면 null 을 돌려줘서 화면이 예전처럼 서버에 묻게 한다. 고치는 요청은 건드리지 않는다. */
(function(W){
'use strict';
var DB='https://firestore.googleapis.com/v1/projects/h-roadmap/databases/(default)/documents/';
var AUTH=null,WD=['일','월','화','수','목','금','토'];
W.__wnAuthReady=function(a){AUTH=a};
function norm(s){return String(s==null?'':s).replace(/\s+/g,'')}
function today(){return new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Seoul',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date())}
function addDays(d,n){var p=d.split('-');return new Date(Date.UTC(+p[0],+p[1]-1,+p[2]+n)).toISOString().slice(0,10)}
function tok(){if(!AUTH||!AUTH.signedIn())return Promise.reject(new Error('nologin'));return AUTH.token()}
function req(path){return tok().then(function(t){return fetch(DB+path,{headers:{Authorization:'Bearer '+t}})})}
function getDoc(path){return req(path).then(function(r){if(r.status===404)return null;if(!r.ok)throw new Error('http '+r.status);return r.json()})}
function listCol(col){
  var out=[];
  function page(tk){return req(col+'?pageSize=300'+(tk?'&pageToken='+encodeURIComponent(tk):'')).then(function(r){if(!r.ok)throw new Error('http '+r.status);return r.json()}).then(function(j){(j.documents||[]).forEach(function(d){out.push(d)});if(j.nextPageToken)return page(j.nextPageToken)})}
  return page('').then(function(){return out});
}
function J(doc){var j=doc&&doc.fields&&doc.fields.j&&doc.fields.j.stringValue;return j?JSON.parse(j):null}
function idOf(doc){return String(doc.name).split('/').pop()}
function parseWn(name,doc,out){
  (J(doc)||[]).forEach(function(x){out.push({row:0,name:name,w:String(x.w),m:String(x.m||''),src:String(x.src||''),how:String(x.how||''),ask:!!x.ask,first:String(x.first||''),c:Number(x.c)||0,st:Number(x.st)||0,nx:String(x.nx||''),grad:!!x.grad,last:String(x.last||''),qid:String(x.qid||'')})});
}
function pub(r){return {w:r.w,m:r.m,src:r.src,ask:r.ask,c:r.c,st:r.st,nx:r.nx,first:r.first,q:r.qid}}
function byPriority(a,b){return (b.c-a.c)||(a.nx<b.nx?-1:a.nx>b.nx?1:0)}
function roster(){
  return getDoc('ros/wn').then(function(d){
    var o=J(d);if(!o)throw new Error('noroster');
    var v=[o.head].concat(o.rows),m={},i;
    for(i=1;i<v.length;i++){
      var n=norm(v[i][0]);if(!n)continue;
      if(String(v[i][7]||'').indexOf('퇴원')>=0)continue;
      m[n]={name:n,grade:String(v[i][1]||''),school:String(v[i][2]||''),cap:Number(v[i][3])||40,dv:String(v[i][4]||''),dvDate:String(v[i][5]==null?'':v[i][5]),start:String(v[i][6]==null?'':v[i][6])};
    }
    return m;
  });
}
function holdMap(){
  return getDoc('cfgsrc/all').then(function(d){
    var a=J(d)||[],m={};
    a.forEach(function(r){var k=String(r[0]);if(k.indexOf('HOLD|')!==0)return;try{m[k.slice(5)]=JSON.parse(String(r[1]))}catch(e){}});
    return m;
  });
}
function inHold(h,d){
  if(!h)return false;
  if(h.hold&&h.hs&&d>=h.hs&&d<=h.hold)return true;
  var a=h.holds||[],i;for(i=0;i<a.length;i++)if(d>=a[i].a&&d<=a[i].b)return true;
  return false;
}
function shiftNx(rows,hm){
  rows.forEach(function(r){
    var h=hm[r.name];if(!h||!r.nx||!r.last||r.nx<=r.last)return;
    var p1=r.last.split('-'),p2=r.nx.split('-');
    var remain=Math.round((Date.UTC(+p2[0],+p2[1]-1,+p2[2])-Date.UTC(+p1[0],+p1[1]-1,+p1[2]))/86400000);
    var cur=r.last,g=0;
    if(remain>15){cur=addDays(r.nx,-1);remain=1}
    while(remain>0&&g++<400){cur=addDays(cur,1);if(!inHold(h,cur))remain--}
    r.nx=cur;
  });
  return rows;
}
var ACT={
  t_students:function(){
    return Promise.all([roster(),listCol('wnsrc')]).then(function(a){
      var ros=a[0],rows=[],t=today(),list=[];
      a[1].forEach(function(d){parseWn(idOf(d),d,rows)});
      Object.keys(ros).forEach(function(n){
        var mine=rows.filter(function(r){return r.name===n&&!r.grad});
        var due=mine.filter(function(r){return r.nx&&r.nx<=t});
        list.push({name:n,grade:ros[n].grade,school:ros[n].school,total:mine.length,due:due.length,askDue:due.filter(function(r){return r.ask}).length,dv:ros[n].dv,dvDate:ros[n].dvDate});
      });
      return {ok:true,today:t,students:list};
    });
  },
  t_list:function(q){
    var n2=norm(q.name);if(!n2||/^샘플/.test(n2))return null;
    return Promise.all([getDoc('wnsrc/'+encodeURIComponent(n2)),holdMap()]).then(function(a){
      var all=[],t2=today(),lim=Number(q.limit)||10;
      if(a[0])parseWn(n2,a[0],all);
      var rows=shiftNx(all.filter(function(r){return r.name===n2&&!r.grad}),a[1]);
      var dueq=rows.filter(function(r){return r.ask&&r.nx&&r.nx<=t2}).sort(byPriority);
      if(q.all)return {ok:true,today:t2,items:rows.slice().sort(byPriority).slice(0,Number(q.max)||3000).map(pub),askDue:dueq.length,total:rows.length,all:true};
      return {ok:true,today:t2,items:dueq.slice(0,lim).map(pub),askDue:dueq.length,total:rows.length};
    });
  },
  t_hw:function(q){
    return listCol('hwsrc').then(function(docs){
      var recs=[],res=[],from=String(q.from||'');
      docs.forEach(function(d){(J(d)||[]).forEach(function(r){recs.push(r)})});
      recs.sort(function(a,b){return a[7]-b[7]});
      recs.forEach(function(v){var d=String(v[5]==null?'':v[5]);if(d>=from)res.push({name:String(v[1]),level:String(v[2]),day:Number(v[3]),score:String(v[4]),date:d,wd:String(v[6])})});
      return {ok:true,items:res};
    });
  },
  t_rev:function(q){
    return listCol('logsrc').then(function(docs){
      var recs=[],fr=String(q.from||''),agg={},out=[];
      docs.forEach(function(d){(J(d)||[]).forEach(function(r){recs.push(r)})});
      recs.sort(function(a,b){return a[7]-b[7]});
      recs.forEach(function(lv){
        if(String(lv[3])!=='학생복습')return;
        var dd=String(lv[0]==null?'':lv[0]).slice(0,10);
        if(dd<fr)return;
        var kk=norm(lv[1])+'|'+dd;
        if(!agg[kk])agg[kk]={name:norm(lv[1]),date:dd,n:0,ok:0};
        agg[kk].n++;if(String(lv[4])==='O')agg[kk].ok++;
      });
      Object.keys(agg).forEach(function(k){var a2=agg[k],pp=a2.date.split('-');a2.wd=WD[new Date(Date.UTC(+pp[0],+pp[1]-1,+pp[2])).getUTCDay()];out.push(a2)});
      return {ok:true,items:out};
    });
  }
};
function authReady(){
  /* 로그인 정보가 확인될 때까지 최대 2초 기다린다 */
  return new Promise(function(z){
    var n=0;(function tick(){
      if(AUTH){Promise.race([AUTH.ready,new Promise(function(y){setTimeout(y,2000)})]).then(function(){z(AUTH.signedIn())});return}
      if(++n>20){z(false);return}
      setTimeout(tick,100);
    })();
  });
}
/* 261203: 선생님 화면에서 쉬는 기간을 바꾸면 학생 프로필 사본(wnprof/이름)의 hold 도 같이 맞춘다.
   파이어베이스로 처리되는 학생의 목록 계산이 같은 쉬는 기간을 쓰게 하기 위해서다. 로그인 안 됐거나 실패하면 아무것도 하지 않는다(구글 서버 쪽은 화면이 그대로 처리) */
function syncHold(name,o){
  var n=norm(name);if(!n)return Promise.resolve();
  var hl=((o&&o.holds)||[]).filter(function(z){return z&&z.a&&z.b}).map(function(z){return{a:String(z.a),b:String(z.b)}});
  var hold=(!hl.length&&!(o&&o.hold))?null:{holds:hl,hold:String((o&&o.hold)||''),hs:String((o&&o.hs)||'')};
  return authReady().then(function(ok){
    if(!ok)return;
    return getDoc('wnprof/'+encodeURIComponent(n)).then(function(d){
      var p=J(d);if(!p)return;
      p.hold=hold;
      return tok().then(function(t){return fetch(DB+'wnprof/'+encodeURIComponent(n),{method:'PATCH',headers:{Authorization:'Bearer '+t,'Content-Type':'application/json'},body:JSON.stringify({fields:{j:{stringValue:JSON.stringify(p)},t:{integerValue:String(Date.now())}}})})});
    });
  }).catch(function(){});
}

/* ---- 261203 쓰기 3종(질문 지정·오답 지우기·시험 리셋): 학생 쪽 Firebase 장치(sync.js)와 같은 계산으로 Firebase 에 바로 쓴다.
   스위치 wnprof/_sw 의 tw 가 1 일 때만 켜진다. 꺼져 있거나 실패하면 null 을 돌려줘 화면이 예전처럼 구글 서버에 묻는다. ---- */
var W2=(function(){
var INT=[1,3,7,15],WD=['일','월','화','수','목','금','토'];
var DB2='https://firestore.googleapis.com/v1/projects/h-roadmap/databases/(default)/documents/';
function enc(s){return encodeURIComponent(s)}
function nowK(){return new Date(Date.now()+9*3600000)}
  function iso(d){return d.toISOString().slice(0,10)}
  function today(){return iso(nowK())}
  function addD(d,n){var p=d.split('-');return iso(new Date(Date.UTC(+p[0],+p[1]-1,+p[2]+n)))}
  function wdOf(d){var p=d.split('-');return new Date(Date.UTC(+p[0],+p[1]-1,+p[2])).getUTCDay()}
  function stamp(){return nowK().toISOString().slice(0,19).replace('T',' ')}
  function norm(s){return String(s==null?'':s).replace(/\s+/g,'')}
  function clone(o){return JSON.parse(JSON.stringify(o))}
  
function inHold(h,d){
    if(!h)return false;
    if(h.hold&&h.hs&&d>=h.hs&&d<=h.hold)return true;
    var a=h.holds||[],i;for(i=0;i<a.length;i++)if(d>=a[i].a&&d<=a[i].b)return true;
    return false;
  }
  function shiftNx(rows,h){
    if(!h)return rows;
    rows.forEach(function(r){
      if(!r.nx||!r.last||r.nx<=r.last)return;
      var p1=r.last.split('-'),p2=r.nx.split('-');
      var remain=Math.round((Date.UTC(+p2[0],+p2[1]-1,+p2[2])-Date.UTC(+p1[0],+p1[1]-1,+p1[2]))/86400000);
      var cur=r.last,g=0;
      if(remain>15){cur=addD(r.nx,-1);remain=1}
      while(remain>0&&g++<400){cur=addD(cur,1);if(!inHold(h,cur))remain--}
      r.nx=cur;
    });
    return rows;
  }
  function pub(r){return{w:r.w,m:r.m,src:r.src,ask:r.ask,c:r.c,st:r.st,nx:r.nx,first:r.first,q:r.qid}}
  function listOut(rows,pr){
    var all=shiftNx(rows.filter(function(r){return !r.grad}).map(clone),pr.hold);
    return{ok:true,cap:pr.cap,max:pr.max,items:all.map(pub)};
  }
  function find(rows,w){var k=String(w).toLowerCase().trim(),i;for(i=0;i<rows.length;i++)if(String(rows[i].w).toLowerCase().trim()===k)return rows[i];return null}
  function body(rows){return rows.map(function(r){return{w:r.w,m:r.m,src:r.src,how:r.how,ask:!!r.ask,first:r.first,c:r.c,st:r.st,nx:r.nx,grad:!!r.grad,last:r.last,qid:r.qid||''}})}
  
function reviewFn(w,ok,kind,logs){
    return function(rows){
      var ex=find(rows,w);if(!ex)return{noWrite:1,res:{ok:false,err:'none'}};
      var t=today(),before=ex.st;
      if(ok&&kind==='선생님질문'&&ex.nx&&ex.nx>t){ex.last=t;logs.push([ex.w,kind,ok,before,ex.st]);return{rows:body(rows),res:{ok:true,st:ex.st,nx:ex.nx,grad:ex.grad,early:true},all:rows}}
      if(ok){ex.st=ex.st+1;if(ex.st>=INT.length){ex.grad=true;ex.nx=''}else ex.nx=addD(t,INT[ex.st])}
      else{ex.st=Math.max(0,ex.st-1);ex.grad=false;ex.nx=addD(t,INT[ex.st]);ex.c+=1}
      ex.last=t;logs.push([ex.w,kind,ok,before,ex.grad?'졸업':ex.st]);
      return{rows:body(rows),res:{ok:true,st:ex.st,nx:ex.nx,grad:ex.grad},all:rows};
    };
  }
  
function rq(method,path,body,q){return tok().then(function(t){return fetch(DB2+path+(q?'?'+q:''),{method:method,headers:{Authorization:'Bearer '+t,'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined}).then(function(r){return r.text().then(function(x){return{code:r.status,text:x}})})})}
function getD(col,id){return rq('GET',col+'/'+enc(id)).then(function(r){if(r.code===404)return{ut:null,d:null};if(r.code!==200)throw new Error('g'+r.code);var o=JSON.parse(r.text),f=o.fields||{},j=f.j&&f.j.stringValue;return{ut:o.updateTime,d:j?JSON.parse(j):null}})}
function putD(col,id,val,ut,isArr){var s=JSON.stringify(val);if(s.length>280000)return Promise.reject(new Error('big'));var f={j:{stringValue:s},t:{integerValue:String(Date.now())}};if(isArr)f.n={integerValue:String(val.length)};var pre=ut===undefined?'':(ut?'currentDocument.updateTime='+enc(ut):'currentDocument.exists=false');return rq('PATCH',col+'/'+enc(id),{fields:f},pre).then(function(r){return r.code})}
function mutate(col,id,fn,ctx){var tries=0;function go(){return getD(col,id).then(function(g){var rows=Array.isArray(g.d)?g.d:[],out=fn(rows);if(!out||out.noWrite)return out;ctx.sent=1;return putD(col,id,out.rows,g.ut,true).then(function(code){if(code===200)return out;if((code===409||code===400)&&++tries<5){ctx.sent=0;return go()}throw new Error('w'+code)})})}return go()}
function noop(){}
function gateW(){return getD('wnprof','_sw').then(function(g){return !!(g.d&&g.d.tw)},function(){return false})}
function prof(name){return getD('wnprof',name).then(function(g){var p=g.d;return p&&p.cap?{cap:p.cap,max:p.max,hold:p.hold||null}:null})}
function logApp(name,logs){if(!logs.length)return Promise.resolve();var id=name+'__'+nowK().toISOString().slice(0,7);return mutate('logsrc',id,function(rows){logs.forEach(function(l){rows.push([stamp(),name,l[0],l[1],l[2]?'O':'X',l[3],l[4],Date.now()*100])});return{rows:rows,res:1}},{sent:0}).catch(noop)}
function after(name,logs,all,pr){var m;try{m=putD('wnlist',name+'_6900',listOut(all,pr)).catch(noop)}catch(e){m=Promise.resolve()}return Promise.all([logApp(name,logs),m]).catch(noop)}
function ask(b){
  var name=norm(b.name);if(!name||!b.w)return Promise.resolve(null);
  return prof(name).then(function(pr){if(!pr)return null;var logs=[],ctx={sent:0};
    return mutate('wnsrc',name,reviewFn(b.w,!!b.okk,'선생님질문',logs),ctx).then(function(o){if(o.noWrite)return o.res;return after(name,logs,o.all,pr).then(function(){return o.res})});
  });
}
function voidAct(b){
  var name=norm(b.name),vs=String(b.src||'').trim();if(!name||!vs)return Promise.resolve({ok:false,err:'param'});
  var has=function(r){return String(r.src||'').split(',').indexOf(vs)>=0};
  if(b.dry)return getD('wnsrc',name).then(function(g){var rows=Array.isArray(g.d)?g.d:[],vr=rows.filter(has),one=vr.filter(function(r){return String(r.src).split(',').length===1}).length;return{ok:true,count:vr.length,del:one,keep:vr.length-one}});
  return prof(name).then(function(pr){if(!pr)return null;var logs=[],ctx={sent:0},cnt=0,tot=0;
    return mutate('wnsrc',name,function(rows){cnt=0;tot=0;var out=[];rows.forEach(function(r){if(!has(r)){out.push(r);return}tot++;var p=String(r.src).split(',').filter(function(x){return x!==vs});if(!p.length){cnt++;return}r.src=p.join(',');out.push(r)});logs.length=0;logs.push(['('+vs+' 오답 무효: '+cnt+'개 삭제)','선생님무효',true,'','']);return{rows:body(out),all:out,res:{ok:true,deleted:cnt,kept:tot-cnt}}},ctx).then(function(o){return after(name,logs,o.all,pr).then(function(){return o.res})});
  });
}
function dvAct(b){
  var name=norm(b.name),rl=String(b.level||'').trim(),rd=Number(b.day);if(!name||!rl||!rd)return Promise.resolve({ok:false,err:'param'});
  return Promise.all([getD('hwsrc',name),getD('wnsrc',name)]).then(function(a){
    var hw=Array.isArray(a[0].d)?a[0].d:[],wn=Array.isArray(a[1].d)?a[1].d:[],srows=[],minD='';
    hw.forEach(function(r){if(norm(r[1])===name&&String(r[2])===rl&&Number(r[3])===rd){var sd=String(r[5]||'');srows.push({score:String(r[4]),date:sd});if(!minD||sd<minD)minD=sd}});
    var isWr=function(r){return String(r.src||'').split(',').indexOf('더블보카')>=0&&String(r.how||'').split(',').indexOf('시험')>=0&&String(r.first||'')>=minD};
    var wr=minD?wn.filter(isWr):[],onlyW=wr.filter(function(r){return String(r.src).split(',').length===1}).length;
    if(b.dry)return{ok:true,scores:srows,count:wr.length,del:onlyW,keep:wr.length-onlyW};
    return prof(name).then(function(pr){if(!pr)return null;var logs=[],ctx={sent:0},cnt=0,all=null;
      return mutate('wnsrc',name,function(rows){cnt=0;var out=[];rows.forEach(function(r){if(!(minD&&isWr(r))){out.push(r);return}var p=String(r.src).split(',').filter(function(x){return x!=='더블보카'});if(!p.length){cnt++;return}r.src=p.join(',');out.push(r)});all=out;return{rows:body(out),all:out,res:1}},ctx).then(function(){
        return mutate('hwsrc',name,function(rows){var out=rows.filter(function(r){return !(norm(r[1])===name&&String(r[2])===rl&&Number(r[3])===rd)});return{rows:out,res:1}},ctx);
      }).then(function(){logs.push(['('+rl+' Day '+rd+' 시험 리셋: 점수 '+srows.length+'개, 오답 '+cnt+'개 삭제)','선생님무효',true,'','']);return after(name,logs,all,pr)}).then(function(){return{ok:true,scoreDeleted:srows.length,deleted:cnt,kept:wr.length-cnt}});
    });
  });
}
function holdAct(b){
  var name=norm(b.name);if(!name)return Promise.resolve({ok:false,err:'name'});
  var hl=(b.holds||[]).filter(function(z){return z&&z.a&&z.b}).map(function(z){return{a:String(z.a),b:String(z.b)}});
  var hold={holds:hl,hold:String(b.hold||''),hs:String(b.hs||'')},empty=!hl.length&&!b.hold,key='HOLD|'+name,ctx={sent:0};
  return prof(name).then(function(pr){if(!pr)return null;
    return mutate('cfgsrc','all',function(rows){var i,at=-1,mx=0;for(i=0;i<rows.length;i++){mx=Math.max(mx,Number(rows[i][3])||0);if(String(rows[i][0])===key)at=i}
      if(empty){if(at<0)return{noWrite:1,res:1};rows.splice(at,1);return{rows:rows,res:1}}
      var pay=JSON.stringify(hold);if(at>=0)rows[at][1]=pay;else rows.push([key,pay,'',mx+1]);return{rows:rows,res:1}},ctx).then(function(){
      return getD('wnprof',name).then(function(g){var p=g.d;if(!p||!p.cap)return;p.hold=empty?null:hold;return putD('wnprof',name,p).then(function(){return getD('wnsrc',name).then(function(s){var rows=Array.isArray(s.d)?s.d:[];return putD('wnlist',name+'_6900',listOut(rows,{cap:p.cap,max:p.max,hold:p.hold||null}))})})}).catch(noop);
    }).then(function(){return{ok:true}});
  });
}
return{gate:gateW,ask:ask,voidAct:voidAct,dvAct:dvAct,holdAct:holdAct};
})();
var WR={t_ask:1,t_void:1,t_dvreset:1,t_hold:1};
function wgo(f){return function(b){return W2.gate().then(function(on){return on?f(b):null})}}
ACT.t_ask=wgo(W2.ask);ACT.t_void=wgo(W2.voidAct);ACT.t_dvreset=wgo(W2.dvAct);ACT.t_hold=wgo(W2.holdAct);
W.WNFS={
  syncHold:syncHold,
  /* 바로 읽을 수 있는 요청이면 Promise(응답 또는 null), 아니면 null 을 돌려준다. null 이면 화면이 서버에 묻는다 */
  handle:function(b){
    var f=b&&ACT[b.act];if(!f)return null;
    return authReady().then(function(ok){
      if(!ok)return null;
      var p=f(b);if(!p)return null;
      return WR[b.act]?p:Promise.race([p,new Promise(function(z,j){setTimeout(function(){j(new Error('slow'))},6000)})]);
    });
  }
};
})(window);
