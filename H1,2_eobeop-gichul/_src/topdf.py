import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('file://'+sys.argv[1]);pg.wait_for_timeout(500);pg.pdf(path=sys.argv[2],format='A4',print_background=True,prefer_css_page_size=True);b.close()
