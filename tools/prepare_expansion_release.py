#!/usr/bin/env python3
"""Prepare the approved four-language release without altering visible copy or images."""
from pathlib import Path
import json,re,shutil
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]
LANGS=("de","en","es","fr","it","pt","ja","zh","nl","ar","ko","hi")
NEW=("nl","ar","ko","hi")
CASES=("audi","qvest","cap-anamur","mini","lanxess","metro")
PAGES=("index.html","contact.html",*(f"cases/{p}.html" for p in CASES))
BASE="https://jmsdesign.de"
def read(path):return (ROOT/path).read_text(encoding="utf-8")
def write(path,s):(ROOT/path).write_text(s,encoding="utf-8")
def replace(path,old,new):
    s=read(path);assert old in s,(path,old);write(path,s.replace(old,new))
def route(lang,page):
    return BASE+"/"+lang+"/"+("" if page=="index.html" else page.removesuffix(".html"))
def alternates(page):
    return [(lang,route(lang,page)) for lang in LANGS]+[("x-default",route("en",page))]
def update_pages():
    pattern=r'<link\b(?=[^>]*\brel=["\']alternate["\'])(?=[^>]*\bhreflang=)[^>]*>'
    for lang in LANGS:
        for page in PAGES:
            path=f"{lang}/{page}";original=read(path)
            links="\n".join(f'<link rel="alternate" hreflang="{c}" href="{h}">' for c,h in alternates(page))
            matches=list(re.finditer(pattern,original));assert matches,path
            s=re.sub(pattern,lambda m:links if m.start()==matches[0].start() else "",original)
            s=re.sub(r'(/styles\.css\?v=)[^"\s]+',r'\g<1>261212-multilingual-02',s)
            a,b=(BeautifulSoup(x,"html.parser") for x in (original,s))
            assert a.body.get_text(" ",strip=True)==b.body.get_text(" ",strip=True),path
            assert [x.get("src") for x in a.select("img")]==[x.get("src") for x in b.select("img")],path
            assert not b.select_one('meta[name="robots"][content*="noindex"]'),path
            write(path,s)
        if lang in ("de","en"):
            for page in ("legal.html","privacy.html"):
                path=f"{lang}/{page}"
                write(path,re.sub(r'(/styles\.css\?v=)[^"\s]+',r'\g<1>261212-multilingual-02',read(path)))
def sitemap():
    ns="http://www.sitemaps.org/schemas/sitemap/0.9";xhtml="http://www.w3.org/1999/xhtml"
    ET.register_namespace("",ns);ET.register_namespace("xhtml",xhtml)
    root=ET.Element("{"+ns+"}urlset")
    for page in PAGES:
        for lang in LANGS:
            node=ET.SubElement(root,"{"+ns+"}url")
            ET.SubElement(node,"{"+ns+"}loc").text=route(lang,page)
            for code,href in alternates(page):ET.SubElement(node,"{"+xhtml+"}link",{"rel":"alternate","hreflang":code,"href":href})
    ET.indent(root,space="  ")
    ET.ElementTree(root).write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
def main():
    update_pages();sitemap()
    old='["es","fr","it","pt","ja","zh"]'
    new='["es","fr","it","pt","ja","zh","nl","ar","ko","hi"]'
    for p in ("functions/index.js","index.html"):replace(p,old,new)
    write("i18n-ready.json",json.dumps({"languages":["en","de",*LANGS[2:]]})+"\n")
    replace("tools/test_language_routing.mjs","['en','de','es','fr','it','pt','ja','zh']","['en','de','es','fr','it','pt','ja','zh','nl','ar','ko','hi']")
    replace("tools/test_language_routing.mjs","['ko-KR,en;q=0.8','','en'],['ko-KR,fr;q=0.8','','fr'],","['ko-KR,en;q=0.8','','ko'],['nl-NL','','nl'],['ar-SA','','ar'],['hi-IN','','hi'],['ru-RU,fr;q=0.8','','fr'],['ru-RU','','en'],['ar-SA','jms_lang=en','en'],")
    replace("tools/verify_localized_pages.py",'LANGS=("de","en","es","fr","it","pt","ja","zh")','LANGS=("de","en","es","fr","it","pt","ja","zh","nl","ar","ko","hi")')
    replace("tools/verify_localized_pages.py","All 64 portfolio pages","All 96 portfolio pages")
    replace("tools/test_localized_browser.py",'LANGS=("es","fr","it","pt","ja","zh")','LANGS=("es","fr","it","pt","ja","zh","nl","ar","ko","hi")')
    replace("tools/check_live_languages.py",'"zh":"zh-CN"}','"zh":"zh-CN","nl":"nl-NL","ar":"ar-SA","ko":"ko-KR","hi":"hi-IN"}')
    replace("tools/check_live_languages.py",'redirect("ko-KR","en");','redirect("ru-RU","en");')
    replace("tools/check_live_languages.py","All 64 live pages","All 96 live pages")
    replace("scripts/audit-site.mjs","['de','en'].flatMap(walk)","['de','en','es','fr','it','pt','ja','zh','nl','ar','ko','hi'].flatMap(walk)")
    for lang in NEW:
        shutil.rmtree(ROOT/f"preview-{lang}")
    print("Release prepared: 96 pages, reciprocal hreflang, 12 language routes, no preview copies.")
if __name__=="__main__":main()
