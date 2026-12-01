#!/usr/bin/env python3
"""Builds every page of the Rento Fun concept site. Run: python3 tools/build.py
Facts: tools/products.py. Map: js/map-data.js. Photos: img/ (+ img/CREDITS.json)."""
import json, html, pathlib, sys, time
V = str(int(time.time()))
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from products import P, BYSLUG, ICONS
_ICODIR = pathlib.Path(__file__).parent / "icons"
def ICON(name):
    svg = (_ICODIR / f"{name}.svg").read_text().strip()
    return svg.replace("<svg ", '<svg class="ph-i" aria-hidden="true" ', 1)
for _k, _n in {"atv":"jeep","car":"car-profile","bus":"bus","park":"tree-palm","star":"star","moto":"motorcycle","scooter":"scooter","bike":"bicycle","van":"van"}.items():
    ICONS[_k] = ICON(_n)

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT / "img"
WA, PHONE = "5997862131", "+599 786 2131"
E = html.escape

CREDITS = {}
if (IMG / "CREDITS.json").exists():
    for c in json.loads((IMG / "CREDITS.json").read_text()):
        CREDITS[c["file"].split("img/")[-1]] = c

def pick(*cands):
    """First existing image (relative to img/). Globs allowed."""
    for c in cands:
        hits = sorted(IMG.glob(c)) if any(ch in c for ch in "*?[") else ([IMG / c] if (IMG / c).exists() else [])
        if hits: return str(hits[0].relative_to(IMG))
    return None

def credit(path, r=""):
    c = CREDITS.get(path)
    if not c or not any(k in c.get("source_url","") for k in ("unsplash","pexels")): return ""
    return f'<span class="credit">Photo: {E(c.get("photographer","") or "")}</span>'

# card image (their own photos first) and hero image (big landscape first)
CARD = {
 "atv-east-coast": ["guests/atv-utv-trail.jpg", "341374.jpg"], "utv-four-seater": ["guests/utv-red-zforce.jpg", "341372.jpg"],
 "cruise-day-beach-escape": ["317446.jpg"], "land-rover-off-road": ["315123.jpg"],
 "party-bus-history-tour": ["guests/party-buses.jpg"], "washington-park-day-tour": ["stock/washington-park.jpg"],
 "private-highlights-tour": ["stock/slave-huts.jpg"], "harley-davidson": ["stock/coast-road.jpg"],
 "cruise-day-scooter": ["guests/scooters-lineup.jpg"], "bike-rental": ["stock/kralendijk.jpg"],
 "mini-van": ["stock/kunuku.jpg"], "private-transport": ["stock/kralendijk-2.jpg"],
}
HERO = {
 "atv-east-coast": ["stock/east-coast.jpg"], "utv-four-seater": ["guests/fleet-lineup.jpg"],
 "land-rover-off-road": ["stock/onima-trail.jpg"], "cruise-day-beach-escape": ["stock/kralendijk-2.jpg"],
 "party-bus-history-tour": ["stock/salt-hills.jpg"], "washington-park-day-tour": ["stock/washington-park.jpg"],
 "private-highlights-tour": ["stock/slave-huts.jpg"], "harley-davidson": ["stock/coast-road.jpg"],
 "cruise-day-scooter": ["guests/scooters-lineup.jpg"], "bike-rental": ["stock/kralendijk.jpg"],
 "mini-van": ["stock/kunuku.jpg"], "private-transport": ["stock/kralendijk-2.jpg"],
}
card_img = {p["slug"]: pick(*CARD.get(p["slug"], [])) for p in P}
hero_img = {p["slug"]: pick(*HERO.get(p["slug"], [])) or card_img[p["slug"]] for p in P}

SCENES = [
 ("lagun|The windward East Coast", ["stock/east-coast.jpg"], "Where the trade winds hit land.",
  "The windward coast is all surf, rock and cactus. No hotels. No crowds. Just the trail.", ["atv-east-coast","utv-four-seater","land-rover-off-road"]),
 ("indian-drawings|The Onima trail", ["stock/onima-trail.jpg"], "Old drawings at the end of a dirt track.",
  "The Indian inscriptions at Onima. Getting there is half the fun.", ["atv-east-coast","land-rover-off-road"]),
 ("caves|A cave stop on the ATV route", ["guests/atv-cave-stop.jpg"], "Park the ATV under the rock.",
  "The caves near Spelonk. Keep a look out for goats, iguanas and donkeys.", ["atv-east-coast","utv-four-seater"]),
 ("pekelmeer", ["stock/flamingos.jpg"], "Pink water. Pink birds.",
  "The Pekelmeer is a flamingo sanctuary. The salt pans glow pink in the sun.", ["party-bus-history-tour"]),
 ("salt-hills", ["stock/salt-hills-3.jpg", "stock/salt-hills.jpg"], "Hills made of salt.",
  "White salt hills, the old slave huts and two centuries of island history.", ["party-bus-history-tour","private-highlights-tour"]),
 ("willemstoren-lighthouse", ["stock/lighthouse.jpg"], "The lighthouse at the south tip.",
  "Willemstoren stands where the salt pans meet the sea. Then it's beach time at Sorobon.", ["party-bus-history-tour"]),
 ("washington-park-gate|Washington Slagbaai National Park", ["stock/washington-park.jpg"], "The north is a national park.",
  "Rincon, iguanas, cactus forest and Boka Slagbaai. A full day by Land Rover, lunch included.", ["washington-park-day-tour"]),
]

def is_tall(path):
    import subprocess
    o = subprocess.run(["sips","-g","pixelWidth","-g","pixelHeight",str(path)],capture_output=True,text=True).stdout.split()
    try: return int(o[o.index("pixelHeight:")+1]) > int(o[o.index("pixelWidth:")+1])
    except Exception: return False


# Real Tripadvisor reviews, read 2026-12-01. Excerpts verbatim, trimmed with an ellipsis.
TA_URL = "https://www.tripadvisor.com/Attraction_Review-g147268-d24126552-Reviews-Rento_Fun_Adventures-Kralendijk_Bonaire.html"
TA_SCORE, TA_COUNT = "4.3", 71
ATV_UTV = ["atv-east-coast","utv-four-seater"]
BUS = ["party-bus-history-tour"]
REVIEWS = [
 ("Derrick","Denver, Colorado","Aug 2026",ATV_UTV,"Riding up and down the coast, taking in the beautiful scenery, visiting a lighthouse, and exploring a cave made for an unforgettable adventure."),
 ("MrsCar","East Haven, Connecticut","May 2026",BUS,"This excursion was very easy to find the place to be to meet when we got off the cruise. … Price was much cheaper than what the cruise ship offered."),
 ("Melanie B","Royse City, Texas","Jul 2026",ATV_UTV,"We stopped at a cave with bats, a lighthouse, a beautiful view and were informed on a lot of the island. I don’t think there is an easier way to see that part of the island than by UTV."),
 ("Stacey C","","May 2026",ATV_UTV,"Excellent communication! Picked us up, had the gear we ordered ready upon arrival and off we went. … Very knowledgeable and made sure we all stayed safe and had fun."),
 ("Steve and Angie","Ohio","Oct 2026",BUS,"Very professional. Gave us a great tour and a lot of information and history of the island. Would highly recommend."),
 ("Lineke B","","Jun 2026",ATV_UTV,"Amazing tour over the east part of Bonaire. Very knowledgable guide Nixon. We had a great time!"),
]
def stars_svg():
    v = float(TA_SCORE); out = ""
    for i in range(5):
        pct = max(0, min(1, v - i)) * 100
        out += f'<svg viewBox="0 0 24 24"><defs><linearGradient id="g{i}"><stop offset="{pct:.0f}%" stop-color="#00AA6C"/><stop offset="{pct:.0f}%" stop-color="transparent"/></linearGradient></defs><circle cx="12" cy="12" r="10" fill="url(#g{i})" stroke="#00AA6C" stroke-width="2"/></svg>'
    return '<span class="stars" aria-hidden="true">' + out + '</span>'
def review_cards(items, r=""):
    out = ""
    for name, place, when, slugs, text in items:
        tour = BYSLUG[slugs[0]]["name"] if len(slugs)==1 else "ATV and UTV tour"
        out += f'''<figure class="rv reveal"><blockquote>{E(text)}</blockquote><figcaption><b>{E(name)}</b>{(" · "+E(place)) if place else ""}<span>{E(tour)} · {E(when)}</span></figcaption></figure>'''
    return out
def reviews_block(items, r="", head="What guests say"):
    if not items: return ""
    return f'''<section class="reviews"><div class="wrap"><div class="head"><h2>{head}</h2><a class="ta" href="{TA_URL}" target="_blank" rel="noopener"><b>{TA_SCORE}</b>{stars_svg()}<span>{TA_COUNT} reviews on Tripadvisor →</span></a></div>
<div class="rvgrid">{review_cards(items, r)}</div></div></section>'''

def url(p, r=""): return f'{r}{"tour" if p["kind"]=="tour" else "rent"}/{p["slug"]}.html'
def money(v): return "Ask" if v is None else f"${v:,.2f}".replace(".00","")
def price_html(p):
    return '<span class="price req"><small>Rates</small>On request</span>' if p["price"] is None else f'<span class="price"><small>From</small>{money(p["price"])}</span>'

def card(p, r):
    im = card_img[p["slug"]]
    ph = f'<img src="{r}img/{im}" alt="{E(p["name"])}" loading="lazy">' if im else ICONS[p["icon"]]
    flag = '<span class="flag">Most booked</span>' if p.get("hot") else ""
    return f'''<a class="tour reveal" href="{url(p,r)}"><div class="ph{"" if im else " art"}">{ph}{flag}<div class="mini-map" data-route="{p["slug"]}" hidden></div></div>
<div class="bd"><span class="meta">{E(p["durtxt"])} · {E(p["unit"]) if p["price"] else "rates on request"}</span><h3>{E(p["name"])}</h3><p>{E(p["short"])}</p>
<div class="row">{price_html(p)}<span class="go">Book →</span></div></div></a>'''

LOGO = '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="#0B2530"/><path d="M6 20c4-8 8-10 11-6s6 2 9-4" fill="none" stroke="#E05A24" stroke-width="2.6" stroke-linecap="round"/><circle cx="23" cy="11" r="2.2" fill="#EF7F95"/></svg>'
NAV = [("tours.html","Tours"),("rentals.html","Rentals"),("cruise-passengers.html","Cruise passengers"),("transportation.html","Transport"),("faq.html","FAQ"),("contact.html","Contact")]

def page(title, desc, body, r="", active="", slug="", ogimg=None):
    nav = "".join(f'<a href="{r}{h}"{" class=on" if h==active else ""}>{t}</a>' for h,t in NAV)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#0B2530">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=DM+Mono:wght@400;500&family=Figtree:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}css/site.css?v={V}">
</head>
<body data-root="{r}" data-slug="{slug}">
<header class="top"><div class="wrap">
<a class="logo" href="{r}index.html">{LOGO}Rento<span>Fun</span></a>
<nav class="nav" id="nav">{nav}</nav>
<a class="btn sm" href="{r}cruise-passengers.html">Plan my port day</a>
<button class="burger" aria-label="Menu" aria-controls="nav" aria-expanded="false"><svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
</div></header>
{body}
<footer><div class="wrap">
<div><a class="logo" href="{r}index.html">{LOGO}Rento<span style="color:var(--flamingo)">Fun</span></a>
<p>Tours and rentals on Bonaire since 1999.<br>Kaya Djabou #10, Kralendijk.<br>Booth left of the cruise terminal.</p></div>
<div><h4>Tours</h4>{"".join(f'<a href="{url(p,r)}">{E(p["name"])}</a>' for p in P if p["kind"]=="tour")}</div>
<div><h4>Rentals</h4>{"".join(f'<a href="{url(p,r)}">{E(p["name"])}</a>' for p in P if p["kind"]!="tour")}</div>
<div><h4>Contact</h4><a href="https://wa.me/{WA}">WhatsApp {PHONE}</a><a href="tel:+5997177790">+599 717 7790</a><a href="mailto:reservation@rentofun.com">reservation@rentofun.com</a><a href="https://www.tripadvisor.com/Attraction_Review-g147268-d24126552-Reviews-Rento_Fun_Adventures-Kralendijk_Bonaire.html">Tripadvisor</a><a href="https://www.facebook.com/profile.php?id=100090632093420">Facebook</a></div>
<div class="fine">Concept by Salty Code Studio. Not the live Rento Fun website. Prices from rentofun.com, November 2026. Landscape photos via Unsplash and Pexels. Guest photos from Rento Fun's own pages.</div>
</div></footer>
<script src="{r}js/data.js?v={V}"></script>
<script src="{r}js/map-data.js?v={V}" onerror="window.RF_MAP=null"></script>
<script src="{r}js/app.js?v={V}"></script>
</body></html>'''

def lis(items, cls="ticks"):
    return f'<ul class="{cls}">' + "".join(f"<li>{E(i)}</li>" for i in items) + "</ul>" if items else ""

def product_page(p):
    r = "../"
    days = "Mon to Sat" if p["days"]==[0,1,2,3,4,5] else ("Sundays" if p["days"]==[6] else "Daily")
    clock = ", ".join(t for t in p["times"] if ":" in t)
    facts = [x for x in [p["durtxt"], days + (f" · {clock}" if clock else ""), p["age"]] if x]
    crumbs = {"tour":("tours.html","Tours"),"rent":("rentals.html","Rentals"),"transport":("transportation.html","Transport")}[p["kind"]]
    hi = hero_img[p["slug"]]
    heroimg = f'<img class="bg" src="{r}img/{hi}" alt="">' + credit(hi) if hi else ""
    own = [x for x in [card_img[p["slug"]]] if x and x != hi and not x.startswith("stock/")]
    imgs = "".join('<img src="%simg/%s" alt="%s" loading="lazy">' % (r, x, E(p["name"])) for x in own)
    gallery = f'<h2>On the trail</h2><div class="gallery">{imgs}</div>' if own else ""
    route = ""
    if p["route"]:
        route = f'''<h2>{"The route" if p["kind"]=="tour" else "Stops"}</h2><div class="routebox"><div class="m" data-bigroute="{p["slug"]}"></div>{lis(p["route"], "route-list")}</div>'''
    split = ""
    if p["incl"] or p["wear"]:
        split = f'''<div class="split"><div>{"<h2>Included</h2>"+lis(p["incl"]) if p["incl"] else ""}</div><div>{("<h2>"+("Bring and wear" if p["kind"]=="tour" else "What you need")+"</h2>"+lis(p["wear"])) if p["wear"] else ""}</div></div>'''
    notes = "".join(f'<div class="note">{E(n)}</div>' for n in p["notes"])
    body = f'''<section class="phero">{heroimg}<div class="wrap">
<div class="crumbs"><a href="{r}index.html">Home</a> / <a href="{r}{crumbs[0]}">{crumbs[1]}</a></div>
<h1>{E(p["name"])}</h1><p>{E(p["short"])}</p>
<div class="facts">{"".join(f"<span>{E(f)}</span>" for f in facts)}<span>{"From "+money(p["price"])+" "+E(p["unit"]) if p["price"] else "Rates on request"}</span></div></div></section>
<main class="wrap"><div class="product"><article>
<h2>About</h2>{"".join(f"<p>{E(b)}</p>" for b in p["body"])}{route}{split}{notes}{gallery}{"".join(review_cards([x for x in REVIEWS if p["slug"] in x[3]][:3], r)).join(['<h2>What guests say</h2><div class="rvgrid one">','</div><p class="talink"><a href="'+TA_URL+'" target="_blank" rel="noopener">'+TA_SCORE+' from '+str(TA_COUNT)+' reviews on Tripadvisor →</a></p>']) if any(p["slug"] in x[3] for x in REVIEWS) else ""}
</article><aside class="book" id="book"></aside></div></main>'''
    return page(f'{p["name"]} · Rento Fun Bonaire', p["short"], body, r, crumbs[0], p["slug"])

def listing(fname, title, h1, lead, items, active):
    body = f'''<main class="wrap"><div class="crumbs"><a href="index.html">Home</a> / {E(title)}</div>
<div class="pagehead"><h1>{h1}</h1><p>{E(lead)}</p></div>
<div class="tours" style="padding-bottom:96px">{"".join(card(p,"") for p in items)}</div></main>'''
    (ROOT/fname).write_text(page(f"{title} · Rento Fun Bonaire", lead, body, "", active))

def home():
    tours = [p for p in P if p["kind"]=="tour"]
    picker = "".join(f'<button type="button" data-route="{p["slug"]}" aria-pressed="false"><span class="dot">{ICONS[p["icon"]]}</span><span><b>{E(p["name"].split(",")[0])}</b><small>{E(p["durtxt"])} · from {money(p["price"])}</small></span><span class="fitmark" hidden></span></button>' for p in tours)
    scenes = ""
    for stopkey, cands, h, line, slugs in SCENES:
        stop, _, area = stopkey.partition("|")
        im = pick(*cands)
        if not im: continue
        links = "".join(f'<a href="{url(BYSLUG[s])}">{E(BYSLUG[s]["name"])} →</a>' for s in slugs)
        tall = is_tall(IMG/im)
        ph = (f'<div class="sc-ph tall"><img class="fill" src="img/{im}" alt="" aria-hidden="true" loading="lazy"><img src="img/{im}" alt="" loading="lazy">{credit(im)}</div>' if tall
              else f'<div class="sc-ph"><img src="img/{im}" alt="" loading="lazy">{credit(im)}</div>')
        scenes += f'''<article class="stopcard" data-stopcard="{stop}">{ph}<div class="sc-bd">
<div class="coord" data-stop="{stop}" data-area="{E(area)}"><svg viewBox="0 0 24 24"><path d="M12 21s-7-6.3-7-11a7 7 0 0 1 14 0c0 4.7-7 11-7 11Z"/><circle cx="12" cy="10" r="2.5"/></svg><span></span></div>
<h3>{E(h)}</h3><p>{E(line)}</p><div class="on-tours">{links}</div></div></article>'''
    guests = sorted(str(x.relative_to(IMG)) for x in (IMG/"guests").glob("*.jpg") if "selfie" not in x.name) if (IMG/"guests").exists() else []
    own = guests + [x for x in ["341374.jpg","341372.jpg","317446.jpg","315123.jpg"] if (IMG/x).exists()]
    reel = "".join(f'<figure><img src="img/{x}" alt="Rento Fun guests on tour" loading="lazy"></figure>' for x in own) * 2
    rentals = [BYSLUG[s] for s in ["cruise-day-scooter","harley-davidson","bike-rental","mini-van"]]
    body = f'''<section class="hero"><div class="wrap"><div>
<h1>Bonaire tours and rentals, <em>right at the cruise pier.</em></h1>
<p class="lead">ATV, UTV, Land Rover and island tours. Scooters, Harleys and bikes to rent. Local guides since 1999.</p>
<form class="dock" id="dock"><h2>When is your port day?</h2>
<div class="row"><div><label for="dd">Date</label><input type="date" id="dd"></div>
<div><label for="da">Ship docks</label><input type="time" id="da" value="08:00"></div>
<div><label for="db">All aboard</label><input type="time" id="db" value="17:00"></div></div>
<div class="out"><p><b id="fitcount">–</b><span id="fittext">tours fit your day</span></p><a class="btn" href="cruise-passengers.html" id="fitlink">See what fits</a></div></form>
</div>
<div><div class="mapcard" id="mapcard"><div class="maplegend"><div class="ttl" id="maptitle">Every route starts at the pier<small id="mapsub">Tap a tour to trace it. Tap a stop to see it.</small></div></div></div>
<div class="picker" id="picker">{picker}</div>
<div class="mapnote"><span id="mapnote">Pick a tour to see where it goes.</span><a id="maplink" href="tours.html">All tours →</a></div></div>
</div></section>

<section class="stops"><div class="wrap stops-intro"><h2>Where the tours go</h2>
<p>Salt flats, flamingos, caves and the East Coast. Scroll and the map follows.</p></div>
<div class="wrap stopsplit"><div class="stopmap" id="stopmap"></div><div class="stoplist">{scenes}</div></div></section>

<section class="block" id="tours"><div class="wrap"><div class="head"><h2>Tours</h2><p>Small groups. Local guides. Real prices before you book.</p></div>
<div class="tours">{"".join(card(p,"") for p in tours[:6])}</div>
<p style="margin-top:28px"><a class="btn ghost" href="tours.html">All tours and the Harley ride</a></p></div></section>

{reviews_block(REVIEWS)}

{f'<section class="guests"><div class="wrap head"><h2>Guest photos</h2><p>Taken on our tours by guests and crew.</p></div><div class="reel">{reel}</div></section>' if own else ""}

<section class="block rentals"><div class="wrap"><div class="head"><h2>Rentals</h2><p>Scooters, Harleys, bikes and vans. Pick up near the pier.</p></div>
<div class="rgrid">{"".join(f'<a class="rent reveal" href="{url(p)}">{ICONS[p["icon"]]}<h3>{E(p["name"])}</h3><p>{E(p["short"])}</p><div class="row">{price_html(p)}<span class="go">→</span></div></a>' for p in rentals)}</div></div></section>

<section class="block wear"><div class="wrap"><div><h2>What to wear on the ATV</h2><p>The East Coast roads are dirt. Bring these.</p></div>
<div class="kit">
<div><span class="ic">{ICON("hoodie")}</span>Long sleeves</div>
<div><span class="ic">{ICON("sneaker")}</span>Closed shoes</div>
<div><span class="ic">{ICON("sunglasses")}</span>Eye protection</div>
<div><span class="ic">{ICON("face-mask")}</span>Mouth and nose cover</div>
<div><span class="ic">{ICON("sun")}</span>Sunblock</div>
<div><span class="ic">{ICON("drop")}</span>We bring the water</div>
</div></div></section>

<section class="cta"><svg class="waves" viewBox="0 0 1200 120" preserveAspectRatio="none"><path d="M0 60c100-40 200 40 300 0s200-40 300 0 200 40 300 0 200-40 300 0v60H0z" fill="#fff"/></svg>
<div class="wrap"><h2>Send us your ship and date</h2><p>We reply with the tours that fit your day.</p>
<a class="btn" href="https://wa.me/{WA}?text={E("Hi Rento Fun! My ship docks in Bonaire on ")}">WhatsApp us</a>
<a class="btn ghost" href="cruise-passengers.html">Plan my port day</a></div></section>'''
    (ROOT/"index.html").write_text(page("Rento Fun Adventures · Bonaire tours and rentals",
        "ATV, Land Rover and island tours on Bonaire since 1999. Meet us left of the cruise terminal. Scooter, bike and Harley rentals.", body))

VEH = [
 ("cruise-day-scooter", "flamingo", "guests/scooters-lineup.jpg", "scooter",
  [("Engine","Yamaha Zuma 50cc"),("Max load","143 kg"),("Age","21+"),("Deposit","$300"),("Return","By 16:00")],
  "Helmet, map, lock, fuel and liability insurance included."),
 ("harley-davidson", "ink", None, "motorcycle",
  [("Ride","Solo or guided"),("Age","18+"),("Licence","Full, valid"),("Deposit","$1,000")],
  "Bring a major credit card for the deposit."),
 ("bike-rental", "cactus", None, "bicycle",
  [("Models","City or pro mountain"),("Rates","On request")],
  "Flat coast roads and a sea breeze."),
 ("mini-van", "sand", None, "van",
  [("Seats","Up to 11"),("Rate","$120 per day"),("Licence","Valid driver's licence")],
  "One van for the whole family or group."),
]
CMP = [("Driver's licence","Yes","Full licence","Ask us","Yes"),
       ("Minimum age","21+","18+","Ask us","Ask us"),
       ("Deposit","$300","$1,000","Ask us","Ask us"),
       ("Payment for deposit","Mastercard, Visa, Diners or cash","Major credit card","Ask us","Ask us"),
       ("Riding experience","Motorcycle experience","Ask us","Ask us","Ask us"),
       ("Fuel included","Yes","Ask us","No fuel needed","Ask us")]

def rentals():
    rows = ""
    for slug, tone, photo, icon, specs, note in VEH:
        p = BYSLUG[slug]
        media = f'<img src="img/{photo}" alt="{E(p["name"])}" loading="lazy">' if photo and (IMG/photo).exists() else f'<div class="vicon">{ICON(icon)}</div>'
        rows += f'''<article class="vrow tone-{tone} reveal"><a class="vmedia" href="{url(p)}">{media}</a>
<div class="vbody"><h2>{E(p["name"])}</h2><p>{E(p["short"])}</p>
<dl class="vspec">{"".join(f"<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>" for k,v in specs)}</dl><p class="vnote">{E(note)}</p></div>
<div class="vbuy">{price_html(p)}<span class="unit">{E(p["unit"]) if p["price"] and p["unit"]!="from" else ""}</span><a class="btn" href="{url(p)}">Reserve</a><a class="vmore" href="{url(p)}">Check dates →</a></div></article>'''
    head = "".join(f"<th>{E(BYSLUG[s]['name'].replace(' Tours & Rental','').replace(' Rental',''))}</th>" for s,*_ in VEH)
    table = "".join(f"<tr><th>{E(r[0])}</th>" + "".join(f"<td{' class=ask' if c=='Ask us' else ''}>{E(c)}</td>" for c in r[1:]) + "</tr>" for r in CMP)
    body = f'''<main><div class="wrap"><div class="crumbs"><a href="index.html">Home</a> / Rentals</div>
<div class="pagehead"><h1>Rentals</h1><p>Scooters, Harleys, bikes and vans. Pick up at our booth next to the cruise terminal.</p></div>
<div class="pickup">
<div><span class="ic">{ICON("map-pin")}</span><b>Booth by the terminal</b><span>Exit the terminal, turn left along the tents.</span></div>
<div><span class="ic">{ICON("clock")}</span><b>09:00 to 16:00</b><span>Booth hours on ship days. Office 09:00 to 17:00.</span></div>
<div><span class="ic">{ICON("calendar-check")}</span><b>Reserve ahead</b><span>Pick a date, we confirm on WhatsApp.</span></div></div>
<div class="vlist">{rows}</div>
<div class="cmp"><h2>What you need</h2><p>Bring these to the booth and you ride the same day.</p>
<div class="cmp-scroll"><table><thead><tr><th></th>{head}</tr></thead><tbody>{table}</tbody></table></div></div>
</div></main>'''
    (ROOT/"rentals.html").write_text(page("Rentals · Rento Fun Bonaire", "Scooter, Harley Davidson, bike and mini van rental by the Bonaire cruise terminal.", body, "", "rentals.html"))

def cruise():
    body = f'''<main class="wrap"><div class="crumbs"><a href="index.html">Home</a> / Cruise passengers</div>
<div class="pagehead"><h1>What fits my ship?</h1><p>Enter your port day. We check every tour against all aboard, with an hour of margin.</p></div>
<form class="planner" id="planner">
<div><label for="pd">Port day</label><input type="date" id="pd" required></div>
<div><label for="pa">Ship docks</label><input type="time" id="pa" value="08:00" required></div>
<div><label for="pb">All aboard</label><input type="time" id="pb" value="17:00" required></div>
<button class="btn" type="submit">Show my options</button></form>
<div class="fit" id="fit" style="padding-bottom:40px"></div>
<div class="two"><div class="card"><h3>Find the booth</h3><p>Exit the cruise terminal and turn left, from either terminal. Walk along the tents to the Rento Fun booth. Show your ticket and get your wristband.</p></div>
<div class="card"><h3>Before you go</h3><ul class="ticks"><li>Bring your SeaPass and a card</li><li>Swimwear under your clothes for beach tours</li><li>Closed shoes and eye protection for ATV and UTV</li><li>Scooter rentals return by 16:00</li></ul></div></div></main>'''
    (ROOT/"cruise-passengers.html").write_text(page("Cruise passengers · Rento Fun Bonaire", "Check which Rento Fun tours fit your ship's port hours in Bonaire.", body, "", "cruise-passengers.html"))

FAQ = [
 ("Where do I meet you as a cruise passenger?","Exit the cruise terminal and turn left along the tents. Our booth is there. Show your ticket voucher and we give you a wristband."),
 ("I'm staying at a hotel. Do you pick up?","Yes. Call or email us 48 hours before your tour to confirm your pickup location. Coming with your own car? We send you the route to the Lagun departure point."),
 ("How old do I need to be?","ATV and UTV drivers are 18+, younger riders come along with an adult. Scooter renters are 21+ with motorcycle experience. Harley riders are 18+ with a full licence."),
 ("What should I wear on the ATV or UTV?","Closed shoes, a mouth and nose cover, eye protection and long sleeves for the sun. We sell goggles and dust masks as add-ons."),
 ("What do I need to rent a scooter?","A valid driver's licence, Mastercard, Visa or Diners, and a USD 300 deposit in card or cash. Without a licence or a working card the reservation is cancelled and one rental day is charged."),
 ("What do I need to rent a Harley?","A full valid driver's licence, a major credit card and a USD 1,000 security deposit."),
 ("Is the national park fee included?","No. The Washington Park tour includes lunch and drinks. The STINAPA nature fee is paid separately."),
 ("Do you take big groups?","Yes. Our buses seat more than 200 guests, so cruise groups and events are welcome."),
 ("Should I tip?","Tips are never required, but always appreciated for a job well done."),
]
def faq():
    body = f'''<main class="wrap"><div class="crumbs"><a href="index.html">Home</a> / FAQ</div>
<div class="pagehead"><h1>Questions</h1><p>Still stuck? WhatsApp us on {PHONE}. We answer fast.</p></div>
<div style="max-width:820px;padding-bottom:96px">{"".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q,a in FAQ)}</div></main>'''
    (ROOT/"faq.html").write_text(page("FAQ · Rento Fun Bonaire", "Meeting point, ages, deposits and what to wear.", body, "", "faq.html"))

def contact():
    body = f'''<main class="wrap"><div class="crumbs"><a href="index.html">Home</a> / Contact</div>
<div class="pagehead"><h1>Talk to us</h1><p>The office is open 09:00 to 17:00. The cruise booth is open 09:00 to 16:00 on ship days.</p></div>
<div class="two"><div class="card"><h3>Send a message</h3>
<form id="contactform"><div class="fld"><label for="cn">Name</label><input id="cn" required autocomplete="name"></div>
<div class="fld"><label for="cm">How can we help?</label><textarea id="cm" rows="5" required placeholder="Ship name, date, group size..."></textarea></div>
<button class="btn" type="submit">Send on WhatsApp</button></form></div>
<div class="card"><h3>Reach us</h3><ul class="ticks">
<li>WhatsApp <a href="https://wa.me/{WA}">{PHONE}</a></li>
<li>Phone <a href="tel:+5997177790">+599 717 7790</a>, <a href="tel:+5997172408">717 2408</a>, <a href="tel:+5997177166">717 7166</a></li>
<li><a href="mailto:reservation@rentofun.com">reservation@rentofun.com</a></li>
<li><a href="mailto:info@rentofun.com">info@rentofun.com</a></li>
<li>Kaya Djabou #10, Kralendijk, Bonaire</li></ul>
<p style="margin-top:18px"><a class="btn ghost" href="https://www.google.com/maps/search/?api=1&query=Kaya+Djabou+10+Kralendijk+Bonaire">Open in Maps</a></p></div></div></main>'''
    (ROOT/"contact.html").write_text(page("Contact · Rento Fun Bonaire", "WhatsApp, phone and address for Rento Fun Adventures in Kralendijk.", body, "", "contact.html"))

def main():
    (ROOT/"tour").mkdir(exist_ok=True); (ROOT/"rent").mkdir(exist_ok=True)
    data = [dict(p, img=card_img[p["slug"]]) for p in P]
    SP = {k: pick(*v) for k, v in {
        "cruise-pier": ["stock/kralendijk-2.jpg"], "kralendijk": ["stock/kralendijk.jpg"], "fort-oranje": ["stock/kralendijk.jpg"],
        "lagun": ["stock/east-coast.jpg"], "lagun-departure": ["guests/fleet-lineup.jpg"], "indian-drawings": ["stock/onima-trail.jpg"],
        "caves": ["guests/atv-cave-stop.jpg"], "willemstoren-lighthouse": ["stock/lighthouse.jpg"], "bolivia-plantation": ["stock/kunuku.jpg"],
        "pekelmeer": ["stock/flamingos.jpg"], "salt-hills": ["stock/salt-hills-3.jpg"], "slave-huts": ["stock/slave-huts.jpg"],
        "seru-largu": ["stock/seru-largu.jpg"], "washington-park-gate": ["stock/washington-park.jpg"], "boka-slagbaai": ["stock/washington-park.jpg"],
        "te-amo-beach": ["317446.jpg"],
    }.items()}
    (ROOT/"js"/"data.js").write_text("window.RF=" + json.dumps({"wa":WA,"products":data}, ensure_ascii=False) + ";\nwindow.RF_STOP_PHOTOS=" + json.dumps({k:v for k,v in SP.items() if v}) + ";\n")
    for p in P: (ROOT/url(p)).write_text(product_page(p))
    home()
    listing("tours.html","Tours","Tours","Off-road, on the bus or by the beach. Every tour starts at the cruise pier or your hotel.",
            [p for p in P if p["kind"]=="tour" or p.get("intour")], "tours.html")
    rentals()
    listing("transportation.html","Transport","Transport","Airport transfers, private drivers and shuttles for any group size.",
            [BYSLUG["private-transport"], BYSLUG["mini-van"]], "transportation.html")
    cruise(); faq(); contact()
    print("built", len(P), "product pages + 7 pages |", sum(1 for v in card_img.values() if v), "card photos |", sum(1 for v in hero_img.values() if v), "hero photos")

if __name__ == "__main__":
    main()
