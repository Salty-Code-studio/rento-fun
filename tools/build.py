#!/usr/bin/env python3
"""Builds every page of the Rento Fun concept site from one product list.
All facts come from rentofun.com (read 2026-11-30). Run: python3 tools/build.py"""
import json, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
WA = "5997862131"           # WhatsApp listed on rentofun.com
PHONE = "+599 786 2131"
E = html.escape

ICONS = {
  "atv": '<svg viewBox="0 0 24 24"><circle cx="6" cy="17" r="3"/><circle cx="18" cy="17" r="3"/><path d="M9 17h6M6 14l3-6h6l3 6"/></svg>',
  "bus": '<svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="11" rx="2"/><path d="M3 11h18M8 5v6M16 5v6"/><circle cx="7.5" cy="18" r="1.6"/><circle cx="16.5" cy="18" r="1.6"/></svg>',
  "park": '<svg viewBox="0 0 24 24"><path d="M12 3v18M12 8c-3-3-6-2-7 0 3 0 5 1 7 3M12 8c3-3 6-2 7 0-3 0-5 1-7 3M12 13c-2-2-5-2-6 0 2 0 4 1 6 2M12 13c2-2 5-2 6 0-2 0-4 1-6 2"/></svg>',
  "star": '<svg viewBox="0 0 24 24"><path d="m12 3 2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.4 6.7 19.4l1.2-6L3.4 9.3l6-.7z"/></svg>',
  "moto": '<svg viewBox="0 0 24 24"><circle cx="5" cy="17" r="3"/><circle cx="19" cy="17" r="3"/><path d="M8 17h8l3-5-5-1-3 3H7M14 11l-2-4h3"/></svg>',
  "scooter": '<svg viewBox="0 0 24 24"><circle cx="5" cy="17" r="3"/><circle cx="19" cy="17" r="3"/><path d="M8 17h7l2-6h-4M13 11 11 6H8"/></svg>',
  "bike": '<svg viewBox="0 0 24 24"><circle cx="5" cy="17" r="3.5"/><circle cx="19" cy="17" r="3.5"/><path d="M5 17l4-8h6l4 8M9 9l3 8M13 6h3"/></svg>',
  "van": '<svg viewBox="0 0 24 24"><path d="M3 15V9a2 2 0 0 1 2-2h11l5 5v3a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1Z"/><circle cx="7" cy="16.5" r="2"/><circle cx="17" cy="16.5" r="2"/></svg>',
  "car": '<svg viewBox="0 0 24 24"><path d="M3 16v-4l2-5h14l2 5v4z"/><circle cx="7" cy="16.5" r="2"/><circle cx="17" cy="16.5" r="2"/><path d="M5 12h14"/></svg>',
}

P = [
 dict(slug="atv-east-coast", kind="tour", name="ATV East Coast Adventures", short="Lighthouse, historic caves and wild goats on the untamed East Coast.",
      price=140, unit="per vehicle", qty="Vehicles", img="341374.jpg", icon="atv", dur=2.5, durtxt="2½ hours", times=["09:00","13:00"], days=None,
      age="18+ to drive (younger riders with an adult)", hot=True,
      body=["Enjoy Bonaire on an action packed 2½ hour ride through the wild East Coast. You visit the lighthouse, the historic caves and more.",
            "Keep a look out for wild goats, iguanas and donkeys along the way. The tour runs as a mix of ATVs and UTVs."],
      route=["East Coast","Lagun Bay","Indian drawings","Historic caves","Spelonk Lighthouse"],
      incl=["Local guide","Water bottle","Goggles and dust mask available as add-ons"],
      wear=["Mouth and nose cover","Closed shoes, no flip flops","Eye protection","Long sleeves for sun"],
      notes=["The tour runs with at least 4 vehicles across all bookings.","Cruise guests: exit the port, turn left along the tents, find the Rento Fun booth. The ride starts at Lagun.","Hotel guests: confirm your pickup 48 hours ahead."],
      addons=["Goggles","Tube dust mask"]),
 dict(slug="utv-four-seater", kind="tour", name="UTV Four-Seater Excursion", short="The wild East Coast side by side. One machine for the whole crew.",
      price=336, unit="per four-seater", qty="UTVs", img="341372.jpg", icon="atv", dur=2.5, durtxt="Half day", times=["09:00","13:00"], days=[0,1,2,3,4,5],
      age="18+ to drive (younger riders with an adult)",
      body=["Bonaire is famous for diving. The East Coast shows a wilder, more local side of the island.",
            "Watch for shy donkeys and curious goats, take in the coast and stop at the historic lighthouse over the Caribbean Sea."],
      route=["East Coast","Spelonk Lighthouse","Indian caves"],
      incl=["Local guide","Water bottle","Goggles and dust mask available as add-ons"],
      wear=["Mouth and nose cover","Closed shoes, no flip flops","Eye protection","Long sleeves for sun"],
      notes=["Runs Monday to Saturday. Ask us about Sundays.","Hotel guests: confirm your pickup 48 hours ahead."],
      addons=["Goggles","Tube dust mask"]),
 dict(slug="cruise-day-beach-escape", kind="tour", name="Classic Cruise Day Beach Escape", short="Lounge chair, umbrella, welcome drink. Ride there and back included.",
      price=34, unit="per person", qty="Guests", img="317446.jpg", icon="star", dur=None, durtxt="Set by your ship", times=["Matched to my ship"], days=None,
      age="All ages",
      body=["Spend your port day in the Caribbean sun. Relax under palm trees with a lounge chair and umbrella.",
            "A beachfront restaurant and bar are steps away for drinks and food."],
      route=["Pickup at the cruise terminal","10 minute drive through Kralendijk","Time at the beach","Back to the cruise terminal"],
      incl=["Round trip transport","Beach lounge chair and umbrella","One welcome drink"],
      wear=["Swimwear","Beach footwear","Sunglasses","SeaPass, card, ship towel, reef-safe sunscreen"],
      notes=["Meet 15 minutes before departure. Exit the terminal, turn left, find the Rento Fun tent.","Meeting time can shift with your ship's arrival."]),
 dict(slug="land-rover-off-road", kind="tour", name="Off-Road Land Rover Excursion", short="Open-air Land Rover to the caves, the drawings and the East Coast.",
      price=35, unit="per person", qty="Guests", img="315123.jpg", icon="car", dur=None, durtxt="Ask us", times=["09:00","13:00"], days=None,
      age="All ages",
      body=["See Bonaire from an open-air Land Rover. Visit the Indian caves and drawings, then head to the East Coast.",
            "No driving needed. Sit back and take in the scenery."],
      route=["Lagun Bay","Indian drawings","Untamed East Coast","Spelonk Lighthouse","Bolivia plantation ruins"],
      incl=["Local guide","Open-air Land Rover"], wear=["Closed shoes","Sunblock","Hat or cap"], notes=["Departure times are confirmed when we reply."]),
 dict(slug="party-bus-history-tour", kind="tour", name="Open-Air Party Bus, History & Beach", short="Flamingos, salt hills, slave huts and two hours at Sorobon Beach.",
      price=37.5, unit="per person", qty="Guests", img=None, icon="bus", dur=None, durtxt="Half day", times=["Matched to my ship"], days=None,
      age="All ages", art="sand",
      body=["Built for cruise guests on our open-air party bus. A narrated drive in search of Bonaire's famous flamingos.",
            "See the salt hills and the 19th-century slave huts, then cool off at Lac Bay Sorobon Beach. Groups up to 200 are welcome."],
      route=["Pickup at the cruise terminal","Salt hills photo stop","White slave huts","The lighthouse","Pekelmeer flamingo sanctuary","Optional 2 hours at Sorobon Beach","Back to your ship"],
      incl=["Water bottle","Free beach drop-off and pickup","Free salt rock sample"],
      wear=["Swimsuit under your clothes","Towel and sunscreen","Flat, non-slip shoes"],
      notes=["Bring your ticket voucher. We hand out wristbands at the tent left of the cruise terminal."]),
 dict(slug="washington-park-day-tour", kind="tour", name="Washington National Park Day Tour", short="A Land Rover safari through Rincon and the national park. Lunch included.",
      price=95, unit="per person", qty="Guests", img=None, icon="park", dur=6, durtxt="About 6 hours", times=["09:00"], days=[6], minq=4, maxq=8,
      age="All ages",
      body=["A safari across the island, through Rincon, Bonaire's oldest settlement, and into Washington Slagbaai National Park.",
            "Swim, snorkel, hike if you like, and feed the iguanas. Something for every age."],
      route=["Drive through Rincon","Bird watching","Boka Slagbaai","Swim and snorkel","Optional hike","Feeding iguanas"],
      incl=["Land Rover with guide","Light lunch and drinks"], wear=["Swimwear","Sun lotion","Towel"],
      notes=["Sundays at 09:00. Minimum 4, maximum 8 guests. Other days on request.","Park entrance fee is not included (STINAPA nature fee)."]),
 dict(slug="private-highlights-tour", kind="tour", name="Bonaire Private Highlights Tour", short="Your family or group, your pace. History, culture and the best views.",
      price=350, unit="per group", qty="Groups", img=None, icon="star", dur=None, durtxt="Tailored", times=["Morning","Afternoon"], days=None, maxq=1,
      age="All ages", art="sand",
      body=["Made for families and groups. A history and culture tour we tailor to what you want to see.",
            "Local guides who know every corner of the island. Escape the crowd."],
      route=["Fort Oranje","Salt Company","Old workers' slave huts","Panorama at Long Hill","Black and red mangrove forest","Historic Kralendijk"],
      incl=["Private guide and vehicle","Route tailored to your group"], wear=["Comfortable shoes","Sunblock"], notes=[]),
 dict(slug="harley-davidson", kind="rent", name="Harley Davidson Tours & Rental", short="The paved side of Bonaire on a V-twin. Ride solo or with a guide.",
      price=80, unit="from", qty="Bikes", img=None, icon="moto", dur=None, durtxt="By the day", times=["09:00"], days=None, intour=True,
      age="18+ with a full licence",
      body=["Some places are best seen from a motorcycle. A company built by riders, for riders."],
      route=[], incl=["Harley Davidson motorcycle"],
      wear=["Full valid driver's licence","Major credit card (Diners, Visa, Mastercard)","USD 1,000 security deposit"],
      notes=["If your date or time is not listed, send a request. We confirm by hand."]),
 dict(slug="cruise-day-scooter", kind="rent", name="Cruise Day Scooter", short="Yamaha Zuma 50cc. Helmet, map and fuel included. Back by 16:00.",
      price=50, unit="per scooter", qty="Scooters", img=None, icon="scooter", dur=None, durtxt="09:00 to 16:00", times=["09:00","10:00","11:00","12:00"], days=None,
      age="21+ with motorcycle experience", hot=True, art="sand",
      body=["Choose how long you want to ride. Our crew tells you the best places to go."],
      route=[], incl=["Helmet","Map","Safety lock","Fuel","Third-party liability insurance"],
      wear=["Valid driver's licence","Mastercard, Visa or Diners","USD 300 security deposit"],
      notes=["Booth outside the cruise terminal, open 09:00 to 16:00. Return by 16:00.","No licence or declined card means no scooter, and one rental day is charged."]),
 dict(slug="bike-rental", kind="rent", name="Bike Rental", short="City bikes and pro mountain bikes.",
      price=None, unit="ask for rates", qty="Bikes", img=None, icon="bike", dur=None, durtxt="By the day", times=["09:00","13:00"], days=None,
      age="All ages",
      body=["Flat coast roads, sea breeze, no rush. Pick a city bike or a pro mountain bike."],
      route=[], incl=["City bike or pro mountain bike"], wear=["Water","Sunblock"], notes=[], models=["City bike","Pro mountain bike"]),
 dict(slug="mini-van", kind="rent", name="Mini Van Rental", short="Up to 11 passengers. One van for the whole group.",
      price=120, unit="per day", qty="Days", img=None, icon="van", dur=None, durtxt="By the day", times=["09:00"], days=None,
      age="Valid driver's licence", art="sand",
      body=["Seats up to 11 passengers. Ideal for families and groups who want to explore together."],
      route=[], incl=["Mini van, maximum 11 passengers"], wear=["Valid driver's licence"], notes=[]),
 dict(slug="private-transport", kind="transport", name="Private Executive Transport", short="Airport transfers, chauffeurs, point to point and event shuttles.",
      price=85, unit="from", qty="Vehicles", img=None, icon="car", dur=None, durtxt="As needed", times=["Tell us in notes"], days=None,
      age="All ages",
      body=["Airport transfers: we track your flight and adjust to delays, then take you straight to your hotel.",
            "Private chauffeurs by the hour, business vans for teams, point to point rides and shuttles for events of any size."],
      route=[], incl=["Local, hand-picked drivers","Flight monitoring on airport pickups"], wear=[], notes=[]),
]
BYSLUG = {p["slug"]: p for p in P}

def url(p, r=""):
    return f'{r}{"tour" if p["kind"]=="tour" else "rent"}/{p["slug"]}.html'

def money(v):
    if v is None: return "Ask"
    return f"${v:,.2f}".replace(".00","")

def price_html(p):
    if p["price"] is None: return '<span class="price"><small>Rates</small>On request</span>'
    return f'<span class="price"><small>From</small>{money(p["price"])}</span>'

def ph(p, r):
    if p.get("img"):
        return f'<div class="ph"><img src="{r}img/{p["img"]}" alt="{E(p["name"])}" loading="lazy"></div>'
    return f'<div class="ph art {p.get("art","")}">{ICONS[p["icon"]]}</div>'

def card(p, r):
    chips = (['<span class="chip hot">Most booked</span>'] if p.get("hot") else []) + [f'<span class="chip">{E(p["durtxt"])}</span>']
    return f'''<a class="tour" href="{url(p,r)}">{ph(p,r)}<div class="bd"><div class="meta">{"".join(chips)}</div>
<h3>{E(p["name"])}</h3><p>{E(p["short"])}</p><div class="row">{price_html(p)}<span class="go">Book →</span></div></div></a>'''

NAV = [("tours.html","Tours"),("rentals.html","Rentals"),("cruise-passengers.html","Cruise passengers"),("transportation.html","Transport"),("faq.html","FAQ"),("contact.html","Contact")]

def page(title, desc, body, r="", active="", slug=""):
    nav = "".join(f'<a href="{r}{h}"{" class=on" if h==active else ""}>{t}</a>' for h,t in NAV)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=Figtree:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}css/site.css">
</head>
<body data-root="{r}" data-slug="{slug}">
<header class="top"><div class="wrap">
<a class="logo" href="{r}index.html">Rento<span>Fun</span></a>
<nav class="nav" id="nav">{nav}</nav>
<a class="btn sm" href="{r}tours.html">Book a tour</a>
<button class="burger" aria-label="Menu" aria-controls="nav" aria-expanded="false"><svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
</div></header>
{body}
<footer><div class="wrap">
<div><a class="logo" href="{r}index.html">Rento<span style="color:#FFB48E">Fun</span></a>
<p>Tours and rentals on Bonaire since 1999.<br>Kaya Djabou #10, Kralendijk. Booth at the cruise port.</p></div>
<div><h4>Tours</h4>{"".join(f'<a href="{url(p,r)}">{E(p["name"])}</a>' for p in P if p["kind"]=="tour")}</div>
<div><h4>Rentals</h4>{"".join(f'<a href="{url(p,r)}">{E(p["name"])}</a>' for p in P if p["kind"]!="tour")}</div>
<div><h4>Contact</h4><a href="https://wa.me/{WA}">WhatsApp {PHONE}</a><a href="tel:+5997177790">+599 717 7790</a><a href="mailto:reservation@rentofun.com">reservation@rentofun.com</a><a href="https://www.tripadvisor.com/Attraction_Review-g147268-d24126552-Reviews-Rento_Fun_Adventures-Kralendijk_Bonaire.html">Tripadvisor</a><a href="https://www.facebook.com/profile.php?id=100090632093420">Facebook</a></div>
<div class="fine">Concept by Salty Code Studio. Not the live Rento Fun website. Prices from rentofun.com, November 2026.</div>
</div></footer>
<script src="{r}js/data.js"></script>
<script src="{r}js/app.js"></script>
</body></html>'''

def lis(items, cls="ticks"):
    return f'<ul class="{cls}">' + "".join(f"<li>{E(i)}</li>" for i in items) + "</ul>" if items else ""

def product_page(p):
    r = "../"
    hero = f'<div class="hero-ph"><img src="{r}img/{p["img"]}" alt="{E(p["name"])}"></div>' if p.get("img") else ""
    sect = ""
    if p["route"]: sect += f'<h2>{"The route" if p["kind"]=="tour" else "Stops"}</h2>' + lis(p["route"], "route")
    if p["incl"]: sect += '<h2>Included</h2>' + lis(p["incl"])
    if p["wear"]: sect += f'<h2>{"Bring and wear" if p["kind"]=="tour" else "What you need"}</h2>' + lis(p["wear"])
    if p["notes"]: sect += "".join(f'<div class="note">{E(n)}</div>' for n in p["notes"])
    days = "Mon to Sat" if p["days"]==[0,1,2,3,4,5] else ("Sundays" if p["days"]==[6] else "Daily")
    facts = f'''<div class="facts"><div><b>{E(p["durtxt"])}</b>Duration</div><div><b>{E(days)}</b>{E(", ".join(t for t in p["times"] if ":" in t) or "Flexible")}</div><div><b>{E(p["age"].split(" ")[0])}</b>{E(p["age"])}</div></div>'''
    crumbs = {"tour":("tours.html","Tours"),"rent":("rentals.html","Rentals"),"transport":("transportation.html","Transport")}[p["kind"]]
    body = f'''<main class="wrap">
<div class="crumbs"><a href="{r}index.html">Home</a> / <a href="{r}{crumbs[0]}">{crumbs[1]}</a> / {E(p["name"])}</div>
<div class="pagehead"><h1>{E(p["name"])}</h1><p>{E(p["short"])}</p></div>
<div class="product"><article>{hero}{facts}<h2>About</h2>{"".join(f"<p>{E(b)}</p>" for b in p["body"])}{sect}</article>
<aside class="book" id="book"></aside></div></main>'''
    return page(f'{p["name"]} · Rento Fun Bonaire', p["short"], body, r, crumbs[0], p["slug"])

def listing(fname, title, h1, lead, items, active):
    body = f'''<main class="wrap"><div class="crumbs"><a href="index.html">Home</a> / {E(title)}</div>
<div class="pagehead"><h1>{h1}</h1><p>{E(lead)}</p></div>
<div class="tours" style="padding-bottom:88px">{"".join(card(p,"") for p in items)}</div></main>'''
    (ROOT/fname).write_text(page(f"{title} · Rento Fun Bonaire", lead, body, "", active))

def home():
    top = [BYSLUG[s] for s in ["atv-east-coast","utv-four-seater","cruise-day-beach-escape","land-rover-off-road"]]
    rest = [BYSLUG[s] for s in ["party-bus-history-tour","washington-park-day-tour","private-highlights-tour","harley-davidson"]]
    rentals = [BYSLUG[s] for s in ["cruise-day-scooter","harley-davidson","bike-rental","mini-van"]]
    body = f'''<section class="hero"><div class="wrap"><div>
<h1>See the wild side of Bonaire. <em>Be back before your ship sails.</em></h1>
<p class="lead">ATV, UTV and island tours from the cruise port. Local guides since 1999.</p>
<div class="ctas"><a class="btn" href="tours.html">Pick a tour</a><a class="btn ghost" href="cruise-passengers.html">What fits my ship?</a></div>
<div class="trust"><div><b>1999</b>on the island</div><div><b>$34</b>tours from</div><div><b>200+</b>seats for groups</div></div>
</div><div class="collage"><figure class="a"><img src="img/341374.jpg" alt="ATV on the Bonaire East Coast"></figure>
<figure class="b"><img src="img/341372.jpg" alt="Four-seater UTV excursion"></figure>
<div class="tag"><b>Find the booth</b>Exit the cruise terminal, turn left along the tents. We're there.</div></div></div></section>

<section class="ship" id="cruise"><div class="wrap"><div>
<h2>Your ship gives you a day. <em>We plan around it.</em></h2>
<p>Tell us when you dock and when all aboard is. We show you which tours fit.</p>
<p style="margin-top:28px"><a class="btn" href="cruise-passengers.html">Check my ship times</a></p></div>
<div class="steps">
<div class="step">{ICONS["bus"].replace("<svg","<svg")}<div><h3>Walk off the ship</h3><p>Turn left along the tents to the Rento Fun booth. Show your ticket.</p></div></div>
<div class="step">{ICONS["atv"]}<div><h3>Ride the island</h3><p>A local guide takes you to the side most visitors never see.</p></div></div>
<div class="step"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg><div><h3>Back at the pier</h3><p>Pickup and drop-off at the terminal on every cruise tour.</p></div></div>
</div></div></section>

<section class="block"><div class="wrap"><div class="head"><h2>Tours</h2><p>Small groups, local guides, real prices up front.</p></div>
<div class="tours">{"".join(card(p,"") for p in top)}</div>
<div class="more">{"".join(f'<a class="mini" href="{url(p)}"><h3>{E(p["name"])}</h3><span>{E(p["short"])}</span><span><b>{"From "+money(p["price"]) if p["price"] else "Ask for rates"}</b></span></a>' for p in rest)}</div>
<p style="margin-top:28px"><a class="btn ghost" href="tours.html">All tours</a></p></div></section>

<section class="block rentals"><div class="wrap"><div class="head"><h2>Rentals</h2><p>Rather explore on your own? Pick your wheels.</p></div>
<div class="rgrid">{"".join(f'<div class="rent">{ICONS[p["icon"]]}<h3>{E(p["name"])}</h3><p>{E(p["short"])}</p>{price_html(p)}<a href="{url(p)}">Reserve →</a></div>' for p in rentals)}</div></div></section>

<section class="block wear"><div class="wrap"><div><h2>Dress for dust</h2><p>The East Coast is wild for a reason. Pack these and you'll love every bump.</p></div>
<div class="kit">
<div><svg viewBox="0 0 24 24"><path d="M7 3h10l1 18h-5l-1-9-1 9H6z"/></svg>Long sleeves</div>
<div><svg viewBox="0 0 24 24"><path d="M3 15c3 0 4-5 9-5s6 5 9 5v3H3z"/></svg>Closed shoes</div>
<div><svg viewBox="0 0 24 24"><circle cx="7" cy="12" r="3.5"/><circle cx="17" cy="12" r="3.5"/><path d="M10.5 12h3"/></svg>Eye protection</div>
<div><svg viewBox="0 0 24 24"><path d="M4 9c4 2 12 2 16 0v5c-4 4-12 4-16 0z"/></svg>Mouth and nose cover</div>
<div><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>Sunblock</div>
<div><svg viewBox="0 0 24 24"><path d="M9 3h6v3l2 3v12H7V9l2-3z"/></svg>We bring the water</div>
</div></div></section>

<section class="cta"><div class="wrap"><h2>Docking soon?</h2>
<p>Send us your ship and date. We tell you what fits before you sail in.</p>
<a class="btn" href="https://wa.me/{WA}?text={E("Hi Rento Fun! My ship docks in Bonaire on ")}">WhatsApp us</a>
<a class="btn ghost" href="contact.html">Other ways to reach us</a></div></section>'''
    (ROOT/"index.html").write_text(page("Rento Fun Adventures · Bonaire tours and rentals",
        "ATV, UTV and island tours on Bonaire since 1999. Meet us at the cruise port booth. Scooter, bike and Harley rentals.", body))

def cruise():
    body = f'''<main class="wrap"><div class="crumbs"><a href="index.html">Home</a> / Cruise passengers</div>
<div class="pagehead"><h1>What fits my ship?</h1><p>Enter your port day. We check every tour against your all-aboard time, with an hour of margin.</p></div>
<form class="planner" id="planner">
<div class="fld"><label for="pd">Port day</label><input type="date" id="pd" required></div>
<div class="fld"><label for="pa">Ship docks</label><input type="time" id="pa" value="08:00" required></div>
<div class="fld"><label for="pb">All aboard</label><input type="time" id="pb" value="17:00" required></div>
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
<div style="max-width:820px;padding-bottom:88px">{"".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q,a in FAQ)}</div></main>'''
    (ROOT/"faq.html").write_text(page("FAQ · Rento Fun Bonaire", "Meeting point, ages, deposits and what to wear.", body, "", "faq.html"))

def contact():
    body = f'''<main class="wrap"><div class="crumbs"><a href="index.html">Home</a> / Contact</div>
<div class="pagehead"><h1>Talk to us</h1><p>The office is open 09:00 to 17:00. The cruise booth is open 09:00 to 16:00 on ship days.</p></div>
<div class="two"><div class="card"><h3>Send a message</h3>
<form id="contactform"><div class="fld"><label for="cn">Name</label><input id="cn" required autocomplete="name"></div>
<div class="fld"><label for="cm">How can we help?</label><textarea id="cm" rows="5" required placeholder="Ship name, date, group size..."></textarea></div>
<button class="btn" type="submit" style="border:0;cursor:pointer">Send on WhatsApp</button></form></div>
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
    (ROOT/"js"/"data.js").write_text("window.RF=" + json.dumps({"wa":WA,"products":P}, ensure_ascii=False) + ";\n")
    for p in P:
        (ROOT/url(p)).write_text(product_page(p))
    home()
    listing("tours.html","Tours","Tours",
            "Off-road, on the bus or by the beach. Every tour starts at the cruise port or your hotel.",
            [p for p in P if p["kind"]=="tour" or p.get("intour")], "tours.html")
    listing("rentals.html","Rentals","Rentals","Scooters, bikes, Harleys and vans. Pick up near the pier.",
            [p for p in P if p["kind"]=="rent"], "rentals.html")
    listing("transportation.html","Transport","Transport","Airport transfers, private drivers and shuttles for any group size.",
            [BYSLUG["private-transport"], BYSLUG["mini-van"]], "transportation.html")
    cruise(); faq(); contact()
    print("built", len(P), "product pages + 7 pages")

if __name__ == "__main__":
    main()
