from pathlib import Path
import http.server, threading, re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT),**kwargs)
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={"width":390,"height":844},reduced_motion="no-preference")
    page.goto(f"http://127.0.0.1:{server.server_port}/ko/",wait_until="load")
    page.wait_for_selector("#approach-title.approach-ready",state="attached")
    letters=page.locator("#approach-title .approach-flap").all_text_contents()
    assert letters and all(re.fullmatch(r"[\uAC00-\uD7A3]",x) for x in letters),letters
    assert page.locator(".hero-motion-phrase").inner_text()=="변화하는"
    page.locator("#approach-title").scroll_into_view_if_needed()
    page.wait_for_selector("#approach-title.approach-answered",state="attached",timeout=10000)
    print("Hangul split-flap and localized hero motion passed.")
    browser.close()
server.shutdown()
