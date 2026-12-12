#!/usr/bin/env python3
from pathlib import Path
import http.server
import threading
import re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
LANGS=("es","fr","it","pt","ja","zh","nl","ar","ko","hi")
CASES=("audi","qvest","cap-anamur","mini","lanxess","metro")
class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT),**kwargs)
    def translate_path(self,path):
        p=super().translate_path(path)
        if not Path(p).exists() and Path(p+".html").is_file(): return p+".html"
        return p
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
BASE=f"http://127.0.0.1:{server.server_port}"
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for lang in LANGS:
        for width,height in ((390,844),(1440,900)):
            page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
            failures=[]
            page.on("pageerror",lambda e:failures.append(str(e)))
            page.on("response",lambda r:failures.append(str(r.status)+" "+r.url) if r.url.startswith(BASE) and r.status>=400 else None)
            pages=("", "contact",*(f"cases/{p}" for p in CASES)) if width==390 else ("",)
            for path in pages:
                resp=page.goto(f"{BASE}/{lang}/{path}",wait_until="load")
                assert resp and resp.ok,(lang,path,resp.status if resp else None)
                page.evaluate("document.fonts.ready")
                assert page.locator("h1").count()==1,(lang,path)
                assert page.locator(".language-switch a").all_text_contents()==["EN","DE"],(lang,path)
                if width==390 and path=="":
                    button=page.locator(".mobile-menu-toggle")
                    button.click();assert button.get_attribute("aria-expanded")=="true"
                    button.click();assert button.get_attribute("aria-expanded")=="false"
                # Check individual non-breaking animated tokens and case-title text fragments.
                overflowing=page.evaluate("""() => [...document.querySelectorAll('.hero-title .hero-motion-word, #approach-title .approach-word, .project-title, .info-title')].filter(e => {const r=e.getBoundingClientRect();return r.width>0&&(r.left < -3 || r.right > innerWidth+3)}).map(e=>e.textContent)""")
                assert not overflowing,(lang,path,width,overflowing)
                print("Browser:",lang,path or "/",width,flush=True)
            assert not failures,(lang,width,failures)
            page.close()
    for lang in ("ja","zh"):
        page=browser.new_page(viewport={"width":390,"height":844},reduced_motion="no-preference")
        page.goto(f"{BASE}/{lang}/",wait_until="load")
        page.wait_for_selector("#approach-title.approach-ready",state="attached")
        letters=page.locator("#approach-title .approach-flap").all_text_contents()
        assert letters and not any(re.search("[A-Za-z]",v) for v in letters),(lang,letters)
        page.locator("#approach-title").scroll_into_view_if_needed()
        page.wait_for_selector("#approach-title.approach-answered",state="attached",timeout=10000)
        page.close()
        print("Native-script animation:",lang,flush=True)
    browser.close()
server.shutdown()
print("Browser smoke tests passed.")
