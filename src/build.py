#!/usr/bin/env python3
"""Builds every page in public_html/ from the fragments in src/fragments/.
Run:  python3 src/build.py
Every page gets the same hero photo, menu, footer, and mobile call bar."""
import html, json, re, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "fragments"
OUT = ROOT / "public_html"
SITE = "https://san-antonio-christmas-light-installation.com/"
BIZ = "San Antonio Christmas Light Installation"
PHONE_TEL = "+15126799023"
PHONE = "(512) 679-9023"
EMAIL = "service@san-antonio-christmas-light-installation.com"
HERO_IMG = "img/hero-christmas-san-antonio.webp"

NAV = [("index.html", "Home"), ("residential-christmas-light-installation.html", "Residential"),
       ("commercial-christmas-light-installation.html", "Commercial"), ("blog/", "Blog"),
       ("about.html", "About"), ("contact.html", "Contact")]

POSTS = [
    dict(slug="benefits-of-professional-christmas-light-installation", tag="Homeowner Guide",
         title="The Benefits of Professional Christmas Light Installation",
         h1='The Benefits of <span>Professional</span> Christmas Light Installation',
         desc="Why more San Antonio families hire pros to hang their Christmas lights: safety, time saved, a cleaner look, no damage to your home, and pricing that's more reasonable than you think.",
         date="2026-11-29", read="6 min read"),
    dict(slug="christmas-light-safety-tips-san-antonio", tag="Safety",
         title="Christmas Light Safety Tips for San Antonio Homeowners",
         h1='Christmas Light <span>Safety Tips</span> for San Antonio Homeowners',
         desc="Ladder safety, choosing safe lights, extension cords, GFCI outlets, and San Antonio weather tips to keep your family safe while decorating for the holidays.",
         date="2026-11-29", read="6 min read"),
    dict(slug="how-to-choose-a-christmas-light-installation-company-san-antonio", tag="Hiring Guide",
         title="How to Choose a Christmas Light Installation Company in San Antonio",
         h1='How to Choose a Christmas Light Installation Company in <span>San Antonio</span>',
         desc="What to look for when hiring a Christmas light installer in San Antonio: pricing, what's included, insurance, reviews, red flags, and the questions to ask first.",
         date="2026-11-29", read="5 min read"),
    dict(slug="when-to-book-christmas-light-installation-san-antonio", tag="Planning",
         title="When to Book Christmas Light Installation in San Antonio",
         h1='When to Book Christmas Light Installation in <span>San Antonio</span>',
         desc="A simple holiday lighting timeline for San Antonio homes and businesses, and why booking your Christmas light installation early gets you the best dates.",
         date="2026-11-29", read="4 min read"),
]


def nav(R, current):
    items = "".join(
        f'<li><a href="{R}{href}"{" aria-current=\"page\"" if href == current else ""}>{label}</a></li>'
        for href, label in NAV)
    return f'''  <nav class="nav" aria-label="Main">
    <div class="wrap">
      <a class="nav__brand" href="{R}index.html">San Antonio <span>Christmas Lights</span></a>
      <ul class="nav__links">
        {items}
        <li class="nav__phone-li"><a class="nav__phone" href="tel:{PHONE_TEL}">{PHONE}</a></li>
      </ul>
    </div>
  </nav>
'''


def hero(R, h, kind):
    cls = {"home": "hero", "inner": "hero hero--inner", "post": "hero hero--post"}[kind]
    eyebrow = f'<span class="hero__eyebrow">{h["eyebrow"]}</span>' if h.get("eyebrow") else ""
    crumbs = h.get("crumbs", "")
    sub = f'<p>{h["sub"]}</p>' if h.get("sub") else ""
    buttons = ""
    if h.get("buttons"):
        buttons = '<div class="hero__buttons">' + "".join(
            f'<a class="btn btn--{style}" href="{href}">{label}</a>' for label, href, style in h["buttons"]) + "</div>"
    return f'''  <!-- ========== HERO START ========== -->
  <header class="{cls}">
    <img class="hero__bg" src="{R}{HERO_IMG}" alt="{h.get("alt", "Home with professionally installed Christmas lights in San Antonio, Texas")}"
      width="1920" height="1080" fetchpriority="high" decoding="async" onerror="this.style.display='none'">
    <div class="hero__content">
      {crumbs}
      {eyebrow}
      <h1>{h["h1"]}</h1>
      {sub}
      {buttons}
    </div>
  </header>
  <!-- ========== HERO END ========== -->
'''


def footer(R):
    links = "".join(f'<li><a href="{R}{href}">{label}</a></li>' for href, label in NAV)
    return f'''
  <footer class="footer">
    <div class="wrap">
      <div>
        <strong style="color:var(--cream)">{BIZ}</strong><br>
        <a href="tel:{PHONE_TEL}">{PHONE}</a> ·
        <a href="mailto:{EMAIL}">{EMAIL}</a><br>
        Serving San Antonio, Texas
      </div>
      <ul>{links}</ul>
    </div>
  </footer>
'''


def mobile_bar(R, quote_href):
    return f'''
  <div class="mobile-bar">
    <a class="btn btn--ghost" href="tel:{PHONE_TEL}">📞 Call Now</a>
    <a class="btn btn--primary" href="{quote_href}">Get a Quote</a>
  </div>
'''


def ld(obj):
    return '  <script type="application/ld+json">\n' + json.dumps(obj, indent=2, ensure_ascii=False) + "\n  </script>\n"


def business_schema():
    return {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "name": BIZ,
            "description": "Professional Christmas light installation in San Antonio, Texas at reasonable prices.",
            "url": SITE, "telephone": "+1-512-679-9023", "email": EMAIL,
            "areaServed": {"@type": "City", "name": "San Antonio",
                           "containedInPlace": {"@type": "State", "name": "Texas"}}}


def faq_schema(body):
    qs = re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", body, re.S)
    if not qs:
        return None
    clean = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t)).strip()
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": clean(q),
                            "acceptedAnswer": {"@type": "Answer", "text": clean(a)}} for q, a in qs]}


def crumbs_schema(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p}
                                for i, (n, p) in enumerate(items)]}


def page(path, title, desc, hero_html, body, current, schemas=(), quote_href=None):
    depth = path.count("/")
    R = "../" * depth
    canon = SITE + (path[:-len("index.html")] if path.endswith("index.html") else path)
    if path == "index.html":
        canon = SITE
    body = body.replace("{R}", R)
    schema_html = "".join(ld(s) for s in schemas if s)
    out = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{canon}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{canon}">
  <meta property="og:image" content="{SITE}{HERO_IMG}">
  <link rel="preload" as="image" href="{R}{HERO_IMG}" fetchpriority="high">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;0,700;1,700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{R}css/site.css">
{schema_html}</head>
<body class="has-mobile-bar">

{nav(R, current)}
{hero_html.replace("{R}", R)}
{body}
{footer(R)}
{mobile_bar(R, quote_href or R + "contact.html")}
  <script src="{R}js/quote-form.js"></script>
</body>
</html>
'''
    dest = OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out)
    return path


def frag(name):
    s = (SRC / name).read_text()
    # mobile bar is now added by the builder
    s = re.sub(r"\s*<!-- STICKY MOBILE CALL BAR -->.*?</div>\n", "\n", s, flags=re.S)
    return s


built = []

# ---------- HOME ----------
home_body = frag("home.html")
built.append(page("index.html",
    "Expert Christmas Light Installation in San Antonio, Texas",
    "Professional Christmas light installation in San Antonio, Texas at reasonable prices. Tired of outrageous quotes? Get a quote from a local San Antonio installer.",
    hero("", dict(eyebrow="Holiday Season 2026",
                  h1="Expert Christmas Light Installation in <span>San Antonio, Texas</span>",
                  sub="We offer professional Christmas light installation in San Antonio, Texas! Tired of getting quoted outrageous prices? Try us! We keep our prices more reasonable to make Christmas light installation accessible to our fellow San Antonians!",
                  buttons=[("Get My Quote", "#quote", "primary"), (f"Call {PHONE}", f"tel:{PHONE_TEL}", "ghost")]), "home"),
    home_body, "index.html", [business_schema(), faq_schema(home_body)], quote_href="#quote"))

# ---------- RESIDENTIAL ----------
res = frag("residential.html")
built.append(page("residential-christmas-light-installation.html",
    "Residential Christmas Light Installation in San Antonio, TX | Homes",
    "Residential Christmas light installation for San Antonio homes. Rooflines, trees, walkways and more, professionally installed at reasonable prices. Stay off the ladder this year.",
    hero("", dict(eyebrow="Residential Service",
                  h1="Residential Christmas Light Installation in <span>San Antonio, TX</span>",
                  sub="Your home, glowing all season. No ladders, no tangles, no outrageous quotes. Just professional holiday lighting made affordable for San Antonio families.",
                  buttons=[("Get My Home Quote", "#quote", "primary"), (f"Call {PHONE}", f"tel:{PHONE_TEL}", "ghost")],
                  alt="San Antonio home decorated with professionally installed Christmas lights"), "inner"),
    res, "residential-christmas-light-installation.html",
    [{"@context": "https://schema.org", "@type": "Service", "serviceType": "Residential Christmas light installation",
      "name": "Residential Christmas Light Installation", "provider": business_schema(),
      "areaServed": {"@type": "City", "name": "San Antonio"}},
     faq_schema(res), crumbs_schema([("Home", ""), ("Residential Christmas Light Installation", "residential-christmas-light-installation.html")])],
    quote_href="#quote"))

# ---------- COMMERCIAL ----------
com = frag("commercial.html")
built.append(page("commercial-christmas-light-installation.html",
    "Commercial Christmas Light Installation in San Antonio, Texas | Businesses",
    "Commercial Christmas light installation for San Antonio businesses: storefronts, restaurants, offices, HOAs and shopping centers. Scheduled around your hours at reasonable prices.",
    hero("", dict(eyebrow="Commercial Service",
                  h1="Commercial Christmas Light Installation in <span>San Antonio, Texas</span>",
                  sub="Holiday lighting for storefronts, restaurants, offices, HOAs and more. Professional results, planned around your business, at a price that makes sense.",
                  buttons=[("Request a Proposal", "#proposal", "primary"), (f"Call {PHONE}", f"tel:{PHONE_TEL}", "ghost")],
                  alt="San Antonio business decorated with commercial Christmas lights"), "inner"),
    com, "commercial-christmas-light-installation.html",
    [{"@context": "https://schema.org", "@type": "Service", "serviceType": "Commercial Christmas light installation",
      "name": "Commercial Christmas Light Installation", "provider": business_schema(),
      "areaServed": {"@type": "City", "name": "San Antonio"}},
     faq_schema(com), crumbs_schema([("Home", ""), ("Commercial Christmas Light Installation", "commercial-christmas-light-installation.html")])],
    quote_href="#proposal"))

# ---------- ABOUT ----------
built.append(page("about.html",
    "About Us | Christmas Light Installation in San Antonio, Texas",
    "Meet your local San Antonio Christmas light installers. Professional holiday lighting at reasonable prices, so every San Antonio family can enjoy a festive home.",
    hero("", dict(eyebrow="About Us", h1="Local Installers. <span>Fair Prices.</span>",
                  sub="We're San Antonians helping San Antonians light up their homes for the holidays, without the outrageous price tag.",
                  buttons=[("Get a Quote", "contact.html", "primary")]), "inner"),
    frag("about.html"), "about.html", [business_schema()]))

# ---------- CONTACT ----------
built.append(page("contact.html",
    "Contact Us | Get a Christmas Light Installation Quote in San Antonio, TX",
    f"Get a quote for professional Christmas light installation in San Antonio, Texas. Call {PHONE} or email {EMAIL}.",
    hero("", dict(eyebrow="Contact Us", h1="Get Your <span>Quote</span>",
                  sub="Tell us a little about your home or business and we'll get back to you with a fair, reasonable price.",
                  buttons=[(f"Call {PHONE}", f"tel:{PHONE_TEL}", "primary")]), "inner"),
    frag("contact.html").replace('class="quote-form"', 'class="quote-form" data-subject="Christmas Light Quote Request"'),
    "contact.html", [business_schema()]))

# ---------- BLOG POSTS ----------
def nice_date(d):
    import datetime
    return datetime.date.fromisoformat(d).strftime("%B %-d, %Y")

def post_card(p, R):
    return f'''          <a class="card post-card" href="{R}blog/{p["slug"]}.html">
            <span class="post-card__tag">{p["tag"]}</span>
            <h3>{p["title"]}</h3>
            <p>{p["desc"]}</p>
            <span class="post-card__more">Read article →</span>
          </a>
'''

for p in POSTS:
    content = (SRC / "posts" / f'{p["slug"]}.html').read_text()
    related = "".join(post_card(o, "{R}") for o in POSTS if o is not p)
    body = f'''  <main>
    <article class="section">
      <div class="wrap prose">
{content}
      </div>
    </article>

    <section class="section section--alt cta">
      <div class="wrap">
        <h2>Ready for a Beautiful, Stress-Free Holiday?</h2>
        <p style="margin-left:auto;margin-right:auto">Professional Christmas light installation in San Antonio at prices that make sense.</p>
        <div class="btns">
          <a class="btn btn--primary" href="{{R}}contact.html">Get a Quote</a>
          <a class="btn btn--ghost" href="tel:{PHONE_TEL}">Call {PHONE}</a>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="wrap">
        <h2>Keep Reading</h2>
        <div class="grid">
{related}        </div>
      </div>
    </section>
  </main>
'''
    crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{{R}}index.html">Home</a> › <a href="{{R}}blog/">Blog</a> › {p["tag"]}</nav>'
    path = f'blog/{p["slug"]}.html'
    built.append(page(path, p["title"], p["desc"],
        hero("", dict(crumbs=crumbs, eyebrow=p["tag"], h1=p["h1"],
                      sub=f'<span class="hero__meta">{nice_date(p["date"])} · {p["read"]}</span>'), "post"),
        body, "blog/",
        [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
          "description": p["desc"], "datePublished": p["date"], "dateModified": p["date"],
          "image": SITE + HERO_IMG, "mainEntityOfPage": SITE + path,
          "author": {"@type": "Organization", "name": BIZ}, "publisher": {"@type": "Organization", "name": BIZ}},
         crumbs_schema([("Home", ""), ("Blog", "blog/"), (p["title"], path)])]))

# ---------- BLOG ARCHIVE ----------
cards = "".join(post_card(p, "{R}") for p in POSTS)
archive = f'''  <main>
    <section class="section">
      <div class="wrap">
        <div class="center">
          <span class="eyebrow">All Articles</span>
          <h2>Tips, Guides &amp; Holiday Lighting Advice</h2>
          <p>Practical advice for San Antonio homeowners and businesses planning their holiday lighting.</p>
        </div>
        <div class="grid">
{cards}        </div>
      </div>
    </section>
    <section class="section section--alt cta">
      <div class="wrap">
        <h2>Skip the Ladder This Year</h2>
        <p style="margin-left:auto;margin-right:auto">Let us handle your Christmas lights at a price that makes sense.</p>
        <div class="btns">
          <a class="btn btn--primary" href="{{R}}contact.html">Get a Quote</a>
          <a class="btn btn--ghost" href="tel:{PHONE_TEL}">Call {PHONE}</a>
        </div>
      </div>
    </section>
  </main>
'''
built.append(page("blog/index.html",
    "Christmas Light Installation Blog | San Antonio Holiday Lighting Tips",
    "Christmas light installation tips, safety advice, hiring guides and planning timelines for San Antonio homeowners and businesses.",
    hero("", dict(eyebrow="Our Blog", h1="San Antonio Holiday <span>Lighting Blog</span>",
                  sub="Guides, safety tips and planning advice to help you light up your home or business."), "inner"),
    archive, "blog/",
    [{"@context": "https://schema.org", "@type": "Blog", "name": "San Antonio Holiday Lighting Blog", "url": SITE + "blog/",
      "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": SITE + f'blog/{p["slug"]}.html',
                    "datePublished": p["date"]} for p in POSTS]}]))

# ---------- SITEMAP + ROBOTS ----------
urls = []
for path in built:
    loc = SITE if path == "index.html" else SITE + (path[:-len("index.html")] if path.endswith("index.html") else path)
    urls.append(f"  <url><loc>{loc}</loc><lastmod>2026-11-29</lastmod></url>")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n")
print("Built:", *built, sep="\n  ")
