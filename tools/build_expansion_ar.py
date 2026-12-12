#!/usr/bin/env python3
"""Build a reviewed Arabic preview without modifying any live language or routing."""
from pathlib import Path
import copy, json, re
from bs4 import BeautifulSoup
import apply_editorial_ui as ui
ROOT=Path(__file__).resolve().parents[1]
LANG="ar"
D=json.loads((ROOT/"tools/expansion-ar.json").read_text())
CASES=json.loads((ROOT/"tools/expansion-ar-cases.json").read_text())
H=json.loads((ROOT/"tools/expansion-headlines.json").read_text())[LANG]
ui.DATA[LANG]=D
ui.HERO[LANG]=H["hero"]
ui.LATER[LANG]="لاحقًا"
ui.LANGS=(*ui.LANGS,LANG)
def sethtml(el,content):
    el.clear()
    fragment=BeautifulSoup(content,"html.parser")
    for child in list(fragment.contents): el.append(child)
def many(els,values):
    assert len(els)==len(values),(len(els),len(values))
    for el,v in zip(els,values):
        if v is not None:sethtml(el,v)
def clone(page):
    s=ui.soup_file(ROOT/"es"/page)
    s.html["lang"]=LANG
    s.html["dir"]="rtl"
    for el in s.find_all(True):
        for attr in ("href","content"):
            val=el.get(attr)
            if isinstance(val,str):el[attr]=val.replace("/es/","/ar/")
    for m in s.select('meta[property="og:locale"]'):m["content"]="ar"
    for el in s.select('a[href^="mailto:"], a[href^="tel:"], address'): el["dir"]="ltr"
    for sc in s.select('script[type="application/ld+json"]'):
        sc.string=sc.string.replace("/es/","/ar/").replace('"inLanguage": "es"','"inLanguage": "ar"')
    for el in s.select("[aria-current]"):del el["aria-current"]
    ui.common_ui(s,LANG,page)
    s.head.append(s.new_tag("link",rel="stylesheet",href="/expansion.css?v=1"))
    return s
def home(s):
    many(s.select("p"),D["p"])
    hs=[e for e in s.select("h2,h3") if e.get("id") not in ("archive-title","approach-title")]
    assert len(hs)==len(D["head"])
    for el,content in zip(hs,D["head"]):
        accent=el.select_one(".index-accent")
        if accent:
            parts=content.split("|");assert len(parts) in (2,3)
            accent.extract();el.clear();el.append(parts[0]);accent.string=parts[1];el.append(accent)
            if len(parts)==3:el.append(parts[2])
        else:ui.settext(el,content)
    ui.setmany(s.select(".experience-tile__headline"),D["tiles"])
    ui.home(s,LANG)
    archive=s.select_one("#archive-title");archive.clear()
    for i,word in enumerate("ما وراء المرئي.".split()):
        if i:archive.append(" ")
        e=ui.tag(s,"span","archive-motion-word",word)
        e["style"]=f"--archive-travel:.22em;--archive-overshoot:-.02em;--archive-delay:{i*.14:.2f}s"
        archive.append(e)
    a=s.select_one("#approach-title");a.clear();a["aria-label"]=" ".join(H["approach"])
    for i,line in enumerate(H["approach"]):
        for j,word in enumerate(line.split()):
            if i or j:a.append(" ")
            if not i:
                e=ui.tag(s,"span","approach-word approach-complex")
                e.append(ui.tag(s,"span","approach-final",word))
                layer=ui.tag(s,"span","approach-letter-layer");layer["aria-hidden"]="true";e.append(layer)
            else:e=ui.tag(s,"span","approach-word approach-clear"+(" approach-idea" if j==len(line.split())-1 else ""),word)
            a.append(e)
    for el in s.select(".case-mini-preview h3, .case-copy h3"):
        if el.get_text(strip=True).startswith("The"): el["dir"]="ltr"
    for el in s.select(".contact-mail"):
        el["dir"]="ltr"
    for el in s.select('script[src^="/approach-motion.js"]'):
        el["src"]="/expansion-word-motion.js?v=1"
    # Highlight the translated motion phrase via the established word animation.
    for e in s.select(".hero-motion-word"):
        if e.get_text(strip=True) in ("تواكب","التغيير."):
            e["class"].append("hero-motion-phrase")
def case(s,page):
    name=Path(page).stem;d=CASES[name]
    many(s.select("p"),d["p"])
    many(s.select("h1,h2,h3"),d["h"])
    ui.setmany(s.select("dt,dd"),d["meta"])
    ui.setmany(s.select("figcaption"),d["caps"])
    tags=s.select_one(".capability-tags")
    ui.setmany(tags.select("span"),d["tags"])
    ui.settext(s.select_one(".project-topline span"),d["n"]+" / "+d["brand"])
    ui.meta(s,d["brand"]+" — JMS أعمال مختارة",d["p"][1])
    source=ui.soup_file(ROOT/"en"/page)
    ui.case_page(s,LANG,page,source)
    credit=s.select_one(".media-credit")
    if credit:
        link=credit.find("a");link.extract();credit.clear();credit.append("صورة الفعالية: AUDI AG · A241851 · ");credit.append(link)
def preview(s,page):
    p=copy.deepcopy(s)
    p.head.insert(0,p.new_tag("meta",attrs={"name":"robots","content":"noindex,nofollow"}))
    for link in p.select('link[href^="/expansion.css"]'):
        style=p.new_tag("style");style.string=(ROOT/"expansion.css").read_text();link.replace_with(style)
    for sc in p.select('script[src^="/expansion-word-motion.js"]'):
        inline=p.new_tag("script");inline.string=(ROOT/"expansion-word-motion.js").read_text();sc.replace_with(inline)
    for el in p.find_all(True):
        for attr in ("href","src","poster"):
            val=el.get(attr)
            if not isinstance(val,str) or not val.startswith("/") or val.startswith("//"):continue
            if attr=="href" and val.startswith("/ar/"):
                local=val[4:]; path,sep,frag=local.partition("#")
                target=(path+".html") if path else "index.html"
                prefix="../" if page.startswith("cases/") else ""
                el[attr]=prefix+target+(sep+frag if sep else "")
            else:el[attr]=ui.BASE+val
        for attr in ("srcset","data-srcset"):
            if isinstance(el.get(attr),str):el[attr]=re.sub(r"(^|,\s*)/(?!/)",lambda m:m.group(1)+ui.BASE+"/",el[attr])
    # Canonical remains the planned production URL, but noindex protects the preview.
    target=ROOT/"preview-ar"/page;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(str(p),encoding="utf-8")
def main():
    for page in ui.PAGES:
        s=clone(page)
        if page=="index.html":home(s)
        elif page=="contact.html":ui.contact(s,LANG)
        else:case(s,page)
        source=ui.soup_file(ROOT/"es"/page)
        assert [x.get("src") for x in s.select("img")]==[x.get("src") for x in source.select("img")]
        assert [x.get("srcset") for x in s.select("source")]==[x.get("srcset") for x in source.select("source")]
        assert s.html["lang"]==LANG
        assert [a.get_text(strip=True) for a in s.select(".language-switch a")]==["EN","DE"]
        assert not any("/es/" in a.get("href","") for a in s.select("body a[href]"))
        target=ROOT/LANG/page;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(str(s),encoding="utf-8")
        preview(s,page)
        print("Arabic page checked:",page,flush=True)
if __name__=="__main__":main()
