#!/usr/bin/env python3
"""Finalize reviewed portfolio translations without running machine translation."""
from pathlib import Path
import copy
import html
import json
import re
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit
from bs4 import BeautifulSoup, NavigableString

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT/"tools/editorial-locales.json").read_text(encoding="utf-8"))
LANGS = ("de","en","es","fr","it","pt","ja","zh")
CASES = ("audi","qvest","cap-anamur","mini","lanxess","metro")
PAGES = ("index.html","contact.html",*(f"cases/{p}.html" for p in CASES))
BASE = "https://jmsdesign.de"
BRANDS = ["AUDI","TELEKOM","BAYER","BMW","MINI","JOHNSON & JOHNSON","QVEST","LANXESS","METRO","MIELE PROFESSIONAL","WELLA","THYSSENKRUPP","COMMERZBANK","CAP ANAMUR"]
CLIENTS = ["Audi","QVEST","Cap Anamur","MINI","LANXESS","METRO / HORECA Select"]
AGENCIES = ["Palmer Hargreaves",None,None,"Interone BBDO","Liquid Campaign","Liquid Campaign"]
FIG_NAMES = ["AUDI","QVEST","CAP ANAMUR","MINI CLUBMAN","LANXESS","METRO / HORECA SELECT","Miele Professional","BMW","Bayer","Wella"]
ARCHIVE_CLIENTS = ["Toyota","SAP","PKR","Telekom / T-Systems","Johnson & Johnson"]
PROFILE_NAMES = ["Palmer Hargreaves","QVEST","Liquid Campaign (later Serviceplan Köln)","antwerpes (later DocCheck agency)","Interone / BBDO"]
LATER = {"es":"posteriormente","fr":"devenue ensuite","it":"in seguito","pt":"posteriormente","ja":"後の","zh":"后来的"}
HERO = {
    "es": ("Ideas, sistemas","e historias para","marcas en movimiento."),
    "fr": ("Idées, systèmes","et récits pour","des marques en mouvement."),
    "it": ("Idee, sistemi","e storie per","marchi in movimento."),
    "pt": ("Ideias, sistemas","e histórias para","marcas em movimento."),
    "ja": ("アイデアとシステム","そしてストーリー","進化するブランドへ。"),
    "zh": ("创意、系统","与品牌故事","让品牌不断向前。"),
}
CJK_APPROACH = {
    "ja": (["課題が","複雑であるほど、"],["アイデアは","明快に。"]),
    "zh": (["挑战越","复杂，"],["创意就越","清晰。"]),
}
# Descriptive texts for images without captions, in the same order as the source.
EXTRA_ALT = {
 "es":{"audi":["Sistema visual OLED de Audi"],"qvest":[]},
 "fr":{"audi":["Système visuel OLED Audi"],"qvest":[]},
 "it":{"audi":["Sistema visivo OLED Audi"],"qvest":[]},
 "pt":{"audi":["Sistema visual OLED Audi"],"qvest":[]},
 "ja":{"audi":["AudiのOLEDビジュアルシステム"],"qvest":[]},
 "zh":{"audi":["Audi OLED视觉系统"],"qvest":[]},
}
def soup_file(path):
    return BeautifulSoup(path.read_text(encoding="utf-8"),"html.parser")
def settext(el,value):
    assert el is not None, f"Missing element for {value}"
    el.clear(); el.append(NavigableString(value))
def setmany(els,values):
    assert len(els)==len(values),(len(els),len(values),values)
    for el,v in zip(els,values): settext(el,v)
def tag(soup,name,cls=None,text=None):
    el=soup.new_tag(name)
    if cls: el["class"]=cls.split()
    if text is not None: el.string=text
    return el
def path_for(lang,page):
    return "/"+lang+"/"+("" if page=="index.html" else page.removesuffix(".html"))
def alternates(page):
    return [(lang,BASE+path_for(lang,page)) for lang in LANGS]+[("x-default",BASE+path_for("en",page))]
def meta(soup,title,desc):
    settext(soup.title,title)
    for m in soup.find_all("meta"):
        name=m.get("name") or m.get("property")
        if name in ("description","og:description","twitter:description"): m["content"]=desc
        if name in ("og:title","twitter:title"): m["content"]=title
        if name=="og:image:alt": m["content"]=title
def common_ui(soup,lang,page):
    u=DATA[lang]["ui"]
    for sel,labels,aria in [(".main-nav",u[:3],u[4]),(".mobile-menu-panel",u[:3],u[5])]:
        nav=soup.select_one(sel); nav["aria-label"]=aria; setmany(nav.select("a"),labels)
    for el in soup.select(".brand,.footer-brand"): el["aria-label"]=u[10]
    nav=soup.select_one(".language-switch");nav["aria-label"]=u[6]
    assert [a.get_text(strip=True) for a in nav.select("a")]==["EN","DE"]
    button=soup.select_one(".mobile-menu-toggle")
    button["aria-label"]=u[7];button["data-label-open"]=u[7];button["data-label-close"]=u[8]
    a=soup.select_one(".availability"); a["aria-label"]=u[11]
    dot=a.select_one(".availability-dot");dot.extract();a.clear();a.append(dot);a.append(u[11])
    footer=soup.select_one(".footer-nav");footer["aria-label"]=u[9]
    for a in footer.select("a"):
        href=a.get("href","")
        if href.endswith("/contact"): settext(a,u[2])
        elif href.endswith("/legal"): settext(a,u[12]);a["lang"]=lang
        elif href.endswith("/privacy"): settext(a,u[13]);a["lang"]=lang
    if not soup.select_one('link[href^="/i18n.css"]'):
        soup.head.append(soup.new_tag("link",rel="stylesheet",href="/i18n.css?v=261212-editorial-01"))
    for el in soup.select('script[src^="/script.js"],script[src^="/approach-motion.js"]'):
        el["src"]=el["src"].split("?")[0]+"?v=261212-i18n-01"
    for link in soup.select('link[rel="alternate"][hreflang]'): link.decompose()
    for code,href in alternates(page):
        soup.head.append(soup.new_tag("link",rel="alternate",hreflang=code,href=href))
def hero(soup,lang):
    h=soup.select_one(".hero-title");h.clear();seq=0
    for line,phrase in enumerate(HERO[lang]):
        if line: h.append(tag(soup,"br"))
        words=phrase.split(" ") if lang not in ("ja","zh") else [phrase]
        for j,word in enumerate(words):
            if j: h.append(" ")
            el=tag(soup,"span","hero-motion-word"+(" accent-word" if line==1 else ""))
            el["style"]=f"--sequence:{seq};--travel:{'.72em' if line==1 else '-.72em'};--overshoot:{'-.035em' if line==1 else '.035em'}"
            if line==2 and j==len(words)-1 and word.endswith((".","。")):
                el.append(word[:-1]);el.append(tag(soup,"span","hero-motion-dot",word[-1]))
            else: el.append(word)
            h.append(el);seq+=1
def cjk_approach(soup,lang):
    h=soup.select_one("#approach-title");h.clear()
    first,last=CJK_APPROACH[lang];h["aria-label"]="".join(first+last)
    for chunk in first:
        el=tag(soup,"span","approach-word approach-complex")
        el.append(tag(soup,"span","approach-final",chunk))
        layer=tag(soup,"span","approach-letter-layer");layer["aria-hidden"]="true";el.append(layer)
        h.append(el)
    for i,chunk in enumerate(last):
        el=tag(soup,"span","approach-word approach-clear"+(" approach-idea" if i==len(last)-1 else ""),chunk)
        h.append(el)
def home(soup,lang):
    data=DATA[lang];d=data["home"];u=data["ui"];meta(soup,d["title"],d["desc"])
    setmany(soup.select(".hero-kicker span"),["Jan Marko Schneider",d["kicker"]])
    hero(soup,lang)
    if lang in CJK_APPROACH: cjk_approach(soup,lang)
    hero_cta=soup.select_one(".hero-bottom .text-link")
    icon=hero_cta.select_one(".external-icon");icon.extract();hero_cta.clear();hero_cta.append(u[0]+" ");hero_cta.append(icon)
    setmany(soup.select(".experience-metrics li span"),d["metrics"])
    soup.select_one(".experience-strip")["aria-label"]=u[14]
    soup.select_one(".experience-brands")["aria-label"]=u[15]
    setmany(soup.select(".experience-brands li"),BRANDS)
    for i,case in enumerate(soup.select("article.case")):
        settext(case.select_one(".case-client"),FIG_NAMES[i] if i!=3 else "MINI")
        setmany(case.select(".case-meta span"),[f"{i+1:02d}",*d["meta"][i]])
        setmany(case.select(".case-tags span"),d["tags"][i])
        first=(d["proof"][0]+" · "+AGENCIES[i]) if AGENCIES[i] else d["proof"][2 if i==1 else 3]
        setmany(case.select(".case-proof span"),[first,d["proof"][1]+" · "+CLIENTS[i]])
        link=case.select_one(".case-link");icon=link.find("span");icon.extract();link.clear();link.append(u[3]+" ");link.append(icon)
        link=case.select_one(".case-visual-link");link["aria-label"]=FIG_NAMES[i]+" — "+d["fig"][i]+" — "+u[3]
    figures=soup.select("figcaption");assert len(figures)==10
    for i,f in enumerate(figures):
        settext(f.find("span") if i<6 else f.find("strong"),FIG_NAMES[i])
        settext(f.find_all("span")[-1],d["fig"][i])
    setmany(soup.select(".experience-tile__top > span:first-child"),d["archive"])
    setmany(soup.select(".experience-tile__role"),d["roles"])
    for el,name in zip(soup.select(".experience-tile__client"),ARCHIVE_CLIENTS):
        accent=el.select_one(".experience-tile__accent");accent.extract();el.clear();el.append(name);el.append(accent)
    names=[s.replace("later",LATER[lang]) if "later" in s else s for s in PROFILE_NAMES]
    setmany(soup.select(".profile-aside li span"),names)
    setmany(soup.select(".profile-aside li em"),d["profile"])
    setmany(soup.select(".contact-kicker span"),d["contact"][:2])
    cta=soup.select_one(".contact-page-link");icon=cta.select_one(".external-icon");icon.extract();cta.clear();cta.append(d["contact"][2]+" ");cta.append(icon)
    settext(soup.select_one(".contact-links a"),u[18])
    mail=soup.select_one(".contact-mail");icon=mail.select_one(".external-icon");icon.extract();mail.clear();mail.append("schneider@");mail.append(tag(soup,"br"));mail.append("jmsdesign.de ");mail.append(icon)
    imgs=soup.select("main img")
    assert len(imgs)==len(d["alt"]),(lang,len(imgs),len(d["alt"]))
    for img,value in zip(imgs,d["alt"]): img["alt"]=value
def contact(soup,lang):
    d=DATA[lang]["contact"];u=DATA[lang]["ui"];h=DATA[lang]["home"]
    title=u[2]+" — JMS · Jan Marko Schneider"
    meta(soup,title,d["intro"])
    setmany(soup.select(".info-kicker span"),[u[2],d["location"]])
    head=soup.select_one(".info-title");head.clear();head.append("" if lang in ("es","fr","it") else d["title"][0]);head.append(tag(soup,"span","accent","".join(d["title"]) if lang in ("es","fr","it") else d["title"][1]))
    settext(soup.select_one(".info-intro"),d["intro"])
    setmany(soup.select(".info-card .info-label"),d["labels"])
    setmany(soup.select(".info-card h2"),d["heads"])
    address=soup.select_one("address");address.clear()
    for i,part in enumerate(["Jan Marko Schneider","Siemensstraße 18","50825 Köln",d["country"]]):
        if i: address.append(tag(soup,"br"))
        address.append(part)
    settext(soup.select_one('.info-card a[href*="linkedin.com"] span:not(.external-icon)'),d["view"])
def case_page(soup,lang,page,source):
    idx=CASES.index(Path(page).stem);u=DATA[lang]["ui"]
    settext(soup.select_one(".project-back"),u[17])
    settext(soup.select_one(".project-title-wrap .eyebrow"),source.select_one(".project-title-wrap .eyebrow").get_text(strip=True))
    next_span=soup.select_one(".project-next a span");source_next=source.select_one(".project-next a span")
    settext(next_span,source_next.get_text(strip=True))
    for el in soup.select("[aria-label]"):
        if "case-results" in el.get("class",[]): el["aria-label"]=u[16]
    # The leading image is distinct from the captioned gallery. Gallery captions have
    # already been reviewed; use them as meaningful image descriptions as well.
    feature=soup.select_one(".project-feature img")
    if feature: feature["alt"]=DATA[lang]["caseAlt"][idx]
    for fig in soup.select("main figure"):
        cap=fig.find("figcaption");img=fig.find("img")
        if cap and img: img["alt"]=CLIENTS[idx]+" — "+cap.get_text(" ",strip=True)
    # Restore the original attribution name in the linked photo credit.
    credit=soup.select_one(".media-credit a")
    if credit: settext(credit,"Audi Media Center")
def make_preview(soup,lang):
    p=copy.deepcopy(soup)
    p.head.insert(0,p.new_tag("meta",attrs={"name":"robots","content":"noindex,nofollow"}))
    for link in p.select('link[href^="/i18n.css"]'):
        style=p.new_tag("style");style.string=(ROOT/"i18n.css").read_text(encoding="utf-8");link.replace_with(style)
    for script in p.select('script[src^="/approach-motion.js"]'):
        inline=p.new_tag("script");inline.string=(ROOT/"approach-motion.js").read_text(encoding="utf-8");script.replace_with(inline)
    for el in p.find_all(True):
        for attr in ("href","src","poster"):
            val=el.get(attr)
            if isinstance(val,str) and val.startswith("/") and not val.startswith("//"):
                if attr=="href" and val.startswith("/"+lang+"/") and ("/cases/" in val or val.endswith("/contact")):
                    val="/en/"+val.split("/",2)[2]
                el[attr]=BASE+val
        for attr in ("srcset","data-srcset"):
            if isinstance(el.get(attr),str):
                el[attr]=re.sub(r"(^|,\s*)/(?!/)",lambda m:m.group(1)+BASE+"/",el[attr])
    (ROOT/f"preview-{lang}.html").write_text(str(p),encoding="utf-8")
def update_original_hreflang():
    for lang in ("de","en"):
        for page in PAGES:
            path=ROOT/lang/page;content=path.read_text(encoding="utf-8")
            links="\n  ".join(f'<link rel="alternate" hreflang="{c}" href="{h}">' for c,h in alternates(page))
            pattern=r'<link\b(?=[^>]*\brel="alternate")(?=[^>]*\bhreflang=")[^>]*>'
            found=list(re.finditer(pattern,content))
            assert found,(lang,page)
            start=found[0].start()
            content=re.sub(pattern,"",content)
            content=content[:start]+links+content[start:]
            content=re.sub(r'(/script\.js|/approach-motion\.js)\?v=[^"\s]+',r'\1?v=261212-i18n-01',content)
            path.write_text(content,encoding="utf-8")
        for page in ("legal.html","privacy.html"):
            path=ROOT/lang/page
            if path.exists():
                content=path.read_text(encoding="utf-8")
                content=re.sub(r'(/script\.js)\?v=[^"\s]+',r'\1?v=261212-i18n-01',content)
                path.write_text(content,encoding="utf-8")
def sitemap():
    ns="http://www.sitemaps.org/schemas/sitemap/0.9";xhtml="http://www.w3.org/1999/xhtml"
    ET.register_namespace("",ns);ET.register_namespace("xhtml",xhtml)
    root=ET.Element("{"+ns+"}urlset")
    for page in PAGES:
        for lang in LANGS:
            node=ET.SubElement(root,"{"+ns+"}url")
            ET.SubElement(node,"{"+ns+"}loc").text=BASE+path_for(lang,page)
            for code,href in alternates(page): ET.SubElement(node,"{"+xhtml+"}link",{"rel":"alternate","hreflang":code,"href":href})
    ET.indent(root,space="  ")
    ET.ElementTree(root).write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
def main():
    for lang in DATA:
        for page in PAGES:
            path=ROOT/lang/page;soup=soup_file(path);source=soup_file(ROOT/"en"/page)
            assert soup.html["lang"]==lang
            common_ui(soup,lang,page)
            if page=="index.html": home(soup,lang)
            elif page=="contact.html": contact(soup,lang)
            else: case_page(soup,lang,page,source)
            path.write_text(str(soup),encoding="utf-8")
            if page=="index.html": make_preview(soup,lang)
            print("Editorial UI:",lang,page,flush=True)
    update_original_hreflang();sitemap()
if __name__=="__main__":main()
