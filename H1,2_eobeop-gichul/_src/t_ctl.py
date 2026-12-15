import json,sys
from playwright.sync_api import sync_playwright
store={}
def handler(route,req):
    u=req.url
    if 'firestore.googleapis.com' not in u: return route.continue_()
    b=json.loads(req.post_data or '{}')
    if u.endswith(':batchGet'):
        out=[{'found':{'name':d,'fields':store[d][1],'updateTime':store[d][0]}} if d in store else {'missing':d} for d in b['documents']]
        return route.fulfill(status=200,content_type='application/json',body=json.dumps(out))
    if u.endswith(':commit'):
        for w in b['writes']:
            n=w['update']['name'];cd=w.get('currentDocument',{})
            if 'updateTime' in cd and (n not in store or store[n][0]!=cd['updateTime']): return route.fulfill(status=409,body='ABORTED')
            store[n]=('2026-12-15T00:00:%02d.000Z'%(len(store)+int(len(json.dumps(w))%50)),w['update']['fields'])
        return route.fulfill(status=200,content_type='application/json',body='{}')
    route.continue_()
hexn=''.join('%02x'%c for c in '홍길동'.encode())
with sync_playwright() as p:
    br=p.chromium.launch();errs=[]
    c=br.new_context();st=c.new_page();st.route('**/*',handler);st.on('pageerror',lambda e:errs.append(str(e)))
    st.add_init_script("window.__egUser={email:'n%s@vita.local'}"%hexn)
    st.goto('file:///home/claude/w/b/nav/a2.html#s0');st.wait_for_timeout(900)
    print('1 locked->home:',st.evaluate('location.hash'),st.inner_text('#hl')[:70].replace('\n',' '),'| open links',st.locator('.sets a:not(.lk)').count(),'locked',st.locator('.sets a.lk').count())
    # 선생님이 1번째(0)와 3번째(2) 세트 열기: ctl 기록을 직접 저장(교사 화면과 같은 EGFS.write)
    st.evaluate("EGFS.write('VIA|어법뽀개기|ctl',{'open.g2':{v:{o:[0,2]},t:Date.now()}})");st.wait_for_timeout(500)
    st.evaluate("document.dispatchEvent(new Event('visibilitychange'))");st.wait_for_timeout(800)
    print('2 view after open:',st.evaluate('document.getElementById("setv").style.display'));st.evaluate("location.hash='#'");st.wait_for_timeout(300);print('2 after open: open',st.locator('.sets a:not(.lk)').count(),'| first set link text',st.locator('.sets a:not(.lk)').first.inner_text().replace('\n',' '))
    st.evaluate("location.hash='#s1'");st.wait_for_timeout(300);print('3 closed set #s1 ->',st.evaluate('location.hash'),'view setv shown:',st.evaluate('document.getElementById("setv").style.display'))
    st.evaluate("location.hash='#s0'");st.wait_for_timeout(300);print('4 open set #s0 setv:',st.evaluate('document.getElementById("setv").style.display'),st.inner_text('#setv .sv h2'))
    st.evaluate("EGFS.write('VIA|어법뽀개기|ctl',{'open.g2':{v:{o:[2]},t:Date.now()+5}})");st.wait_for_timeout(300);st.evaluate("document.dispatchEvent(new Event('visibilitychange'))");st.wait_for_timeout(800)
    print('5 teacher closed #s0 while viewing ->',st.evaluate('location.hash'),'home shown:',st.evaluate('document.getElementById("home").style.display'))
    st2=c.new_page();st2.route('**/*',handler);st2.add_init_script("window.__egUser={email:'n%s@vita.local'}"%hexn);st2.goto('file:///home/claude/w/b/nav/a1.html');st2.wait_for_timeout(800)
    print('6 grade1 unaffected: open',st2.locator('.sets a:not(.lk)').count())
    print('errors',errs)
