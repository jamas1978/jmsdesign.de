#!/usr/bin/env python3
"""Check all localized portfolio pages and unchanged original visible text."""
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit,unquote
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
LANGS=("de","en","es","fr","it","pt","ja","zh","nl","ar","ko","hi")
CASES=("audi","qvest","cap-anamur","mini","lanxess","metro")
PAGES=("index.html","contact.html",*(f"cases/{p}.html" for p in CASES))
BASE="https://jmsdesign.de"
def soup(path):return BeautifulSoup(path.read_text(encoding="utf-8"),"html.parser")
def route(lang,page):return "/"+lang+"/"+("" if page=="index.html" else page.removesuffix(".html"))
def exists(url):
    x=urlsplit(url)
    if x.scheme or x.netloc or not x.path.startswith("/"):return True
    p=ROOT/unquote(x.path.lstrip("/"))
    return p.is_file() or (p/"index.html").is_file() or Path(str(p)+".html").is_file()
def check():
    errors=[]
    for lang in LANGS:
        for page in PAGES:
            path=ROOT/lang/page; s=soup(path)
            key=f"{lang}/{page}"
            def require(cond,msg):
                if not cond: errors.append(key+": "+msg)
            require(s.html.get("lang")==lang,"html lang")
            require([a.get_text(strip=True) for a in s.select(".language-switch a")]==(["DE","EN"] if lang=="de" and [a.get_text(strip=True) for a in s.select(".language-switch a")]==["DE","EN"] else ["EN","DE"]),"language navigation")
            canonical=s.select_one('link[rel="canonical"]')
            require(canonical and canonical.get("href")==BASE+route(lang,page),"canonical")
            actual={a.get("hreflang"):a.get("href") for a in s.select('link[rel="alternate"][hreflang]')}
            expected={l:BASE+route(l,page) for l in LANGS};expected["x-default"]=BASE+route("en",page)
            require(actual==expected,"hreflang")
            for el in s.select("[href],[src],[srcset]"):
                for attr in ("href","src"):
                    if el.has_attr(attr):require(exists(el[attr]),"missing "+el[attr])
                if el.has_attr("srcset"):
                    for candidate in el["srcset"].split(","):
                        url=candidate.strip().split()[0]
                        require(exists(url),"missing "+url)
            if lang not in ("de","en"):
                original=soup(ROOT/"en"/page)
                require([i.get("src") for i in s.select("img")]==[i.get("src") for i in original.select("img")],"image sources changed")
                require([i.get("srcset") for i in s.select("source")]==[i.get("srcset") for i in original.select("source")],"responsive image sources changed")
                require(all(i.get("alt") is not None for i in s.select("img")),"missing alt attribute")
                require(not any(x in s.get_text() for x in ("# speranza","専門の美食","专业胃学","洪都拉斯","ジェムスデザイン")),"known translation defect")
                if page=="index.html":
                    require(s.select_one(".contact-mail").get_text("",strip=True)=="schneider@jmsdesign.de","contact address")
                    require([a["href"] for a in s.select(".case-link")]==[f"/{lang}/cases/{p}" for p in CASES],"localized case links")
                    require(len(s.select(".experience-brands li"))==14,"brand list")
                if page=="contact.html":
                    require(s.select_one("address").get_text("|",strip=True).startswith("Jan Marko Schneider|Siemensstraße 18|50825 Köln|"),"postal address")
                    require(s.select_one('a[href^="mailto:"]')["href"]=="mailto:schneider@jmsdesign.de","email")
                    require(s.select_one('a[href^="tel:"]')["href"]=="tel:+491788991100","phone")
            else:
                before=subprocess.check_output(["git","show",f"HEAD:{lang}/{page}"],cwd=ROOT,text=True)
                b=BeautifulSoup(before,"html.parser")
                require(s.body.get_text(" ",strip=True)==b.body.get_text(" ",strip=True),"existing visible content changed")
            print("Checked",key)
    if errors: raise SystemExit("\n".join(errors))
    print("All 96 portfolio pages passed static checks.")
if __name__=="__main__":check()
