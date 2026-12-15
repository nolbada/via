import json
from playwright.sync_api import sync_playwright
store={}
def fs(route,req):
    u=req.url
    if 'firestore.googleapis.com' in u:
        if '/documents/ros' in u and req.method=='GET': return route.fulfill(status=200,content_type='application/json',body='{}')
        b=json.loads(req.post_data or '{}')
        if u.endswith(':batchGet'): return route.fulfill(status=200,content_type='application/json',body=json.dumps([{'found':{'name':d,'fields':store[d][1],'updateTime':store[d][0]}} if d in store else {'missing':d} for d in b['documents']]))
        if u.endswith(':commit'):
            for w in b['writes']: store[w['update']['name']]=('2026-12-15T00:00:%02d.000Z'%(len(json.dumps(w))%50),w['update']['fields'])
            return route.fulfill(status=200,content_type='application/json',body='{}')
    if 'gstatic.com/firebasejs' in u:
        if 'firebase-app' in u: js='export function initializeApp(){return {}} export function getApps(){return [{}]} export function getApp(){return {}}'
        else: js='export function getAuth(){return {}} export class GoogleAuthProvider{setCustomParameters(){}} export function signInWithPopup(){} export function signInWithRedirect(){} export function signOut(){} export function onAuthStateChanged(a,cb){cb({email:"nolbada727@gmail.com",emailVerified:true,getIdToken:async()=>"x"})}'
        return route.fulfill(status=200,content_type='application/javascript',body=js)
    route.continue_()
with sync_playwright() as p:
    br=p.chromium.launch();pg=br.new_page(viewport={'width':420,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/*',fs)
    pg.goto('file:///home/claude/w/b/t/index.html');pg.wait_for_timeout(1200)
    print('buttons',pg.locator('[data-ck]').count(),'tab text',pg.locator('[data-cg]').first.inner_text())
    pg.locator('[data-ck="1"]').click();pg.wait_for_timeout(500);pg.locator('[data-ck="3"]').click();pg.wait_for_timeout(500)
    print(pg.inner_text('#cm'),'|',pg.locator('[data-cg]').first.inner_text())
    print('stored',pg.evaluate("EGFS.read('VIA|어법뽀개기|ctl')"))
    pg.locator('[data-cg="2"]').click();pg.locator('[data-call="1"]').click();pg.wait_for_timeout(500)
    print(pg.locator('[data-cg]').nth(1).inner_text(),pg.evaluate("EGFS.read('VIA|어법뽀개기|ctl')"))
    pg.locator('[data-call="0"]').click();pg.wait_for_timeout(500);print(pg.locator('[data-cg]').nth(1).inner_text())
    pg.screenshot(path='/tmp/teach.png');print('errors',errs)
