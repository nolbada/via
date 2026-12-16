from playwright.sync_api import sync_playwright
import json,sys
f=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.route('**/firestore.googleapis.com/**',lambda r:r.abort());pg.route('**/gstatic.com/**',lambda r:r.abort())
    pg.goto('file://'+f+'?open=all');pg.wait_for_timeout(500)
    print('pages',pg.locator('.pg button').count(),'locked',pg.locator('.pg button.lk').count())
    pg.goto('file://'+f);pg.wait_for_timeout(400);print('no-open locked',pg.locator('.pg button.lk').count(),pg.inner_text('.sub'))
    pg.goto('file://'+f+'?open=all');pg.wait_for_timeout(300)
    pg.locator('[data-p="0"]').click();print('list items',pg.locator('.li').count())
    for i in range(pg.locator(".li").count()):
        pg.locator('.li').nth(i).click() if i==0 else None
        pg.locator('.opt').nth(0 if i%2==0 else 1).click()
        pg.locator('.rsb').nth(0).click()
        assert pg.locator('.c').count()>=2 and pg.locator('.tr').count()==1
        pg.locator('#nx').click()
    print('summary:',pg.inner_text('.sum')[:200].replace('\n',' | '))
    wrong=pg.locator('#rt').count();print('retry btn',wrong)
    if wrong:
        pg.locator('#rt').click();pg.locator('.opt').nth(0).click();print('retry item has end btn',pg.locator('.golist').first.inner_text())
        pg.locator('.golist').first.click();print('after end:',pg.inner_text('.top').replace('\n',' '))
        pg.locator('#np').click() if pg.locator('#np').count() else None
    pg.reload();pg.wait_for_timeout(300);pg.locator('[data-p="0"]').click();print('persist statuses',pg.locator('.li .st').all_inner_texts())
    pg.locator('[data-p]').count()
    print('errors',errs)
