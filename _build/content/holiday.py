"""Holiday page (/holiday) content. Imported from the Holiday Collection landing page that was embedded on Wix.
SHOW = True:  in season. Banner, menu link, home-page band and the full festive /holiday page.
SHOW = False: off season. All of those are hidden and /holiday becomes a short "season's over" page (OFF below), so
              the address keeps its Google history and old links still work. Update dates, prices and code before turning it back on."""

SHOW = False

# Off-season version of /holiday
OFF = {
    "seo_title": "The Holiday Collection | Omega Beauty & Wellness",
    "seo_desc": "Our holiday spa menu has wrapped for the season. Explore head spas, facials, massage and more all year at Omega Beauty & Wellness in Cincinnati.",
    "eyebrow": "The Holiday Collection",
    "title": "That's a wrap",
    "lede": "Our holiday rituals have finished for the season and are enjoying a spa day of their own. The rest of the menu is wide awake and would love to see you.",
    # Gift card bonus reminder. Set to None after Feb 28, 2027 to remove it.
    "bonus": {"eyebrow": "Holiday gift card bonus", "title": "Got a bonus? It's your turn.",
              "text": "If you bought a gift card during our holiday special, your bonus is yours to spend on any service or product, at either location, from January 1 through February 28, 2027."},
}
ANNOUNCEMENT = "The Holiday Collection is here · Gift cards come with a 10% bonus through Dec 25"
ANNOUNCEMENT_SHORT = "The Holiday Collection is here →"
CODE = "2026CHRISTMAS"

HERO = {
    "eyebrow": "Omega Beauty · Holiday 2026",
    "title": "The Holiday Collection",
    "sub": "Four limited-edition rituals and one sweet add-on, here for the season only. Slow down, glow up, and give the gift of a true reset.",
    "img": "holiday-hero",
}
INTRO = {
    "eyebrow": "'Tis the season",
    "title": "Our most-loved treatments, wrapped in warmth, peppermint, and a little holiday sparkle.",
    "text": "Available at our OTR and West Side locations for a limited time. Book early: holiday appointments fill fast.",
    "facts": [("Holiday menu begins", "Nov 23"), ("Gift card bonus", "Through Dec 25")],
}
PROMO_NOTE = "Enter this code at checkout on our booking page to unlock the holiday prices below."

SERVICES = [
    {"tag": "Signature", "name": "Winter Solstice Head Spa", "dur": "45 minutes", "was": "$155", "price": "$130", "save": "Save $25",
     "img": "holiday-winter-solstice-head-spa",
     "desc": "A cozy escape: a deeply relaxing warm oil scalp massage, a luxurious double cleanse, and a nourishing hair mask, infused with frankincense and refreshing peppermint. It ends with warm, aromatic steam towels over the neck and chest and a gentle hair brushing ritual. A little warmth, a little stillness, and a whole lot of relaxation."},
    {"name": "Merry & Bright Facial", "dur": "90 minutes", "was": "$199", "price": "$160", "save": "Save $39",
     "img": "holiday-merry-and-bright-facial",
     "desc": "Our full festive facial. A gentle exfoliating enzyme mask reveals a fresh, luminous complexion, then a deeply hydrating mask nourishes winter skin. Melt into an extended face, neck and shoulder massage with warm hot stones, finished with the refreshing touch of cooling globes. Cozy comfort and winter glow in one."},
    {"name": "Merry & Bright Express Facial", "dur": "30 minutes", "was": "$110", "price": "$90", "save": "Save $20",
     "img": "holiday-merry-and-bright-express-facial",
     "desc": "All the holiday glow, on a busy-season schedule. A brightening enzyme mask and a deeply hydrating winter mask, paired with cooling globes and a relaxing scalp massage, leave you merry, bright, and beautifully refreshed in just 30 minutes."},
    {"tag": "New · Dry service", "name": "Silent Night ASMR Hair Ritual", "dur": "60 minutes · Dry service, no wash", "was": "$165", "price": "$125", "save": "Save $40",
     "img": "holiday-silent-night-asmr-hair-ritual",
     "desc": "A full hour of slow, soothing hair play set to soft winter sounds. Brushing, combing, scalp scratching, gentle braiding and whispered calm, with warm glowing light and warm spice in the air. It’s the coziest way to escape the holiday rush. No products, no wash, no rush: you leave relaxed, with your hair just as it was."},
    {"tag": "Add-on", "name": "Holiday Lip Sugar Scrub", "dur": "Add to any facial", "was": "+$10", "price": "+$5", "save": "Save $5",
     "img": "holiday-lip-sugar-scrub",
     "desc": "A sweet finishing touch for winter-weary lips. A festive sugar scrub gently buffs away dry, flaky skin, leaving lips soft, smooth, and ready for every holiday kiss and party lipstick."},
]
GIFT = {
    "eyebrow": "Now through Christmas Day",
    "title": "Give a gift, get a gift",
    "text": "From now through Christmas Day, every Omega Beauty gift card you buy comes with a little something for you: <b>10% of its value back as a bonus</b>, to redeem on yourself this January and February. Good for any service or product at either location.",
    "tiers": [("Buy a $100 gift card", "Get $10 for you"), ("Buy a $200 gift card", "Get $20 for you"), ("Buy a $500 gift card", "Get $50 for you")],
    "note": "No code needed. Your 10% bonus is added automatically when you buy a gift card through December 25.",
}
CLOSER = {"eyebrow": "Merry & Bright", "title": "Make the season yours.",
          "text": "Holiday services are available for a limited time only. Reserve your spot before the calendar fills."}
FINE_PRINT = ("Holiday services available starting November 23, 2026, for a limited time. Promotional pricing applies with code 2026CHRISTMAS "
              "entered on our booking page; original prices shown for reference. Gift card bonus available November 28 through December 25, 2026; "
              "bonus is applied automatically at purchase. Bonus value equals 10% of the gift card amount purchased, is issued to the purchaser, "
              "and is redeemable January 1 – February 28, 2027.")
