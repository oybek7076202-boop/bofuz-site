# -*- coding: utf-8 -*-
"""Builds the static bofuz.uz site (en / ru / uz) into the repo root.
Run: python3 tools/build.py     Every text lives in content.py / content2.py in all three languages."""
import json, os, sys, html, urllib.parse, datetime, shutil
sys.path.insert(0, os.path.dirname(__file__))
from content import *
from content2 import *
from content3 import *
from content4 import *
from content5 import *
from content6 import *

HERE = os.path.dirname(__file__)
ROOT = os.path.abspath(os.path.join(HERE, ".."))
TODAY = datetime.date.today().isoformat()
e = html.escape

MT = {x["slug"]: x for x in json.load(open(os.path.join(HERE, "data/madinatour-excursions.json")))["EXCURSIONS"]}
MTS = {x["slug"]: x for x in json.load(open(os.path.join(HERE, "data/madinatour-services.json")))}

# ---- the site belongs to BOF only: drop anything that names the former partner, and neutral wording for guide languages
import re as _re
_BAD = ("Madina", "Vida Consta", "VIDA CONSTA", "345767")
_LANG = [(r"in one of 13 languages", "in the language you need"), (r"in 13 languages", "in the language you need"), (r"one of 13 languages", "the language you need"),
         (r"на одном из 13 языков", "на нужном вам языке"), (r"на 13 языках", "на нужном вам языке"), (r"из 13 языков", "на нужном вам языке"),
         (r"13 tildan birida", "kerakli tilda"), (r"13 tilda", "kerakli tilda"), (r"13 ta tilda", "kerakli tilda")]
def _bad(x):
    return isinstance(x, dict) and any(b in json.dumps(x, ensure_ascii=False) for b in _BAD)
def _clean(x):
    if isinstance(x, dict):
        if set(x) >= {"en", "ru", "uz"} and all(isinstance(x[k], str) for k in ("en", "ru", "uz")):
            return {k: (_re.sub("|".join(p for p, _ in _LANG), lambda m: next(r for p, r in _LANG if _re.fullmatch(p, m.group(0))), v) if isinstance(v, str) else v) for k, v in x.items()}
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_clean(v) for v in x if not _bad(v)]
    return x
MT = _clean(MT); MTS = _clean(MTS)

# ------------------------------------------------------------------ url map
EXC_SLUG = {"chorsu-plov": "chorsu-bazaar-plov"}
TOUR_SLUG = {"golden-triangle": "golden-triangle", **{k: v["slug"] for k, v in TOURS_I18N.items()}}
PAGES = {"home": "", "excursions": "excursions/", "tours": "tours/", "corporate": "corporate/",
         "about": "about/", "contacts": "contacts/", "faq": "faq/"}
for c in CITY_ORDER:
    PAGES["city:" + c] = c + "/"
for it in ITEMS:
    if it["page"] == "multi":
        PAGES["item:" + it["id"]] = "tours/" + TOUR_SLUG[it["id"]] + "/"
    else:
        PAGES["item:" + it["id"]] = "excursions/" + EXC_SLUG.get(it["id"], it["id"]) + "/"
for s in SERVICES:
    PAGES["svc:" + s] = "services/" + s + "/"
PAGES["guides"] = "guides/"
for g in GUIDES:
    PAGES["guide:" + g["slug"]] = "guides/" + g["slug"] + "/"
GUIDE = {g["slug"]: g for g in GUIDES}
PAGES["documents"] = "documents/"
for d in DOC_ORDER:
    PAGES["doc:" + d] = d + "/"

def url(key, lang):
    return PREFIX[lang] + PAGES[key]

def wa(text):
    return "https://wa.me/" + WA + "?text=" + urllib.parse.quote(text)

def tg(text):
    return "https://t.me/" + TG + "?text=" + urllib.parse.quote(text)

def chat_btns(text, label, cls="", tg_label=None):
    """Telegram button, plus WhatsApp when WA_ON."""
    out = f'<a class="btn tg {cls}" href="{tg(text)}" rel="noopener">{icon("tg")}<span>{e(tg_label or label)}</span></a>'
    if WA_ON:
        out += f' <a class="btn wa {cls}" href="{wa(text)}" rel="noopener">{icon("wa")}<span>WhatsApp</span></a>'
    return out

EXC_ITEMS = [i for i in ITEMS if i["page"] != "multi"]
TOUR_ITEMS = [i for i in ITEMS if i["page"] == "multi"]
SITEMAP = []

def icon(name):
    p = {"wa": "M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.7.3-.2.3-.9.9-.9 2.2s1 2.5 1.1 2.7c.1.2 1.9 2.9 4.6 4 1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.1-1.2l-.4-.3Z",
         "phone": "M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1l-2.3 2.2Z",
         "pin": "M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7Zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5Z",
         "clock": "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm1 10.4V6h-2v7.4l5 3 1-1.7-4-2.3Z",
         "tg": "M21.9 4.3 18.7 19.4c-.2 1-.9 1.3-1.8.8l-4.9-3.6-2.4 2.3c-.3.3-.5.5-1 .5l.4-5 9.1-8.2c.4-.4-.1-.6-.6-.2L6.2 13 1.4 11.5c-1-.3-1-1 .2-1.5L20.5 2.8c.9-.3 1.6.2 1.4 1.5Z",
         "star": "M12 2l2.9 6.9 7.1.6-5.4 4.7 1.6 7L12 17.5 5.8 21.2l1.6-7L2 9.5l7.1-.6Z"}[name]
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{p}"/></svg>'

def band(cls=""):
    return f'<div class="band {cls}" aria-hidden="true"></div>'

def cities_of(it):
    return CITY_OF.get(it["id"], [])

def city_name(c, lang):
    return CITIES[c]["name"][lang]

def place_of(it, lang):
    if it["page"] == "multi":
        return {"en": "Uzbekistan", "ru": "Узбекистан", "uz": "Oʻzbekiston"}[lang]
    return ", ".join(city_name(c, lang) for c in cities_of(it))

# ------------------------------------------------------------------ head / header / footer
def head(lang, key, title, meta, image="hero-samarkand-tiles.jpg", extra_ld=(), noindex=False):
    canon = SITE + url(key, lang)
    alts = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{SITE + url(key, l)}">' for l in LANGS)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{SITE + url(key, "en")}">'
    org = {
        "@context": "https://schema.org", "@type": "TravelAgency", "@id": SITE + "/#bof",
        "name": "Best of Uzbekistan", "legalName": "OYBEK-YUSUFBEK TRANS LLC", "taxID": "305045730", "alternateName": ["BOFUZ", "BOF", "bofuz.uz"],
        "url": SITE + "/", "telephone": PHONE_RAW, "sameAs": ["https://t.me/" + TG, "https://www.instagram.com/bof.uz", "https://www.facebook.com/profile.php?id=61597899990864", "https://www.google.com/maps?cid=17826133567465144116", "https://yandex.uz/maps/org/best_of_uzbekistan/101243089483/", "https://2gis.uz/tashkent/firm/70000001120711634"], "hasMap": "https://www.google.com/maps?cid=17826133567465144116", "image": SITE + "/assets/img/hero-samarkand-tiles.jpg",
        "logo": SITE + "/assets/brand/bof-favicon-512.png", "description": UI["footer_note"]["en"],
        "address": {"@type": "PostalAddress", "streetAddress": "Lashkarbegi street 11, Makon, 2nd floor",
                    "addressLocality": "Tashkent", "addressCountry": "UZ"},
        "areaServed": [{"@type": "City", "name": "Tashkent"}, {"@type": "Country", "name": "Uzbekistan"}],
        "knowsLanguage": ["en", "ru", "uz"], "priceRange": "$17–$2540", "currenciesAccepted": "USD",
    }
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in [org] + list(extra_ld))
    if not noindex:
        SITEMAP.append(key)
    robots = '<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{canon}">\n{alts}'
    return f"""<!doctype html>
<html lang="{HTML_LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{''.join(f'<meta name="{k}" content="{v}">' + chr(10) for k, v in VERIFY.items()) if key == "home" else ""}<title>{e(title)}</title>
<meta name="description" content="{e(meta)}">
{robots}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Best of Uzbekistan">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(meta)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}/assets/img/{image}">
<meta property="og:locale" content="{ {'en':'en_US','ru':'ru_RU','uz':'uz_UZ'}[lang] }">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0B2E6B">
<link rel="icon" href="/assets/brand/bof-favicon-48.png" type="image/png" sizes="48x48">
<link rel="apple-touch-icon" href="/assets/brand/bof-apple-180.png">
<link rel="preload" href="/assets/fonts/cormorant-garamond-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<script>document.documentElement.classList.add("js")</script>
{ld}
</head>"""

def header(lang, key):
    lk = key if key in PAGES and key != "404" else "home"
    cur = lambda k: ' aria-current="page"' if k == key else ""
    exc_links = "".join(f'<a href="{url("city:" + c, lang)}"{cur("city:" + c)}>{e(city_name(c, lang))}</a>' for c in CITY_ORDER)
    exc_links += f'<a href="{url("excursions", lang)}"{cur("excursions")}>{e(UI2["nav_all"][lang])}</a>'
    grp_links = f'<a href="{url("corporate", lang)}"{cur("corporate")}>{e(UI["nav_corporate"][lang])}</a>' + "".join(
        f'<a href="{url("svc:" + s, lang)}"{cur("svc:" + s)}>{e(SERVICES[s]["name"][lang])}</a>' for s in SERVICES)
    langs = "".join(f'<a href="{url(lk, l)}" hreflang="{l}" lang="{l}"' + (' aria-current="true"' if l == lang else "") + f'>{ {"en":"EN","ru":"RU","uz":"UZ"}[l] }</a>' for l in LANGS)
    in_exc = key.startswith("city:") or key == "excursions" or (key.startswith("item:") and ITEM[key[5:]]["page"] != "multi")
    in_tour = key == "tours" or (key.startswith("item:") and ITEM[key[5:]]["page"] == "multi")
    in_grp = key == "corporate" or key.startswith("svc:")
    on = lambda b: ' class="on"' if b else ""
    return f"""<body>
<a class="skip" href="#main">{e(UI['skip'][lang])}</a>
<header class="top">
 <div class="wrap top-in">
  <a class="brand" href="{url('home', lang)}" aria-label="Best of Uzbekistan, {e(UI['home'][lang])}"><img class="brand-logo" src="/assets/brand/bof-logo.png" alt="BOF — Best of Uzbekistan" width="180" height="63"></a>
  <nav class="nav" aria-label="Main">
   <div class="dd"><a href="{url('excursions', lang)}"{on(in_exc)}>{e(UI2['nav_excursions'][lang])}</a><div class="dd-menu">{exc_links}</div></div>
   <a href="{url('tours', lang)}"{on(in_tour)}>{e(UI2['nav_tours'][lang])}</a>
   <div class="dd"><a href="{url('corporate', lang)}"{on(in_grp)}>{e(GROUPS_NAV[lang])}</a><div class="dd-menu">{grp_links}</div></div>
   <a href="{url('about', lang)}"{cur('about')}>{e(UI['nav_about'][lang])}</a>
   <a href="{url('guides', lang)}"{cur('guides')}>{e(GUIDES_PAGE['name'][lang])}</a>
   <a href="{url('contacts', lang)}"{cur('contacts')}>{e(UI['nav_contacts'][lang])}</a>
  </nav>
  <div class="langs" aria-label="Language">{langs}</div>
  <div class="hcontact hide-m"><a class="ic tg" href="{tg(UI['wa_general'][lang])}" rel="noopener" aria-label="Telegram" title="Telegram">{icon('tg')}</a>{f'<a class="ic wa" href="{wa(UI["wa_general"][lang])}" rel="noopener" aria-label="WhatsApp" title="WhatsApp">{icon("wa")}</a>' if WA_ON else ''}</div>
  <details class="mnav">
   <summary aria-label="{e(UI2['menu'][lang])}"><span></span><span></span><span></span></summary>
   <div class="mnav-panel">
    <p class="mnav-h">{e(UI2['nav_excursions'][lang])}</p>{exc_links}
    <p class="mnav-h">{e(UI2['nav_tours'][lang])}</p><a href="{url('tours', lang)}">{e(UI2['all_tours'][lang])}</a>
    <p class="mnav-h">{e(GROUPS_NAV[lang])}</p>{grp_links}
    <p class="mnav-h">BOF</p><a href="{url('about', lang)}">{e(UI['nav_about'][lang])}</a><a href="{url('faq', lang)}">{e(UI2['nav_faq'][lang])}</a><a href="{url('guides', lang)}">{e(GUIDES_PAGE['name'][lang])}</a><a href="{url('contacts', lang)}">{e(UI['nav_contacts'][lang])}</a>
   </div>
  </details>
 </div>
</header>
<main id="main">"""

def footer(lang, credits=()):
    credits = sorted(set(c for c in credits if c))
    cr = f'<details class="credits"><summary>{e(UI["credits"][lang])}</summary><p>' + "; ".join(e(c) for c in credits) + "</p></details>" if credits else ""
    col = lambda links: "".join(f'<a href="{u}">{e(n)}</a>' for n, u in links)
    return f"""</main>
{band('foot-band')}
<footer class="foot">
 <div class="wrap foot-in">
  <div>
   <p class="foot-brand"><img src="/assets/brand/bof-logo.png" alt="BOF — Best of Uzbekistan" width="200" height="70" loading="lazy"></p>
   <p>{e(UI['footer_note'][lang])}</p>
   <p><a class="foot-phone" href="tel:{PHONE_RAW}">{PHONE}</a></p>
   <p><a href="https://t.me/{TG}" rel="noopener">Telegram @{TG}</a>{f' · <a href="{wa(UI["wa_general"][lang])}" rel="noopener">WhatsApp</a>' if WA_ON else ''}</p>
   <p class="muted">{e(UI['address'][lang])}</p>
   <p class="muted">{e(HOME3['hours_l'][lang])}: <span style="white-space:nowrap">{e(HOME3['hours'][lang])}</span></p>
   <p class="muted small foot-reqs">{e(UI['partner'][lang].split(',')[0])} · {e(COMPANY['stir_l'][lang])}&nbsp;{COMPANY['stir'].replace(' ', '&nbsp;')} · {e(COMPANY['lic_l'][lang])}&nbsp;{e(COMPANY['lic']).replace(' ', '&nbsp;')}</p>
  </div>
  <nav aria-label="{e(UI2['nav_excursions'][lang])}"><p class="foot-h">{e(UI2['nav_excursions'][lang])}</p>{col([(city_name(c, lang), url('city:' + c, lang)) for c in CITY_ORDER] + [(UI2['nav_all'][lang], url('excursions', lang))])}</nav>
  <nav aria-label="{e(UI2['nav_tours'][lang])}"><p class="foot-h">{e(UI2['nav_tours'][lang])}</p>{col([(it['name'][lang], url('item:' + it['id'], lang)) for it in TOUR_ITEMS])}</nav>
  <nav aria-label="BOF"><p class="foot-h">BOF</p>{col([(UI['nav_corporate'][lang], url('corporate', lang))] + [(SERVICES[s]['name'][lang], url('svc:' + s, lang)) for s in SERVICES] + [(UI['nav_about'][lang], url('about', lang)), (UI2['nav_faq'][lang], url('faq', lang)), (GUIDES_PAGE['name'][lang], url('guides', lang)), (UI['nav_contacts'][lang], url('contacts', lang))])}</nav>
 </div>
 <div class="wrap foot-docs"><p class="foot-docs-h">{e(DOCS_UI['foot_h'][lang])}</p><nav aria-label="{e(DOCS_UI['foot_h'][lang])}">{"".join(f'<a href="{url("doc:" + d, lang)}">{e(DOCS[d]["name"][lang])}</a>' for d in DOC_ORDER)}<a href="{url('documents', lang)}">{e(DOCS_UI['all'][lang])}</a></nav></div>
 <div class="wrap foot-bottom">{cr}<p class="muted small">© {datetime.date.today().year} bofuz.uz. {e(UI['partner'][lang])}. {e(UI['price_note'][lang])}</p></div>
</footer>
<div class="fabs" aria-label="Chat">
 <a class="fab tg" href="{tg(UI['wa_general'][lang])}" rel="noopener" aria-label="Telegram" title="Telegram">{icon('tg')}</a>{f'''
 <a class="fab wa" href="{wa(UI["wa_general"][lang])}" rel="noopener" aria-label="WhatsApp" title="WhatsApp">{icon("wa")}</a>''' if WA_ON else ''}
</div>
<div class="dock">
 <a class="btn tg" href="{tg(UI['wa_general'][lang])}" rel="noopener">{icon('tg')}<span>Telegram</span></a>{f'''
 <a class="btn wa" href="{wa(UI["wa_general"][lang])}" rel="noopener">{icon("wa")}<span>WhatsApp</span></a>''' if WA_ON else ''}
 <a class="btn ghost dock-call" href="tel:{PHONE_RAW}" aria-label="{e(UI['call'][lang])}">{icon('phone')}</a>
</div>
<script src="/assets/site.js" defer></script>
</body>
</html>"""

def crumbs(lang, trail):
    items = [(UI["home"][lang], url("home", lang))] + trail
    vis = " / ".join(f'<a href="{u}">{e(n)}</a>' if i < len(items) - 1 else f'<span aria-current="page">{e(n)}</span>' for i, (n, u) in enumerate(items))
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}
    return f'<nav class="crumbs" aria-label="Breadcrumbs">{vis}</nav>', ld

def faq_block(lang, faq, h=None, cls="wrap faq"):
    rows = "".join(f'<details><summary>{e(q[lang])}</summary><p>{e(a[lang])}</p></details>' for q, a in faq)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q[lang], "acceptedAnswer": {"@type": "Answer", "text": a[lang]}} for q, a in faq]}
    hh = "" if h == "" else f'<h2>{e(h or UI["faq"][lang])}</h2>'
    return f'<section class="{cls}">{hh}{rows}</section>', ld

def trip_ld(it, lang):
    u = SITE + url("item:" + it["id"], lang)
    d = {"@type": "TouristTrip", "name": it["name"][lang], "description": it["desc"][lang],
         "image": SITE + "/assets/img/" + it["img"], "url": u, "provider": {"@id": SITE + "/#bof"}}
    if it.get("usd"):
        d["offers"] = {"@type": "Offer", "price": it["usd"], "priceCurrency": "USD", "availability": "https://schema.org/InStock",
                       "url": u, "description": it["price"][lang]}
    return d

def card(it, lang):
    return f"""<a class="card" href="{url('item:' + it['id'], lang)}" data-city="{' '.join(cities_of(it))}" data-type="{TYPE_OF.get(it['id'], 'tour')}">
 <span class="card-img"><img src="/assets/img/{it['img']}" alt="" loading="lazy" width="480" height="360"></span>
 <span class="card-place">{icon('pin')}{e(place_of(it, lang))}</span>
 <span class="card-t">{e(it['name'][lang])}</span>
 <span class="card-row"><span class="card-p">{e(it['price'][lang])}</span><span class="card-d">{icon('clock')}{e(it['dur'][lang])}</span></span>
</a>"""

def booking_form(lang, it=None):
    opts = ""
    if it is None:
        opts = f'<label>{e(UI2["f_trip"][lang])}<select name="trip"><option value="">{e(UI2["f_trip_any"][lang])}</option>' + \
            "".join(f'<option>{e(x["name"][lang])}</option>' for x in ITEMS) + "</select></label>"
    trip = f' data-trip="{e(it["name"][lang])}"' if it else ""
    return f"""<form class="book" data-tg="{TG}" data-wa="{WA if WA_ON else ''}" data-msg="{e(UI2['f_msg'][lang])}" data-need="{e(UI2['f_need'][lang])}"{trip}
  data-l-trip="{e(UI2['f_trip'][lang])}" data-l-date="{e(UI2['f_date'][lang])}" data-l-people="{e(UI2['f_people'][lang])}" data-l-name="{e(UI2['f_name'][lang])}" data-l-lang="{e(UI2['f_lang'][lang])}" data-l-note="{e(UI2['f_note'][lang])}" novalidate>
 {opts}
 <div class="f2"><label>{e(UI2['f_date'][lang])}<input type="date" name="date" required></label>
 <label>{e(UI2['f_people'][lang])}<input type="number" name="people" min="1" max="500" inputmode="numeric" required></label></div>
 <label>{e(UI2['f_name'][lang])}<input type="text" name="name" autocomplete="name" required></label>
 <label>{e(UI2['f_lang'][lang])}<select name="lang"><option>English</option><option>Русский</option><option>Oʻzbekcha</option><option>Deutsch</option><option>Français</option><option>Español</option><option>Italiano</option><option>中文</option><option>日本語</option><option>한국어</option><option>Türkçe</option><option>العربية</option></select></label>
 <label>{e(UI2['f_note'][lang])}<textarea name="note" rows="2"></textarea></label>
 <p class="f-err" role="alert" hidden></p>
 <div class="f-send"><button class="btn tg" type="submit" name="via" value="tg">{icon('tg')}<span>{e(HOME3['f_send_tg'][lang])}</span></button>{f'<button class="btn wa" type="submit" name="via" value="wa">{icon("wa")}<span>{e(HOME3["f_send_wa"][lang])}</span></button>' if WA_ON else ''}</div>
 <p class="small muted">{e(HOME3['f_hint'][lang] if WA_ON else UI2['f_hint'][lang])}</p>
 <div class="f-done" hidden role="status">
  <p class="f-done-h">{icon('tg')}{e(UI2['f_done_h'][lang])}</p>
  <p>{e(HOME3['f_done'][lang] if WA_ON else UI2['f_done'][lang])}</p>
  <pre class="f-text"></pre>
  <a class="btn tg f-open-tg" href="https://t.me/{TG}" rel="noopener">{icon('tg')}<span>{e(UI2['f_open_tg'][lang])}</span></a>
  {f'<a class="btn wa f-open-wa" href="https://wa.me/{WA}" rel="noopener">{icon("wa")}<span>{e(UI2["f_open_wa"][lang])}</span></a>' if WA_ON else ''}
 </div>
</form>"""

def write(key, lang, body):
    path = os.path.join(ROOT, PREFIX[lang].strip("/"), PAGES[key], "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(body)

def min_price(items):
    v = [int(i["usd"]) for i in items if i.get("usd")]
    return min(v) if v else None

def hero_block(img, crumbs_html, h1, lead=None, extra="", alt="", cls=""):
    return f"""
<section class="pagehero {cls}">
 <img src="/assets/img/{img}" alt="{e(alt)}" width="2000" height="1000" fetchpriority="high">
 <div class="wrap pagehero-in"><div class="hero-card slim">{crumbs_html}<h1>{e(h1)}</h1>{f'<p class="lead">{e(lead)}</p>' if lead else ''}{extra}</div></div>
</section>"""

def home_trust(lang):
    H = HOME3
    return f"""<section class="hsec" id="ishonch"><div class="wrap">
 <p class="eb">{e(H['trust_eb'][lang])}</p><h2>{e(H['trust_h'][lang])}</h2>
 <div class="htrust">
  <div class="htr"><h3>{e(H['lic_h'][lang])}</h3><p>{e(H['lic_p'][lang])}</p></div>
  <div class="htr"><h3>{e(H['co_h'][lang])}</h3><p>{e(H['co_p'][lang])}</p></div>
  <div class="htr"><h3>{e(H['team_h'][lang])}</h3><p>{e(H['team_p'][lang])}</p></div>
 </div>
 <p class="htrust-more"><a class="btn line" href="{url('about', lang)}">{e(H['trust_more'][lang])}</a> <a class="btn ghost" href="{url('contacts', lang)}">{e(H['docs_link'][lang])}</a></p>
</div></section>"""

def home_guides(lang):
    H = HOME3
    cards = "".join(f'<a class="gcard" href="{url("guide:" + g["slug"], lang)}"><span class="gcard-img"><img src="/assets/img/{g["img"]}" alt="" loading="lazy" width="480" height="300"></span><span class="gcard-tx"><b>{e(g["h1"][lang])}</b><small>{e(g["card"][lang])}</small><span class="gcard-go">{e(GUIDES_PAGE["read"][lang])}</span></span></a>' for g in GUIDES[:3])
    return f"""<section class="hsec hsec-w" id="maqolalar"><div class="wrap">
 <p class="eb">{e(H['guides_eb'][lang])}</p><h2>{e(H['guides_h'][lang])}</h2>
 <div class="gcards">{cards}</div>
 <p class="htrust-more"><a class="btn line" href="{url('guides', lang)}">{e(H['guides_all'][lang])}</a></p>
</div></section>"""

MAP_SRC = "https://www.openstreetmap.org/export/embed.html?bbox=69.2880%2C41.3175%2C69.3005%2C41.3240&layer=mapnik&marker=41.320786%2C69.294219"

def home_contacts(lang):
    H = HOME3
    q = urllib.parse.quote("Lashkarbegi 11, Tashkent")
    return f"""<section class="hsec" id="aloqa"><div class="wrap hcon">
 <div class="hcon-tx">
  <p class="eb">{e(H['contact_eb'][lang])}</p><h2>{e(H['contact_h'][lang])}</h2>
  <dl class="hcon-dl">
   <dt>{e(H['addr_l'][lang])}</dt><dd>{e(UI['address'][lang])}</dd>
   <dt>{e(H['hours_l'][lang])}</dt><dd>{e(H['hours'][lang])}<br><span class="muted small">{e(H['sunday'][lang])}</span></dd>
   <dt>{e(H['phone_l'][lang])}</dt><dd><a href="tel:{PHONE_RAW}">{PHONE}</a></dd>
  </dl>
  <p class="hcon-btns"><a class="btn line" href="https://www.google.com/maps?cid=17826133567465144116" rel="noopener">Google Maps</a> <a class="btn line" href="https://yandex.uz/maps/org/best_of_uzbekistan/101243089483/" rel="noopener">Yandex</a> <a class="btn line" href="https://2gis.uz/tashkent/firm/70000001120711634" rel="noopener">2GIS</a></p>
 </div>
 <div class="hcon-map"><iframe src="{MAP_SRC}" title="{e(H['map_t'][lang])}" loading="lazy" referrerpolicy="no-referrer"></iframe></div>
</div></section>"""

# ------------------------------------------------------------------ home
def page_home(lang):
    H = HOME2
    faq, faq_ld = faq_block(lang, HOME["faq"])
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": H["exc_h"][lang],
          "itemListElement": [{"@type": "ListItem", "position": n + 1, "item": trip_ld(it, lang)} for n, it in enumerate(EXC_ITEMS + TOUR_ITEMS)]}
    # price data for the widget, read from the English price line
    import re as R
    def calc(it):
        p = it["price"]["en"]; v = it.get("usd")
        m = R.search(r"per group of up to (\d+)", p)
        if m and v: return {"k": "g", "v": int(v), "cap": int(m.group(1))}
        if p.startswith("from $") and v: return {"k": "f", "v": int(v)}
        if R.match(r"\$\d+–\d+ per person", p) and v: return {"k": "f", "v": int(v)}
        if R.match(r"\$\d+ per person", p) and v: return {"k": "x", "v": int(v)}
        return {"k": "n"}
    data = {"items": {it["id"]: dict(n=it["name"][lang], **calc(it)) for it in ITEMS},
            "s": {k: H[k][lang] for k in ("c_group", "c_big_ask", "c_group_over", "c_from_big", "c_from", "c_exact", "c_none", "msg", "msg_date")},
            "segs": [[H["cities"][c][lang], cap[lang]] for c, cap in H["segs"]], "tg": TG, "wa": WA if WA_ON else ""}
    opts = f'<optgroup label="{e(H["w_excursions"][lang])}">' + "".join(f'<option value="{it["id"]}">{e(it["name"][lang])}</option>' for it in EXC_ITEMS) + "</optgroup>"
    opts += f'<optgroup label="{e(H["w_tours"][lang])}">' + "".join(f'<option value="{it["id"]}">{e(it["name"][lang])}</option>' for it in TOUR_ITEMS) + "</optgroup>"
    chips = "".join(f"<li>{e(c[lang])}</li>" for c in H["chips"])
    c0 = H["cities"][H["segs"][0][0]][lang]
    # Tashkent route, stops from the city tour itself
    ct = ITEM["tashkent-city-tour"]
    stops = item_content(ct, lang)[1]
    simg = ["exc-tashkent.jpg", "chorsu-bozor.jpg", None, "exc-metro.jpg", "exc-tashkent-clock.jpg"]
    route = ""
    for i, ((t, d), im) in enumerate(zip(stops, simg)):
        ph = f'<img src="/assets/img/{im}" alt="{e(t)}" loading="lazy" width="380" height="475">' if im else '<span class="rt-orn" aria-hidden="true"></span>'
        route += f'<li class="rt-stop" style="--i:{i}"><span class="rt-ph">{ph}</span><span class="rt-no">{i + 1}</span><b>{e(t)}</b><small>{e(d)}</small></li>'
    # excursion grid
    city_chips = f'<button type="button" class="on" data-c="all">{e(H["all"][lang])}</button>' + "".join(f'<button type="button" data-c="{c}">{e(city_name(c, lang))}</button>' for c in CITY_ORDER)
    def acard(it, n):
        cs = cities_of(it)
        return f"""<a class="acard{' later' if n >= 8 else ''}" href="{url('item:' + it['id'], lang)}" data-city="{' '.join(cs)}">
 <span class="acard-ar"><img src="/assets/img/{it['img']}" alt="" loading="lazy" width="380" height="475"><span class="acard-go">{e(H['price_btn'][lang])}</span></span>
 <span class="acard-c">{e(city_name(cs[0], lang) if cs and cs[0] in CITY_ORDER else place_of(it, lang))}</span>
 <span class="acard-t">{e(it['name'][lang])}</span>
 <span class="acard-d">{e(it['dur'][lang])}</span>
 <span class="acard-p">{e(it['price'][lang])}</span>
</a>"""
    grid = "".join(acard(it, n) for n, it in enumerate(EXC_ITEMS))
    tours = "".join(f"""<a class="tcard" href="{url('item:' + it['id'], lang)}" draggable="false"><img src="/assets/img/{it['img']}" alt="" loading="lazy" width="520" height="390" draggable="false"><span class="tcard-tx"><span class="tcard-d">{e(it['dur'][lang])}</span><span class="tcard-t">{e(it['name'][lang])}</span><span class="tcard-p">{e(it['price'][lang])}</span></span></a>""" for it in TOUR_ITEMS)
    out = head(lang, "home", HOME["title"][lang], HOME["meta"][lang], "hero-samarkand-tiles.jpg", [faq_ld, il]) + header(lang, "home")
    out += f"""
<section class="vhero">
 <video class="vhero-v" autoplay muted loop playsinline preload="metadata" poster="/assets/img/hero-poster.jpg" aria-hidden="true"><source src="/assets/video/hero.mp4" type="video/mp4"></video>
 <p class="vhero-cap" aria-hidden="true">{e(H['segs'][0][1][lang])}</p>
 <div class="wrap vhero-in">
  <div class="vh-card">
   <p class="eb">{e(H['eyebrow'][lang])}</p>
   <h1>{e(H['q_pre'][lang])}<span class="vh-city">{e(c0)}</span>{e(H['q_suf'][lang])}</h1>
   <p class="lead">{e(H['sub'][lang])}</p>
   <div class="actions"><a class="btn primary big" href="#bron">{e(HOME3['book_btn'][lang])}</a><a class="btn line big" href="#ekskursiyalar">{e(H['btn_exc'][lang])}</a><a class="btn line big" href="#turlar">{e(H['btn_tours'][lang])}</a></div>
   <ul class="vh-chips">{chips}</ul>
  </div>
  <form class="pw" id="bron" novalidate>
   <h2>{e(H['w_h'][lang])}</h2>
   <p class="pw-sub">{e(H['w_sub'][lang])}</p>
   <label class="pw-f"><span>{e(H['w_exc'][lang])}</span><select name="x">{opts}</select></label>
   <label class="pw-f"><span>{e(H['w_date'][lang])}</span><input type="date" name="d"></label>
   <div class="pw-f"><span>{e(H['w_people'][lang])}</span><div class="pw-cnt"><button type="button" data-d="-1" aria-label="{e(H['w_minus'][lang])}">−</button><b class="pw-n">2</b><button type="button" data-d="1" aria-label="{e(H['w_plus'][lang])}">+</button></div></div>
   <div class="pw-pv" aria-live="polite"><b></b><span></span></div>
   <div class="pw-btns"><a class="btn tg" href="https://t.me/{TG}" rel="noopener">{icon('tg')}<span>Telegram</span></a>{f'<a class="btn wa" href="https://wa.me/{WA}" rel="noopener">{icon("wa")}<span>WhatsApp</span></a>' if WA_ON else ''}</div>
  </form>
 </div>
</section>
{band()}
<section class="hsec" id="marshrut"><div class="wrap">
 <p class="eb">{e(H['route_eb'][lang])}</p><h2>{e(H['route_h'][lang])}</h2><p class="lead">{e(H['route_lead'][lang])}</p>
 <ol class="route"><span class="route-trk" aria-hidden="true"></span><span class="route-fill" aria-hidden="true"></span>{route}</ol>
 <div class="route-sum"><b>{e(ct['dur'][lang])} · {e(ct['price'][lang])}</b><a class="btn primary" href="{url('item:tashkent-city-tour', lang)}">{e(H['route_btn'][lang])}</a></div>
</div></section>
<section class="hsec hsec-w" id="ekskursiyalar"><div class="wrap">
 <p class="eb">{e(H['exc_eb'][lang])}</p><h2>{e(H['exc_h'][lang])}</h2>
 <div class="achips" role="group" aria-label="{e(H['exc_h'][lang])}">{city_chips}</div>
 <div class="agrid">{grid}</div>
 <p class="amore"><button type="button" class="btn line">{e(H['more'][lang])}</button> <a class="btn ghost" href="{url('excursions', lang)}">{e(UI2['nav_all'][lang])}</a></p>
</div></section>
<section class="hsec" id="turlar"><div class="wrap">
 <div class="thead"><div><p class="eb">{e(H['tours_eb'][lang])}</p><h2>{e(H['tours_h'][lang])}</h2><p class="lead">{e(H['tours_lead'][lang])}</p></div>
 <div class="tarw"><button type="button" data-d="-1" aria-label="{e(H['prev'][lang])}">←</button><button type="button" data-d="1" aria-label="{e(H['next'][lang])}">→</button></div></div>
 <div class="ttrack">{tours}</div>
</div></section>
{home_trust(lang)}
{home_guides(lang)}
{band()}
{faq}
{home_contacts(lang)}
<section class="wrap hcta"><div class="hcta-in">
 <div><p class="eb">{e(H['cta_eb'][lang])}</p><h2>{e(H['cta_h'][lang])}</h2><p class="lead">{e(H['cta_lead'][lang])}</p>
 <div class="actions">{chat_btns(UI['wa_general'][lang], 'Telegram', 'big')}<a class="btn line big" href="tel:{PHONE_RAW}">{icon('phone')}<span>{PHONE}</span></a></div>
 <p class="muted">{e(UI['address'][lang])}</p></div>
 <img class="hcta-b" src="/assets/brand/bof-b.png" alt="" width="300" height="300" loading="lazy">
</div></section>
<script>window.BOF_HOME={json.dumps(data, ensure_ascii=False)}</script>
"""
    out += footer(lang, [it.get("credit") for it in ITEMS] + [H["video_credit"][lang], "Makeittohappen, Wikimedia Commons, CC BY-SA 4.0"])
    write("home", lang, out)

# ------------------------------------------------------------------ listing pages
def list_page(lang, key, title, meta, h1, intro, groups, img, crumb_trail):
    c, c_ld = crumbs(lang, crumb_trail)
    allitems = [it for _, its in groups for it in its]
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": h1,
          "itemListElement": [{"@type": "ListItem", "position": n + 1, "item": trip_ld(it, lang)} for n, it in enumerate(allitems)]}
    out = head(lang, key, title, meta, img, [c_ld, il]) + header(lang, key)
    out += hero_block(img, c, h1, intro)
    for h, its in groups:
        out += '<section class="wrap block tight">' + (f'<h2>{e(h)}</h2>' if h else "") + f'<div class="cards">{"".join(card(it, lang) for it in its)}</div></section>'
    out += f'<p class="wrap muted small note">{e(UI["price_note"][lang])}</p>'
    out += footer(lang, [it.get("credit") for it in allitems])
    write(key, lang, out)

def page_city(lang, c):
    d = CITIES[c]
    its = [i for i in EXC_ITEMS if c in cities_of(i)]
    groups = []
    for t in ["tour", "food", "craft", "trip"]:
        g = [i for i in its if TYPE_OF.get(i["id"]) == t]
        if g:
            groups.append((TYPES[t][lang], g))
    if c == "bukhara":
        groups.append((UI2["tours_h"][lang], [ITEM["bukhara-2-days"]]))
    list_page(lang, "city:" + c, d["title"][lang], d["meta"][lang], d["h1"][lang], d["intro"][lang], groups, d["img"],
              [(d["h1"][lang], url("city:" + c, lang))])

def page_tours(lang):
    list_page(lang, "tours", TOURS_PAGE["title"][lang], TOURS_PAGE["meta"][lang], TOURS_PAGE["h1"][lang], TOURS_PAGE["intro"][lang],
              [(None, TOUR_ITEMS)], "hero-samarkand.jpg", [(TOURS_PAGE["h1"][lang], url("tours", lang))])

def page_catalog(lang):
    key = "excursions"
    c, c_ld = crumbs(lang, [(CATALOG["h1"][lang], url(key, lang))])
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": CATALOG["h1"][lang],
          "itemListElement": [{"@type": "ListItem", "position": n + 1, "item": trip_ld(it, lang)} for n, it in enumerate(EXC_ITEMS)]}
    out = head(lang, key, CATALOG["title"][lang], CATALOG["meta"][lang], "hero-tashkent.jpg", [c_ld, il]) + header(lang, key)
    city_chips = f'<button type="button" class="chip" aria-pressed="true" data-f="city" data-v="">{e(CATALOG["any_city"][lang])}</button>' + "".join(
        f'<button type="button" class="chip" aria-pressed="false" data-f="city" data-v="{cc}">{e(city_name(cc, lang))}</button>' for cc in CITY_ORDER)
    type_chips = f'<button type="button" class="chip" aria-pressed="true" data-f="type" data-v="">{e(CATALOG["all"][lang])}</button>' + "".join(
        f'<button type="button" class="chip" aria-pressed="false" data-f="type" data-v="{t}">{e(TYPES[t][lang])}</button>' for t in ["tour", "food", "craft", "trip"])
    out += hero_block("hero-tashkent.jpg", c, CATALOG["h1"][lang], CATALOG["intro"][lang])
    out += f"""
<section class="wrap block tight" data-catalog>
 <div class="filters"><div class="chips" role="group">{city_chips}</div><div class="chips" role="group">{type_chips}</div><p class="count" aria-live="polite"><b data-count>{len(EXC_ITEMS)}</b> {e(CATALOG['count'][lang])}</p></div>
 <div class="cards">{''.join(card(it, lang) for it in EXC_ITEMS)}</div>
</section>
<p class="wrap muted small note">{e(UI['price_note'][lang])}</p>
"""
    out += footer(lang, [it.get("credit") for it in EXC_ITEMS])
    write(key, lang, out)

# ------------------------------------------------------------------ item pages
def item_content(it, lang):
    iid = it["id"]
    det = next((d for d in DETAILS.values() if d["item"] == iid), None)
    title = f'{it["name"][lang]}: {it["price"][lang]} | Best of Uzbekistan'
    meta = f'{it["desc"][lang]} {it["price"][lang]}.'
    if det:
        return (det["lead"][lang], [(a[lang], b[lang]) for a, b in det["stops"]], [x[lang] for x in det["inc"]], [x[lang] for x in det["exc"]],
                list(det["faq"]), det["title"][lang], det["meta"][lang])
    if iid in TOURS_I18N:
        t = TOURS_I18N[iid]
        pf = (T("How much does it cost?", "Сколько стоит?", "Narxi qancha?"),
              T(f'{it["price"]["en"]}. The final price depends on group size, season and hotel level.',
                f'{it["price"]["ru"]}. Итог зависит от размера группы, сезона и уровня отелей.',
                f'{it["price"]["uz"]}. Yakuniy narx guruh hajmi, mavsum va mehmonxona darajasiga bogʻliq.'))
        return (t["lead"][lang], [(a[lang], b[lang]) for a, b in t["days"]], [x[lang] for x in t["inc"]], [x[lang] for x in t["exc"]],
                [pf, FAQ_PAGE["extra"][3]], title, meta)
    if iid.startswith("plov-class"):
        return (it["desc"][lang], [(a[lang], b[lang]) for a, b in PLOV_PROGRAM], [x[lang] for x in PLOV_INC], [x[lang] for x in PLOV_EXC], PLOV_FAQ, title, meta)
    m = MT[MT_SLUG[iid]]
    faq = [(f["q"], f["a"]) for f in m["faq"] if "Telegram" not in f["a"]["en"] and "Telegram" not in f["q"]["en"]]
    return (it["desc"][lang], [(p["t"][lang], p["d"][lang]) for p in m["program"]], [x[lang] for x in m["included"]],
            [x[lang] for x in m["notIncluded"]], faq, title, meta)

def page_item(lang, it):
    key = "item:" + it["id"]
    lead, stops, inc, exc, faq, title, meta = item_content(it, lang)
    if it["page"] == "multi":
        parent = ("tours", TOURS_PAGE["h1"][lang])
    else:
        cc = cities_of(it)[0]
        parent = ("city:" + cc, CITIES[cc]["h1"][lang])
    c, c_ld = crumbs(lang, [(parent[1], url(parent[0], lang)), (it["name"][lang], url(key, lang))])
    fq, fq_ld = faq_block(lang, faq, cls="faq")
    trip = trip_ld(it, lang); trip["@context"] = "https://schema.org"
    trip["itinerary"] = {"@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": n + 1, "item": {"@type": "TouristAttraction", "name": a, "description": b}} for n, (a, b) in enumerate(stops)]}
    if it["page"] == "multi":
        rel = [x for x in TOUR_ITEMS if x is not it][:3]
    else:
        rel = [x for x in EXC_ITEMS if x is not it and set(cities_of(x)) & set(cities_of(it))][:3]
    out = head(lang, key, title, meta, it["img"], [c_ld, trip, fq_ld]) + header(lang, key)
    stops_html = "".join(f'<li><h3>{e(a)}</h3><p>{e(b)}</p></li>' for a, b in stops)
    extra = f'<p class="meta-line"><span>{icon("pin")}{e(place_of(it, lang))}</span><span>{icon("clock")}{e(it["dur"][lang])}</span></p><p class="price big">{e(it["price"][lang])}</p><p><a class="btn primary" href="#book">{e(UI2["form_h"][lang])}</a></p>'
    out += hero_block(it["img"], c, it["name"][lang], None, extra, it["name"][lang], "item")
    out += f"""
<section class="wrap detail">
 <div class="detail-main">
  <p class="lead">{e(lead)}</p>
  <h2>{e(UI2['program'][lang])}</h2>
  <ol class="stops">{stops_html}</ol>
  <div class="incl">
   <div><h2>{e(UI['included'][lang])}</h2><ul class="yes">{''.join(f'<li>{e(x)}</li>' for x in inc)}</ul></div>
   <div><h2>{e(UI['not_included'][lang])}</h2><ul class="no">{''.join(f'<li>{e(x)}</li>' for x in exc)}</ul></div>
  </div>
  {fq}
 </div>
 <aside class="pricebox" id="book">
  <p class="label">{e(UI['price'][lang])}</p>
  <p class="price big">{e(it['price'][lang])}</p>
  <h2 class="form-h">{e(UI2['form_h'][lang])}</h2>
  {booking_form(lang, it)}
  <p class="or"><a href="tel:{PHONE_RAW}">{icon('phone')}{PHONE}</a></p>
 </aside>
</section>
<section class="wrap block">
 <h2>{e(UI2['related'][lang])}</h2>
 <div class="cards">{''.join(card(x, lang) for x in rel)}</div>
</section>
"""
    out += footer(lang, [it.get("credit")] + [x.get("credit") for x in rel])
    write(key, lang, out)

# ------------------------------------------------------------------ corporate, services, about, contacts, faq
def page_corporate(lang):
    c, c_ld = crumbs(lang, [(CORPORATE["h1"][lang], url("corporate", lang))])
    svc = {"@context": "https://schema.org", "@type": "Service", "name": CORPORATE["h1"][lang], "description": CORPORATE["meta"][lang],
           "provider": {"@id": SITE + "/#bof"}, "areaServed": {"@type": "Country", "name": "Uzbekistan"}}
    out = head(lang, "corporate", CORPORATE["title"][lang], CORPORATE["meta"][lang], "guide-bukhara-2-days.jpg", [c_ld, svc]) + header(lang, "corporate")
    blocks = "".join(f'<div class="way"><h3>{e(h[lang])}</h3><p>{e(t[lang])}</p></div>' for h, t in CORPORATE["blocks"])
    blocks += "".join(f'<a class="way link" href="{url("svc:" + s, lang)}"><h3>{e(SERVICES[s]["name"][lang])}</h3><p>{e(SERVICES[s]["lead"][lang])}</p></a>' for s in SERVICES)
    out += hero_block("guide-bukhara-2-days.jpg", c, CORPORATE["h1"][lang], CORPORATE["sub"][lang], alt=CORPORATE["photo_cap"][lang])
    out += f"""
<section class="wrap block tight"><div class="ways">{blocks}</div></section>
<section class="tint"><div class="wrap block split">
 <div><h2>{e(CORPORATE['what_h'][lang])}</h2><ul class="yes">{''.join(f'<li>{e(x[lang])}</li>' for x in CORPORATE['what'])}</ul>
</div>
 <div class="formbox"><h3>{e(UI2['form_h_any'][lang])}</h3>{booking_form(lang)}</div>
</div></section>
"""
    out += footer(lang)
    write("corporate", lang, out)

def page_service(lang, s):
    d = SERVICES[s]; m = MTS[d["mt"]]; key = "svc:" + s
    c, c_ld = crumbs(lang, [(GROUPS_NAV[lang], url("corporate", lang)), (d["name"][lang], url(key, lang))])
    faq = [(f["q"], f["a"]) for f in m["faq"] if "Cases" not in f["a"]["en"]]
    fq, fq_ld = faq_block(lang, faq, cls="faq")
    svc = {"@context": "https://schema.org", "@type": "Service", "name": d["name"][lang], "description": d["meta"][lang],
           "provider": {"@id": SITE + "/#bof"}, "areaServed": {"@type": "Country", "name": "Uzbekistan"}}
    out = head(lang, key, d["title"][lang], d["meta"][lang], d["img"], [c_ld, svc, fq_ld]) + header(lang, key)
    out += hero_block(d["img"], c, d["name"][lang], d["lead"][lang])
    out += f"""
<section class="wrap detail">
 <div class="detail-main">
  <h2>{e(m['listTitle'][lang])}</h2><ul class="yes">{''.join(f'<li>{e(x[lang])}</li>' for x in m['items'])}</ul>
  <h2 class="mt">{e(SERVICE_UI['steps'][lang])}</h2><ol class="stops">{''.join(f'<li><p>{e(x[lang])}</p></li>' for x in m['steps'])}</ol>
  {guide_links(lang) if s == "ziyarat-tours" else ""}
  {fq}
 </div>
 <aside class="pricebox" id="book">
  <p class="label">{e(UI['price'][lang])}</p><p class="price">{e(SERVICE_UI['price'][lang])}</p>
  <h2 class="form-h">{e(UI2['form_h_any'][lang])}</h2>
  {booking_form(lang, {'name': d['name']})}
  <p class="or"><a href="tel:{PHONE_RAW}">{icon('phone')}{PHONE}</a></p>
 </aside>
</section>
"""
    out += footer(lang)
    write(key, lang, out)

def page_about(lang):
    c, c_ld = crumbs(lang, [(ABOUT["h1"][lang], url("about", lang))])
    out = head(lang, "about", ABOUT["title"][lang], ABOUT["meta"][lang], "hero-tashkent.jpg", [c_ld]) + header(lang, "about")
    trust = "".join(f'<div class="stat"><p class="stat-n">{e(n[lang])}</p><p>{e(t[lang])}</p></div>' for n, t in UI2["trust"])
    out += hero_block("hero-tashkent.jpg", c, ABOUT["h1"][lang], ABOUT["name"][lang])
    out += f"""
<section class="wrap prose block tight">
 <h2>{e(STORY['h'][lang])}</h2>{"".join(f"<p>{e(x[lang])}</p>" for x in STORY['p'])}
 <h2>{e(STORY['values_h'][lang])}</h2><ul>{"".join(f"<li><strong>{e(t[lang])}:</strong> {e(d[lang])}</li>" for t, d in STORY['values'])}</ul>
 <h2>{e(STORY['why_h'][lang])}</h2><p>{e(STORY['why'][lang])}</p>
 <h2>{e(ABOUT['team_h'][lang])}</h2><p>{e(ABOUT['team'][lang])}</p>
 <h2>{e(ABOUT['partner_h'][lang])}</h2><p>{e(ABOUT['partner'][lang])}</p>
 <p><a class="btn line" href="{url('contacts', lang)}">{e(UI['nav_contacts'][lang])}</a></p>
</section>
<section class="trust"><div class="wrap block"><div class="stats">{trust}</div></div></section>
"""
    out += footer(lang)
    write("about", lang, out)

def page_contacts(lang):
    c, c_ld = crumbs(lang, [(CONTACTS["h1"][lang], url("contacts", lang))])
    lb = {"@context": "https://schema.org", "@type": "ContactPage", "name": CONTACTS["h1"][lang], "mainEntity": {"@id": SITE + "/#bof"}}
    out = head(lang, "contacts", CONTACTS["title"][lang], CONTACTS["meta"][lang], "hero-tashkent.jpg", [c_ld, lb]) + header(lang, "contacts")
    q = urllib.parse.quote("Lashkarbegi 11, Tashkent")
    out += hero_block("hero-tashkent.jpg", c, CONTACTS["h1"][lang], CONTACTS["sub"][lang])
    out += f"""
<section class="wrap block tight split">
 <div class="contact-list">
  <p class="label">{e(UI['call'][lang])}</p><p class="price big"><a href="tel:{PHONE_RAW}">{PHONE}</a></p>
  <p class="label">Telegram</p><p class="price big"><a href="https://t.me/{TG}" rel="noopener">@{TG}</a></p>
  <p>{chat_btns(UI['wa_general'][lang], UI['book'][lang])}</p>
  <p class="label">{e(CONTACTS['office_h'][lang])}</p><p>{e(UI['address'][lang])}</p><p class="label">{e(HOME3['hours_l'][lang])}</p><p>{e(HOME3['hours'][lang])}</p><p class="muted">{e(CONTACTS['near'][lang])}</p>
  <p><a class="btn line" href="https://www.google.com/maps?cid=17826133567465144116" rel="noopener">Google Maps</a> <a class="btn line" href="https://yandex.uz/maps/org/best_of_uzbekistan/101243089483/" rel="noopener">Yandex</a> <a class="btn line" href="https://2gis.uz/tashkent/firm/70000001120711634" rel="noopener">2GIS</a></p>
 </div>
 <div class="formbox"><h3>{e(UI2['form_h_any'][lang])}</h3>{booking_form(lang)}</div>
</section>
<section class="wrap block split company">
 <div>
  <h2>{e(COMPANY['h'][lang])}</h2>
  <p class="muted">{e(COMPANY['sub2'][lang])}</p>
  <dl class="reqs">
   <dt>{e(COMPANY['name_l'][lang])}</dt><dd>{e(COMPANY['name'])}</dd>
   <dt>{e(COMPANY['stir_l'][lang])}</dt><dd>{e(COMPANY['stir'])}</dd>
   <dt>{e(COMPANY['addr_l'][lang])}</dt><dd>{e(COMPANY['addr'][lang])}</dd>
   <dt>{e(COMPANY['cert_l'][lang])}</dt><dd>{e(COMPANY['cert'])}</dd>
   <dt>{e(COMPANY['lic_l'][lang])}</dt><dd>{e(COMPANY['lic'])}<br><span class="muted small">{e(COMPANY['lic_what'][lang])}</span></dd>
  </dl>
  <p class="btns"><a class="btn line" href="/assets/docs/oybek-yusufbek-trans-guvohnoma.pdf" target="_blank" rel="noopener">{e(COMPANY['open'][lang])}</a> <a class="btn line" href="/assets/docs/oybek-yusufbek-trans-litsenziya.pdf" target="_blank" rel="noopener">{e(COMPANY['lic_open'][lang])}</a></p>
 </div>
 <div class="certs">
  <figure><a class="cert" href="/assets/docs/oybek-yusufbek-trans-guvohnoma.pdf" target="_blank" rel="noopener"><img src="/assets/img/guvohnoma-oybek-yusufbek-trans.jpg" alt="{e(COMPANY['alt'][lang])}" width="930" height="1316" loading="lazy"></a><figcaption>{e(COMPANY['cap_cert'][lang])}</figcaption></figure>
  <figure><a class="cert" href="/assets/docs/oybek-yusufbek-trans-litsenziya.pdf" target="_blank" rel="noopener"><img src="/assets/img/litsenziya-oybek-yusufbek-trans.jpg" alt="{e(COMPANY['lic_alt'][lang])}" width="910" height="1287" loading="lazy"></a><figcaption>{e(COMPANY['cap_lic'][lang])}</figcaption></figure>
 </div>
</section>
"""
    out += footer(lang)
    write("contacts", lang, out)

def page_faq(lang):
    c, c_ld = crumbs(lang, [(FAQ_PAGE["h1"][lang], url("faq", lang))])
    fq, fq_ld = faq_block(lang, HOME["faq"] + FAQ_PAGE["extra"], h="")
    out = head(lang, "faq", FAQ_PAGE["title"][lang], FAQ_PAGE["meta"][lang], "hero-samarkand.jpg", [c_ld, fq_ld]) + header(lang, "faq")
    out += hero_block("hero-samarkand.jpg", c, FAQ_PAGE["h1"][lang]) + fq
    out += footer(lang)
    write("faq", lang, out)

# ------------------------------------------------------------------ legal documents
def reqs_block(lang):
    return f"""<dl class="reqs">
 <dt>{e(COMPANY['name_l'][lang])}</dt><dd>{e(COMPANY['name'])}</dd>
 <dt>{e(COMPANY['stir_l'][lang])}</dt><dd>{e(COMPANY['stir'])}</dd>
 <dt>{e(COMPANY['cert_l'][lang])}</dt><dd>{e(COMPANY['cert'])}</dd>
 <dt>{e(COMPANY['addr_l'][lang])}</dt><dd>{e(COMPANY['addr'][lang])}</dd>
 <dt>{e(DOCS_UI['office_l'][lang])}</dt><dd>{e(UI['address'][lang])}</dd>
 <dt>{e(DOCS_UI['phone_l'][lang])}</dt><dd><a href="tel:{PHONE_RAW}">{PHONE}</a></dd>
 <dt>Telegram</dt><dd><a href="https://t.me/{TG}" rel="noopener">@{TG}</a></dd>
 <dt>{e(DOCS_UI['email_l'][lang])}</dt><dd><a href="mailto:info@bofuz.uz">info@bofuz.uz</a></dd>
 <dt>{e(DOCS_UI['hours_l'][lang])}</dt><dd>{e(DOCS_UI['hours'][lang])}</dd>
</dl>"""

def refund_table(lang):
    rows = "".join(f"<tr><td>{e(w[lang])}</td><td><strong>{e(v if isinstance(v, str) else v[lang])}</strong></td></tr>" for w, v in DOCS_UI["r_rows"])
    return f'<table class="refund"><thead><tr><th>{e(DOCS_UI["r_when"][lang])}</th><th>{e(DOCS_UI["r_back"][lang])}</th></tr></thead><tbody>{rows}</tbody></table>'

def doc_body(body, lang):
    h = ""
    for kind, v in body:
        if kind == "h2":
            h += f"<h2>{e(v[lang])}</h2>"
        elif kind == "p":
            h += f"<p>{e(v[lang])}</p>"
        elif kind == "ul":
            h += "<ul>" + "".join(f"<li>{e(x[lang])}</li>" for x in v) + "</ul>"
        elif kind == "refund":
            h += refund_table(lang)
        elif kind == "reqs":
            h += reqs_block(lang)
    return h

def doc_links(lang, skip=None):
    return "".join(f'<a class="way link" href="{url("doc:" + d, lang)}"><h3>{e(DOCS[d]["name"][lang])}</h3><p>{e(DOCS[d]["card"][lang])}</p></a>' for d in DOC_ORDER if d != skip)

def page_documents(lang):
    c, c_ld = crumbs(lang, [(HUB["name"][lang], url("documents", lang))])
    out = head(lang, "documents", HUB["title"][lang], HUB["meta"][lang], "hero-tashkent.jpg", [c_ld]) + header(lang, "documents")
    out += hero_block("hero-tashkent.jpg", c, HUB["h1"][lang], HUB["lead"][lang])
    out += f"""
<section class="wrap block tight"><div class="ways">{doc_links(lang)}</div></section>
<section class="wrap block tight prose"><h2>{e(DOCS_UI['req_h'][lang])}</h2>{reqs_block(lang)}</section>
"""
    out += footer(lang)
    write("documents", lang, out)

def page_doc(lang, d):
    key = "doc:" + d
    D = DOCS[d]
    c, c_ld = crumbs(lang, [(HUB["name"][lang], url("documents", lang)), (D["name"][lang], url(key, lang))])
    out = head(lang, key, D["title"][lang], D["meta"][lang], "hero-tashkent.jpg", [c_ld]) + header(lang, key)
    out += hero_block("hero-tashkent.jpg", c, D["name"][lang], f'{DOCS_UI["edition"][lang]} {DOCS_DATE}')
    out += f"""
<section class="wrap block tight prose doc">{doc_body(D['body'], lang)}</section>
<section class="wrap block tight"><h2>{e(DOCS_UI['other_h'][lang])}</h2><div class="ways">{doc_links(lang, d)}</div></section>
"""
    out += footer(lang)
    write(key, lang, out)

# ------------------------------------------------------------------ guides
def guide_links(lang, skip=None):
    items = "".join(f'<a class="way link" href="{url("guide:" + g["slug"], lang)}"><h3>{e(g["h1"][lang])}</h3><p>{e(g["card"][lang])}</p></a>'
                    for g in GUIDES if g["slug"] != skip)
    return f'<h2 class="mt">{e(GUIDES_PAGE["more_h"][lang])}</h2><div class="ways{" two" if skip else ""}">{items}</div>'

def page_guides(lang):
    c, c_ld = crumbs(lang, [(GUIDES_PAGE["name"][lang], url("guides", lang))])
    il = {"@context": "https://schema.org", "@type": "ItemList", "name": GUIDES_PAGE["h1"][lang],
          "itemListElement": [{"@type": "ListItem", "position": n + 1, "url": SITE + url("guide:" + g["slug"], lang), "name": g["h1"][lang]} for n, g in enumerate(GUIDES)]}
    out = head(lang, "guides", GUIDES_PAGE["title"][lang], GUIDES_PAGE["meta"][lang], "hero-samarkand.jpg", [c_ld, il]) + header(lang, "guides")
    out += hero_block("hero-samarkand.jpg", c, GUIDES_PAGE["h1"][lang], GUIDES_PAGE["intro"][lang])
    cards = "".join(f"""<a class="card" href="{url('guide:' + g['slug'], lang)}">
 <span class="card-img"><img src="/assets/img/{g['img']}" alt="" loading="lazy" width="480" height="360"></span>
 <span class="card-t">{e(g['h1'][lang])}</span>
 <span class="card-row"><span class="card-d">{e(g['card'][lang])}</span></span>
</a>""" for g in GUIDES)
    out += f'<section class="wrap block tight"><div class="cards">{cards}</div></section>'
    out += footer(lang)
    write("guides", lang, out)

def render_body(body, lang):
    h = ""
    for kind, v in body:
        if kind == "h2":
            h += f"<h2>{e(v[lang])}</h2>"
        elif kind == "p":
            h += f"<p>{e(v[lang])}</p>"
        elif kind == "ul":
            h += '<ul class="yes">' + "".join(f"<li>{e(x[lang])}</li>" for x in v) + "</ul>"
        elif kind == "ol":
            h += '<ol class="stops">' + "".join(f"<li><h3>{e(a[lang])}</h3><p>{e(b[lang])}</p></li>" for a, b in v) + "</ol>"
    return h

def page_guide(lang, g):
    key = "guide:" + g["slug"]
    c, c_ld = crumbs(lang, [(GUIDES_PAGE["name"][lang], url("guides", lang)), (g["h1"][lang], url(key, lang))])
    fq, fq_ld = faq_block(lang, g["faq"], cls="faq")
    art = {"@context": "https://schema.org", "@type": "Article", "headline": g["h1"][lang], "description": g["meta"][lang],
           "image": SITE + "/assets/img/" + g["img"], "inLanguage": HTML_LANG[lang], "datePublished": GUIDES_DATE, "dateModified": GUIDES_DATE,
           "author": {"@id": SITE + "/#bof"}, "publisher": {"@id": SITE + "/#bof"}, "mainEntityOfPage": SITE + url(key, lang)}
    trips = [ITEM[i] for i in g["trips"]]
    out = head(lang, key, g["title"][lang], g["meta"][lang], g["img"], [c_ld, art, fq_ld]) + header(lang, key)
    out += hero_block(g["img"], c, g["h1"][lang], g["lead"][lang])
    out += f"""
<section class="wrap detail">
 <div class="detail-main prose">
  {render_body(g['body'], lang)}
  {fq}
  <p class="muted small">{e(GUIDES_PAGE['updated'][lang])}: {GUIDES_DATE}</p>
 </div>
 <aside class="pricebox" id="book">
  <h2 class="form-h">{e(GUIDES_PAGE['plan_h'][lang])}</h2>
  <p class="small">{e(GUIDES_PAGE['plan_p'][lang])}</p>
  {booking_form(lang, {'name': SERVICES['ziyarat-tours']['name']})}
  <p class="or"><a href="tel:{PHONE_RAW}">{icon('phone')}{PHONE}</a></p>
 </aside>
</section>
<section class="wrap block">
 <h2>{e(GUIDES_PAGE['trips_h'][lang])}</h2>
 <div class="cards">{''.join(card(x, lang) for x in trips)}</div>
</section>
<section class="wrap block tight">{guide_links(lang, g['slug'])}</section>
"""
    out += footer(lang, [x.get("credit") for x in trips])
    write(key, lang, out)

# ------------------------------------------------------------------ extras
def sitemap():
    parts = []
    for k in list(dict.fromkeys(SITEMAP)):
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{SITE + url(k, x)}"/>' for x in LANGS)
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE + url(k, "en")}"/>'
        for l in LANGS:
            parts.append(f"<url><loc>{SITE + url(k, l)}</loc><lastmod>{TODAY}</lastmod>{alts}</url>")
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(parts) + "\n</urlset>\n")
    return len(parts)

def llms():
    L = ["# Best of Uzbekistan (BOF), bofuz.uz", "",
         "> Excursions in Tashkent, Samarkand, Bukhara and Khiva and tours across Uzbekistan for foreign travellers, groups and companies. Run by OYBEK-YUSUFBEK TRANS LLC, Tashkent (taxpayer ID 305045730). Price quotes within 24 hours.", "",
         f"Contact: {PHONE} (phone), Telegram @{TG} (https://t.me/{TG}). Office: Tashkent, Lashkarbegi street 11, Makon coworking, 2nd floor. Site languages: English, Russian (/ru/), Uzbek (/uz/).", ""]
    for c in CITY_ORDER:
        L += [f"## {CITIES[c]['name']['en']}", ""]
        for it in [i for i in EXC_ITEMS if c == cities_of(i)[0]]:
            L.append(f"- [{it['name']['en']}]({SITE + url('item:' + it['id'], 'en')}): {it['price']['en']}, {it['dur']['en']}. {it['desc']['en']}")
        L.append("")
    L += ["## Multi-day tours", ""]
    for it in TOUR_ITEMS:
        L.append(f"- [{it['name']['en']}]({SITE + url('item:' + it['id'], 'en')}): {it['price']['en']}, {it['dur']['en']}. {it['desc']['en']}")
    L += ["", "## Groups and companies", "", f"- [Corporate trips for 50–200 people]({SITE + url('corporate', 'en')})"]
    for s in SERVICES:
        L.append(f"- [{SERVICES[s]['name']['en']}]({SITE + url('svc:' + s, 'en')}): {SERVICES[s]['lead']['en']}")
    L += ["", "## Guides", ""]
    for g in GUIDES:
        L.append(f"- [{g['h1']['en']}]({SITE + url('guide:' + g['slug'], 'en')}): {g['meta']['en']}")
    L += ["", "## More", "", f"- [All excursions]({SITE}/excursions/)", f"- [Questions and answers]({SITE}/faq/)", f"- [About]({SITE}/about/)", f"- [Contacts]({SITE}/contacts/)", f"- [Documents: public offer, terms, privacy, cancellation and refund]({SITE}/documents/)"]
    open(os.path.join(ROOT, "llms.txt"), "w").write("\n".join(L) + "\n")

def misc():
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(ROOT, "CNAME"), "w").write("bofuz.uz\n")
    open(os.path.join(ROOT, ".nojekyll"), "w").write("")
    open(os.path.join(ROOT, "2f97c0df360ac8c920ca9215f82aecc6.txt"), "w").write("2f97c0df360ac8c920ca9215f82aecc6")  # IndexNow key (Yandex, Bing)
    PAGES["404"] = "404-tmp/"
    nf = head("en", "404", "Page not found | Best of Uzbekistan", "Page not found.", noindex=True) + header("en", "404") + \
        '<section class="wrap block"><h1>This page does not exist</h1><p class="lead">Try the list of excursions.</p><p><a class="btn primary" href="/excursions/">All excursions</a> <a class="btn line" href="/ru/">Русский</a> <a class="btn line" href="/uz/">Oʻzbekcha</a></p></section>' + footer("en")
    open(os.path.join(ROOT, "404.html"), "w").write(nf)
    del PAGES["404"]

def clean():
    for l in LANGS:
        base = os.path.join(ROOT, PREFIX[l].strip("/"))
        for d in ["excursions", "tours", "services", "tashkent-excursions", "uzbekistan-tours", "corporate", "about", "contacts", "faq", "guides", "documents"] + DOC_ORDER + CITY_ORDER:
            p = os.path.join(base, d)
            if os.path.isdir(p):
                shutil.rmtree(p)

if __name__ == "__main__":
    clean()
    for lang in LANGS:
        page_home(lang); page_catalog(lang); page_tours(lang)
        for c in CITY_ORDER: page_city(lang, c)
        for it in ITEMS: page_item(lang, it)
        page_corporate(lang)
        for s in SERVICES: page_service(lang, s)
        page_about(lang); page_contacts(lang); page_faq(lang)
        page_guides(lang)
        for g in GUIDES: page_guide(lang, g)
        page_documents(lang)
        for d in DOC_ORDER: page_doc(lang, d)
    n = sitemap(); llms(); misc()
    print("pages per language:", len(set(SITEMAP)), "| total urls:", n)
