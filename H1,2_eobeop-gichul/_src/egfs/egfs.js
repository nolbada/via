/* 어법 뽀개기 기록 저장소: 기존 rec 기록(학생이 직접 쓰는 Firestore 문서 8조각)과 같은 방식.
   한 기록(id) = 8조각, 키 → 조각은 해시, 키마다 더 나중 시각(t)이 이긴다. 쓸 때는 읽은 시각(updateTime)을 조건으로 건다. */
var EGFS=(function(){
  var FSB='https://firestore.googleapis.com/v1/',DB='projects/h-roadmap/databases/(default)/documents',own=Object.prototype.hasOwnProperty;
  function rh(k){var h=5381,i;k=String(k);for(i=0;i<k.length;i++)h=((h<<5)+h+k.charCodeAt(i))|0;return (h>>>0)%8}
  function enc(id){return String(id).replace(/%/g,'%25').replace(/\//g,'%2F')}
  function nmOf(id,c){return DB+'/rec/'+enc(id)+'~'+c}
  function call(op,body,ms){var ac=window.AbortController?new AbortController():null,tm=ac?setTimeout(function(){ac.abort()},ms||5000):0;
    return fetch(FSB+DB+':'+op,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:ac?ac.signal:undefined})
      .then(function(r){clearTimeout(tm);return r.text().then(function(t){return{code:r.status,body:t}})},function(){clearTimeout(tm);return null})}
  function parse(r,cs,id){ if(!r||r.code!==200)return null;var a;try{a=JSON.parse(r.body)}catch(e){return null}
    if(!Array.isArray(a)||a.length!==cs.length)return null;var g={},i,x,nm,j,o;
    for(i=0;i<a.length;i++){x=a[i];
      if(x.found){nm=x.found.name;j=x.found.fields&&x.found.fields.j&&x.found.fields.j.stringValue;try{o=j?JSON.parse(j):{}}catch(e){return null}g[nm.slice(nm.lastIndexOf('~')+1)]={ut:x.found.updateTime,d:o}}
      else if(x.missing){nm=x.missing;g[nm.slice(nm.lastIndexOf('~')+1)]={ut:null,d:{}}}else return null}
    return g}
  /* 읽기: id 의 8조각 전체 → {키:{v:값,t:시각}} (없으면 {}) , 실패면 null */
  function read(id){var cs=[0,1,2,3,4,5,6,7];return call('batchGet',{documents:cs.map(function(c){return nmOf(id,c)})},6000).then(function(r){var g=parse(r,cs,id);if(!g)return null;var out={},c,k,d;
    for(c in g){d=g[c].d;for(k in d){try{out[k]={v:JSON.parse(d[k][0]),t:Number(d[k][1])}}catch(e){}}}return out})}
  /* 쓰기: data={키:{v:값,t:시각}} , 성공 true */
  function write(id,data){var need={},k,n=0;for(k in data){if(own.call(data,k)&&data[k]){need[rh(k)]=1;n++}}if(!n)return Promise.resolve(true);var cs=Object.keys(need).map(Number);
    function attempt(left){return call('batchGet',{documents:cs.map(function(c){return nmOf(id,c)})},6000).then(function(r){var g=parse(r,cs,id);if(!g)return false;var dirty={},d,val,c;
      for(k in data){if(!own.call(data,k))continue;d=data[k];if(!d)continue;val=JSON.stringify(d.v);if(val===undefined||val.length>45000)continue;c=rh(k);if(!g[c])return false;
        if(!own.call(g[c].d,k)||d.t>Number(g[c].d[k][1])){g[c].d[k]=[val,d.t];dirty[c]=1}}
      var ws=[],s;for(c in dirty){s=JSON.stringify(g[c].d);if(s.length>900000)return false;
        ws.push({update:{name:nmOf(id,c),fields:{j:{stringValue:s},t:{integerValue:String(Date.now())},id:{stringValue:String(id)}}},currentDocument:g[c].ut?{updateTime:g[c].ut}:{exists:false}})}
      if(!ws.length)return true;
      return call('commit',{writes:ws},8000).then(function(r2){if(!r2)return false;if(r2.code===200)return true;
        if(left>0&&(r2.code===409||/FAILED_PRECONDITION|ALREADY_EXISTS|ABORTED/.test(r2.body)))return attempt(left-1);return false})}).catch(function(){return false})}
    return attempt(4)}
  return{read:read,write:write,rh:rh}
})();
