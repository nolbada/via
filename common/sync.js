/* VIA 통합 연동: H로드맵과 거기에 묶인 활동(데일리보카·더블보카·데일리어법 등)의 기록을 이름 하나로 모든 기기에 잇는다.
   고등 내신 앱의 rec.js와 같은 방식(같은 구글 시트 서버, 같은 요청 형식). id는 VIA| 로 시작해 다른 기록과 섞이지 않는다.
   이름은 한 번만 넣으면 되고(wn_name), 선생님 확인 링크(?t=1&c=A|B)는 신유정A/B 로 따로 이어진다. 오류가 나도 앱 본체에는 영향이 없도록 모두 try 안에서 돈다. */
(function(){try{
  var W=window,D=document,P=location.pathname;
  if(W.__viaSync)return;W.__viaSync=1;
  if(/\/wn-t\//.test(P))return;
  var URL_=W.REC_URL||'https://script.google.com/macros/s/AKfycbw1YQfKsgAXNk8NYoxOfz4bsCSy66fiim7HoFAUk162ksxrEbmspMs2UifNZ-93sdf05A/exec';
  var LS=null;try{LS=W.localStorage;LS.getItem('x')}catch(e){return}
  /* 261117g: 기록 서버에 "받기만" 하는 요청(act:'put' 에 data 가 빈 것)은 Firebase 에서 바로 답한다(서버를 거치지 않는다).
     이 파일을 쓰는 화면(로드맵·데일리보카·더블보카·데일리어법)의 받기 요청이 모두 해당된다. 한 기록은 8조각이라 한 번에 받는다.
     조각이 하나도 없거나 실패·2.5초 초과면 원래 요청을 그대로 서버로 보낸다. 쓰기 요청과 내신 기록(REC|·RECM| - 명단 확인이 필요)은 건드리지 않는다 */
  try{(function(){
    if(W.__recFs||!W.fetch||!W.Response)return;W.__recFs=1;
    var of=W.fetch;
    function fsRead(id){
      try{
        var smp=/(^|[|:])샘플\d*([|:]|$)/.test(id),base='projects/h-roadmap/databases/(default)/documents/'+(smp?'rec_s':'rec')+'/'+String(id).replace(/%/g,'%25').replace(/\//g,'%2F')+'~',names=[],i;
        for(i=0;i<8;i++)names.push(base+i);
        var ac=W.AbortController?new AbortController():null,tm=ac?setTimeout(function(){ac.abort()},2500):0;
        return of.call(W,'https://firestore.googleapis.com/v1/projects/h-roadmap/databases/(default)/documents:batchGet',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({documents:names}),signal:ac?ac.signal:undefined})
          .then(function(r){clearTimeout(tm);return r.ok?r.json():null})
          .then(function(a){
            if(!Array.isArray(a)||a.length!==8)return null;
            var data={},found=0,miss=0,j,o,k,x;
            for(j=0;j<a.length;j++){
              x=a[j];if(x.missing){miss++;continue}if(!x.found)return null;found++;
              o=x.found.fields&&x.found.fields.j&&x.found.fields.j.stringValue;if(!o)continue;o=JSON.parse(o);
              for(k in o){try{data[k]={v:JSON.parse(String(o[k][0])),t:Number(o[k][1])}}catch(e){}}
            }
            return found?{ok:1,data:data,fs:1}:(miss===8&&/^VIA\|/.test(String(id))?{ok:1,data:{},fs:1}:null);
          }).catch(function(){clearTimeout(tm);return null});
      }catch(e){return Promise.resolve(null)}
    }
    /* 261123: 올리기(쓰기)도 Firebase 로 바로 보낸다. 서버가 하던 일(조각 정하기·합치기·충돌 확인)을 그대로 한다 —
       한 기록 = 8조각, 키 → 조각은 서버와 같은 해시, 합치기는 키마다 더 나중 시각이 이김, 쓸 때는 읽은 시각(updateTime)을 조건으로 걸어 동시에 쓴 것을 덮지 않는다(어긋나면 다시 읽고 4번까지).
       VIA| 기록만(내신 REC|·RECM| 은 명단 확인이 필요해 서버 그대로). 실패·시간 초과이거나 페이지를 닫는 중(keepalive)이면 원래대로 서버로 보낸다 */
    function rh(k){var h=5381,i;k=String(k);for(i=0;i<k.length;i++)h=((h<<5)+h+k.charCodeAt(i))|0;return (h>>>0)%8}
    var FSB='https://firestore.googleapis.com/v1/',DB='projects/h-roadmap/databases/(default)/documents';
    function enc(id){return String(id).replace(/%/g,'%25').replace(/\//g,'%2F')}
    function fsCall(op,body){
      var ac=W.AbortController?new AbortController():null,tm=ac?setTimeout(function(){ac.abort()},4000):0;
      return of.call(W,FSB+DB+':'+op,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:ac?ac.signal:undefined})
        .then(function(r){clearTimeout(tm);return r.text().then(function(t){return{code:r.status,body:t}})},function(){clearTimeout(tm);return null});
    }
    function fsWrite(id,data){
      var smp=/(^|[|:])샘플\d*([|:]|$)/.test(id),col=smp?'rec_s':'rec',need={},k,c,n=0,own=Object.prototype.hasOwnProperty;
      for(k in data){if(own.call(data,k)&&data[k]){need[rh(k)]=1;n++}}
      if(!n)return Promise.resolve(true);
      var cs=Object.keys(need).map(Number);
      function nmOf(c){return DB+'/'+col+'/'+enc(id)+'~'+c}
      function attempt(left){
        return fsCall('batchGet',{documents:cs.map(nmOf)}).then(function(r){
          if(!r||r.code!==200)return false;
          var a;try{a=JSON.parse(r.body)}catch(e){return false}
          if(!Array.isArray(a)||a.length!==cs.length)return false;
          var g={},i,x,nm,o,j;
          for(i=0;i<a.length;i++){
            x=a[i];
            if(x.found){nm=x.found.name;j=x.found.fields&&x.found.fields.j&&x.found.fields.j.stringValue;try{o=j?JSON.parse(j):{}}catch(e){return false}g[nm.slice(nm.lastIndexOf('~')+1)]={ut:x.found.updateTime,d:o}}
            else if(x.missing){nm=x.missing;g[nm.slice(nm.lastIndexOf('~')+1)]={ut:null,d:{}}}
            else return false;
          }
          var dirty={},d,val;
          for(k in data){
            if(!own.call(data,k))continue;d=data[k];if(!d)continue;
            val=JSON.stringify(d.v);if(val===undefined||val.length>45000)continue;
            c=rh(k);if(!g[c])return false;
            if(!own.call(g[c].d,k)||d.t>Number(g[c].d[k][1])){g[c].d[k]=[val,d.t===undefined?'':d.t];dirty[c]=1}
          }
          var ws=[],s;
          for(c in dirty){
            s=JSON.stringify(g[c].d);if(s.length>900000)return false;
            ws.push({update:{name:nmOf(c),fields:{j:{stringValue:s},t:{integerValue:String(Date.now())},id:{stringValue:String(id)}}},currentDocument:g[c].ut?{updateTime:g[c].ut}:{exists:false}});
          }
          if(!ws.length)return true;
          return fsCall('commit',{writes:ws}).then(function(r2){
            if(!r2)return false;
            if(r2.code===200)return true;
            if(left>0&&(r2.code===409||/FAILED_PRECONDITION|ALREADY_EXISTS|ABORTED/.test(r2.body)))return attempt(left-1);
            return false;
          });
        });
      }
      return attempt(4).catch(function(){return false});
    }
    var SRV_='AKfycbw1YQfKsgAXNk8NYoxOfz4bsCSy66fiim7HoFAUk162ksxrEbmspMs2UifNZ-93sdf05A';
    function okResp(r){return new W.Response(JSON.stringify(r),{status:200,headers:{'Content-Type':'application/json'}})}
    W.fetch=function(u,o){
      try{
        if(typeof u==='string'&&u.indexOf(SRV_)>0&&o&&o.method==='POST'&&typeof o.body==='string'){
          var self=this,args=arguments,b,k,n=0;
          if(o.body.length<600000){
            b=JSON.parse(o.body);
            if(b&&b.act==='put'&&typeof b.id==='string'&&b.id.length>=3&&!/^RECM?\|/.test(b.id)&&b.data&&typeof b.data==='object'){
              for(k in b.data)n++;
              if(!n){if(o.body.length<600)return fsRead(b.id).then(function(r){return r?okResp(r):(b.id.indexOf('VIA|')===0?okResp({ok:0}):of.apply(self,args))})}
              else if(b.id.indexOf('VIA|')===0&&(o.keepalive||!b.nr))return Promise.resolve(okResp({ok:0}));
              else if(b.nr&&!o.keepalive&&b.id.indexOf('VIA|')===0&&b.id.length>=5&&b.id.length<=60){
                return fsWrite(b.id,b.data).then(function(ok){return ok?okResp({ok:1,fs:1}):okResp({ok:0})});
              }
            }
          }
        }
      }catch(e){}
      return of.apply(this,arguments);
    };
  })()}catch(e){}
  var UK='via_uid',MK='via_meta',AK='via_at',LK='via_lt',TK='via_tomb',MAXV=60000,T0=Date.now();
  function g(k){try{return LS.getItem(k)}catch(e){return null}}
  var inS=0;
  function s(k,v){inS++;try{LS.setItem(k,v)}catch(e){}inS--}
  function d(k){inS++;try{LS.removeItem(k)}catch(e){}inS--}
  function jg(k){try{return JSON.parse(g(k)||'null')}catch(e){return null}}
  /* 이 연동이 잇는 기록. 누적복습(wn_rv*)은 로드맵이 따로 잇는다. 데일리어법은 날짜별 점수 연동(EO_)과 함께 문제별 기록까지 잇는다 */
  function mirrored(k){
    if(!k||typeof k!=='string')return false;
    if(k.indexOf('via_')===0||k.indexOf('rec_')===0||k.indexOf('demo_')===0)return false;
    /* 261118: 보드 밖에서 바로 여는 앱의 기록도 같은 방식으로 잇는다(앱마다 저장값 이름을 여기에 더한다). 천일문S: 놓친 문장·본 문장 목록 */
    if(/^(sj_missed|sj_looked2)$/.test(k))return true;
    return /^(dv_|dvc_|dvp_|wl_|star_|wn_mm_|wn_star_|wn_fp_|eobeop_daily_v1_)/.test(k);
  }
  function keys(){var o=[],i,k;for(i=0;i<LS.length;i++){k=LS.key(i);if(mirrored(k))o.push(k)}return o}
  /* 별표·틀린 목록·이어풀기 진행처럼 '지우거나 줄어드는' 기록은 합치지 않고, 더 나중에 바꾼 쪽이 이긴다(지운 것도 기록으로 남긴다) */
  function lww(k){return /^(wn_star_|wn_fp_|dvc_|dvp_|star_|wl_|sj_missed$|sj_looked2$)/.test(k)}
  function stamp(k){var o=jg(LK)||{};o[k]=Date.now();s(LK,JSON.stringify(o));var tb=jg(TK)||{};if(k in tb){delete tb[k];s(TK,JSON.stringify(tb))}}
  function tomb(k){var tb=jg(TK)||{};tb[k]=Date.now();s(TK,JSON.stringify(tb));var o=jg(LK)||{};delete o[k];s(LK,JSON.stringify(o))}
  function nm(){
    var q=W.location.search;
    if(/[?&]t=1(&|$)/.test(q)){var c=(/[?&]c=([AB])(&|$)/.exec(q)||[])[1]||'';return '신유정'+c}
    /* 261118: 보드에서 연 화면이 '지금 보드에 들어온 학생'을 알려 주면 그 이름으로 잇는다 */
    if(W.__bdName)return String(W.__bdName).replace(/\s+/g,'');
    return (g('wn_name')||g('recm_name')||g('rec_name')||'').replace(/\s+/g,'');
  }
  function ident(){var n=nm();return n?'VIA|'+n.toLowerCase():''}
  function dm(a,b){
    if(a===b)return a;
    var ta=typeof a,tb=typeof b,o,k;
    if(ta==='number'&&tb==='number')return Math.max(a,b);
    if(ta==='boolean'&&tb==='boolean')return a||b;
    if(Array.isArray(a)&&Array.isArray(b)){/* 261116: 이 기기 목록은 그대로 두고, 저쪽에만 더 있는 것만 뒤에 붙인다(같은 값이 여러 번 있어도 지우지 않는다) */var cnt={};o=a.slice();a.forEach(function(x){var t=JSON.stringify(x);cnt[t]=(cnt[t]||0)+1});b.forEach(function(x){var t=JSON.stringify(x);if(cnt[t]>0)cnt[t]--;else o.push(x)});return o}
    if(a&&b&&ta==='object'&&tb==='object'&&!Array.isArray(a)&&!Array.isArray(b)){
      o={};for(k in a)o[k]=(k in b)?dm(a[k],b[k]):a[k];for(k in b)if(!(k in a))o[k]=b[k];return o}
    return b;
  }
  function merge(loc,rem,k){try{var a=JSON.parse(loc),b=JSON.parse(rem);
    if(k&&k.indexOf('eobeop_daily_v1_')===0&&a&&b){
      /* 처음부터 다시(rsT)를 누른 쪽이 이긴다. 같은 시점이면 합치되 '전체 열기'는 이 기기 값을 쓴다 */
      var ra=Number(a.rsT||0),rb=Number(b.rsT||0);
      if(ra>rb)return loc;if(rb>ra)return rem;
      var m=dm(a,b);m.open=!!a.open;return JSON.stringify(m)}
    return JSON.stringify(dm(a,b))}catch(e){return rem}}
  function post(body,keep){
    return fetch(URL_,{method:'POST',headers:{'Content-Type':'text/plain'},body:JSON.stringify(body),keepalive:!!keep})
      .then(function(r){return r.json()}).then(function(r){if(!r||!r.ok)throw new Error('via');return r});
  }
  function unwrap(v){return(v&&typeof v==='object'&&typeof v.s==='string')?v.s:null}
  var busy=false,again=false;
  function pending(){
    var meta=jg(MK)||{},ch={},sent={};
    keys().forEach(function(k){var v=g(k);if(v===null||v.length>MAXV)return;if(meta[k]!==v){ch[k]={v:{s:v},t:Date.now()};sent[k]=v}});
    var tb=jg(TK)||{},lt=jg(LK)||{};
    for(var k in tb){if(g(k)===null&&meta[k]!==''){ch[k]={v:{s:''},t:tb[k]};sent[k]=''}}
    for(var k2 in ch){if(ch[k2].v.s!==''&&lww(k2)&&lt[k2])ch[k2].t=lt[k2]}
    return {ch:ch,sent:sent,n:Object.keys(sent).length};
  }
  function push(id,keep){
    var c=pending();if(!c.n)return Promise.resolve(false);
    /* 261116e: 올리기만 할 때는 서버가 기록을 돌려주지 않게 한다(nr:1) */
    return post({act:'put',id:id,nr:1,data:c.ch},keep).then(function(){
      var meta=jg(MK)||{},k;for(k in c.sent)meta[k]=c.sent[k];s(MK,JSON.stringify(meta));return true});
  }
  function sync(id){
    if(busy){again=true;return Promise.resolve(false)}busy=true;
    return post({act:'put',id:id,data:{}}).then(function(r){
      var rem=r.data||{},meta=jg(MK)||{},rl=false,k,ltA=jg(LK)||{};
      for(k in rem){
        if(!mirrored(k))continue;
        var rs=unwrap(rem[k]&&rem[k].v);if(rs===null)continue;
        var lv=g(k);
        if(lww(k)){
          var rt=Number(rem[k].t||0),tbm=jg(TK)||{},ltm=jg(LK)||{};
          if(lv===null){
            if(rs===''){meta[k]='';continue}
            if(tbm[k]&&tbm[k]>=rt)continue; /* 이 기기에서 지운 게 더 나중 → 그대로 지운 채로 두고 올린다 */
            s(k,rs);meta[k]=rs;rl=true;continue}
          if(lv===rs){meta[k]=rs;continue}
          if(rs===''){ /* 다른 기기에서 지움 */
            if(meta[k]!==lv&&ltm[k]&&ltm[k]>rt)continue;
            d(k);meta[k]='';rl=true;continue}
          if(meta[k]!==lv){
            if(ltm[k]){ if(ltm[k]>rt)continue; s(k,rs);meta[k]=rs;rl=true;continue }
            /* 변경 시각을 모르는 예전 값: 예전 방식대로 합친다 */
            var mg0=merge(lv,rs,k);if(mg0!==lv){s(k,mg0);rl=true}continue}
          s(k,rs);meta[k]=rs;rl=true;continue}
        if(lv===rs){meta[k]=rs;continue}
        if(lv===null){s(k,rs);meta[k]=rs;rl=true;continue}
        if(meta[k]!==lv){
          var mg=merge(lv,rs,k);if(mg!==lv){s(k,mg);rl=true}
        }else{
          /* 261116b: 서버 값이 이 기기에서 바꾼 시각보다 옛것이면 받지 않고, 이 기기 값을 다시 올린다(옛 값이 새 값을 덮어쓰지 못하게) */
          var rt2=Number((rem[k]&&rem[k].t)||0);
          if(ltA[k]&&rt2&&rt2<ltA[k]){delete meta[k]}else{s(k,rs);meta[k]=rs;rl=true}
        }
      }
      s(MK,JSON.stringify(meta));s(AK,String(Date.now()));
      return push(id,false).then(function(){busy=false;if(again){again=false;sched()}return rl},function(){busy=false;return rl});
    },function(e){busy=false;throw e});
  }
  function wipe(){keys().forEach(d);d(MK);d(LK);d(TK)}
  function reloadOnce(){
    try{var t=Number(sessionStorage.getItem('via_rl')||0);if(Date.now()-t>20000){sessionStorage.setItem('via_rl',String(Date.now()));location.reload()}}catch(e){}
  }
  var isBoard=/\/wn\/?(index\.html)?$/.test(P);
  function after(rl,early){if(W.__wnBusy)return;/* 복습을 푸는 중에는 새로고침하지 않는다 */if(rl&&(early||isBoard))reloadOnce()}
  var timer=null,started=false;
  /* 261116b: 저장이 일어날 때마다 서버와 맞추지 않는다. 마지막 저장 뒤 5초 조용하면(계속 풀고 있으면 늦어도 15초마다) 바뀐 것만 한 번 올린다.
     받기는 화면을 열 때·돌아올 때 한다. 서버가 한 번에 한 요청씩만 처리하므로 요청 수를 줄이는 것이 곧 속도다 */
  var firstAt=0;
  function pushNow(){
    var id=ident();if(!id||id!==g(UK))return;
    if(busy){again=true;return}
    busy=true;push(id,false).catch(function(){}).then(function(){busy=false;if(again){again=false;sched()}});
  }
  function sched(){
    var now=Date.now();if(!firstAt)firstAt=now;
    if(timer)clearTimeout(timer);
    timer=setTimeout(function(){timer=null;firstAt=0;pushNow()},Math.max(0,Math.min(5000,firstAt+15000-now)));
  }
  try{var sp=W.Storage.prototype,os=sp.setItem;var orm=sp.removeItem;sp.removeItem=function(k){var had=null;try{if(this===LS&&!inS&&lww(k)&&mirrored(k))had=LS.getItem(k)}catch(e){}orm.apply(this,arguments);try{if(had!==null){tomb(k);sched()}}catch(e){}};
  /* 261116b: 합치는 기록도, 앱이 값을 실제로 바꿨을 때 시각을 적는다 */
  sp.setItem=function(k,v){var old,mine=false;try{mine=this===LS&&!inS&&mirrored(k);if(mine&&!lww(k))old=LS.getItem(k)}catch(e){}os.apply(this,arguments);try{if(this===LS){if(mirrored(k)){if(mine&&(lww(k)||old!==String(v)))stamp(k);if(!inS)sched()}else if(k==='wn_name'&&!started)setTimeout(start,50)}}catch(e){}}}catch(e){}
  function start(){
    if(started)return;var id=ident();if(!id)return;started=true;
    var prev=g(UK);
    var early=function(){return Date.now()-T0<12000};
    var first=function(){s(UK,id);d(MK);return sync(id).then(function(rl){after(rl,true)}).catch(function(){})};
    if(prev&&prev!==id){
      /* 공용 기기에서 다른 학생이 들어옴: 이전 학생 기록을 올리고 지운 뒤 새 학생 기록을 받는다 */
      push(prev,false).catch(function(){return new Promise(function(ok){setTimeout(ok,1500)}).then(function(){return push(prev,false)})}).catch(function(){return new Promise(function(ok){setTimeout(ok,3000)}).then(function(){return push(prev,false)})}).catch(function(){}).then(function(){wipe();return first()});
    }else if(!prev){first()}
    /* 261116b: 45초 안에 이미 맞췄으면(앱 사이를 오갈 때) 다시 받지 않고, 올릴 것이 있을 때만 올린다. 1분마다도 올리기만 한다 */
    else if(Date.now()-Number(g(AK)||0)>45000){sync(id).then(function(rl){after(rl,early())}).catch(function(){})}
    else if(pending().n)sched();
    setInterval(function(){if(!D.hidden&&pending().n)pushNow()},60000);
    var hid=0;
    D.addEventListener('visibilitychange',function(){
      if(D.hidden){hid=Date.now();push(id,true).catch(function(){})}
      else if(hid&&Date.now()-hid>30000){sync(id).then(function(rl){after(rl,false)}).catch(function(){})}
    });
    W.addEventListener('pagehide',function(){push(id,true).catch(function(){})});
  }
  start();
  /* 이름이 나중에 입력되는 경우를 위해 잠시 확인 */
  var tries=0,iv=setInterval(function(){if(started||++tries>200){clearInterval(iv);return}start()},1500);
}catch(e){}})();

/* 261203 H로드맵 서버 요청 처리를 Firebase 로 옮김(구글 서버를 거치지 않는다).
   바꾸는 요청: add · list · review · pace · del · hwget · hw (학생 이름+PIN 으로 오는 것). 선생님용(t_*)은 건드리지 않는다.
   켜짐 여부: Firestore wnprof/_sw 문서(j = {"on":1,"names":["이름",...] 또는 "all"}). 꺼져 있거나 읽기 실패·명단에 없는 이름(wnprof/이름 없음)이면 원래대로 구글 서버로 보낸다.
   쓰기를 보낸 뒤 실패하면 구글로 다시 보내지 않는다(두 번 적용 방지). 규칙은 서버 route_/add_/apply_ 와 같다. */
;(function(){try{
  var W=window,P=(W.location&&W.location.pathname)||'';
  if(W.__wnFs||!W.fetch||!W.Response)return;W.__wnFs=1;
  if(/\/wn-t\//.test(P))return;
  var prev=W.fetch,SRV='AKfycbzc2ei1hfWwFPviIFZndCLPchR7NRlrUtY9IqZ6mL2sruJxshFJMpGaKp3LeHHUEl6Apg';
  var DB='https://firestore.googleapis.com/v1/projects/h-roadmap/databases/(default)/documents/',KEY='AIzaSyC88G-OjMJOqVqnIVqunzh7fvk91wtKKnA';
  var ACTS={add:1,list:1,review:1,pace:1,del:1,hwget:1,hw:1},INT=[1,3,7,15],WD=['일','월','화','수','목','금','토'];
  function enc(s){return encodeURIComponent(s)}
  function nowK(){return new Date(Date.now()+9*3600000)}
  function iso(d){return d.toISOString().slice(0,10)}
  function today(){return iso(nowK())}
  function addD(d,n){var p=d.split('-');return iso(new Date(Date.UTC(+p[0],+p[1]-1,+p[2]+n)))}
  function wdOf(d){var p=d.split('-');return new Date(Date.UTC(+p[0],+p[1]-1,+p[2])).getUTCDay()}
  function stamp(){return nowK().toISOString().slice(0,19).replace('T',' ')}
  function norm(s){return String(s==null?'':s).replace(/\s+/g,'')}
  function clone(o){return JSON.parse(JSON.stringify(o))}
  function okResp(r){return new W.Response(JSON.stringify(r),{status:200,headers:{'Content-Type':'application/json'}})}
  function req(method,path,body,q){
    var ac=W.AbortController?new AbortController():null,tm=ac?setTimeout(function(){ac.abort()},8000):0;
    return prev.call(W,DB+path+'?'+(q?q+'&':'')+'key='+KEY,{method:method,headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined,signal:ac?ac.signal:undefined})
      .then(function(r){clearTimeout(tm);return r.text().then(function(t){return{code:r.status,text:t}})},function(e){clearTimeout(tm);throw e});
  }
  function getDoc(col,id){
    return req('GET',col+'/'+enc(id)).then(function(r){
      if(r.code===404)return{ut:null,d:null};
      if(r.code!==200)throw new Error('g'+r.code);
      var o=JSON.parse(r.text),f=o.fields||{},j=f.j&&f.j.stringValue;
      return{ut:o.updateTime,d:j?JSON.parse(j):null};
    });
  }
  function put(col,id,val,ut,isArr){
    var s=JSON.stringify(val);if(s.length>280000)return Promise.reject(new Error('big'));
    var f={j:{stringValue:s},t:{integerValue:String(Date.now())}};if(isArr)f.n={integerValue:String(val.length)};
    var pre=ut===undefined?'':(ut?'currentDocument.updateTime='+enc(ut):'currentDocument.exists=false');
    return req('PATCH',col+'/'+enc(id),{fields:f},pre).then(function(r){return r.code});
  }
  /* 한 문서를 읽고 → fn 으로 고치고 → 읽은 시각을 조건으로 쓴다. 어긋나면 다시 읽고 4번까지 */
  function mutate(col,id,fn,ctx){
    var tries=0;
    function go(){
      return getDoc(col,id).then(function(g){
        var rows=Array.isArray(g.d)?g.d:[],out=fn(rows);
        if(!out||out.noWrite)return out;
        ctx.sent=1;
        return put(col,id,out.rows,g.ut,true).then(function(code){
          if(code===200)return out;
          if((code===409||code===400)&&++tries<5){ctx.sent=0;return go()}
          throw new Error('w'+code);
        });
      });
    }
    return go();
  }
  /* ---- 규칙(서버와 같음) ---- */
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
  function addFn(items){
    return function(rows){
      var t=today(),tm=addD(t,1),n=0;
      (items||[]).forEach(function(it){
        var w=String(it.w||'').trim();if(!w)return;
        var src=String(it.src||''),how=String(it.how||''),ask=!!it.ask,m=String(it.m||'');
        var qn=String(it.q||'').trim().slice(0,20),ex=find(rows,w),bump=(how==='시험'||how==='문제 오답');
        if(ex){
          if(ex.grad){ex.grad=false;ex.st=0;ex.nx=tm;ex.c+=1}
          else if(bump){ex.c+=1}
          if(!ex.m&&m)ex.m=m;
          if(src&&ex.src.split(',').indexOf(src)<0)ex.src=ex.src?ex.src+','+src:src;
          if(how&&ex.how.split(',').indexOf(how)<0)ex.how=ex.how?ex.how+','+how:how;
          if(ask)ex.ask=true;
          if(qn){var ql=ex.qid?ex.qid.split(',').filter(function(x){return x&&x!==qn}):[];ql.push(qn);ex.qid=ql.slice(-3).join(',')}
        }else{
          rows.push({w:w,m:m,src:src,how:how,ask:ask,first:t,c:1,st:0,nx:tm,grad:false,last:'',qid:qn});
        }
        n++;
      });
      return{rows:body(rows),res:{ok:true,n:n},all:rows};
    };
  }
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
  function delFn(q,logs){
    return function(rows){
      var dw=String(q.w||'').trim(),dsrc=String(q.src||''),dex=find(rows,dw),i;
      if(q.all&&dex){rows.splice(rows.indexOf(dex),1);logs.push([dex.w,'학생삭제',true,dex.src,'']);return{rows:body(rows),res:{ok:true,removed:true,all:true},all:rows}}
      if(!dex||!dsrc)return{noWrite:1,res:{ok:true,removed:false,reason:'none'}};
      var dp=dex.src.split(',').filter(function(x){return x});
      if(dp.indexOf(dsrc)<0)return{noWrite:1,res:{ok:true,removed:false,reason:'none'}};
      if(dp.length>1){dex.src=dp.filter(function(x){return x!==dsrc}).join(',');return{rows:body(rows),res:{ok:true,removed:true},all:rows}}
      if(dex.grad||dex.st!==0||dex.last||dex.first!==today()||dex.c>1)return{noWrite:1,res:{ok:true,removed:false,reason:'late'}};
      rows.splice(rows.indexOf(dex),1);logs.push([dex.w,'학생취소',true,'','']);
      return{rows:body(rows),res:{ok:true,removed:true},all:rows};
    };
  }
  function hwFn(name,q){
    return function(rows){
      var t=today(),wd=WD[wdOf(t)],j,row=-1;
      for(j=0;j<rows.length;j++)if(norm(rows[j][1])===name&&String(rows[j][2])===String(q.level)&&Number(rows[j][3])===Number(q.day)){row=j;break}
      if(row>=0&&String(q.score)==='진행중'&&String(rows[row][4])!=='진행중')return{noWrite:1,res:{ok:true,kept:true}};
      var rec=[stamp(),name,q.level,q.day,q.score,t,wd];
      if(row<0)rows.push(rec.concat([Date.now()*100]));
      else{for(j=0;j<7;j++)rows[row][j]=rec[j]}
      return{rows:rows,res:{ok:true},all:rows};
    };
  }
  /* ---- 속도(pace): 날짜 목록으로 날마다 새로 센다 ---- */
  function datesOf(hwRows){
    var o={},day=0;
    hwRows.forEach(function(r){
      var sc=String(r[4]==null?'':r[4]);if(sc==='진행중'||sc==='')return;
      var d=String(r[5]||'');if(!d)return;
      if(/^[HBM]$/.test(String(r[2]))){var n=Number(r[3])||0;if(n>day)day=n}
      o[d]=1;
    });
    return{day:day,dates:o};
  }
  function stat(o,tt){
    var mon=addD(tt,-((wdOf(tt)+6)%7)),wk=0,st2=0,cur=tt,g2=0;
    Object.keys(o.dates).forEach(function(d){if(d>=mon&&d<=tt)wk++});
    while(g2++<120){
      if(wdOf(cur)===5){cur=addD(cur,-1);continue}
      if(o.dates[cur]){st2++;cur=addD(cur,-1);continue}
      if(cur===tt){cur=addD(cur,-1);continue}
      break;
    }
    return{day:o.day,week:wk,streak:st2};
  }
  function paceFn(name,hwRows,others){
    var tt=today(),by={};
    Object.keys(others).forEach(function(n){by[n]=others[n]});
    var me=datesOf(hwRows);
    if(Object.keys(me.dates).length)by[name]=me;else delete by[name];
    var list=Object.keys(by).map(function(n){return stat(by[n],tt)});
    var mine=by[name]?stat(by[name],tt):{day:0,week:0,streak:0};
    function agg(f){var m=0,s=0;list.forEach(function(x){if(x[f]>m)m=x[f];s+=x[f]});return{top:m,avg:list.length?Math.round(s/list.length*10)/10:0}}
    return{ok:true,n:list.length,me:mine,day:agg('day'),week:agg('week'),streak:agg('streak')};
  }
  function paceDocs(){
    return req('GET','wnpace','', 'pageSize=300').then(function(r){
      if(r.code!==200)throw new Error('p'+r.code);
      var o=JSON.parse(r.text),out={};
      (o.documents||[]).forEach(function(d){
        var n=decodeURIComponent(d.name.split('/').pop()),f=d.fields||{},ds=f.dates&&f.dates.stringValue||'',m={};
        if(/^신유정/.test(n)||/^샘플/.test(n))return;
        ds.split(',').forEach(function(x){if(x)m[x]=1});
        if(Object.keys(m).length)out[n]={day:Number(f.day&&f.day.integerValue)||0,dates:m};
      });
      return out;
    });
  }
  function paceWrite(name,hwRows){
    var o=datesOf(hwRows),lim=addD(today(),-130),ds=Object.keys(o.dates).filter(function(d){return d>=lim}).sort().join(',');
    return req('PATCH','wnpace/'+enc(name),{fields:{day:{integerValue:String(o.day)},dates:{stringValue:ds},t:{integerValue:String(Date.now())}}}).catch(function(){});
  }
  /* ---- 진입 ---- */
  var SW=null;
  function gate(name){
    if(SW&&Date.now()-SW.t<60000)return Promise.resolve(chk(SW.v,name));
    return getDoc('wnprof','_sw').then(function(g){SW={t:Date.now(),v:g.d};return chk(g.d,name)});
  }
  function chk(v,name){
    if(!v||!v.on)return false;
    if(v.names==='all')return true;
    return Array.isArray(v.names)&&v.names.indexOf(name)>=0;
  }
  function mirror(name,rows,pr){
    try{return put('wnlist',name+'_6900',listOut(rows,pr)).catch(function(){})}catch(e){return Promise.resolve()}
  }
  function logAppend(name,logs,ctx){
    if(!logs.length)return Promise.resolve();
    var id=name+'__'+nowK().toISOString().slice(0,7);
    return mutate('logsrc',id,function(rows){
      logs.forEach(function(l){rows.push([stamp(),name,l[0],l[1],l[2]?'O':'X',l[3],l[4],Date.now()*100])});
      return{rows:rows,res:1};
    },{sent:0}).catch(function(){});
  }
  function run(b,name,pr,ctx){
    var act=b.act,logs=[],fin;
    if(act==='list')return getDoc('wnsrc',name).then(function(g){var r=listOut(Array.isArray(g.d)?g.d:[],pr);r.today=today();return r});
    if(act==='hwget')return getDoc('hwsrc',name).then(function(g){return{ok:true,hw:(Array.isArray(g.d)?g.d:[]).filter(function(r){return norm(r[1])===name}).map(function(r){return{level:String(r[2]),day:Number(r[3]),score:String(r[4])}})}});
    if(act==='pace')return Promise.all([getDoc('hwsrc',name),paceDocs()]).then(function(a){return paceFn(name,Array.isArray(a[0].d)?a[0].d:[],a[1])});
    if(act==='hw')return mutate('hwsrc',name,hwFn(name,b),ctx).then(function(o){if(!o.noWrite)paceWrite(name,o.all);return o.res});
    var fn=act==='add'?addFn(b.items):act==='review'?reviewFn(b.w,!!b.okk,'학생복습',logs):act==='del'?delFn(b,logs):null;
    if(!fn)return Promise.resolve(null);
    return mutate('wnsrc',name,fn,ctx).then(function(o){
      if(o.noWrite)return o.res;
      return Promise.all([logAppend(name,logs),mirror(name,o.all,pr)]).then(function(){return o.res});
    });
  }
  function handle(b,ctx){
    var name=norm(b.name);
    if(!name||String(b.pin)!=='6900'||!ACTS[b.act])return Promise.resolve(null);
    return gate(name).then(function(on){
      if(!on)return null;
      return getDoc('wnprof',name).then(function(g){
        var pr=g.d;if(!pr||!pr.cap)return null;
        return run(b,name,{cap:pr.cap,max:pr.max,hold:pr.hold||null},ctx);
      });
    });
  }
  W.__wnFsApi={handle:handle,listOut:listOut,addFn:addFn,reviewFn:reviewFn,delFn:delFn,hwFn:hwFn,paceFn:paceFn,shiftNx:shiftNx,datesOf:datesOf,stat:stat};
  W.fetch=function(u,o){
    try{
      if(typeof u==='string'&&u.indexOf(SRV)>0&&o&&o.method==='POST'&&typeof o.body==='string'&&o.body.length<200000&&!o.keepalive){
        var b=JSON.parse(o.body),self=this,args=arguments;
        if(b&&ACTS[b.act]){
          var ctx={sent:0};
          return handle(b,ctx).then(function(r){return r?okResp(r):prev.apply(self,args)},function(e){if(ctx.sent)throw e;return prev.apply(self,args)});
        }
      }
    }catch(e){}
    return prev.apply(this,arguments);
  };
}catch(e){}})();
