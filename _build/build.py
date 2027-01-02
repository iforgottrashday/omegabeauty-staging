"""Generates the whole Omega Beauty & Wellness site.

    python3 _build/build.py                              # staging build into this repo (staging.omegabeautycincy.com)
    python3 _build/build.py --target live --out DIR      # live build into a checkout of the live repo (use _build/promote.py)

Page text lives in _build/content/ (one file per service page, plus holiday, policies and blog posts).
Site-wide facts (phone, hours, booking links, pixels) are the constants below.
Photos: originals in _src/images/, web copies are generated into images/ (see _build/images.py).
"""
import argparse, datetime, hashlib, html, importlib.util, json, os, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_build"))
import images as imgpipe  # noqa: E402
from alts import ALT  # noqa: E402  (alt text for photos, for SEO)

ap = argparse.ArgumentParser()
ap.add_argument("--target", choices=["staging", "live"], default="staging")
ap.add_argument("--out", default=None, help="output folder (default: this repo for staging)")
args = ap.parse_args()
LIVE = args.target == "live"
OUT = pathlib.Path(args.out).resolve() if args.out else ROOT
if LIVE and OUT == ROOT:
    sys.exit("A live build must go to the live repo checkout: --out ../omegabeauty-site (use _build/promote.py)")

# ------------------------------------------------------------------ site facts
NAME = "Omega Beauty & Wellness"
LIVE_DOMAIN = "https://www.omegabeautycincy.com"
STAGING_DOMAIN = "https://staging.omegabeautycincy.com"
DOMAIN = LIVE_DOMAIN if LIVE else STAGING_DOMAIN
CANON = LIVE_DOMAIN  # canonical URLs always point at the live site

BOOK = "https://booking.omegabeautycincy.com"
SERVICES_URL = "https://omegabeauty.zenoti.com/webstoreNew/services"
GIFT = "https://omegabeauty.zenoti.com/webstoreNew/giftcards/9f5b27e3-d6de-4239-a458-aeb5e0d5ec9a"
PHONE, TEL = "513-402-2216", "tel:+15134022216"
EMAIL = "clients@omegabeautycincy.com"
IG = "https://www.instagram.com/omegabeautycincy"
FB = "https://www.facebook.com/OmegaBeautyCincy/"
CAREERS_APPLY = "https://www.indeed.com/q-Omega-jobs.html?vjk=b81f6ab86b99c1f1"

# Tracking. Only loaded on the live site, so testing on staging never pollutes ad data.
META_PIXEL = "685513925176704"
TIKTOK_PIXEL = "DAHHKV3C77U6DLE3JK70"
GA4 = ""  # e.g. "G-XXXXXXX" — Wix Analytics goes away with Wix; add GA4 here if you want visitor stats
GSC_VERIFY = "48OylPCPrHWo_mzTbVK4skcXrER1P2gzcCNfAjShv1U"

# Website chat: Zenoti HyperConnect SmartBot (HyperConnect > Settings > SmartBot > Webbot Settings > Script).
# Chats land in HyperConnect, where staff take over when the bot hands off. Loads on staging AND live
# (so it can be tested), a moment after the page finishes loading so it never slows the page down.
# Set SMARTBOT_ORG = "" to turn chat off.
SMARTBOT_ORG = "b393de12-33a3-4007-94ca-7d3306d71beb"
SMARTBOT_CENTER = "9f5b27e3-d6de-4239-a458-aeb5e0d5ec9a"  # Omega OTR

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
LOCATIONS = [
    {"id": "otr", "name": "Omega OTR", "area": "Over-the-Rhine", "street": "212 W 12th Street", "zip": "45202",
     "map": "https://maps.app.goo.gl/oK6AVDF2fHSFvBCm7", "img": "otr-palm-hallway",
     "hours": [("09:00", "19:00")] * 6 + [("09:00", "16:00")],
     "blurb": "Mediterranean gardens in the middle of the city: old stone, dense greenery and rooms that open up for friends.",
     "notes": ["Double-check your GPS is taking you to Cincinnati, not the similar address in Covington.",
               "On-street parking is metered on the CINCYEZPARK app. There are also lots beneath Washington Park, on Elm and on Central."]},
    {"id": "west", "name": "Omega West", "area": "West Side", "street": "5981 Harrison Ave, Suite 4", "zip": "45248",
     "map": "https://maps.app.goo.gl/3BAxCQtan8GGKRHy8", "img": "west-lobby-chairs",
     "hours": [("09:00", "20:00")] * 5 + [("09:00", "19:00"), ("09:00", "16:00")],
     "blurb": "A hometown favorite in Dent. Earthy, moody and serene, with all-private rooms and free parking out front.",
     "notes": ["Free lot parking directly in front of the spa."]},
]

EXPERIENCES = [  # (path, menu label, card title, image, blurb)
    ("/japaneseheadspa", "Japanese Head Spa", "Japanese Head Spa", "ultimate-head-spa", "Home of Cincinnati's original."),
    ("/facials", "Facials, Peels & Sculpting", "Facials", "spa-facial", "World-class facials, peels and sculpting."),
    ("/massage", "Massage", "Massage", "body-massage", "A body massage for repair and total relaxation."),
    ("/asmr", "ASMR", "ASMR", "scratch-therapy-asmr-experience", "Nurture your senses for balance and clarity."),
    ("/foot-spa", "Foot Spa", "Foot Spa", "foot-spa-massage-blue-water", "All heels welcome."),
    ("/blowout-bar", "Blowout Bar", "Blowout Bar", "signature-wash-and-blowout", "The perfect finish to your hair."),
    ("/daypackages", "Day Packages", "Day Packages", "kidspa", "Indulge in a day of pampering."),
    ("/add-ons", "Add-Ons", "Add-Ons", "dermaplaning-facial-add-on", "Customize your spa day."),
]
ENHANCEMENTS = [
    ("/browandlash", "Brows & Lashes", "Brows & Lashes", "lashlift-tint", "Cincinnati's most beautiful brows."),
    ("/permanentmakeup", "Permanent Makeup", "Permanent Makeup", "microblading", "Nail the look. Every single day."),
    ("/microneedling", "Liquid Microneedling", "Liquid Microneedling", "liquid-microneedling", "Tighter skin without downtime."),
    ("/hairrestoration", "Hair Restoration", "Hair Restoration", "nanostamp", "Stimulate growth, nourish and renew."),
    ("/scalpcare", "Scalp Care", "Scalp Care", "soothing-scalp-relief", "Hydration, detox and relief."),
    ("/spraytan", "Spray Tan", "Spray Tan", "spraytan2", "A beautiful glow without the harmful rays."),
    ("/waxing", "Waxing", "Waxing", "wax", "Brazilian and full body, done right."),
]
ABOUT = [("/facilities", "Facilities"), ("/omegateam", "Our Team"), ("/policies", "Policies"),
         ("/careers", "Careers"), ("/contact", "Contact"), ("/blog", "Blog")]

# ------------------------------------------------------------------ content modules
def load(name):
    f = ROOT / "_build/content" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
HOL = load("holiday")
POLICIES = load("policies").SECTIONS
POSTS = []
for f in sorted((ROOT / "_build/content/posts").glob("*.py")):
    spec = importlib.util.spec_from_file_location(f.stem, f)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    POSTS.append(m.POST)
POSTS.sort(key=lambda p: p["date"], reverse=True)
CATS = [("facials", "Facials"), ("skincare", "Skincare"), ("lashes", "Lashes"), ("hair-growth", "Hair Growth")]

# ------------------------------------------------------------------ helpers
OUT.mkdir(parents=True, exist_ok=True)
if OUT != ROOT:  # copy static files into the live checkout
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    shutil.copyfile(ROOT / "favicon.ico", OUT / "favicon.ico")
SIZES = imgpipe.process(OUT)
ASSET_V = hashlib.md5((ROOT / "assets/style.css").read_bytes() + (ROOT / "assets/site.js").read_bytes()).hexdigest()[:8]
GENERATED = []
IMG_LOG = []        # photos used on the page being built (for the image sitemap)
PAGE_IMAGES = {}    # path -> [(name, alt)]
TODAY = datetime.date.today().isoformat()

def esc(s):
    return html.escape(s or "", quote=True)

def x(url):
    return f'href="{esc(url)}" target="_blank" rel="noopener"'

def pic(name, alt="", sizes="100vw", cls="", eager=False, focus=None):
    """Responsive <img> for a photo in _src/images (by file name without extension)."""
    if name not in SIZES:
        raise SystemExit(f"Missing image: _src/images/{name}.jpg (used with alt '{alt}')")
    alt = ALT.get(name) or alt
    IMG_LOG.append((name, alt))
    s = SIZES[name]
    W, H = s["w"], s["h"]
    srcset = ", ".join(f"/images/{name}-{w}.webp {min(w, W)}w" for w in s["widths"])
    mid = [w for w in s["widths"] if w <= 960][-1]
    load_attr = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    st = f' style="object-position:{focus}"' if focus else ""
    return (f'<img src="/images/{name}-{mid}.webp" srcset="{srcset}" sizes="{sizes}" width="{W}" height="{H}" '
            f'alt="{esc(alt)}" {load_attr}{c}{st}>')

def paras(lst):
    return "".join(f"<p>{esc(p)}</p>" for p in lst)

def url_of(path):
    return CANON + ("/" if path == "/" else path)

def outfile(path):
    if path == "/":
        return OUT / "index.html"
    return OUT / (path.lstrip("/") + ".html")

def hours_rows(loc):
    rows = []
    for d, (a, b) in zip(DAYS, loc["hours"]):
        rows.append(f"<tr><th scope=\"row\">{d}</th><td>{fmt_t(a)} – {fmt_t(b)}</td></tr>")
    return "".join(rows)

def fmt_t(t):
    h, m = map(int, t.split(":"))
    suf = "am" if h < 12 else "pm"
    h = h % 12 or 12
    return f"{h}{':%02d' % m if m else ''}{suf}"

# ------------------------------------------------------------------ structured data
ORG_ID = CANON + "/#organization"
def spa_ld(loc):
    spec = []
    for d, (a, b) in zip(DAYS, loc["hours"]):
        spec.append({"@type": "OpeningHoursSpecification", "dayOfWeek": d, "opens": a, "closes": b})
    return {"@type": "DaySpa", "@id": f"{CANON}/#{loc['id']}", "name": f"{NAME} – {loc['area']}",
            "parentOrganization": {"@id": ORG_ID}, "url": CANON + "/", "telephone": "+1-513-402-2216", "email": EMAIL,
            "image": f"{CANON}/images/{loc['img']}.jpg", "priceRange": "$$$", "hasMap": loc["map"],
            "address": {"@type": "PostalAddress", "streetAddress": loc["street"], "addressLocality": "Cincinnati",
                        "addressRegion": "OH", "postalCode": loc["zip"], "addressCountry": "US"},
            "openingHoursSpecification": spec}
ORG_LD = {"@type": "Organization", "@id": ORG_ID, "name": NAME, "alternateName": "Omega Beauty", "url": CANON + "/",
          "logo": CANON + "/assets/omega-logo.png", "email": EMAIL, "telephone": "+1-513-402-2216",
          "foundingDate": "2019", "sameAs": [IG, FB]}
SITE_LD = {"@type": "WebSite", "@id": CANON + "/#website", "name": NAME, "url": CANON + "/", "publisher": {"@id": ORG_ID}}

def crumbs_ld(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": url_of(p)} for i, (p, n) in enumerate(trail)]}

def first_price(p):
    m = re.search(r"\$\s?([\d,]+(?:\.\d+)?)", p or "")
    return m.group(1).replace(",", "") if m else None

# ------------------------------------------------------------------ layout
def nav_html(current):
    def group(label, items, gid):
        cur = any(p == current for p, *_ in items)
        links = "".join(f'<li><a href="{p}"{" aria-current=\"page\"" if p == current else ""}>{esc(lbl)}</a></li>' for p, lbl, *_ in items)
        return (f'<li class="{"current" if cur else ""}"><button type="button" aria-expanded="false" aria-controls="{gid}">{label}</button>'
                f'<ul class="drop" id="{gid}">{links}</ul></li>')
    exp = [("/experiences", "Browse all experiences")] + [(p, l) for p, l, *_ in EXPERIENCES]
    enh = [("/enhancements", "Browse all enhancements")] + [(p, l) for p, l, *_ in ENHANCEMENTS]
    hol = (f'<li><a href="/holiday"{" aria-current=\"page\"" if current == "/holiday" else ""}>Holidays</a></li>' if HOL.SHOW else "")
    return (f'<ul class="nav" id="nav">{hol}{group("Experiences", exp, "m-exp")}{group("Enhancements", enh, "m-enh")}'
            f'{group("About", ABOUT, "m-about")}<li><a {x(GIFT)}>Gift Cards</a></li></ul>')

def pixels():
    if not LIVE:
        return ""
    out = ""
    if META_PIXEL:
        out += ("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
                "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];"
                "s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
                f"fbq('init','{META_PIXEL}');fbq('track','PageView');</script>\n"
                f'<noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id={META_PIXEL}&amp;ev=PageView&amp;noscript=1"></noscript>\n')
    if TIKTOK_PIXEL:
        out += ("<script>!function(w,d,t){w.TiktokAnalyticsObject=t;var ttq=w[t]=w[t]||[];ttq.methods=['page','track','identify','instances','debug','on','off','once','ready','alias','group','enableCookie','disableCookie','holdConsent','revokeConsent','grantConsent'],"
                "ttq.setAndDefer=function(t,e){t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}};for(var i=0;i<ttq.methods.length;i++)ttq.setAndDefer(ttq,ttq.methods[i]);"
                "ttq.instance=function(t){for(var e=ttq._i[t]||[],n=0;n<ttq.methods.length;n++)ttq.setAndDefer(e,ttq.methods[n]);return e};"
                "ttq.load=function(e,n){var r='https://analytics.tiktok.com/i18n/pixel/events.js';ttq._i=ttq._i||{},ttq._i[e]=[],ttq._i[e]._u=r,ttq._t=ttq._t||{},ttq._t[e]=+new Date,ttq._o=ttq._o||{},ttq._o[e]=n||{};"
                "var o=d.createElement('script');o.type='text/javascript',o.async=!0,o.src=r+'?sdkid='+e+'&lib='+t;var a=d.getElementsByTagName('script')[0];a.parentNode.insertBefore(o,a)};"
                f"ttq.load('{TIKTOK_PIXEL}');ttq.page();}}(window,document,'ttq');</script>\n")
    if GA4:
        out += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>'
                f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA4}');</script>\n")
    return out

# Photo behind the title area of each page (like Facilities): path -> (photo, focus point "x% y%" for cropping)
HEROES = {
    "/experiences": ("head-spa-water-halo-closeup", "60% 45%"), "/enhancements": ("lash-extension-application", "50% 40%"),
    "/japaneseheadspa": ("head-spa-water-halo", "50% 35%"), "/facials": ("esthetician-facial-treatment", "50% 40%"),
    "/massage": ("hot-stone-massage", "50% 50%"), "/asmr": ("gold-scratch-therapy-claws-asmr", "50% 50%"),
    "/foot-spa": ("omega-foot-spa", "50% 60%"), "/blowout-bar": ("otr-blowout-bar-wide", "50% 50%", "bright"),
    "/daypackages": ("head-spa-scalp-treatment", "50% 50%"), "/add-ons": ("dermaplaning-facial-add-on", "50% 58%"),
 "/facials-over-the-rhine": ("otr-facial-room-wide", "50% 50%"), "/facials-west-side": ("west-treatment-room", "50% 50%"),
    "/browandlash": ("lash-lift-application", "50% 40%"), "/permanentmakeup": ("otr-facial-room-wide", "50% 50%"),
    "/microneedling": ("facial-skin-treatment-hands", "50% 88%"), "/hairrestoration": ("head-spa-halo-rinse", "50% 45%"),
    "/scalpcare": ("head-spa-scalp-wash", "50% 50%"), "/spraytan": ("west-lobby", "50% 50%", "bright"),
    "/waxing": ("otr-facial-room-purple", "50% 50%"), "/omegateam": ("otr-garden-shelf-wide", "50% 50%", "bright"),
    "/careers": ("otr-hallway-curtains", "50% 50%", "bright"), "/contact": ("west-reception-retail", "50% 50%", "bright"),
    "/policies": ("otr-candle-wall", "50% 55%"), "/blog": ("otr-product-bottles", "50% 50%", "bright"),
}
if not HOL.SHOW:  # the off-season /holiday page uses the regular photo hero
    HEROES["/holiday"] = ("head-spa-water-halo", "50% 35%")
def photo_hero(path, body):
    """Turn a page's plain/split title block into a full-width photo hero (text over the photo)."""
    key = path if path in HEROES else ("/blog" if path.startswith("/blog") else None)
    m = re.match(r'\s*<section class="page-hero[^>]*>(.*?)</section>', body, re.S)
    if not key or not m:
        return body
    inner = m.group(1)
    get = lambda rx: (re.search(rx, inner, re.S) or [""])[0]
    crumbs, eyebrow, h1 = get(r'<div class="crumbs">.*?</div>'), get(r'<div class="eyebrow">.*?</div>'), get(r'<h1>.*?</h1>')
    lede, btns, chips = get(r'<p class="lede">.*?</p>'), get(r'<div class="btns">.*?</div>'), get(r'<ul class="chips.*?</ul>')
    copy = re.search(r'<div class="copy">(.*?)</div>', inner, re.S)
    img, focus, *opt = HEROES[key]
    title = re.sub(r"<[^>]+>", "", h1)
    out = f'''<section class="hero inner on-dark{" bright" if opt else ""}" style="padding:0">
  {pic(img, html.unescape(title) + " at Omega Beauty & Wellness in Cincinnati", "100vw", eager=True, focus=focus)}
  <div class="wrap">{crumbs}{eyebrow}{h1}{lede}{btns}</div>
</section>'''
    if copy and copy.group(1).strip():
        out += f'\n<section class="intro-sec"><div class="wrap"><div class="copy">{copy.group(1)}</div></div></section>'
    if chips:
        out += f'\n<section class="intro-sec"><div class="wrap">{chips.replace("chips center", "chips")}</div></section>'
    return out + body[m.end():]

def chat_html():
    if not SMARTBOT_ORG:
        return ""
    return ("<script>addEventListener('load',function(){setTimeout(function(){var s=document.createElement('script');"
            "s.src='https://smartbotui.simplified.io/widget/smartbot.js';"
            f"s.onload=function(){{typeof smartbot!=='undefined'&&smartbot.init('{SMARTBOT_ORG}','{SMARTBOT_CENTER}')}};"
            "document.body.appendChild(s)},1200)})</script>")


def page(path, title, desc, body, ld=None, img="omega-hero", noindex=False, og_type="website", extra_head=""):
    body = photo_hero(path, body)
    canon = url_of(path)
    graph = [d for d in (ld or [])]
    lds = f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)}</script>\n' if graph else ""
    robots = '<meta name="robots" content="noindex, nofollow">\n' if (noindex or not LIVE) else ""
    verify = f'<meta name="google-site-verification" content="{GSC_VERIFY}">\n' if (LIVE and path == "/") else ""
    announce = (f'<div class="announce"><a href="/holiday"><span class="long">{esc(HOL.ANNOUNCEMENT)}</span><span class="short">{esc(HOL.ANNOUNCEMENT_SHORT)}</span></a></div>' if HOL.SHOW and path != "/holiday" else "")
    staging = '' if LIVE else '<div class="staging" aria-hidden="true">Staging · not the live site</div>'
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
{robots}{verify}<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{DOMAIN}/images/{HEROES[path][0] if path in HEROES else img}.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/icon-192.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<meta name="theme-color" content="#ffffff">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Lora:ital,wght@0,400;0,500;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={ASSET_V}">
{extra_head}{lds}{pixels()}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{announce}
<header class="site-head">
  <div class="wrap head-in">
    <a href="/" class="logo"><img src="/assets/omega-logo.webp" width="640" height="208" alt="Omega Beauty &amp; Wellness home"></a>
    {nav_html(path)}
    <div class="head-cta">
      <a class="link" href="{TEL}">{PHONE}</a>
      <a class="btn sm" {x(BOOK)}>Book now</a>
      <button class="menu-btn" aria-expanded="false" aria-controls="nav"><i></i><i></i><span class="sr">Menu</span></button>
    </div>
  </div>
</header>
<main id="main">
{body}
</main>
{footer()}
<div class="mbar"><a class="btn ghost" href="{TEL}">Call</a><a class="btn" {x(BOOK)}>Book now</a></div>
{staging}
<script src="/assets/site.js?v={ASSET_V}" defer></script>
{chat_html()}
</body>
</html>
"""
    f = outfile(path)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc)
    GENERATED.append(str(f.relative_to(OUT)))
    seen, imgs = set(), []
    for n, a in IMG_LOG:
        if n not in seen and f"/images/{n}-" in doc:
            seen.add(n); imgs.append((n, a))
    PAGE_IMAGES[path] = imgs
    IMG_LOG.clear()

def footer():
    locs = "".join(f'''<div><h4>{esc(l["name"])}</h4><address>{esc(l["street"])}<br>Cincinnati, OH {l["zip"]}</address>
      <p style="margin:12px 0 0"><a {x(l["map"])}>Get directions</a></p></div>''' for l in LOCATIONS)
    return f'''<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a href="/" class="foot-logo"><picture><source srcset="/assets/omega-logo-footer.webp" type="image/webp"><img src="/assets/omega-logo-footer.png" width="640" height="208" alt="Omega Beauty &amp; Wellness" loading="lazy" decoding="async"></picture></a>
        <p>Cincinnati's luxury day spa since 2019. By appointment only.</p>
        <p><a href="{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p><a {x(IG)}>Instagram</a> · <a {x(FB)}>Facebook</a></p>
      </div>
      {locs}
      <div><h4>Explore</h4><ul>
        <li><a {x(BOOK)}>Book an appointment</a></li><li><a {x(GIFT)}>Gift cards</a></li>
        <li><a href="/experiences">Experiences</a></li><li><a href="/facilities">Facilities</a></li><li><a href="/policies">Policies</a></li>
        <li><a href="/careers">Spa careers</a></li><li><a href="/blog">Blog</a></li><li><a href="/contact">Contact</a></li></ul></div>
    </div>
    <div class="foot-base"><span>© {datetime.date.today().year} {esc(NAME)}</span><span>Over-the-Rhine · West Side · Cincinnati, Ohio</span></div>
  </div>
</footer>'''

# ------------------------------------------------------------------ shared blocks
WAYS = [
    ("Solo spa day", "Book a visit for just you and really soak in the experience. Typically preferred for technical services such as permanent makeup.", BOOK, "Book"),
    ("Friends experience", "Experience Omega with a friend or loved one. Head Spa and facials are most popular choices.", BOOK, "Book"),
    ("Gift cards", "No scheduling required. Gift cards for a specific service or dollar amount. e-Gift cards and physical gift cards available online.", GIFT, "Shop gift cards"),
    ("Book a surprise", "Great choice for anniversaries, getaways and special occasions.", BOOK, "Book"),
    ("Group experience", "Happily hosting groups such as corporate events and get-togethers. Curating special offerings so everyone in your group has a great experience.", BOOK, "Book"),
    ("Day packages", "The highest luxury experiences we offer. These include multiple services in one visit. Can be enjoyed solo, together or with a group.", "/daypackages", "See packages"),
    ("Free consultation", "We offer a complete skincare and scalp care regimen in-store. We recommend a free skincare consult for an esthetician to recommend the best products for you.", BOOK, "Book"),
]
def ways_section(cls="bg-linen"):
    items = "".join(f'''<a class="way" {x(u) if u.startswith("http") else f'href="{u}"'}><h3>{esc(t)}</h3><p>{esc(d)}</p><span class="link">{esc(c)}</span></a>'''
                    for t, d, u, c in WAYS)
    return f'''<section class="{cls}" id="booking">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">Booking a spa day</div><h2>We make it easy to book for yourself or someone else.</h2></div>
      <p class="copy">Need help booking or have questions? We're happy to help! Give us a call at <a href="{TEL}">{PHONE}</a>.</p></div>
    <div class="ways">{items}</div>
  </div>
</section>'''

def cta_band(title="Your quiet hour is waiting.", text="Book online in a minute, or call and we'll find the perfect time.", cls="bg-linen"):
    return f'''<section class="cta-band {cls}">
  <div class="wrap center">
    <div class="eyebrow">By appointment only</div>
    <h2>{esc(title)}</h2>
    <p class="copy">{esc(text)}</p>
    <div class="btns"><a class="btn" {x(BOOK)}>Book now</a><a class="btn ghost" {x(GIFT)}>Gift cards</a></div>
  </div>
</section>'''

def card(path, title, img, blurb, meta="", sizes="(max-width: 520px) 50vw, (max-width: 1000px) 50vw, 25vw"):
    m = f'<span class="meta">{esc(meta)}</span>' if meta else '<span class="meta">Explore</span>'
    return f'''<a class="card" href="{path}"><div class="img">{pic(img, f"{title} at Omega Beauty & Wellness, Cincinnati", sizes)}</div>{m}<h3>{esc(title)}</h3><p>{esc(blurb)}</p></a>'''

def related(path):
    group = EXPERIENCES if any(p == path for p, *_ in EXPERIENCES) else ENHANCEMENTS
    others = [g for g in group if g[0] != path][:4]
    label = "More experiences" if group is EXPERIENCES else "More enhancements"
    hub, hub_label = ("/experiences", "Browse all experiences") if group is EXPERIENCES else ("/enhancements", "Browse all enhancements")
    cards = "".join(card(p, t, i, b) for p, _, t, i, b in others)
    return f'''<section>
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">{label}</div><h2>While you're here</h2></div>
      <a class="link" href="{hub}">{hub_label}</a></div>
    <div class="cards">{cards}</div>
  </div>
</section>'''

def locations_section(cls="bg-linen", title="Two Cincinnati-area locations"):
    cards = ""
    for l in LOCATIONS:
        today = "".join([])
        summary = "Mon–Sat 9am–7pm · Sun 9am–4pm" if l["id"] == "otr" else "Mon–Fri 9am–8pm · Sat 9am–7pm · Sun 9am–4pm"
        cards += f'''<div class="loc">
      <div class="img">{pic(l["img"], f"{l['name']} in {l['area']}", "(max-width: 520px) 100vw, 25vw")}</div>
      <div class="body"><div class="eyebrow">{esc(l["area"])}</div><h3>{esc(l["name"])}</h3>
        <address>{esc(l["street"])}<br>Cincinnati, OH {l["zip"]}</address>
        <p class="note">{esc(summary)}</p>
        <p class="note">{esc(l["notes"][-1])}</p>
        <a class="link" {x(l["map"])}>Get directions</a></div>
    </div>'''
    return f'''<section class="{cls}" id="locations">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">Our facilities</div><h2>{esc(title)}</h2></div>
      <p class="copy">Proudly serving guests in Over-the-Rhine and on the West Side. <a href="/facilities">Take a look inside</a>.</p></div>
    <div class="locs">{cards}</div>
  </div>
</section>'''

def hours_section():
    cols = "".join(f'<div><h3>{esc(l["name"])}</h3><table>{hours_rows(l)}</table></div>' for l in LOCATIONS)
    return f'''<section id="hours">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">Operating hours</div><h2>By appointment only.</h2></div>
      <a class="btn" {x(BOOK)}>Book here</a></div>
    <div class="hours">{cols}</div>
  </div>
</section>'''

# ------------------------------------------------------------------ service pages
def price_html(p, note=None):
    m = re.match(r"^(.*?)(\$[\d,]+.*)$", p)
    label, amt = (m.group(1).strip(), m.group(2)) if m else ("", p)
    if label.lower().startswith("full sets start at"):
        label = "Full sets from"
    small = f"<small>{esc(label)}</small>" if label else ""
    return f'<div class="price">{small}{esc(amt)}</div>'

MENU_STYLE = os.environ.get("MENU_STYLE", "cards")  # how service menus look: "cards", "zigzag" or "list"

def item_html(it, page_url):
    alt = it["name"] + " at Omega Beauty & Wellness in Cincinnati"
    sizes = "(max-width: 600px) 100vw, (max-width: 1000px) 50vw, 33vw" if MENU_STYLE == "cards" else "(max-width: 860px) 100vw, 50vw"
    img = f'<div class="svc-img">{pic(it["img"], alt, sizes)}</div>' if (it.get("img") and MENU_STYLE != "list") else ""
    dur = f'<span class="dur">{esc(it["dur"])}</span>' if it.get("dur") else ""
    if it.get("note") and "call" in it["note"].lower():
        action = f'<a class="btn sm ghost" href="{TEL}">Call to book</a>'
    else:
        action = f'<a class="btn sm" {x(it.get("book") or BOOK)}>Book now</a>'
    return f'''<article class="svc{"" if img else " noimg"}">
      {img}
      <div class="svc-body">
        <div class="svc-top"><h3>{esc(it["name"])}</h3>{price_html(it["price"])}</div>
        {dur}<div class="desc">{paras(it["desc"])}</div>
        <div class="svc-foot">{action}</div>
      </div>
    </article>'''

def menu_html(items):
    body = "".join(item_html(it, "") for it in items)
    strip = ""
    if MENU_STYLE == "list":
        imgs = [it for it in items if it.get("img")][:4]
        if imgs:
            strip = '<div class="svc-strip">' + "".join(
                f'<figure>{pic(it["img"], it["name"] + " at Omega Beauty & Wellness in Cincinnati", "(max-width: 700px) 50vw, 25vw", cls="crop45")}<figcaption>{esc(it["name"])}</figcaption></figure>'
                for it in imgs) + "</div>"
    return f'{strip}<div class="svc-grid {MENU_STYLE}">{body}</div>'

def know_block(sec):
    t = sec["type"]
    inner = ""
    if sec.get("intro"):
        inner += "".join(f"<p>{esc(p)}</p>" if isinstance(p, str) else (f'<p><a class="link" href="{esc(p["href"])}">{esc(p["link"])}</a></p>' if p["href"].startswith("/") else f'<p><a {x(p["href"])}>{esc(p["link"])}</a></p>') for p in sec["intro"])
    if t == "faq":
        inner += '<div class="faq">' + "".join(
            f'<details><summary>{esc(q["q"])}</summary><div class="ans">{paras(q["a"])}</div></details>' for q in sec["items"]) + "</div>"
    elif sec["items"]:
        if all(i.get("term") for i in sec["items"]):
            inner += '<dl class="terms">' + "".join(f'<div><dt>{esc(i["term"])}</dt><dd>{esc(i["text"])}</dd></div>' for i in sec["items"]) + "</dl>"
        else:
            inner += '<ul class="plain">' + "".join(
                f'<li>{"<b>" + esc(i["term"]) + ":</b> " if i.get("term") else ""}{esc(i["text"])}</li>' for i in sec["items"]) + "</ul>"
    return f'<div class="know"><h2>{esc(sec["title"])}</h2><div class="copy">{inner}</div></div>'

def faq_ld(sections):
    qs = [q for s in sections if s["type"] == "faq" for q in s["items"]]
    if not qs:
        return []
    return [{"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": " ".join(q["a"])}} for q in qs]}]

def service_page(mod, group_label):
    P = load(mod).PAGE
    path = P["path"]
    menus = [s for s in P["sections"] if s["type"] == "menu"]
    infos = [s for s in P["sections"] if s["type"] != "menu"]
    hero_img = P["hero"].get("img") or next((it["img"] for s in menus for it in s["items"] if it.get("img")), None) \
        or next((s.get("img") for s in infos if s.get("img")), None) or "omega-hero"
    intro = f'<div class="copy">{paras(P["intro"])}</div>' if P["intro"] else ""
    first = "#menu" if menus else "#about"
    body = f'''<section class="page-hero" style="padding:0">
  <div class="txt">
    <div class="crumbs"><a href="/">Home</a> / <a href="/{group_label.lower()}">{esc(group_label)}</a></div>
    <div class="eyebrow">{esc(group_label)}</div>
    <h1>{esc(P["hero"]["title"])}</h1>
    {f'<p class="lede">{esc(P["hero"]["sub"])}</p>' if P["hero"].get("sub") else ""}
    {intro}
    <div class="btns"><a class="btn" {x(BOOK)}>Book now</a><a class="btn ghost" href="{first}">{"See the menu" if menus else "Learn more"}</a></div>
  </div>
  <div class="ph-img">{pic(hero_img, P["hero"]["title"] + " at Omega Beauty & Wellness in Cincinnati", "(max-width: 900px) 100vw, 50vw", eager=True)}</div>
</section>'''
    for k, s in enumerate(menus):
        title = s["title"] if s["title"] != "Services" else "The menu"
        sintro = f'<p class="copy">{esc(" ".join(x for x in s["intro"] if isinstance(x, str)))}</p>' if s["intro"] else ""
        items = menu_html(s["items"])
        body += f'''<section class="menu-sec"{' id="menu"' if k == 0 else ""}>
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">{esc(P["hero"]["title"])}</div><h2>{esc(title)}</h2></div>{sintro}</div>
    {items}
  </div>
</section>'''
    if infos:
        blocks = "".join(know_block(s) for s in infos)
        body += f'''<section class="bg-linen" id="about">
  <div class="wrap">
    <div class="eyebrow">{esc(P.get("about_title") or "Good to know")}</div>
    <div style="margin-top:36px">{blocks}</div>
  </div>
</section>'''
    body += related(path) + cta_band()
    services = [{"@type": "Service", "name": it["name"], "description": " ".join(it["desc"])[:300], "provider": {"@id": ORG_ID},
                 "areaServed": {"@type": "City", "name": "Cincinnati"}, "url": url_of(path),
                 **({"offers": {"@type": "Offer", "price": first_price(it["price"]), "priceCurrency": "USD", "url": BOOK}} if first_price(it["price"]) else {})}
                for s in menus for it in s["items"]]
    ld = [crumbs_ld([("/", "Home"), ("/" + group_label.lower(), group_label), (path, P["hero"]["title"])])] + services + faq_ld(infos)
    page(path, P["seo_title"], P["desc"], body, ld=ld, img=hero_img)

for mod in ["japaneseheadspa", "facials", "massage", "asmr", "foot_spa", "blowout_bar", "daypackages"]:
    service_page(mod, "Experiences")
for mod in ["browandlash", "permanentmakeup", "microneedling", "hairrestoration", "scalpcare", "spraytan"]:
    service_page(mod, "Enhancements")


# ------------------------------------------------------------------ location facial pages (local SEO: "facials Cincinnati")
FACIAL_LOCS = {
    "otr": dict(path="/facials-over-the-rhine", h1="Facials in Over-the-Rhine",
        sub="Glass Skin, signature and sculpting facials at Omega OTR, 212 W 12th Street",
        seo="Facials in Over-the-Rhine (OTR), Cincinnati | Omega Beauty & Wellness",
        desc="Luxury facials in Over-the-Rhine at Omega OTR, 212 W 12th Street, Cincinnati. Glass Skin, signature, hydrating and acne facials from $90. Book online.",
        intro=["Omega OTR is our Over-the-Rhine spa: Mediterranean gardens in the middle of the city, with old stone, dense greenery and "
               "quiet treatment rooms a few blocks from Washington Park. It’s an easy escape from downtown, the Banks or a day of errands on Vine.",
               "Every facial on our menu is offered here, from the 45-minute Bearcat Facial to the 90-minute Glass Skin Facial."],
        picks=["Glass Skin Facial", "Omega Signature Facial", "Advanced Sculpting Facial", "Intense Hydration Facial", "Acne Facial", "Bearcat Facial"],
        photos=["otr-facial-room-purple", "otr-facial-room-2", "otr-quiet-room-lanterns"]),
    "west": dict(path="/facials-west-side", h1="Facials on the West Side",
        sub="Glass Skin, signature and sculpting facials at Omega West, 5981 Harrison Ave",
        seo="Facials on Cincinnati's West Side (Dent) | Omega Beauty & Wellness",
        desc="Luxury facials on Cincinnati's West Side at Omega West, 5981 Harrison Ave in Dent. Glass Skin, signature, hydrating and acne facials from $90. Free parking.",
        intro=["Omega West is our West Side spa, a hometown favorite in Dent: earthy, moody and serene, with all-private treatment rooms "
               "and free parking right out front. Close to home for Bridgetown, Green Township, Cheviot, Westwood and Harrison.",
               "Every facial on our menu is offered here, from the 45-minute Bearcat Facial to the 90-minute Glass Skin Facial."],
        picks=["Glass Skin Facial", "Omega Signature Facial", "Advanced Sculpting Facial", "Intense Hydration Facial", "Calm Skin Facial", "Gentleman's Facial"],
        photos=["west-treatment-room", "west-room-door", "west-water-wall"]),
}
def facial_location_page(loc):
    F = FACIAL_LOCS[loc["id"]]
    FP = load("facials").PAGE
    items = {it["name"]: it for sec in FP["sections"] if sec["type"] == "menu" for it in sec["items"]}
    picks = [items[n] for n in F["picks"]]
    other = next(l for l in LOCATIONS if l["id"] != loc["id"])
    oF = FACIAL_LOCS[other["id"]]
    notes = "".join(f"<p>{esc(n)}</p>" for n in loc["notes"])
    body = f"""<section class="page-hero" style="padding:0">
  <div class="txt">
    <div class="crumbs"><a href="/">Home</a> / <a href="/facials">Facials</a></div>
    <div class="eyebrow">{esc(loc["name"])} · {esc(loc["area"])}</div>
    <h1>{esc(F["h1"])}</h1>
    <p class="lede">{esc(F["sub"])}</p>
    <div class="copy">{paras(F["intro"])}</div>
    <div class="btns"><a class="btn" {x(BOOK)}>Book a facial</a><a class="btn ghost" href="#menu">See favorites</a></div>
  </div>
  <div class="ph-img">{pic(F["photos"][0], "", "(max-width: 900px) 100vw, 50vw", eager=True)}</div>
</section>
<section class="menu-sec" id="menu">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">{esc(loc["name"])}</div><h2>Facial favorites</h2></div>
      <a class="link" href="/facials">See the full facial menu</a></div>
    {menu_html(picks)}
  </div>
</section>
<section class="bg-linen">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">Visit</div><h2>{esc(loc["name"])}</h2></div><a class="link" {x(loc["map"])}>Get directions</a></div>
    <div class="split-info">
      <div><address>{esc(loc["street"])}<br>Cincinnati, OH {loc["zip"]}</address>
        <p><a href="{TEL}">{PHONE}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>{notes}
        <p>Prefer the {esc(other["area"])}? <a class="link" href="{oF["path"]}">See facials at {esc(other["name"])}</a></p></div>
      <div><table>{hours_rows(loc)}</table></div>
    </div>
    <div class="photo-pair">{"".join(pic(n, "", "(max-width: 700px) 100vw, 50vw") for n in F["photos"][1:])}</div>
  </div>
</section>""" + cta_band()
    services = [{"@type": "Service", "name": it["name"], "serviceType": "Facial", "description": " ".join(it["desc"])[:300],
                 "provider": {"@id": f"{CANON}/#{loc['id']}"}, "areaServed": {"@type": "City", "name": "Cincinnati"}, "url": url_of(F["path"]),
                 **({"offers": {"@type": "Offer", "price": first_price(it["price"]), "priceCurrency": "USD", "url": BOOK}} if first_price(it["price"]) else {})}
                for it in picks]
    ld = [crumbs_ld([("/", "Home"), ("/facials", "Facials"), (F["path"], F["h1"])]), spa_ld(loc)] + services
    page(F["path"], F["seo"], F["desc"], body, ld=ld, img=F["photos"][0])
for loc in LOCATIONS:
    facial_location_page(loc)

# ------------------------------------------------------------------ add-ons
ADDONS = [
    ("Head Spa Add-Ons", ["Dermaplane", "Bang Trim", "Haircut", "Blowout", "Hot Stones", "Nap Time", "Red Light Therapy", "Scratch Therapy"]),
    ("Facial Add-Ons", ["Brow Tint", "Brow Wax", "Dermaplane", "Hot Stones", "Hydrojelly Mask", "Microcurrent", "Nap Time", "Omega Lip Plump",
                        "Red Light Therapy", "Scalp Massage", "Skin Polish (Enzyme)"]),
    ("Massage Add-Ons", ["Aromatherapy", "CBD Oil", "Cupping", "Red Light Therapy", "Nap Time"]),
]
cols = "".join(f'<div><h3>{esc(t)}</h3><ul class="pricelist">{"".join(f"<li><span>{esc(i)}</span></li>" for i in items)}</ul></div>' for t, items in ADDONS)
page("/add-ons", "Add-Ons | Omega Beauty & Wellness",
     "Service add-ons at Omega Beauty & Wellness, Cincinnati day spa. Customize your spa day with hot stones, red light therapy, dermaplaning, nap time and more.",
     f'''<section class="page-hero" style="padding:0">
  <div class="txt">
    <div class="crumbs"><a href="/">Home</a> / <a href="/experiences">Experiences</a></div>
    <div class="eyebrow">Experiences</div>
    <h1>Experience add-ons</h1>
    <p class="lede">Make it yours. When booking, begin by selecting a service and then choose your favorite customizations.</p>
    <div class="btns"><a class="btn" {x(SERVICES_URL)}>Book now</a><a class="btn ghost" href="#menu">See add-ons</a></div>
  </div>
  <div class="ph-img">{pic("dermaplaning-facial-add-on", "Spa add-ons at Omega", "(max-width: 900px) 100vw, 50vw", eager=True)}</div>
</section>
<section id="menu"><div class="wrap"><div class="cols3">{cols}</div></div></section>
{related("/add-ons")}{cta_band()}''',
     ld=[crumbs_ld([("/", "Home"), ("/experiences", "Experiences"), ("/add-ons", "Add-Ons")])], img="dermaplaning-facial-add-on")

# ------------------------------------------------------------------ waxing
WAX = [("Facial Waxing", [("Brow Wax and Shape Up", "$35")]),
       ("Body Waxing", [("Leg Wax – Full", "$85"), ("Leg Wax – Half", "$50"), ("Underarm Wax", "$30")]),
       ("Bikini & Brazilian Waxing", [("Bikini Wax", "$50"), ("Brazilian Wax", "$65")])]
cols = "".join(f'<div><h3>{esc(t)}</h3><ul class="pricelist">{"".join(f"<li><span>{esc(n)}</span><span>{p}</span></li>" for n, p in items)}</ul></div>' for t, items in WAX)
wax_ld = [{"@type": "Service", "name": n, "provider": {"@id": ORG_ID}, "offers": {"@type": "Offer", "price": p.strip("$"), "priceCurrency": "USD"}} for _, items in WAX for n, p in items]
page("/waxing", "Waxing | Omega Beauty & Wellness",
     "Get the smoothest skin in town with a wax from Omega Beauty & Wellness. Professional Brazilian, bikini, body and facial waxing by licensed estheticians in Cincinnati.",
     f'''<section class="page-hero" style="padding:0">
  <div class="txt">
    <div class="crumbs"><a href="/">Home</a> / <a href="/enhancements">Enhancements</a></div>
    <div class="eyebrow">Enhancements</div>
    <h1>Waxing</h1>
    <p class="lede">One of Cincinnati's top destinations for Brazilian and full body.</p>
    <div class="copy"><p>Waxing at Omega Beauty in Cincinnati is all about expert technique, comfort, and consistently smooth results. Our licensed estheticians and waxing specialists bring years of hands‑on experience, creating a space where clients feel cared for, confident, and completely at ease. From brows to Brazilians, every service is performed with precision and a gentle touch, using high‑quality products that minimize irritation and leave the skin soft and refreshed.</p></div>
    <div class="btns"><a class="btn" {x(BOOK)}>Book now</a><a class="btn ghost" href="#menu">See prices</a></div>
  </div>
  <div class="ph-img">{pic("wax", "Waxing at Omega Beauty", "(max-width: 900px) 100vw, 50vw", eager=True)}</div>
</section>
<section id="menu"><div class="wrap"><div class="head"><div><div class="eyebrow">Waxing</div><h2>The menu</h2></div></div><div class="cols3">{cols}</div></div></section>
<section class="bg-linen"><div class="wrap"><div class="know"><h2>What to expect</h2><div class="copy"><p>Omega Beauty’s waxing team is licensed, highly trained, and trusted, offering years of hands‑on experience in both Brazilian and full‑body waxing. Our estheticians focus on comfort, precision, and skin health, using quality waxes and soothing techniques that make every appointment smooth, quick, and confidence‑boosting. It’s why clients across Cincinnati consider Omega Beauty their go‑to spot for beautifully consistent results.</p></div></div></div></section>
{related("/waxing")}{cta_band()}''',
     ld=[crumbs_ld([("/", "Home"), ("/enhancements", "Enhancements"), ("/waxing", "Waxing")])] + wax_ld, img="wax")

# ------------------------------------------------------------------ experiences
exp_cards = "".join(card(p, t, i, b, "Experience") for p, _, t, i, b in EXPERIENCES)
enh_cards = "".join(card(p, t, i, b, "Enhancement") for p, _, t, i, b in ENHANCEMENTS)
amb = "".join(f'<figure style="margin:0">{pic(n, a, "(max-width: 860px) 100vw, 33vw")}<figcaption class="eyebrow" style="margin-top:14px">{esc(a)}</figcaption></figure>'
              for n, a in [("historic-architecture", "Historic architecture"), ("day-spa-room", "Day spa room"), ("sounds-of-water", "Sounds of water")])
page("/experiences", "Browse Experiences | Omega Beauty & Wellness",
     "Luxury spa experiences at Omega Beauty & Wellness. Japanese head spa, facials, massage, ASMR therapy, blowout bar and more. Two Cincinnati locations with convenient online booking.",
     f'''<section class="page-hero plain">
  <div class="txt"><div class="eyebrow">Experiences at Omega</div><h1>Find your ritual</h1>
    <p class="lede">From Cincinnati's original Japanese Head Spa to facials, massage and ASMR, every visit is built around one goal: you, fully unwound.</p>
    <div class="btns"><a class="btn" {x(SERVICES_URL)}>Book now</a><a class="btn ghost" {x(GIFT)}>Gift cards</a></div></div>
</section>
<section><div class="wrap"><div class="head"><div><div class="eyebrow">Experiences</div><h2>Luxury day spa</h2></div></div><div class="cards">{exp_cards}</div></div></section>
<section><div class="wrap"><div class="head"><div><div class="eyebrow">Enhancements</div><h2>World-class skincare &amp; beauty</h2></div><a class="link" href="/enhancements">Browse all enhancements</a></div><div class="cards">{enh_cards}</div></div></section>
<section class="bg-linen"><div class="wrap"><div class="head"><div><div class="eyebrow">Our ambiance</div><h2>Made for slowing down</h2></div><a class="link" href="/facilities">See our facilities</a></div>
  <div class="cards three">{amb}</div></div></section>
{ways_section("")}{cta_band()}''',
     ld=[crumbs_ld([("/", "Home"), ("/experiences", "Experiences")])], img="ultimate-head-spa")

# ------------------------------------------------------------------ enhancements
page("/enhancements", "Enhancements | Omega Beauty & Wellness",
     "Beauty enhancements at Omega Beauty & Wellness in Cincinnati: brows and lashes, permanent makeup, liquid microneedling, hair restoration, scalp care, spray tans and waxing.",
     f'''<section class="page-hero plain">
  <div class="txt"><div class="eyebrow">Enhancements at Omega</div><h1>World-class skincare &amp; beauty</h1>
    <p class="lede">Beauty and technical services using the best methods and products available, from Cincinnati's most beautiful brows to results-driven skin and scalp care.</p>
    <div class="btns"><a class="btn" {x(BOOK)}>Book now</a><a class="btn ghost" {x(BOOK)}>Free consultation</a></div></div>
</section>
<section><div class="wrap"><div class="head"><div><div class="eyebrow">Enhancements</div><h2>Find your enhancement</h2></div><a class="link" href="/experiences">Browse experiences</a></div><div class="cards">{enh_cards}</div></div></section>
{ways_section()}{cta_band()}''',
     ld=[crumbs_ld([("/", "Home"), ("/enhancements", "Enhancements")])], img="lashlift-tint")

# ------------------------------------------------------------------ home
# Home page gallery: 10 photos in an editorial mosaic; photos 1 and 8 are shown large.
HOME_GALLERY = ["japanese-head-spa", "gallery-8", "gallery-4", "red-jelly-mask-facial", "gallery-11",
                "gallery-13", "gallery-14", "gallery-6", "gallery-16", "gallery-18"]
GALLERY = ["gallery-4", "japanese-head-spa", "gallery-5", "gallery-6", "red-jelly-mask-facial", "gallery-8", "mom-s-day-out", "gallery-9", "gallery-10",
           "gallery-11", "gallery-12", "gallery-13", "gallery-14", "gallery-15", "gallery-16", "gallery-17", "gallery-18", "gallery-19",
           "historic-architecture", "gallery-21", "day-spa-room", "gallery-23", "gallery-24", "gallery-25", "sounds-of-water"]
def gallery_html(names, alt="Inside Omega Beauty & Wellness", bento=False, big=()):
    """Photo grid; tap a photo to see it full size.
    bento=True: first photo large, the rest uniform squares (use 1 + 4n photos).
    big=(i, j, ...): editorial mosaic of uniform squares where those photos are 2x2 (home page uses (0, 7) with 10 photos)."""
    out = ""
    bigs = set(big) or ({0} if bento else set())
    for k, n in enumerate(names):
        s = SIZES[n]
        full = f"/images/{n}-{s['widths'][-1]}.webp"
        a = ALT.get(n) or alt
        sizes = "(max-width: 700px) 100vw, 50vw" if k in bigs else "(max-width: 700px) 50vw, 25vw"
        cls = ' class="big"' if k in bigs else ""
        out += f'<button type="button"{cls} data-full="{full}" aria-label="View larger: {esc(a)}">{pic(n, a, sizes)}</button>'
    return f'<div class="{"bento" if (bento or big) else "gallery"}">{out}</div>'

pillars = "".join(card(p, t, i, b, m, "(max-width: 1000px) 50vw, 33vw") for p, t, i, b, m in [
    ("/experiences", "Luxury day spa", "japanese-head-spa", "Home of Cincinnati's original Japanese Head Spa and more experiences that will take your breath away.", "Experiences"),
    ("/facials", "World-class skincare", "liquid-microneedling", "Beauty and technical services using the best methods and products available.", "Enhancements"),
    ("/daypackages", "Shared moments", "group-spa-day", "A spa day is great alone and even better with friends.", "Groups"),
])
holiday_band = ""
if HOL.SHOW:
    holiday_band = f'''<section class="bg-ink on-dark">
  <div class="wrap split">
    <div class="media">{pic(HOL.SERVICES[0]["img"] if HOL.SERVICES[0]["img"] in SIZES else "japanese-head-spa", HOL.SERVICES[0]["name"], "(max-width: 860px) 100vw, 50vw")}</div>
    <div><div class="eyebrow">Limited edition</div><h2 style="font-style:italic">{esc(HOL.HERO["title"])}</h2>
      <p class="lede" style="margin-top:20px">{esc(HOL.HERO["sub"])}</p>
      <div class="promo"><span style="font:400 11px var(--sans);letter-spacing:.2em;text-transform:uppercase">Holiday code</span><code>{HOL.CODE}</code></div>
      <div class="btns"><a class="btn" href="/holiday">See the holiday menu</a><a class="btn ghost" {x(GIFT)}>Gift cards +10%</a></div></div>
  </div>
</section>'''
home_body = f'''<section class="hero on-dark" style="padding:0">
  {pic("omega-hero", "Japanese head spa water halo at Omega Beauty & Wellness", "100vw", eager=True)}
  <div class="wrap">
    <div class="eyebrow">Luxury day spa · Cincinnati</div>
    <h1>Cincinnati's luxury escape</h1>
    <p class="lede">Home of the original Japanese Head Spa, in Over-the-Rhine and on the West Side.</p>
    <div class="btns"><a class="btn" {x(BOOK)}>Book now</a><a class="btn ghost" {x(GIFT)}>Gift cards</a></div>
  </div>
</section>
<section class="statement">
  <div class="wrap">
    <div class="center"><div class="eyebrow">We want to be your favorite</div></div>
    <h2>Cincinnati’s go‑to luxury day spa since 2019.</h2>
    <div class="copy"><p>You may know us as the home of the original Japanese Head Spa experience, the treatment that put Cincinnati on the map for elevated relaxation.</p>
    <p>What we're really about is making a tranquil space where everyone can feel that they belong and filling it with the best experiences we can imagine. Come as you are and allow us to show you how amazing you feel after a day at the spa!</p></div>
    <div class="btns" style="justify-content:center"><a class="btn" {x(BOOK)}>Book now</a></div>
  </div>
</section>
<section style="padding-top:0;border-top:0"><div class="wrap"><div class="cards three">{pillars}</div></div></section>
{holiday_band}
<section>
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">The menu</div><h2>Find your ritual</h2></div><a class="link" href="/experiences">Browse all experiences</a></div>
    <div class="cards">{"".join(card(p, t, i, b) for p, _, t, i, b in EXPERIENCES)}</div>
  </div>
</section>
{locations_section()}
{ways_section("")}
<section class="bg-linen">
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">Photo gallery</div><h2>The experience, ambiance and results</h2></div>
      <a class="link" {x(IG)}>Follow on Instagram</a></div>
    {gallery_html(HOME_GALLERY, big=(0, 7))}
  </div>
</section>
{hours_section()}
{cta_band()}'''
page("/", "Omega Beauty & Wellness | Cincinnati Luxury Day Spa",
     "Cincinnati's luxury day spa since 2019 and home of the original Japanese Head Spa. Facials, massage, ASMR, brows, lashes and permanent makeup in OTR and on the West Side.",
     home_body, ld=[ORG_LD, SITE_LD] + [spa_ld(l) for l in LOCATIONS])

# ------------------------------------------------------------------ facilities
def amen(title, text, imgs):
    ims = "".join(f'<div class="media">{pic(n, a, "(max-width: 860px) 100vw, 25vw")}</div>' for n, a in imgs)
    return f'''<div class="split top" style="margin-bottom:clamp(56px,7vw,96px)">
      <div><h3 style="font-size:clamp(26px,3vw,36px);font-style:italic">{esc(title)}</h3><div class="copy" style="margin-top:18px">{paras(text)}</div></div>
      <div style="display:grid;grid-template-columns:repeat({max(1, len(imgs))},1fr);gap:12px">{ims}</div></div>'''
OTR_GALLERY = ["otr-lounge", "otr-garden-shelf-wide", "otr-hallway-curtains", "otr-candle-wall", "otr-quiet-room-entrance",
               "otr-water-wall", "otr-red-light-room", "otr-waterfall-garden", "otr-front-door"]
WEST_GALLERY = ["west-lobby", "west-lobby-2", "west-reception-retail", "west-window-statue", "west-retail-wide",
                "west-water-wall", "west-room-door", "west-blowout-station", "west-head-spa-halo"]
def row3(items):
    return '<div class="cards three">' + "".join(f'<figure style="margin:0">{pic(n, a, "(max-width: 520px) 100vw, 33vw", cls="crop45")}</figure>' for n, a in items) + "</div>"
fac_body = f'''<section class="hero on-dark" style="padding:0">
  {pic("otr-palm-hallway-wide", "Palm-lined hallway at Omega OTR", "100vw", eager=True)}
  <div class="wrap"><div class="eyebrow">About</div><h1>Facilities</h1>
    <p class="lede">Explore our spas and amenities: two Cincinnati escapes, one in Over-the-Rhine and one on the West Side.</p>
    <div class="btns"><a class="btn" href="#otr">Omega OTR</a><a class="btn ghost" href="#west">Omega West</a></div></div>
</section>
<section id="otr">
  <div class="wrap split">
    <div class="media">{pic("otr-garden-shelf", "Mediterranean garden at Omega OTR", "(max-width: 860px) 100vw, 50vw")}</div>
    <div><div class="eyebrow">Omega OTR</div><h2 style="font-style:italic">Over-the-Rhine</h2>
      <div class="copy" style="margin-top:20px"><p>Our brand new facility in Over-The-Rhine is an escape in the city! The ambiance is best described as Mediterranean Gardens with old stone and dense greenery. Guests may choose between a private room or a shared room with friends.</p>
      <p>We embrace lush greenery and the healing properties of water at every turn. Day spa rooms are private for each guest with great care taken to create a deeply relaxing atmosphere.</p></div>
      <p class="note" style="font-size:14px;color:var(--muted);margin-top:18px">{esc(LOCATIONS[0]["street"])}, Cincinnati, OH {LOCATIONS[0]["zip"]}</p>
      <div class="btns"><a class="btn ghost" {x(LOCATIONS[0]["map"])}>Get directions</a></div></div>
  </div>
  <div class="wrap" style="margin-top:56px">{row3([("otr-facial-room-2", "Facial room at Omega OTR"), ("otr-quiet-room-lanterns", "The quiet room at Omega OTR"), ("otr-blowout-bar", "Blowout bar at Omega OTR")])}</div>
  <div class="wrap" style="margin-top:56px"><div class="eyebrow" style="margin-bottom:24px">Inside Omega OTR</div>{gallery_html(OTR_GALLERY, "Inside Omega OTR", bento=True)}</div>
</section>
<section class="bg-linen" id="west">
  <div class="wrap split">
    <div><div class="eyebrow">Omega West</div><h2 style="font-style:italic">West Side</h2>
      <div class="copy" style="margin-top:20px"><p>Our facility in Dent is a hometown favorite for West Siders. Opened in 2024 and featuring all-private rooms, you can always count on seeing friendly and familiar faces at Omega West. Conveniently located across from Cooper's Hawk and away from the hustle of downtown, this is a great place to unwind for a peaceful spa day.</p>
      <p>The ambiance here is earthy, moody and serene. While we can accommodate up to 5 clients at a time, the maximum possible is two in one room and only upon request.</p></div>
      <p class="note" style="font-size:14px;color:var(--muted);margin-top:18px">{esc(LOCATIONS[1]["street"])}, Cincinnati, OH {LOCATIONS[1]["zip"]} · Free parking out front</p>
      <div class="btns"><a class="btn ghost" {x(LOCATIONS[1]["map"])}>Get directions</a></div></div>
    <div class="media">{pic("west-lobby-chairs", "Lobby at Omega West", "(max-width: 860px) 100vw, 50vw")}</div>
  </div>
  <div class="wrap" style="margin-top:56px">{row3([("west-front-desk", "Front desk at Omega West"), ("west-hallway", "Hallway at Omega West"), ("west-head-spa-room", "Head spa room at Omega West")])}</div>
  <div class="wrap" style="margin-top:56px"><div class="eyebrow" style="margin-bottom:24px">Inside Omega West</div>{gallery_html(WEST_GALLERY, "Inside Omega West", bento=True)}</div>
</section>
<section>
  <div class="wrap">
    <div class="head"><div><div class="eyebrow">Amenities</div><h2>The little things are the big things</h2></div></div>
    {amen("Spa rooms", ["When you have a spa day at Omega, you will enjoy your service in a private room. Our rooms at OTR are also joinable for a shared experience.", "Climb onto a comfy heated spa bed, wrapped in warm blankets. The lights dim low while you drift off to soothing sounds and melodies."], [("otr-facial-room", "Private spa room at Omega OTR"), ("otr-treatment-room", "Treatment room at Omega OTR")])}
    {amen("Quiet room", ["Begin your sensory reset in our quiet room before you begin your appointment. Enjoy tea and snacks in a tranquil and relaxing atmosphere. Please note the Quiet Room is currently an OTR exclusive."], [("otr-quiet-room", "The quiet room at Omega OTR"), ("otr-quiet-room-lamp", "Salt lamp in the quiet room")])}
    {amen("Blow-out stations", ["Need to look put-together after your appointment? All good! Feel free to use our blowout stations to style your hair before you go.", "We also offer blowout and styling service, bookable standalone or combined with another service such as the Japanese Head Spa."], [("otr-blowout-bar", "Blowout stations at Omega OTR"), ("west-blowout-station", "Blowout station at Omega West")])}
    {amen("Sensory detail", ["The smells are what keep us coming back. We use a host of organics that burst with fragrance. Bergamot, sage and citrus calm the nerve while leaving you feeling fresh and reset. Spa services use steam and alternate heat and cool to bring your senses to life."], [("otr-candle-wall", "Candles and aromatherapy at Omega OTR")])}
    {amen("At-home products", ["We have spent years curating a selection of the all-around best products for your face and body. Let us help you create a healthy regimen with products we know and trust to work.", "Want to have a professional take a look and make some recommendations? Schedule a free skincare consultation and one of our estheticians will help you find the products that will help your skin the most."], [("otr-retail-wall", "Skincare products at Omega OTR"), ("west-retail-shelves", "Skincare products at Omega West")])}
    <p class="fine" style="text-align:right;margin:0">Facility photography by Sophie Seay Photography</p>
  </div>
</section>
{locations_section()}
{hours_section()}
{cta_band()}'''
page("/facilities", "Facilities | Omega Beauty & Wellness",
     "Take a look inside Omega Beauty & Wellness and see what your spa day will be like. Luxury day spa accommodations at both Cincinnati locations: Over-the-Rhine and the West Side.",
     fac_body, ld=[crumbs_ld([("/", "Home"), ("/facilities", "Facilities")])] + [spa_ld(l) for l in LOCATIONS], img="otr-palm-hallway-wide")

# ------------------------------------------------------------------ team
MICHELE = ["Michele is the visionary founder of Omega, a beauty brand she launched in 2019 with a single service and a limitless belief in what was possible. What began with permanent makeup quickly grew into a multi‑location, award‑winning company known for artistry, education, and an unwavering commitment to natural beauty. Michele’s signature brow technique has earned her widespread recognition for creating the most natural‑looking results in the industry, and her dedication to excellence has helped Omega become a trusted name in esthetics.",
           "As Omega expanded, so did Michele’s passion for building a team and a community. She believes deeply that there is room for everyone at the table — that every artist deserves a chance to succeed, and that collaboration will always outshine competition. Because she never had a mentor herself, she now pours into others, guiding new artists with the support, encouragement, and opportunity she once wished for.",
           "For Michele, being a service provider in the beauty industry is more than a career, it’s a calling. She sees beauty as a way to help people feel confident, cared for, and truly seen. Her work is rooted in impact, connection, and the belief that small moments of care can change someone’s life.",
           "At the heart of everything she does is one simple word: LOVE. Michele’s mission is to ensure that every person who walks through Omega’s doors feels cherished, valued, and uplifted. And she won’t stop until everyone in her city has experienced the warmth, artistry, and love that define Omega."]
page("/omegateam", "Meet the Team | Omega Beauty & Wellness",
     "Meet the team at Omega Beauty & Wellness, Cincinnati's luxury day spa. The people who have made a career of helping you look and feel your best.",
     f'''<section class="page-hero plain"><div class="txt"><div class="eyebrow">About</div><h1>Our team</h1>
  <p class="lede">The people behind every quiet hour.</p></div></section>
<section><div class="wrap person">
  {pic("michele-silvers", "Michele Silvers, owner of Omega Beauty & Wellness", "(max-width: 860px) 100vw, 380px", focus="50% 35%")}
  <div><h2 style="font-style:italic">Michele Silvers</h2><div class="role">Owner &amp; founder</div><div class="copy">{paras(MICHELE)}</div></div>
</div></section>
<section class="bg-linen"><div class="wrap person">
  {pic("quinn-webster", "Quinn Webster, general manager of Omega Beauty & Wellness", "(max-width: 860px) 100vw, 380px", focus="50% 35%")}
  <div><h2 style="font-style:italic">Quinn Webster</h2><div class="role">General manager</div>
    <p class="copy">Quinn keeps both spas running beautifully, from OTR to the West Side.</p></div>
</div></section>
<section><div class="wrap"><div class="cards three" style="grid-template-columns:1fr 1fr">
  <figure style="margin:0">{pic("omega-otr-grand-opening", "The Omega team at the OTR grand opening", "(max-width: 520px) 100vw, 50vw", cls="crop45")}<figcaption class="eyebrow" style="margin-top:14px">OTR grand opening</figcaption></figure>
  <figure style="margin:0">{pic("group-spa-day", "Groups at Omega", "(max-width: 520px) 100vw, 50vw", cls="crop45")}<figcaption class="eyebrow" style="margin-top:14px">Groups at Omega</figcaption></figure>
</div></div></section>
<section class="cta-band"><div class="wrap center"><div class="eyebrow">Join us</div><h2>Love beauty, kindness and a calm workday?</h2>
  <div class="btns"><a class="btn" href="/careers">See open positions</a></div></div></section>''',
     ld=[crumbs_ld([("/", "Home"), ("/omegateam", "Our Team")]),
         {"@type": "Person", "name": "Michele Silvers", "jobTitle": "Owner", "worksFor": {"@id": ORG_ID}, "image": CANON + "/images/michele-silvers.jpg"}],
     img="michele-silvers")

# ------------------------------------------------------------------ careers
PERKS = [("A supportive, empowering team culture", "You’re surrounded by kind, motivated women who genuinely want you to grow, feel confident, and love coming to work."),
         ("A calm, luxury environment", "Our space is designed for relaxation — for clients and for the team. No chaos, no pressure‑cooker energy, just a peaceful place to do what you love."),
         ("Ongoing education & skill development", "From advanced skincare techniques to service refinement and product knowledge, you’ll always have opportunities to learn, evolve, and elevate your craft."),
         ("Employee service + product perks", "Enjoy discounted treatments and retail so you can take care of yourself the way you help clients care for themselves."),
         ("A workplace that values balance", "We respect your time, your boundaries, and your life outside the spa. Healthy schedules and a supportive environment are part of our culture."),
         ("A brand built on kindness, connection, and confidence", "You’re not just doing services — you’re part of a mission to help people feel seen, cared for, and transformed.")]
perks = '<dl class="terms">' + "".join(f"<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>" for a, b in PERKS) + "</dl>"
page("/careers", "Careers | Omega Beauty & Wellness",
     "Spa careers at Omega Beauty & Wellness in Cincinnati. Now hiring licensed massage therapists and licensed estheticians. Join a kind, supportive team in a calm luxury setting.",
     f'''<section class="page-hero" style="padding:0">
  <div class="txt"><div class="eyebrow">Careers</div><h1>Join our team</h1>
    <div class="copy"><p>At Omega, a career in esthetics is an invitation to do work that matters. We believe in the power of touch, the science of skin, and the kind of service that leaves people feeling seen, valued, and renewed. When you join our team, you’re stepping into a culture built on growth, integrity, and genuine connection, a place where your craft is respected and your potential is supported.</p>
    <p>Esthetics at Omega isn’t just a profession; it’s a pathway to impact, creativity, and long-term success. Here, you’re not simply providing a service. You’re elevating someone’s day, someone’s confidence, and sometimes even someone’s life and that’s the kind of career worth choosing.</p></div>
    <div class="btns"><a class="btn" {x(CAREERS_APPLY)}>Apply here</a><a class="btn ghost" href="#open">Open positions</a></div></div>
  <div class="ph-img">{pic("mediterranean-jungle-inspiration", "Inside Omega Beauty & Wellness", "(max-width: 900px) 100vw, 50vw", eager=True)}</div>
</section>
<section><div class="wrap know"><h2>Perks and benefits</h2><div class="copy">{perks}</div></div></section>
<section class="bg-linen"><div class="wrap know"><h2>Is Omega for me?</h2><div class="copy">
  <p>At Omega Beauty, finding the right fit matters—and you deserve a team that feels like home. If you love beauty, value education, enjoy uplifting others, and thrive in a positive, supportive environment, you’ll feel right at place here.</p>
  <p>We’re a kind, hardworking, and genuinely caring team who takes pride in creating a space where both clients and staff feel their best. The real joy is simple: we love what we do, and we love who we do it with.</p>
  <p>This role is perfect for experienced professionals seeking a healthy, happy work culture or for those ready to leave the isolation of suite renting and rejoin a collaborative community. If you’re committed to your craft, your clients, and excellence, Omega Beauty is where your career can truly grow.</p></div></div></section>
<section id="open" class="cta-band"><div class="wrap center narrow"><div class="eyebrow">Open positions</div><h2>Currently hiring</h2>
  <ul class="pricelist" style="margin-top:32px;text-align:left"><li><span>Licensed Massage Therapist</span></li><li><span>Licensed Esthetician</span></li></ul>
  <p class="copy" style="margin-top:24px">We’re looking for people who are genuinely excited to join a team built on kindness, growth, and exceptional client care. If you love creating a calm, elevated experience and want to be part of a supportive, empowering environment, Omega Beauty in Cincinnati may be the perfect fit.</p>
  <div class="btns"><a class="btn" {x(CAREERS_APPLY)}>Apply here</a></div></div></section>''',
     ld=[crumbs_ld([("/", "Home"), ("/careers", "Careers")])], img="mediterranean-jungle-inspiration")

# ------------------------------------------------------------------ contact
loc_blocks = "".join(f'''<div><h3 style="font-style:italic">{esc(l["name"])}</h3><address class="copy" style="font-style:normal;margin:10px 0">{esc(l["street"])}<br>Cincinnati, OH {l["zip"]}</address>
  <p class="copy" style="font-size:15px">{"<br>".join(esc(n) for n in l["notes"])}</p><a class="link" {x(l["map"])}>Get directions</a></div>''' for l in LOCATIONS)
page("/contact", "Contact | Omega Beauty & Wellness",
     "Contact Omega Beauty & Wellness: call 513-402-2216 or email clients@omegabeautycincy.com. Locations in Over-the-Rhine (212 W 12th St) and on the West Side (5981 Harrison Ave).",
     f'''<section class="page-hero plain"><div class="txt"><div class="eyebrow">About</div><h1>Contact us</h1>
  <p class="lede">Questions, bookings or a little help choosing? We'd love to hear from you.</p>
  <div class="btns"><a class="btn" href="{TEL}">Call {PHONE}</a><a class="btn ghost" href="mailto:{EMAIL}">Email us</a></div></div></section>
<section><div class="wrap split top">
  <div><div class="eyebrow">Appointment question?</div><h2 style="font-style:italic">Manage it online</h2>
    <p class="copy" style="margin-top:20px">Did you know you can manage your appointments and client profile online? <a {x(BOOK)}>Log in here</a> and go to the menu. You can also call or email if you prefer.</p>
    <dl class="terms" style="margin-top:32px"><div><dt>Telephone</dt><dd><a href="{TEL}">{PHONE}</a></dd></div><div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div></dl></div>
  <div class="cols3" style="grid-template-columns:1fr 1fr">{loc_blocks}</div>
</div></section>
{hours_section()}
<section class="bg-linen"><div class="wrap split">
  <div><div class="eyebrow">Job hunting?</div><h2 style="font-style:italic">We're always looking for local talent</h2>
    <p class="copy" style="margin-top:20px">Omega regularly posts vacant positions on our careers page. Check it out to submit your application.</p>
    <div class="btns"><a class="btn ghost" href="/careers">Check it out</a></div></div>
  <div class="media">{pic("west-reception", "Reception at Omega West", "(max-width: 860px) 100vw, 50vw")}</div>
</div></section>''',
     ld=[crumbs_ld([("/", "Home"), ("/contact", "Contact")])] + [spa_ld(l) for l in LOCATIONS], img="west-reception")

# ------------------------------------------------------------------ policies
def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
chips = "".join(f'<li><a href="#{slugify(s["title"])}">{esc(s["title"])}</a></li>' for s in POLICIES)
pol = "".join(f'<div class="know" id="{slugify(s["title"])}"><h2>{esc(s["title"])}</h2><div class="copy">{paras(s["paras"])}</div></div>' for s in POLICIES)
pol = pol.replace(esc(EMAIL), f'<a href="mailto:{EMAIL}">{EMAIL}</a>')
page("/policies", "Policies | Omega Beauty & Wellness",
     "Booking, cancellation, late arrival, credit card and guest policies for appointments at Omega Beauty & Wellness in Cincinnati.",
     f'''<section class="page-hero plain"><div class="txt"><div class="eyebrow">About</div><h1>Policies</h1>
  <p class="lede">Policies related to appointments at Omega.</p></div>
  <div class="wrap" style="margin-top:32px"><ul class="chips center">{chips}</ul></div></section>
<section><div class="wrap">{pol}</div></section>{cta_band()}''',
     ld=[crumbs_ld([("/", "Home"), ("/policies", "Policies")])])

# ------------------------------------------------------------------ holiday
# The Holiday Collection keeps its own festive design (gold foil, falling sparkles) from the original landing page.
# Body: _build/content/holiday.html · styles: assets/holiday.css (scoped under .hx) · switches: _build/content/holiday.py
def holiday_off_season():
    o, b = HOL.OFF, HOL.OFF["bonus"]
    bonus = (f'''<section class="bg-linen"><div class="wrap center"><div class="eyebrow">{esc(b["eyebrow"])}</div><h2>{esc(b["title"])}</h2>
  <p class="copy" style="margin:20px auto 0">{esc(b["text"])}</p></div></section>''' if b else "")
    cards = "".join(card(p, t, i, d) for p, _, t, i, d in EXPERIENCES[:4])
    page("/holiday", o["seo_title"], o["seo_desc"],
         f'''<section class="page-hero plain"><div class="txt"><div class="eyebrow">{esc(o["eyebrow"])}</div><h1>{esc(o["title"])}</h1>
  <p class="lede">{esc(o["lede"])}</p>
  <div class="btns"><a class="btn" {x(BOOK)}>Book now</a><a class="btn ghost" href="/experiences">Browse the menu</a></div></div></section>
{bonus}
<section><div class="wrap"><div class="head"><div><div class="eyebrow">Always in season</div><h2>Find your ritual</h2></div><a class="link" href="/experiences">Browse all experiences</a></div>
  <div class="cards">{cards}</div></div></section>
{cta_band(cls="bg-linen" if not b else "")}''',
         ld=[crumbs_ld([("/", "Home"), ("/holiday", "The Holiday Collection")])])

HOL_V = hashlib.md5((ROOT / "assets/holiday.css").read_bytes()).hexdigest()[:8]
if not HOL.SHOW:
    holiday_off_season()
else:
  page("/holiday", "The Holiday Collection | Omega Beauty & Wellness",
     "Omega Beauty's limited-edition holiday menu: Winter Solstice Head Spa, Merry & Bright facials, Silent Night ASMR and more. Plus a 10% bonus on gift cards through Christmas Day.",
     (ROOT / "_build/content/holiday.html").read_text(),
     ld=[crumbs_ld([("/", "Home"), ("/holiday", "Holidays")])] + [
         {"@type": "Service", "name": sv["name"], "description": sv["desc"], "provider": {"@id": ORG_ID},
          "offers": {"@type": "Offer", "price": first_price(sv["price"]), "priceCurrency": "USD"}} for sv in HOL.SERVICES],
     img="holiday-hero",
     extra_head=('<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">\n'
                 f'<link rel="stylesheet" href="/assets/holiday.css?v={HOL_V}">\n'))

# ------------------------------------------------------------------ blog
def nice_date(d):
    try:
        return datetime.date.fromisoformat(d).strftime("%B %-d, %Y")
    except Exception:
        return d
def post_card(p):
    cat = p["cats"][0] if p["cats"] else "Journal"
    return f'''<a class="card post-card" href="/post/{p["slug"]}"><div class="img">{pic(p["cover"], p["title"], "(max-width: 600px) 100vw, (max-width: 960px) 50vw, 33vw")}</div>
      <span class="meta">{esc(cat)} · {esc(nice_date(p["date"]))}</span><h3>{esc(p["title"])}</h3><p>{esc(p["desc"][:140].rsplit(" ", 1)[0])}…</p></a>'''
def blog_list(path, title, h1, desc, posts, current):
    chips = f'<li><a href="/blog"{" aria-current=\"page\"" if current == "all" else ""}>All posts</a></li>' + "".join(
        f'<li><a href="/blog/categories/{s}"{" aria-current=\"page\"" if current == s else ""}>{n}</a></li>' for s, n in CATS)
    page(path, title, desc, f'''<section class="page-hero plain"><div class="txt"><div class="eyebrow">The Omega journal</div><h1>{esc(h1)}</h1>
  <p class="lede">The inside scoop on the best beauty practices, products and perspectives.</p></div></section>
<section><div class="wrap"><ul class="chips">{chips}</ul><div class="posts">{"".join(post_card(p) for p in posts)}</div></div></section>{cta_band()}''',
         ld=[crumbs_ld([("/", "Home"), ("/blog", "Blog")] + ([(path, h1)] if path != "/blog" else []))], img=posts[0]["cover"] if posts else "omega-hero")
blog_list("/blog", "Blog | Omega Beauty & Wellness", "Blog", "Omega Beauty & Wellness blog. Get the inside scoop on the best beauty practices, products and perspectives.", POSTS, "all")
for s, n in CATS:
    ps = [p for p in POSTS if n in p["cats"]]
    blog_list(f"/blog/categories/{s}", f"{n} | Omega Beauty & Wellness Blog", n, f"{n} articles from the Omega Beauty & Wellness blog.", ps, s)

def post_body(blocks):
    out = ""
    for b in blocks:
        t = b[0]
        if t == "p":
            out += f"<p>{esc(b[1])}</p>"
        elif t in ("h2", "h3"):
            out += f"<{t}>{esc(b[1])}</{t}>"
        elif t == "ul":
            out += "<ul>" + "".join(f"<li>{esc(li)}</li>" for li in b[1]) + "</ul>"
        elif t == "img" and b[1] in SIZES:
            out += f'<figure>{pic(b[1], b[2], "(max-width: 760px) 100vw, 720px")}{f"<figcaption>{esc(b[2])}</figcaption>" if b[2] and not b[2].lower().startswith(("img", "image")) else ""}</figure>'
    return out
def facial_cta(p):
    if not ({"Skincare", "Facials"} & set(p["cats"])):
        return ""
    return ('<p class="post-cta"><b>Ready for a professional reset?</b> Our estheticians build every facial around your skin. '
            '<a href="/facials">See our facials in Cincinnati</a>, available in <a href="/facials-over-the-rhine">Over-the-Rhine</a> '
            'and on the <a href="/facials-west-side">West Side</a>.</p>')
for p in POSTS:
    others = [q for q in POSTS if q is not p][:3]
    cat = p["cats"][0] if p["cats"] else ""
    catslug = dict((n, s) for s, n in CATS).get(cat, "")
    body = f'''<section style="padding-bottom:0"><div class="wrap">
  <div class="post-head"><div class="crumbs"><a href="/blog">Blog</a>{f' / <a href="/blog/categories/{catslug}">{esc(cat)}</a>' if catslug else ""}</div>
    <h1>{esc(p["title"])}</h1><div class="byline">By {esc(p["author"])} · {esc(nice_date(p["date"]))}</div></div>
  <div class="post-cover">{pic(p["cover"], p["title"], "(max-width: 1000px) 100vw, 1000px", eager=True)}</div></div></section>
<section style="border-top:0"><div class="wrap"><article class="prose">{post_body(p["body"])}{facial_cta(p)}</article></div></section>
<section class="bg-linen"><div class="wrap"><div class="head"><div><div class="eyebrow">Keep reading</div><h2>More from the journal</h2></div><a class="link" href="/blog">All posts</a></div>
  <div class="posts">{"".join(post_card(q) for q in others)}</div></div></section>{cta_band()}'''
    ld = [crumbs_ld([("/", "Home"), ("/blog", "Blog"), (f"/post/{p['slug']}", p["title"])]),
          {"@type": "BlogPosting", "headline": p["title"], "description": p["desc"], "datePublished": p["date"], "dateModified": p["updated"] or p["date"],
           "author": {"@type": "Person", "name": p["author"]}, "publisher": {"@id": ORG_ID}, "image": f"{CANON}/images/{p['cover']}.jpg",
           "mainEntityOfPage": url_of(f"/post/{p['slug']}")}]
    page(f"/post/{p['slug']}", f"{p['seo_title']} | Omega Beauty & Wellness", p["desc"] or p["title"], body, ld=ld, img=p["cover"], og_type="article")

# ------------------------------------------------------------------ hotel guide landing page (QR code in the printed booklet)
GUIDE = load("guide")
_menus = {}
def menu_item(mod, name):
    """Look up one service on the menu, so /guide always shows the current price and time."""
    def walk(o):
        if isinstance(o, dict):
            if o.get("name") == name and "price" in o:
                return o
            o = list(o.values())
        if isinstance(o, (list, tuple)):
            for v in o:
                r = walk(v)
                if r:
                    return r
    m = _menus.setdefault(mod, load(mod))
    for k in dir(m):
        if not k.startswith("_"):
            r = walk(getattr(m, k))
            if r:
                return r
    raise SystemExit(f"/guide: '{name}' is not on the {mod} menu any more; update _build/content/guide.py")
def fav_html(mod, name, short, line):
    it = menu_item(mod, name)
    many = " / " in it["price"]
    price = ("from " if many else "") + it["price"].split(" / ")[0]
    dur = ("from " if many else "") + it["dur"].split(" / ")[0].replace("minutes", "min")
    call = "call" in (it.get("note") or "").lower()
    act = (f'<a class="btn sm ghost" href="{TEL}" aria-label="Call to book {esc(short)}">Call to book</a>' if call
           else f'<a class="btn sm" {x(it.get("book") or BOOK)} aria-label="Book {esc(short)}">Book</a>')
    return (f'<li><div><h3>{esc(short)}</h3><p>{esc(line)}</p></div>'
            f'<div class="g-price"><b>{esc(price)}</b><span>{esc(dur)}</span></div>{act}</li>')
def stop_html(st):
    links = ([("Book your visit", BOOK), ("Get directions", LOCATIONS[0]["map"])] if st.get("omega") else st["links"])
    ls = "".join(f'<a class="link" {x(u)} aria-label="{esc(t)}: {esc(st["name"])}">{esc(t)}</a>' for t, u in links)
    return (f'<li class="{"us" if st.get("omega") else ""}"><div class="g-time">{esc(st["time"])}</div>'
            f'<div><h3>{esc(st["name"])}</h3><div class="g-tag">{esc(st["tag"])}</div><p>{esc(st["text"])}</p><address>{esc(st["where"])}</address><div class="g-links">{ls}</div></div></li>')
guide_body = f'''<section class="hero inner on-dark g-hero" style="padding:0">
  {pic("head-spa-water-halo", "Japanese head spa at Omega", "100vw", eager=True, focus="50% 30%")}
  <div class="wrap"><div class="eyebrow">Visiting Cincinnati? Start here</div><h1>Cincinnati’s <span style="white-space:nowrap">luxury escape</span></h1>
    <p class="lede">You found our little guide. Here’s the spa menu, and our favorite way to spend a day in Cincinnati.</p>
    <div class="btns"><a class="btn" {x(BOOK)}>Book now</a><a class="btn ghost" href="#day">Plan my day</a></div></div>
</section>
<section id="favorites"><div class="wrap">
  <div class="head"><div><div class="eyebrow">Guest favorites</div><h2>Start with one of these</h2></div><a class="link" href="/experiences">See the full menu</a></div>
  <ul class="g-favs">{"".join(fav_html(*f) for f in GUIDE.FAVORITES)}</ul>
</div></section>
<section class="bg-linen" id="day"><div class="wrap g-day">
  <div class="g-side"><div class="eyebrow">A day in Cincinnati</div><h2>{esc(GUIDE.DAY_TITLE).replace("Over-the-Rhine", '<span style="white-space:nowrap">Over-the-Rhine</span>')}</h2><p class="copy">{esc(GUIDE.DAY_INTRO)}</p>
    <div class="g-photo">{pic("otr-front-door", "Omega OTR front door", "(max-width: 900px) 100vw, 40vw", focus="50% 100%")}</div></div>
  <div><ol class="g-stops">{"".join(stop_html(s) for s in GUIDE.DAY)}</ol><p class="g-note">{esc(GUIDE.DAY_NOTE)}</p></div>
</div></section>
<section id="menu"><div class="wrap">
  <div class="head"><div><div class="eyebrow">The menu</div><h2>Find your ritual</h2></div><a class="link" href="/experiences">Browse all experiences</a></div>
  <div class="cards">{"".join(card(p, t, i, b, "See prices") for p, _, t, i, b in EXPERIENCES)}</div>
  <div class="g-enh"><h3>Award-winning enhancements</h3><p>In town for a big event, or a while? We do these beautifully too.</p>
    <ul class="chips">{"".join(f'<li><a href="{p}">{esc(t)}</a></li>' for p, _, t, _, _ in ENHANCEMENTS)}</ul></div>
</div></section>
<section class="bg-linen" id="know"><div class="wrap"><div class="know"><h2>Before you visit</h2>
  <dl class="terms">{"".join(f"<div><dt>{esc(t)}</dt><dd>{esc(d)}</dd></div>" for t, d in GUIDE.KNOW)}</dl></div></div></section>
{locations_section("", "Two places to unwind")}
{cta_band("Your quiet hour is waiting.", "Book online in a minute, or call and we’ll find a time that fits your trip.")}'''
page("/guide", GUIDE.TITLE, GUIDE.DESC, guide_body,
     ld=[crumbs_ld([("/", "Home"), ("/guide", "A Day in Cincinnati")]), spa_ld(LOCATIONS[0])], img="head-spa-water-halo")

# ------------------------------------------------------------------ 404 + retired Wix pages
page("/404", "Page not found | Omega Beauty & Wellness", "This page doesn't exist.",
     f'''<section class="page-hero plain" style="padding:140px 0"><div class="txt"><div class="eyebrow">404</div><h1>This page took a spa day</h1>
  <p class="lede">We couldn't find what you were looking for. Try one of these instead.</p>
  <div class="btns"><a class="btn" href="/">Home</a><a class="btn ghost" href="/experiences">Experiences</a><a class="btn ghost" {x(BOOK)}>Book now</a></div></div></section>''',
     noindex=True)
REDIRECTS = {  # old URL -> new URL (Wix template pages that had no real content)
    "/blog/index": "/blog",  # so /blog/ works as well as /blog
    "/terms-conditions": "/policies",
    "/privacy-policy": "/policies",
    "/shipping-policy": "/policies",
}
for old, new in REDIRECTS.items():
    f = outfile(old)
    f.write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta http-equiv="refresh" content="0; url={new}">'
                 f'<link rel="canonical" href="{url_of(new)}"><meta name="robots" content="noindex"><title>Moved</title></head>'
                 f'<body><a href="{new}">This page has moved.</a></body></html>')
    GENERATED.append(str(f.relative_to(OUT)))

# ------------------------------------------------------------------ SEO + hosting files
def to_path(f):
    return "/" if f == "index.html" else "/" + f[:-5]
paths = sorted({to_path(f) for f in GENERATED if f.endswith(".html") and f != "404.html"} - set(REDIRECTS),
               key=lambda p: (p != "/", p.count("/"), p))
post_dates = {f"/post/{p['slug']}": p["updated"] or p["date"] for p in POSTS}
def sm_images(p):  # image sitemap entries help photos show up in Google Images
    return "".join(f"<image:image><image:loc>{CANON}/images/{n}.jpg</image:loc></image:image>" for n, _ in PAGE_IMAGES.get(p, [])[:30])
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
    'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "".join(
    f"  <url><loc>{url_of(p)}</loc>{f'<lastmod>{post_dates[p]}</lastmod>' if p in post_dates else ''}{sm_images(p)}</url>\n" for p in paths) + "</urlset>\n")
if LIVE:
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {LIVE_DOMAIN}/sitemap.xml\n")
    (OUT / "CNAME").write_text("www.omegabeautycincy.com\n")
    (OUT / ".nojekyll").write_text("")
else:
    (OUT / "robots.txt").write_text("# Staging site: keep it out of search engines\nUser-agent: *\nDisallow: /\n")
    (OUT / "CNAME").write_text("staging.omegabeautycincy.com\n")
GENERATED += ["sitemap.xml", "robots.txt", "CNAME"]

# remove pages generated by a previous build that no longer exist
man = OUT / ".build-manifest.json"
try:
    old = set(json.loads(man.read_text()))
except Exception:
    old = set()
for stale in old - set(GENERATED):
    sp = OUT / stale
    if sp.exists() and sp.suffix == ".html":
        sp.unlink()
man.write_text(json.dumps(sorted(GENERATED), indent=0))
print(f"Built {len([g for g in GENERATED if g.endswith('.html')])} pages for {args.target} into {OUT}")
