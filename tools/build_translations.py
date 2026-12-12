#!/usr/bin/env python3
"""Build static portfolio translations from English. Run in a preview branch first."""
from pathlib import Path
import json
import re
from functools import lru_cache
from bs4 import BeautifulSoup, NavigableString, Comment, Tag
from argostranslate import package, translate

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("es", "fr", "it", "pt", "ja", "zh")
PAGES = ("index.html", "contact.html", "cases/audi.html", "cases/qvest.html",
         "cases/cap-anamur.html", "cases/mini.html", "cases/lanxess.html", "cases/metro.html")
# Designed phrases, rather than translating individual animated words.
HERO = {
    "es": ("Ideas y sistemas", "e historias para", "marcas en movimiento."),
    "fr": ("Des idées, des systèmes", "et des récits pour", "des marques en mouvement."),
    "it": ("Idee, sistemi", "e storie per", "marchi in movimento."),
    "pt": ("Ideias, sistemas", "e histórias para", "marcas em movimento."),
    "ja": ("アイデアとシステム", "そしてストーリー", "進化するブランドへ。"),
    "zh": ("创意、系统", "与品牌故事", "让品牌不断向前。"),
}
APPROACH = {
    "es": ("Cuanto más complejo es el reto,", "más clara es la idea."),
    "fr": ("Plus le défi est complexe,", "plus l’idée est claire."),
    "it": ("Più complessa è la sfida,", "più chiara è l’idea."),
    "pt": ("Quanto mais complexo o desafio,", "mais clara a ideia."),
    "ja": ("課題が複雑であるほど、", "アイデアは明快に。"),
    "zh": ("挑战越复杂，", "创意就越清晰。"),
}
ARCHIVE = {"es":"Más allá de lo visible.", "fr":"Au-delà du visible.", "it":"Oltre il visibile.",
           "pt":"Além do visível.", "ja":"見えるものの、その先へ。", "zh":"超越所见。"}
UI = {
    "es": {"Work":"Proyectos","Profile":"Perfil","Contact":"Contacto","View full case":"Ver proyecto completo","Legal Notice":"Aviso legal","Privacy Policy":"Política de privacidad","Challenge":"Desafío","My role":"Mi función","Results":"Resultados"},
    "fr": {"Work":"Projets","Profile":"Profil","Contact":"Contact","View full case":"Voir le projet","Legal Notice":"Mentions légales","Privacy Policy":"Politique de confidentialité","Challenge":"Défi","My role":"Mon rôle","Results":"Résultats"},
    "it": {"Work":"Progetti","Profile":"Profilo","Contact":"Contatti","View full case":"Vedi il progetto","Legal Notice":"Note legali","Privacy Policy":"Informativa sulla privacy","Challenge":"Sfida","My role":"Il mio ruolo","Results":"Risultati"},
    "pt": {"Work":"Projetos","Profile":"Perfil","Contact":"Contacto","View full case":"Ver projeto completo","Legal Notice":"Aviso legal","Privacy Policy":"Política de privacidade","Challenge":"Desafio","My role":"O meu papel","Results":"Resultados"},
    "ja": {"More ways to get in touch":"その他のお問い合わせ方法","Interested in working together?":"一緒にお仕事をしませんか？","Let’s talk.":"お気軽にご相談ください。","Work":"実績","Profile":"プロフィール","Contact":"お問い合わせ","View full case":"プロジェクトを見る","Legal Notice":"法的情報","Privacy Policy":"プライバシーポリシー","Challenge":"課題","My role":"担当","Results":"成果"},
    "zh": {"Work":"作品","Profile":"个人简介","Contact":"联系","View full case":"查看完整案例","Legal Notice":"法律声明","Privacy Policy":"隐私政策","Challenge":"挑战","My role":"我的职责","Results":"成果"},
}
# Preserve actual brand names, contact details, numerals and source campaign artwork.
PROPER = {"JMS", "Jan Marko Schneider", "Audi", "AUDI", "QVEST", "Cap Anamur", "CAP ANAMUR",
          "MINI", "LANXESS", "METRO", "METRO / HORECA SELECT", "METRO / HORECA Select",
          "BMW", "SAP", "Toyota", "Bayer", "Wella", "Miele Professional", "LinkedIn",
          "Palmer Hargreaves", "Liquid Campaign", "Interone / BBDO", "Johnson & Johnson",
          "The Other MINI.", "The Chefs’ Choice", "EN", "DE"}
SKIP = {"script", "style", "code", "svg", "noscript", "pre"}
LOCALES = {"es":"es_ES","fr":"fr_FR","it":"it_IT","pt":"pt_PT","ja":"ja_JP","zh":"zh_CN"}
def words(s):
    return s.split() if " " in s else [s]

def tag(soup, name, cls=None, text=None):
    el=soup.new_tag(name)
    if cls: el["class"]=cls.split()
    if text is not None: el.string=text
    return el

def animated(soup, lang):
    hero=soup.select_one(".hero-title")
    if hero:
        hero.clear()
        seq=0
        for line, phrase in enumerate(HERO[lang]):
            if line: hero.append(tag(soup,"br"))
            for i, word in enumerate(words(phrase)):
                if i: hero.append(" ")
                el=tag(soup,"span","hero-motion-word"+(" accent-word" if line==1 else ""))
                el["style"]=f"--sequence:{seq};--travel:{'.72em' if line==1 else '-.72em'};--overshoot:{'-.035em' if line==1 else '.035em'}"
                if seq and line==2 and i==len(words(phrase))-1 and word.endswith("."):
                    el.append(word[:-1]); el.append(tag(soup,"span","hero-motion-dot","."))
                else: el.append(word)
                hero.append(el); seq+=1
    approach=soup.select_one("#approach-title")
    if approach:
        first,last=APPROACH[lang]; approach.clear(); approach["aria-label"]=first+" "+last
        for i, word in enumerate(words(first)):
            if i: approach.append(" ")
            el=tag(soup,"span","approach-word approach-complex")
            el.append(tag(soup,"span","approach-final",word))
            layer=tag(soup,"span","approach-letter-layer");layer["aria-hidden"]="true";el.append(layer)
            approach.append(el)
        approach.append(" ")
        for i, word in enumerate(words(last)):
            if i: approach.append(" ")
            approach.append(tag(soup,"span","approach-word approach-clear"+(" approach-idea" if i==len(words(last))-1 else ""),word))
    archive=soup.select_one("#archive-title")
    if archive:
        archive.clear()
        for i, word in enumerate(words(ARCHIVE[lang])):
            if i: archive.append(" ")
            el=tag(soup,"span","archive-motion-word",word)
            el["style"]=f"--archive-travel:.22em;--archive-overshoot:-.02em;--archive-delay:{i*.14:.2f}s"
            archive.append(el)

def url_for(page, lang):
    suffix="" if page=="index.html" else page.removesuffix(".html")
    return f"/{lang}/{suffix}"

def internal(href,lang):
    if not href.startswith("/en/"): return href
    tail=href[4:]
    # Legal texts stay in the original English and German versions.
    if tail.split("#")[0].split("?")[0].rstrip("/") in ("legal","privacy","legal.html","privacy.html"): return href
    return "/"+lang+"/"+tail

def build(lang, model):
    @lru_cache(maxsize=20000)
    def tr_core(s):
        if s in PROPER or not any(c.isalpha() for c in s) or "@" in s or s.startswith(("http://","https://")):
            return s
        if s in UI[lang]: return UI[lang][s]
        return model.translate(s).strip() or s
    def tr(s):
        core=s.strip()
        if not core: return s
        return s[:len(s)-len(s.lstrip())]+tr_core(core)+s[len(s.rstrip()):]
    for page in PAGES:
        source=ROOT/"en"/page
        soup=BeautifulSoup(source.read_text(encoding="utf-8"),"html.parser")
        soup.html["lang"]=lang
        for n in list(soup.find_all(string=True)):
            if isinstance(n,Comment) or not n.parent or any(p.name in SKIP for p in n.parents):
                continue
            if not (n.parent.name=="title" or n.find_parent("body")): continue
            if n.find_parent("a", href=re.compile(r"^(mailto:|tel:)")): continue
            if n.find_parent(class_="language-switch") or n.find_parent(class_="hero-title") or n.find_parent(id="approach-title") or n.find_parent(id="archive-title"): continue
            if str(n).strip(): n.replace_with(NavigableString(tr(str(n))))
        for el in soup.find_all(True):
            if el.name in SKIP: continue
            for attr in ("alt","aria-label","title","data-label-open","data-label-close"):
                if isinstance(el.get(attr),str) and el[attr].strip(): el[attr]=tr(el[attr])
            if el.name=="a" and el.has_attr("href") and not el.find_parent(class_="language-switch"):
                el["href"]=internal(el["href"],lang)
        for nav in soup.select(".language-switch"):
            for a in nav.select("a"): a.attrs.pop("aria-current",None)
        for m in soup.find_all("meta"):
            name=m.get("name") or m.get("property")
            if name in ("description","og:title","og:description","og:image:alt","twitter:title","twitter:description") and m.get("content"): m["content"]=tr(m["content"])
            if name=="og:url": m["content"]="https://jmsdesign.de"+url_for(page,lang)
            if name=="og:locale": m["content"]=LOCALES[lang]
            if name=="og:locale:alternate": m.decompose()
        canonical=soup.select_one('link[rel="canonical"]')
        if canonical: canonical["href"]="https://jmsdesign.de"+url_for(page,lang)
        for link in soup.select('link[rel="alternate"][hreflang]'): link.decompose()
        for code in ("en","de",*LANGS,"x-default"):
            link=soup.new_tag("link",rel="alternate",hreflang=code,href="https://jmsdesign.de"+url_for(page,"en" if code=="x-default" else code)); soup.head.append(link)
        for ld in soup.select('script[type="application/ld+json"]'):
            if not ld.string: continue
            try:
                data=json.loads(ld.string)
                for obj in data.get("@graph",[]):
                    if obj.get("inLanguage")=="en": obj["inLanguage"]=lang
                    if isinstance(obj.get("url"),str): obj["url"]=obj["url"].replace("/en/","/"+lang+"/")
                ld.string=json.dumps(data,ensure_ascii=False)
            except (ValueError,TypeError): pass
        animated(soup,lang)
        dest=ROOT/lang/page; dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(str(soup),encoding="utf-8")
        print(lang,page,flush=True)

def main():
    package.update_package_index()
    available=package.get_available_packages()
    for lang in LANGS:
        if not any(p.from_code=="en" and p.to_code==lang for p in package.get_installed_packages()):
            candidate=next((p for p in available if p.from_code=="en" and p.to_code==lang),None)
            if candidate is None: raise RuntimeError(f"No direct English model for {lang}")
            package.install_from_path(candidate.download())
        languages=translate.get_installed_languages()
        en=next(l for l in languages if l.code=="en")
        target=next(l for l in languages if l.code==lang)
        build(lang,en.get_translation(target))
    # Do not publish a partial set: routing is generated only after every page exists.
    for lang in LANGS:
        for page in PAGES:
            assert (ROOT/lang/page).is_file()
    (ROOT/"i18n-ready.json").write_text(json.dumps({"languages":["en","de",*LANGS]})+"\n",encoding="utf-8")
if __name__=="__main__": main()
