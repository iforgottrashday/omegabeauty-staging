"""The hotel guide landing page (/guide). The QR code printed in the hotel guide booklet points here:
NEVER change this page's URL without adding a redirect, or the printed booklets stop working.

Prices and times come from each service's own content file, so they stay right when the menu changes.
"""
TITLE = "A Day in Cincinnati: Spa, Coffee, Ramen & Theater | Omega Beauty"
DESC = ("Staying in Cincinnati? Book a Japanese Head Spa, facial or massage at Omega, then follow our perfect day in "
        "Over-the-Rhine: coffee, ramen, Shakespeare and a nightcap.")

# (content file, item name on the menu, short name, one line)
FAVORITES = [
    ("japaneseheadspa", "The Signature Head Spa Ritual", "Signature Head Spa", "Scalp massage, deep cleanse and our halo waterfall. The one everybody talks about."),
    ("japaneseheadspa", "The Ultimate Head Spa Ritual", "Ultimate Head Spa", "The head spa plus a gua sha facial. Good luck staying awake."),
    ("facials", "Glass Skin Facial", "Glass Skin Facial", "Dermaplaning, microcurrent and massage for serious glow."),
    ("massage", "Swedish Body Massage", "Swedish Massage", "Long, flowing strokes. Goodbye, airplane shoulders."),
    ("foot_spa", "Omega Foot Spa", "Omega Foot Spa", "A warm soak, exfoliation and massage for feet that did all the sightseeing."),
    ("asmr", "Scratch Therapy", "Scratch Therapy", "Light, tingly scratching across the scalp, neck, back and shoulders."),
    ("daypackages", "Ultimate Relaxation", "Ultimate Relaxation", "Japanese Head Spa and a spa facial, back to back."),
    ("daypackages", "Full Spa Day", "Full Spa Day", "Facial, head spa, foot spa, and a massage or scratch therapy. Cancel your plans."),
]

def _map(q):
    return "https://www.google.com/maps/search/?api=1&query=" + q.replace(" ", "+").replace("&", "%26").replace(",", "%2C")

# The day. "links" are (label, url); Omega's own stop is filled in by build.py.
DAY_TITLE = "One perfect day in Over-the-Rhine"
DAY_INTRO = ("Everything here is a short walk from our front door on West 12th Street. These are the neighbors we send our own friends to.")
DAY = [
    {"time": "Morning", "name": "Redtree Coffee & Art", "where": "229 W 12th Street", "tag": "Coffee and local art",
     "text": "Start across the street with a latte and walls full of work by local artists. You came for caffeine. You may leave with a painting.",
     "links": [("Get directions", _map("Redtree Coffee & Art, 229 W 12th St, Cincinnati, OH 45202"))]},
    {"time": "Late morning", "name": "Omega Beauty & Wellness", "where": "212 W 12th Street", "tag": "Your spa visit", "omega": True,
     "text": "Tea and a snack in the Quiet Room, then a Japanese Head Spa, facial or massage. Phone off, shoulders down.",
     "links": []},
    {"time": "Afternoon", "name": "Washington Park", "where": "1230 Elm Street", "tag": "A slow lap",
     "text": "Take your new calm for a stroll. Music Hall is right across Elm Street and very photogenic.",
     "links": [("Get directions", _map("Washington Park, 1230 Elm St, Cincinnati, OH 45202"))]},
    {"time": "Early dinner", "name": "Zundo Ramen & Donburi", "where": "220 W 12th Street", "tag": "Ramen, donburi and sake",
     "text": "A few doors down from us. Order the ramen, add a donburi for the table, and embrace the slurp.",
     "links": [("Get directions", _map("Zundo Ramen & Donburi, 220 W 12th St, Cincinnati, OH 45202"))]},
    {"time": "Curtain up", "name": "Cincinnati Shakespeare Company", "where": "The Otto M. Budig Theater, 1195 Elm Street", "tag": "Live theater",
     "text": "Shakespeare, classics and brand-new plays, right beside Washington Park. Check what’s on and grab seats before you go.",
     "links": [("See what’s on", "https://cincyshakes.com/on-stage"), ("Get directions", _map("Cincinnati Shakespeare Company, 1195 Elm St, Cincinnati, OH 45202"))]},
    {"time": "Nightcap", "name": "Queen City Radio", "where": "222 W 12th Street", "tag": "Bar and beer garden",
     "text": "A 1920s service station turned bar and beer garden. Debate the play over a local beer or a boozy slushie.",
     "links": [("Get directions", _map("Queen City Radio, 222 W 12th St, Cincinnati, OH 45202"))]},
]
DAY_NOTE = "Hours change with the season, so give each spot a quick check before you head out."

KNOW = [
    ("Book ahead", "We’re by appointment only. Book online or call 513-402-2216, and a credit card holds your spot. We don’t accept cash."),
    ("Plans change", "We need 48 hours’ notice to cancel or reschedule. Inside 48 hours the fee is 50% of the service; inside 24 hours it’s 100%."),
    ("Arrive early", "Come 15 minutes ahead for a short intake form. We’ll have a spa gown waiting."),
    ("Head spa hair", "Come with clean, product-free hair. Head spas aren’t available for locs or braids; with extensions, book the Extension Comfort Head Spa."),
    ("Afterward", "Our self-serve blow-dry stations are complimentary. Want someone else to hold the dryer? Add a blowout when you book."),
    ("Who can come", "Guests must be 10 or older. Friends are welcome to book together."),
]
