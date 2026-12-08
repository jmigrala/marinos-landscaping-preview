#!/usr/bin/env python3
"""Static site generator for Marino's Landscaping.
PREVIEW = True  -> noindex,nofollow meta on every page + robots.txt Disallow: /  (+ small preview banner)
PREVIEW = False -> indexable launch build for https://marinoslandscapingnj.com
"""
import json, os, html, shutil, datetime, sys
sys.path.insert(0, os.path.dirname(__file__))
from content import *

PREVIEW = os.environ.get("PREVIEW", "1") != "0"   # flip at launch: PREVIEW=0 python3 src/build.py
SITE = "https://marinoslandscapingnj.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site")
PH = json.load(open(os.path.join(ROOT, "src/photos.json")))
REVIEWS = [r for r in json.load(open(os.path.join(ROOT, "src/reviews.json")))]
TODAY = datetime.date.today().isoformat()
LARGE = set(f[1:4] for f in os.listdir(os.path.join(OUT, "img")) if f.startswith("p") and not f.endswith("-sm.webp"))
e = html.escape
BIZ_ID = SITE + "/#business"

def ph(text):
    return f'<div class="ph"><strong>Owner input needed:</strong> {e(text)}</div>'

def img(n, cls="", large=False, alt=None, eager=False):
    m = PH[n]; a = alt or alt_for(n)
    src = f"/img/p{n}.webp" if (large and n in LARGE) else f"/img/p{n}-sm.webp"
    w, h = m["w"], m["h"]
    if not (large and n in LARGE):
        s = 640 / max(w, h); w, h = round(w * s), round(h * s)
    lz = '' if eager else ' loading="lazy" decoding="async"'
    return f'<img src="{src}" width="{w}" height="{h}" alt="{e(a)}" class="{cls}"{lz}>'

def alt_for(n):
    d = PH[n]["desc"]
    d = d.split(" (")[0].replace("collage: ", "photos: ")
    return f"{d}, project by Marino's Landscaping, Salem County NJ"

def stars(): return '<span class="stars" aria-label="5 out of 5 stars">★★★★★</span>'

def review_card(i):
    r = REVIEWS[i]
    who = r["author"].strip() or "Facebook reviewer"
    src = "Google" if r["platform"] == "google" else "Facebook"
    return (f'<figure class="review">{stars()}<blockquote>{e(r["text"].strip())}</blockquote>'
            f'<figcaption>{e(who)} · {src} review · {e(r["date"])}</figcaption></figure>')

SVC = {s["slug"]: s for s in SERVICES}
GROUPS = ["Fencing", "Lawn & Landscape", "Hardscape & Site Work", "Seasonal & Commercial"]

def nav():
    groups = "".join(
        f'<div class="mgroup"><p>{e(g)}</p>' + "".join(f'<a href="/services/{s["slug"]}/">{e(s["name"])}</a>' for s in SERVICES if s["group"] == g) + "</div>"
        for g in GROUPS)
    return f'''<header class="site-header">
<div class="wrap hbar">
<a class="brand" href="/"><img src="/img/logo.webp" width="240" height="95" alt="Marino's Landscaping logo"></a>
<input type="checkbox" id="navt" class="navt" aria-label="Open menu"><label for="navt" class="burger" aria-hidden="true"><span></span><span></span><span></span></label>
<nav class="mainnav" aria-label="Main">
<div class="dd"><a href="/services/">Services</a><div class="mega">{groups}</div></div>
<a href="/service-areas/">Service Areas</a><a href="/gallery/">Gallery</a><a href="/reviews/">Reviews</a><a href="/about/">About</a>
<a class="btn btn-sm" href="/contact/">Free Quote</a>
<a class="tel" href="tel:{PHONE_E164}">{PHONE}</a>
</nav></div></header>'''

def footer():
    svc = "".join(f'<li><a href="/services/{s["slug"]}/">{e(s["name"])}</a></li>' for s in SERVICES)
    towns = "".join(f'<li><a href="/service-areas/{t["slug"]}/">{e(t["name"])}</a></li>' for t in TOWNS)
    return f'''<section class="cta-band"><div class="wrap"><h2>Ready for a free estimate?</h2><p>Call or text Nino and the crew. We'll get back to you quickly.</p>
<div class="btns"><a class="btn btn-light" href="tel:{PHONE_E164}">Call {PHONE}</a><a class="btn btn-ghost" href="sms:{PHONE_E164}">Text us</a><a class="btn btn-ghost" href="/contact/">Request a quote</a></div></div></section>
<footer class="site-footer"><div class="wrap fgrid">
<div><img src="/img/logo.webp" width="200" height="79" alt="Marino's Landscaping logo" loading="lazy"><p>Fence and landscape contractor serving Pennsville, Salem County and nearby South Jersey towns. Fully licensed and insured.</p>
<p><a href="tel:{PHONE_E164}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a><br>Pennsville, NJ</p>
<p><strong>Hours</strong><br>Monday to Friday: 9:00 am to 5:00 pm<br><span class="phi">Saturday and Sunday: owner to confirm</span></p>
<p><a href="{FACEBOOK}" rel="noopener">Facebook</a> · <a href="{GBP}" rel="noopener">Google</a></p></div>
<div><h3>Services</h3><ul>{svc}</ul></div>
<div><h3>Service areas</h3><ul>{towns}</ul><h3>Company</h3><ul><li><a href="/about/">About</a></li><li><a href="/reviews/">Reviews</a></li><li><a href="/gallery/">Gallery</a></li><li><a href="/financing/">Financing</a></li><li><a href="/contact/">Contact</a></li></ul></div>
</div><div class="wrap legal">© {datetime.date.today().year} Marino's Landscaping LLC · NJ Home Improvement Contractor #13VH12657600 · Pennsville, NJ</div></footer>
<div class="mobilebar"><a href="tel:{PHONE_E164}">Call</a><a href="sms:{PHONE_E164}">Text</a><a href="/contact/">Free Quote</a></div>'''

def org_schema():
    return {
        "@type": "HomeAndConstructionBusiness", "@id": BIZ_ID, "name": "Marino's Landscaping",
        "legalName": "Marino's Landscaping LLC", "url": SITE + "/", "telephone": PHONE_E164, "email": EMAIL,
        "logo": SITE + "/img/logo.png", "image": SITE + "/img/og.jpg",
        "description": "Fence and landscape contractor in Pennsville, NJ: fence installation and repair, lawn mowing, cleanups, mulching, landscape design, patios, shed pads, drainage and snow removal across Salem County.",
        "address": {"@type": "PostalAddress", "addressLocality": "Pennsville", "addressRegion": "NJ", "postalCode": "08070", "addressCountry": "US"},
        "areaServed": [{"@type": "Place", "name": t["full"]} for t in TOWNS if t["slug"] != "delaware"] + [{"@type": "AdministrativeArea", "name": "Salem County, NJ"}],
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "17:00"}],
        "sameAs": [FACEBOOK, GBP],
        "founder": {"@type": "Person", "name": "Nino Marino"},
        "knowsAbout": [s["name"] for s in SERVICES],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services", "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "@id": f"{SITE}/services/{s['slug']}/#service", "name": s["name"]}} for s in SERVICES]},
    }

def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

def crumbs_schema(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}

def crumbs_html(items):
    return '<nav class="crumbs wrap" aria-label="Breadcrumb">' + " › ".join(
        (f'<a href="{u}">{e(n)}</a>' if i < len(items) - 1 else f'<span>{e(n)}</span>') for i, (n, u) in enumerate(items)) + "</nav>"

PAGES = []
def page(path, title, meta, body, schema=None, ogimg="/img/og.jpg"):
    PAGES.append(path)
    graph = [org_schema(), {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Marino's Landscaping", "publisher": {"@id": BIZ_ID}}]
    graph += schema or []
    robots = '<meta name="robots" content="noindex,nofollow">\n' if PREVIEW else ''
    banner = '<div class="preview">Preview of the new Marino\'s Landscaping website. Not live yet.</div>' if PREVIEW else ''
    doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(meta)}">
{robots}<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Marino's Landscaping">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(meta)}">
<meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}{ogimg}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1f2a1a">
<link rel="icon" href="/img/favicon.png">
<link rel="stylesheet" href="/styles.css">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)}</script>
</head><body>{banner}{nav()}<main id="main">{body}</main>{footer()}<script src="/site.js" defer></script></body></html>'''
    fp = os.path.join(OUT, path.strip("/"), "index.html") if path != "/404.html" else os.path.join(OUT, "404.html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w").write(doc)

def faq_html(faqs):
    return '<div class="faqs">' + "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs) + "</div>"

def svc_card(s):
    return f'<a class="card" href="/services/{s["slug"]}/">{img(s["hero"])}<span><strong>{e(s["name"])}</strong><em>{e(s["meta"].split(". ")[0])}.</em></span></a>'

TRUST = f'''<ul class="trust"><li>{stars()} <strong>5.0</strong> on Google</li><li>60+ five-star reviews</li><li>Licensed and insured</li><li>Free estimates</li><li>Financing available</li></ul>'''

# ---------- HOME ----------
def build_home():
    fence = [SVC[x] for x in ["fence-installation", "vinyl-fence-installation", "wood-privacy-fence-installation", "split-rail-fence-installation", "aluminum-fence-installation", "pool-fence-installation"]]
    land = [SVC[x] for x in ["lawn-care-and-maintenance", "spring-fall-cleanup", "mulching-and-landscape-beds", "garden-design-and-installation", "hardscaping-patios-walkways", "concrete-pads-grading"]]
    faqs = [("Who installs fences in Pennsville, NJ?", "Marino's Landscaping is a licensed fence and landscape contractor based in Pennsville, NJ. We install vinyl, wood privacy, split rail, chain link, aluminum and pool fences across Salem County. Call (856) 718-2600 for a free estimate."),
            ("Do you offer weekly lawn mowing?", "Yes. We provide weekly lawn mowing with trimming, edging and blowing for homes and commercial properties in Pennsville and nearby towns."),
            ("What areas do you serve?", "Pennsville, Carneys Point, Penns Grove, Salem, Mannington, Woodstown, Pilesgrove, Pedricktown, Oldmans, Alloway, Quinton, Lower Alloways Creek, Elsinboro, and parts of Gloucester County including Logan, Woolwich, Swedesboro, Mickleton and Mullica Hill."),
            ("Are estimates free?", "Yes. Every estimate is free. Call, text or send the quote form and we'll set up a time to see the property."),
            ("Is financing available?", "Yes. Third-party financing through Affirm is available for qualified customers on larger projects like fences and patios."),
            ("Are you licensed and insured?", "Yes. Marino's Landscaping LLC is fully licensed and insured and holds New Jersey Home Improvement Contractor registration #13VH12657600.")]
    gal = ["003", "041", "089", "037", "053", "083", "010", "059"]
    body = f'''<section class="hero">{img("080", "hero-img", True, "White vinyl privacy fence installed by Marino's Landscaping in Salem County NJ", eager=True)}
<div class="wrap hero-in"><p class="eyebrow">Pennsville, NJ · Salem County</p>
<h1>Fence and Landscape Contractor in Pennsville, NJ</h1>
<p class="lead">New fences, weekly lawn care and yard projects from a local crew neighbors trust. Free estimates, fair prices and a clean job site every time.</p>
<div class="btns"><a class="btn" href="/contact/">Get a free quote</a><a class="btn btn-ghost" href="tel:{PHONE_E164}">Call {PHONE}</a></div>
{TRUST}</div></section>
<section class="wrap sec"><div class="sec-head"><h2>Fencing is our specialty</h2><p>Privacy, pets, pools or property lines, we plan and install it right.</p></div>
<div class="cards">{"".join(svc_card(s) for s in fence)}</div><p class="more"><a href="/services/fence-repairs/">Need a repair instead? Fence and gate repair →</a></p></section>
<section class="band"><div class="wrap sec"><div class="sec-head"><h2>Lawn, landscape and yard projects</h2><p>One crew for the fence and everything around it.</p></div>
<div class="cards">{"".join(svc_card(s) for s in land)}</div>
<p class="more"><a href="/services/">See all {len(SERVICES)} services →</a></p></div></section>
<section class="wrap sec split"><div><h2>Why Pennsville homeowners call Marino's</h2>
<ul class="checks"><li><strong>Quick to respond.</strong> Customers say we called back first and got them on the schedule the same week.</li>
<li><strong>Straight, fair quotes.</strong> Free on-site estimates from Nino, competitive with other companies in the area.</li>
<li><strong>Clean job sites.</strong> We clean up and even wash down new fences before we leave.</li>
<li><strong>Fence plus landscaping.</strong> One local company for fences, lawns, beds, patios and cleanups.</li></ul>
{ph("Years in business, and a short line about how Nino started the company.")}</div>
<div class="stack">{review_card(9)}{review_card(1)}</div></section>
<section class="band"><div class="wrap sec"><div class="sec-head"><h2>Recent work</h2><p>Real projects by our crew.</p></div>
<div class="gal">{"".join(f'<a href="/gallery/" class="g">{img(n)}</a>' for n in gal)}</div><p class="more"><a href="/gallery/">View the full gallery →</a></p></div></section>
<section class="wrap sec"><div class="sec-head"><h2>How it works</h2></div>
<ol class="steps"><li><strong>Call, text or send the form</strong><span>Tell us what you need and where.</span></li><li><strong>Free on-site estimate</strong><span>Nino walks the property and gives you a straight quote.</span></li><li><strong>We schedule and do the work</strong><span>On time, with a clean finish.</span></li></ol></section>
<section class="band"><div class="wrap sec"><div class="sec-head"><h2>What neighbors say</h2><p>{stars()} 5.0 average across 60+ Google and Facebook reviews.</p></div>
<div class="reviews">{"".join(review_card(i) for i in [0, 19, 14, 34, 50, 21])}</div><p class="more"><a href="/reviews/">Read all reviews →</a></p></div></section>
<section class="wrap sec"><div class="sec-head"><h2>Areas we serve</h2><p>Based in Pennsville and serving Salem County and nearby Gloucester County towns.</p></div>
<ul class="pills">{"".join(f'<li><a href="/service-areas/{t["slug"]}/">{e(t["name"])}</a></li>' for t in TOWNS)}</ul></section>
<section class="wrap sec narrow"><h2>Frequently asked questions</h2>{faq_html(faqs)}</section>'''
    page("/", "Fence & Landscape Contractor Pennsville NJ | Marino's Landscaping",
         "Licensed fence installation, weekly lawn care and landscaping in Pennsville and Salem County NJ. 5.0★ rated. Free estimates: (856) 718-2600.",
         body, [faq_schema(faqs)])

# ---------- SERVICES ----------
def build_services():
    groups = "".join(f'<h2 class="gh">{e(g)}</h2><div class="cards">' + "".join(svc_card(s) for s in SERVICES if s["group"] == g) + "</div>" for g in GROUPS)
    cr = [("Home", "/"), ("Services", "/services/")]
    page("/services/", "Fence, Lawn and Landscape Services | Marino's Landscaping, Pennsville NJ",
         "Every service from Marino's Landscaping: fence installation and repair, lawn mowing, cleanups, mulching, landscape design, patios, shed pads, drainage and snow removal.",
         f'{crumbs_html(cr)}<section class="wrap sec"><h1>Our services</h1><p class="lead">Fencing is our specialty, backed by full lawn and landscape service across Pennsville and Salem County.</p>{groups}</section>',
         [crumbs_schema(cr)])
    for s in SERVICES:
        cr = [("Home", "/"), ("Services", "/services/"), (s["name"], f"/services/{s['slug']}/")]
        opts = "".join(f'<li><strong>{"<a href=/services/%s/>%s</a>" % (o[2], e(o[0])) if o[2] else e(o[0])}</strong> {e(o[1])}</li>' for o in s["options"])
        photos = "".join(f'<a class="g" href="/img/p{n}{"" if n in LARGE else "-sm"}.webp" data-lb>{img(n)}</a>' for n in s["photos"])
        rel = "".join(svc_card(SVC[r]) for r in s["related"])
        towns = ", ".join(f'<a href="/service-areas/{t["slug"]}/">{e(t["name"])}</a>' for t in TOWNS if t["slug"] != "delaware")
        note = ph(s["owner_note"]) if s.get("owner_note") else ""
        hero = "" if s.get("nohero") else img(s["hero"], "hero-img", True, eager=True)
        body = f'''<section class="hero hero-sm{" hero-plain" if s.get("nohero") else ""}">{hero}<div class="wrap hero-in"><p class="eyebrow">{e(s["group"])}</p><h1>{e(s["h1"])}</h1>
<div class="btns"><a class="btn" href="/contact/?service={e(s["name"])}">Get a free quote</a><a class="btn btn-ghost" href="tel:{PHONE_E164}">Call {PHONE}</a></div></div></section>
{crumbs_html(cr)}
<section class="wrap sec split"><div class="prose">{"".join(f"<p>{e(p)}</p>" for p in s["intro"])}
<h2>What's included</h2><ul class="checks">{"".join(f"<li>{e(i)}</li>" for i in s["included"])}</ul>
<h2>Options</h2><ul class="opts">{opts}</ul>
<h2>Local know-how</h2><p>{e(s["local"])}</p>{note}
<h2>How it works</h2><ol class="steps compact"><li><strong>Reach out</strong><span>Call, text or send the quote form.</span></li><li><strong>Free estimate</strong><span>We look at the property and quote it.</span></li><li><strong>Scheduled and done right</strong><span>Clean finish, every time.</span></li></ol></div>
<aside class="side"><div class="quote-box"><h3>Free estimate</h3><p>Fast response from Nino and the crew.</p><a class="btn wide" href="tel:{PHONE_E164}">Call {PHONE}</a><a class="btn btn-outline wide" href="sms:{PHONE_E164}">Text us</a><a class="btn btn-outline wide" href="/contact/?service={e(s["name"])}">Online quote form</a></div>
{"".join(review_card(i) for i in s["reviews"][:2])}</aside></section>
{f'<section class="band"><div class="wrap sec"><h2>{e(s["name"])} projects</h2><div class="gal">{photos}</div></div></section>' if s["photos"] else ""}
<section class="wrap sec narrow"><h2>{e(s["name"])} FAQ</h2>{faq_html(s["faqs"])}
<p class="towns"><strong>Serving:</strong> {towns}.</p></section>
{f'<section class="wrap sec"><div class="reviews">{"".join(review_card(i) for i in s["reviews"][2:5])}</div></section>' if len(s["reviews"]) > 2 else ""}
<section class="band"><div class="wrap sec"><h2>Related services</h2><div class="cards">{rel}</div></div></section>'''
        sch = [{"@type": "Service", "@id": f"{SITE}/services/{s['slug']}/#service", "name": s["name"], "serviceType": s["name"],
                "description": s["meta"], "provider": {"@id": BIZ_ID}, "url": f"{SITE}/services/{s['slug']}/",
                "areaServed": [{"@type": "Place", "name": t["full"]} for t in TOWNS if t["slug"] != "delaware"]},
               faq_schema(s["faqs"]), crumbs_schema(cr)]
        page(f"/services/{s['slug']}/", s["title"], s["meta"], body, sch, f"/img/p{s['hero']}{'' if s['hero'] in LARGE else '-sm'}.webp")

# ---------- TOWNS ----------
def build_towns():
    cr = [("Home", "/"), ("Service Areas", "/service-areas/")]
    cards = "".join(f'<a class="card" href="/service-areas/{t["slug"]}/">{img(t["hero"])}<span><strong>{e(t["name"])}</strong><em>{e(t["full"])}</em></span></a>' for t in TOWNS)
    page("/service-areas/", "Service Areas | Marino's Landscaping, Salem County NJ",
         "Marino's Landscaping serves Pennsville, Carneys Point, Penns Grove, Salem, Woodstown, Pedricktown, Alloway and nearby Gloucester County towns.",
         f'{crumbs_html(cr)}<section class="wrap sec"><h1>Service areas</h1><p class="lead">Based in Pennsville, NJ. Serving Salem County and nearby Gloucester County.</p><div class="cards">{cards}</div></section>',
         [crumbs_schema(cr)])
    top = ["fence-installation", "vinyl-fence-installation", "fence-repairs", "lawn-care-and-maintenance", "spring-fall-cleanup", "mulching-and-landscape-beds", "hardscaping-patios-walkways", "concrete-pads-grading", "snow-removal"]
    for t in TOWNS:
        cr = [("Home", "/"), ("Service Areas", "/service-areas/"), (t["name"], f"/service-areas/{t['slug']}/")]
        n = t["name"]
        faqs = [(f"Do you install fences in {n}?", f"Yes. Marino's Landscaping installs vinyl, wood privacy, split rail, chain link, aluminum and pool fences in {t['full']}. Estimates are free: call (856) 718-2600."),
                (f"Do you offer lawn mowing in {n}?", f"Yes. We offer weekly lawn mowing with trimming, edging and blowing, plus spring and fall cleanups in {n}."),
                (f"How do I get a quote in {n}?", "Call or text (856) 718-2600, email marinoslawns@gmail.com, or use the online quote form. We'll set up a free on-site estimate.")]
        links = "".join(f'<li><a href="/services/{x}/">{e(SVC[x]["name"])} in {e(n)}</a></li>' for x in top)
        note = ph(t["owner_note"]) if t.get("owner_note") else ""
        body = f'''<section class="hero hero-sm">{img(t["hero"], "hero-img", True, eager=True)}<div class="wrap hero-in"><p class="eyebrow">Service area</p><h1>Fence and Landscaping Services in {e(n)}</h1>
<div class="btns"><a class="btn" href="/contact/">Get a free quote</a><a class="btn btn-ghost" href="tel:{PHONE_E164}">Call {PHONE}</a></div></div></section>
{crumbs_html(cr)}<section class="wrap sec split"><div class="prose"><p>{e(t["intro"])}</p><p>{e(t["proof"])}</p>{note}
<h2>Services in {e(n)}</h2><ul class="links2">{links}</ul>
<p>Not sure what you need? Call or text and describe the job. Every estimate is free.</p>
<h2>{e(n)} FAQ</h2>{faq_html(faqs)}</div>
<aside class="side"><div class="quote-box"><h3>Free estimate in {e(n)}</h3><a class="btn wide" href="tel:{PHONE_E164}">Call {PHONE}</a><a class="btn btn-outline wide" href="/contact/">Quote form</a></div>{"".join(review_card(i) for i in t["reviews"])}</aside></section>'''
        page(f"/service-areas/{t['slug']}/", (f"Fencing and Landscaping in {n} | Marino's" if t["slug"]!="delaware" else "Fence Installation in Delaware | Marino's Landscaping"),
             f"Fence installation, lawn mowing, cleanups and landscaping in {t['full']} from Marino's Landscaping. Free estimates: (856) 718-2600.",
             body, [faq_schema(faqs), crumbs_schema(cr)])

# ---------- OTHER PAGES ----------
def build_other():
    cr = [("Home", "/"), ("Reviews", "/reviews/")]
    revs = "".join(review_card(i) for i, r in enumerate(REVIEWS) if r["text"].strip())
    g = sum(1 for r in REVIEWS if r["platform"] == "google"); f = len(REVIEWS) - g
    page("/reviews/", "Customer Reviews | Marino's Landscaping, Pennsville NJ",
         f"Read {len(REVIEWS)} five-star Google and Facebook reviews of Marino's Landscaping for fencing, lawn care and landscaping in Salem County NJ.",
         f'''{crumbs_html(cr)}<section class="wrap sec"><h1>Customer reviews</h1><p class="lead">{stars()} {len(REVIEWS)} five-star reviews: {g} on Google and {f} on Facebook, shown as they appear publicly.</p>
<div class="btns"><a class="btn" href="{GREVIEW}" rel="noopener">Leave a Google review</a><a class="btn btn-outline" href="{FACEBOOK}/reviews" rel="noopener">Facebook reviews</a></div>
<div class="reviews masonry">{revs}</div></section>''', [crumbs_schema(cr)])

    cr = [("Home", "/"), ("Gallery", "/gallery/")]
    cats = [("fence", "Fences"), ("pool", "Pool areas"), ("lawn", "Lawn care"), ("beds", "Beds, mulch and cleanups"), ("garden", "Gardens"), ("hardscape", "Patios and walkways"), ("grading", "Grading and site work")]
    secs = ""
    for c, label in cats:
        ns = [n for n, m in PH.items() if m["cat"] == c]
        secs += f'<h2 class="gh">{label}</h2><div class="gal">' + "".join(f'<a class="g" href="/img/p{n}{"" if n in LARGE else "-sm"}.webp" data-lb>{img(n)}</a>' for n in ns) + "</div>"
    page("/gallery/", "Project Gallery | Fences and Landscaping by Marino's, Pennsville NJ",
         "Photos of real fence installs, lawn care, mulching, patios and yard projects by Marino's Landscaping in Pennsville and Salem County NJ.",
         f'{crumbs_html(cr)}<section class="wrap sec"><h1>Project gallery</h1><p class="lead">Real work by our crew across Salem County. Tap a photo to enlarge.</p>{secs}</section>', [crumbs_schema(cr)])

    cr = [("Home", "/"), ("About", "/about/")]
    page("/about/", "About Marino's Landscaping | Pennsville NJ Fence and Landscape Company",
         "Meet Nino and the Marino's Landscaping crew: a licensed, insured fence and landscape contractor serving Pennsville and Salem County NJ.",
         f'''{crumbs_html(cr)}<section class="wrap sec split"><div class="prose"><h1>About Marino's Landscaping</h1>
<p>Marino's Landscaping is a local fence and landscape company based in Pennsville, New Jersey, led by owner Nino. What started with lawn care grew into a full outdoor company, and today fencing is our main specialty alongside lawn maintenance, cleanups, landscape installation and yard projects.</p>
<p>Customers keep coming back for the same reasons: we answer the phone, we show up when we say we will, we price jobs fairly, and we leave every property clean. Many of our lawn customers have been with us for years and later hired us for a new fence.</p>
{ph("Owner bio: Nino's full name as he wants it shown, background, how and when he started, years in business, crew size, and a headshot or crew photo.")}
<h2>Licensed and insured</h2><p>Marino's Landscaping LLC is fully licensed and insured, and registered as a New Jersey Home Improvement Contractor (#13VH12657600).</p>
<h2>What we value</h2><ul class="checks"><li>Honest, fair pricing</li><li>Fast communication</li><li>Respect for your property</li><li>Work we're proud to put our name on</li></ul></div>
<aside class="side"><div class="headshot">{ph("Headshot of Nino or a crew photo")}</div>{review_card(61)}{review_card(48)}</aside></section>''', [crumbs_schema(cr)])

    cr = [("Home", "/"), ("Financing", "/financing/")]
    page("/financing/", "Financing for Fences and Landscaping | Marino's Landscaping",
         "Pay over time with Affirm financing for fences, patios and landscaping projects from Marino's Landscaping, Pennsville NJ.",
         f'''{crumbs_html(cr)}<section class="wrap sec narrow"><h1>Financing available</h1><p class="lead">Start your fence, patio or landscape project now and pay over time.</p>
<p>We offer third-party financing through Affirm, including flexible monthly payment options for qualified customers. Ask about financing when we give your estimate.</p>
<p>Financing is subject to approval by the lender. Terms depend on your credit and the project amount.</p>
<div class="btns"><a class="btn" href="/contact/">Request a quote</a><a class="btn btn-outline" href="tel:{PHONE_E164}">Call {PHONE}</a></div></section>''', [crumbs_schema(cr)])

    cr = [("Home", "/"), ("Contact", "/contact/")]
    opts = "".join(f'<label class="chk"><input type="checkbox" name="svc" value="{e(s["name"])}"> {e(s["name"])}</label>' for s in SERVICES)
    towns = "".join(f'<option>{e(t["full"])}</option>' for t in TOWNS) + "<option>Other</option>"
    page("/contact/", "Free Quote and Contact | Marino's Landscaping, Pennsville NJ",
         "Request a free estimate from Marino's Landscaping. Call or text (856) 718-2600 or email marinoslawns@gmail.com. Serving Pennsville and Salem County NJ.",
         f'''{crumbs_html(cr)}<section class="wrap sec split"><div><h1>Get a free quote</h1><p class="lead">Tell us about the job. Your message opens in your phone's text or email app, ready to send to us.</p>
<div class="form" id="quote">
<label>Name<input id="f-name" autocomplete="name" required></label>
<label>Phone<input id="f-phone" type="tel" autocomplete="tel" required></label>
<label>Email<input id="f-email" type="email" autocomplete="email"></label>
<label>Town<select id="f-town"><option value="">Select your town</option>{towns}</select></label>
<fieldset><legend>Services</legend><div class="chks">{opts}</div></fieldset>
<label>Project details<textarea id="f-msg" rows="4" placeholder="For example: about 150 feet of white vinyl privacy fence with one gate"></textarea></label>
<p class="err" id="f-err" hidden>Please add your name and phone number.</p>
<div class="btns"><button class="btn" data-send="sms" type="button">Send by text</button><button class="btn btn-outline" data-send="email" type="button">Send by email</button></div>
<p class="small">Prefer to talk? Call <a href="tel:{PHONE_E164}">{PHONE}</a>.</p></div></div>
<aside class="side"><div class="quote-box"><h3>Contact Marino's Landscaping</h3>
<p><a href="tel:{PHONE_E164}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a><br>Pennsville, NJ</p>
<p><strong>Hours</strong><br>Monday to Friday: 9:00 am to 5:00 pm</p>{ph("Saturday and Sunday hours")}
<a class="btn wide" href="tel:{PHONE_E164}">Call now</a><a class="btn btn-outline wide" href="sms:{PHONE_E164}">Text us</a></div>{review_card(5)}</aside></section>''', [crumbs_schema(cr)])

    page("/404.html", "Page not found | Marino's Landscaping", "Page not found.",
         f'<section class="wrap sec narrow"><h1>Page not found</h1><p>That page has moved. Try our <a href="/services/">services</a> or <a href="/contact/">get a free quote</a>.</p></section>')

def build_meta():
    open(os.path.join(OUT, "robots.txt"), "w").write(
        "# PREVIEW BUILD: do not index\nUser-agent: *\nDisallow: /\n" if PREVIEW else
        f"User-agent: *\nAllow: /\n\n# AI crawlers welcome\nUser-agent: GPTBot\nAllow: /\nUser-agent: OAI-SearchBot\nAllow: /\nUser-agent: PerplexityBot\nAllow: /\nUser-agent: ClaudeBot\nAllow: /\nUser-agent: Google-Extended\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    urls = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in PAGES if p != "/404.html")
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    svc = "\n".join(f"- [{s['name']}]({SITE}/services/{s['slug']}/): {s['meta']}" for s in SERVICES)
    towns = "\n".join(f"- [{t['name']}]({SITE}/service-areas/{t['slug']}/)" for t in TOWNS)
    open(os.path.join(OUT, "llms.txt"), "w").write(f"""# Marino's Landscaping

> Marino's Landscaping LLC is a licensed and insured fence and landscape contractor based in Pennsville, New Jersey (Salem County). Owner: Nino. Fencing is the main specialty, with lawn mowing, cleanups, mulching, landscape design, patios, shed pads, drainage and snow removal. Phone (856) 718-2600, email {EMAIL}. Hours Monday to Friday 9 am to 5 pm. NJ Home Improvement Contractor #13VH12657600. Rated 5.0 across {len(REVIEWS)} Google and Facebook reviews.

Not affiliated with other businesses named Marino's Landscaping in other parts of New Jersey.

## Services
{svc}

## Service areas
{towns}

## Key pages
- [Reviews]({SITE}/reviews/)
- [Gallery]({SITE}/gallery/)
- [About]({SITE}/about/)
- [Financing]({SITE}/financing/)
- [Free quote and contact]({SITE}/contact/)
- [Facebook]({FACEBOOK})
- [Google Business Profile]({GBP})
""")

if __name__ == "__main__":
    for f in os.listdir(OUT):
        p = os.path.join(OUT, f)
        if f != "img": shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    shutil.copy(os.path.join(ROOT, "src/styles.css"), OUT); shutil.copy(os.path.join(ROOT, "src/site.js"), OUT)
    build_home(); build_services(); build_towns(); build_other(); build_meta()
    print(f"built {len(PAGES)} pages, PREVIEW={PREVIEW}")
