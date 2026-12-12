#!/usr/bin/env python3
"""Verify the deployed public website, separately from local browser tests."""
import concurrent.futures
import re
import time
import urllib.error
import urllib.parse
import urllib.request
BASE="https://jmsdesign.de"
LANGS={"de":"de-DE","en":"en-GB","es":"es-ES","fr":"fr-FR","it":"it-IT","pt":"pt-PT","ja":"ja-JP","zh":"zh-CN","nl":"nl-NL","ar":"ar-SA","ko":"ko-KR","hi":"hi-IN"}
PAGES=("","contact","cases/audi","cases/qvest","cases/cap-anamur","cases/mini","cases/lanxess","cases/metro")
UA="Mozilla/5.0 (compatible; JMSDesignReleaseCheck/1.0; +https://jmsdesign.de/)"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
def check_page(lang,path):
    url=f"{BASE}/{lang}/{path}"
    request=urllib.request.Request(url,headers={"User-Agent":UA,"Accept-Language":LANGS[lang],"Cache-Control":"no-cache"})
    with urllib.request.urlopen(request,timeout=15) as response:
        body=response.read().decode("utf-8","replace")
        match=re.search(r'<html\b[^>]*\blang=["\']([^"\']+)',body,re.I)
        assert response.status==200 and match and match.group(1).lower()==lang,(url,response.status,match.group(1) if match else None)
        assert urllib.parse.urlsplit(response.geturl()).path.rstrip("/")==urllib.parse.urlsplit(url).path.rstrip("/"),(url,response.geturl())
        if path=="" and lang not in ("de","en"):
            assert "i18n.css" in body and "jmsdesign.de" in body,(url,"outdated homepage")
        print("Live page:",url,flush=True)
def redirect(accept,expected,cookie=""):
    query="__language_check="+str(time.time_ns())
    req=urllib.request.Request(BASE+"/?"+query,headers={"User-Agent":UA,"Accept-Language":accept,"Cookie":cookie,"Cache-Control":"no-cache"})
    try:
        response=urllib.request.build_opener(NoRedirect()).open(req,timeout=15)
    except urllib.error.HTTPError as error:
        response=error
    with response:
        status=response.code;location=response.headers.get("Location","")
        target=urllib.parse.urlsplit(urllib.parse.urljoin(BASE,location))
        assert status==302 and target.path==f"/{expected}/" and target.query==query,(accept,cookie,status,location)
        assert "no-store" in response.headers.get("Cache-Control",""),(accept,"cache control")
        print("Live redirect:",accept,"=>",location,flush=True)
def attempt():
    for lang in LANGS: check_page(lang,"")
    for lang,accept in LANGS.items():redirect(accept,lang)
    redirect("ru-RU","en");redirect("ja-JP","de","jms_lang=de")
def main():
    deadline=time.monotonic()+240
    while True:
        try:attempt();break
        except Exception as e:
            print("Deployment not verified:",repr(e),flush=True)
            if time.monotonic()>=deadline:raise
            time.sleep(20)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        jobs=[pool.submit(check_page,l,p) for l in LANGS for p in PAGES if p]
        for j in concurrent.futures.as_completed(jobs):j.result()
    print("All 96 live pages and automatic redirects verified.")
if __name__=="__main__":main()
