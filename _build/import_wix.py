"""One-time importer: turns the Wix export (content.json from the old omegabeautycincy.com)
into editable content modules in _build/content/. Kept for reference; you never need to run it again.

    python3 _build/import_wix.py /path/to/export
"""
import json, re, sys, pathlib, pprint, shutil, hashlib

SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/home/claude/export")
ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = ROOT / "_build/content"
d = json.loads((SRC / "content.json").read_text())
P = d["pages"]
DIMS = {k.replace("https://static.wixstatic.com/media/", ""): v for k, v in d["images"]}

BOOK = "https://booking.omegabeautycincy.com"
SERVICES_URL = "https://omegabeauty.zenoti.com/webstoreNew/services"

# ------------------------------------------------------------------ images: Wix id -> friendly name
NAMES = {}            # stem -> friendly name
USED = set()
def stem(i):
    return re.sub(r"\.[a-z]+$", "", i.replace("https://static.wixstatic.com/media/", ""), flags=re.I)
def slug(s):
    s = re.sub(r"\.(jpe?g|png|webp|gif)$", "", s or "", flags=re.I)
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s
GENERIC = re.compile(r"^(img|image|dsc|photo|\d{6,}|[0-9a-f]{6}|screenshot|untitled)", re.I)
def img(i, alt="", hint=""):
    """Register an image and return its friendly name."""
    if not i:
        return None
    s = stem(i)
    if s in NAMES:
        return NAMES[s]
    base = slug(alt) if alt and not GENERIC.match(slug(alt) or "x") else ""
    if not base or len(base) < 3:
        base = slug(hint) or "omega"
    base = base[:48].strip("-")
    name, n = base, 2
    while name in USED:
        name, n = f"{base}-{n}", n + 1
    USED.add(name)
    NAMES[s] = name
    return name

# ------------------------------------------------------------------ text helpers
def tidy(t):
    t = (t or "").replace("​", "").replace("\xa0", " ")
    t = re.sub(r"[ \t]+", " ", t)
    return t.strip()
def title_case(t):
    """WIX ALL-CAPS headings -> Title Case (keeps already-mixed-case text)."""
    if t != t.upper():
        return t
    small = {"and", "or", "of", "the", "a", "an", "to", "for", "in", "on", "at", "with"}
    words = t.lower().split()
    out = []
    for k, w in enumerate(words):
        if w in {"otr", "led", "asmr", "faq", "pmu", "tca"}:
            out.append(w.upper())
        elif k and w in small:
            out.append(w)
        else:
            out.append(w[:1].upper() + w[1:])
    return " ".join(out).replace("&", "&")
PRICE = re.compile(r"(\$|call|free|start)", re.I)
DUR = re.compile(r"^\(?\s*\d+[\d\s\-–/]*(min|minutes|hr|hour)", re.I)

def split_term(t):
    """'Term: text' or 'Term\ntext' -> (term, text)."""
    t = tidy(t)
    if "\n" in t:
        a, b = t.split("\n", 1)
        if len(a) < 70:
            return (a.strip().rstrip(":"), tidy(b))
    m = re.match(r"^([^:]{2,60}):\s+(.*)$", t, re.S)
    if m:
        return (m.group(1).strip(), tidy(m.group(2)))
    return (None, t)

def is_heading(b):
    return b["t"] in ("h1", "h2", "h3", "h4", "h5", "h6")

# ------------------------------------------------------------------ service-page converter
SKIP_TEXT = {"ABOUT", "SERVICES", "SKIN TREATMENTS", "SCULPTING", "PEELS"}
def convert_service_page(u, hero_img_hint):
    blocks = [b for b in P[u]["blocks"] if b["t"] not in ("button", "input", "form")]
    # drop carousel duplicates: imgs without dims that follow a "MORE ABOUT"/"ABOUT X" heading
    page = {"hero": {}, "intro": [], "sections": []}
    i = 0
    # hero: first h1/h2 + subtitle p
    while i < len(blocks) and not is_heading(blocks[i]):
        if blocks[i]["t"] == "img":
            page["hero"]["img"] = img(blocks[i]["id"], blocks[i].get("alt"), hero_img_hint)
        i += 1
    page["hero"]["title"] = title_case(tidy(blocks[i]["x"])); i += 1
    if i < len(blocks) and blocks[i]["t"] == "p":
        page["hero"]["sub"] = tidy(blocks[i]["x"]); i += 1
    sec = None
    item = None
    pending_img = None
    last_item_closed = None

    def new_section(title, kind="text"):
        nonlocal sec, item
        sec = {"type": kind, "title": title, "intro": [], "items": []}
        page["sections"].append(sec)
        item = None
        return sec

    n = len(blocks)
    while i < n:
        b = blocks[i]; t = b["t"]
        nxt = blocks[i + 1] if i + 1 < n else None
        if t == "a":
            x = tidy(b["x"]).upper()
            if item is not None and x.startswith("BOOK"):
                item["book"] = b["href"].rstrip("/")
            elif sec and sec["type"] == "menu" and x.startswith("BOOK") and not sec.get("book"):
                sec["book"] = b["href"].rstrip("/")
            elif x and x not in SKIP_TEXT and not x.startswith("BOOK") and "omegabeautycincy.com" not in b["href"]:
                (sec["intro"] if sec else page["intro"]).append({"link": tidy(b["x"]), "href": b["href"]})
            i += 1; continue
        if t == "img":
            if not b.get("w"):          # carousel copies (no dimensions) — skip
                i += 1; continue
            name = img(b["id"], b.get("alt"), (item or {}).get("name") or (sec or {}).get("title") or u.strip("/"))
            # belongs to the previous item if it has none and next block starts a new item/heading
            prev = item or last_item_closed
            if prev is not None and "img" not in prev and (nxt is None or is_heading(nxt) or nxt["t"] == "img"):
                prev["img"] = name
            else:
                pending_img = name
            i += 1; continue
        if is_heading(b) and nxt is not None and nxt["t"] in ("h4",) and PRICE.search(nxt["x"]) and t != "h4":
            # a service item
            if sec is None or sec["type"] != "menu":
                if sec is not None and sec["type"] == "text" and not sec["items"] and len(sec["intro"]) <= 3 and sec["title"]:
                    sec["type"] = "menu"
                else:
                    new_section("Services", "menu")
            price = tidy(nxt["x"])
            note = None
            if "\n" in price:
                price, note = [tidy(x) for x in price.split("\n", 1)]
            item = {"name": tidy(b["x"]).replace("\n", " "), "price": price.replace(".00", "").replace(" // ", " / "), "desc": []}
            if note: item["note"] = title_case(note)
            if pending_img:
                item["img"] = pending_img; pending_img = None
            sec["items"].append(item)
            last_item_closed = item
            i += 2; continue
        if is_heading(b):
            x = tidy(b["x"])
            item = None
            if x.upper() in ("SERVICES",):
                new_section("Services", "menu"); i += 1; continue
            if re.match(r"^(MORE )?ABOUT\b", x.upper()) and nxt is not None and (nxt["t"] in ("img", "h3", "h2") or nxt["t"] == "button"):
                # just a band title above the "about" content — keep as group label
                page.setdefault("about_title", title_case(x))
                i += 1; continue
            kind = "faq" if "QUESTION" in x.upper() else "text"
            new_section(title_case(x), kind)
            if pending_img:
                sec["img"] = pending_img; pending_img = None
            i += 1; continue
        if t in ("p", "li"):
            x = tidy(b["x"])
            if item is not None:
                if DUR.match(x) and len(x) < 40:
                    item["dur"] = x.rstrip(".").replace(" // ", " / ").replace("Min", "min")
                else:
                    item["desc"].append(x)
                i += 1; continue
            if sec is None:
                page["intro"].append(x); i += 1; continue
            if sec["type"] == "faq":
                if x.endswith("?") and nxt is not None and nxt["t"] == "p":
                    sec["items"].append({"q": x, "a": [tidy(nxt["x"])]}); i += 2
                    # following non-question paragraphs belong to the same answer
                    while i < n and blocks[i]["t"] == "p" and not tidy(blocks[i]["x"]).endswith("?"):
                        sec["items"][-1]["a"].append(tidy(blocks[i]["x"])); i += 1
                    continue
                sec["intro"].append(x); i += 1; continue
            if t == "li":
                term, rest = split_term(x)
                sec["items"].append({"term": term, "text": rest} if term else {"text": rest})
                i += 1; continue
            if re.search(r"(^|\n)\s*(o|•)\s+\S", x):
                lines = [re.sub(r"^\s*(o|•)\s+", "", l).strip() for l in x.split("\n")]
                head = [l for l in x.split("\n") if not re.match(r"^\s*(o|•)\s", l)]
                for l in head:
                    if l.strip(): sec["intro"].append(tidy(l))
                for l in x.split("\n"):
                    if re.match(r"^\s*(o|•)\s", l):
                        sec["items"].append({"text": re.sub(r"^\s*(o|•)\s+", "", l).strip()})
                i += 1; continue
            sec["intro"].append(x); i += 1; continue
        i += 1
    if pending_img:
        page.setdefault("extra_imgs", []).append(pending_img)
    # drop empty sections
    page["sections"] = [s for s in page["sections"] if s["intro"] or s["items"]]
    return page

# ------------------------------------------------------------------ blog post converter
def convert_post(u):
    p = P[u]
    blocks = p["blocks"]
    # start after the post title h1 (2nd h1 is often an in-body title)
    start = next(k for k, b in enumerate(blocks) if b["t"] == "h1")
    title = tidy(blocks[start]["x"])
    body, cover = [], None
    end = len(blocks)
    for k in range(len(blocks) - 1, start, -1):
        if blocks[k]["t"] == "li" and blocks[k]["x"] in ("Lashes", "Skincare", "Facials", "Hair Growth"):
            end = k
    cats = [b["x"] for b in blocks[end:] if b["t"] == "li"]
    for b in blocks[start + 1:end]:
        t = b["t"]
        if t == "img":
            if b.get("alt", "").startswith("Writer"):
                continue
            name = img(b["id"], b.get("alt") or title, title)
            if cover is None:
                cover = name
            else:
                body.append(["img", name, tidy(b.get("alt", ""))])
        elif t in ("h1", "h2", "h3", "h4", "h5", "h6"):
            body.append(["h2" if t in ("h1", "h2") else "h3", tidy(b["x"])])
        elif t == "p":
            body.append(["p", tidy(b["x"])])
        elif t == "li":
            if body and body[-1][0] == "ul":
                body[-1][1].append(tidy(b["x"]))
            else:
                body.append(["ul", [tidy(b["x"])]])
        elif t == "a" and b["x"] and not b["href"].startswith("https://www.omegabeautycincy.com/blog"):
            pass
    ld = json.loads(p["ld"][0]) if p["ld"] else {}
    return {"slug": u.split("/")[-1], "title": title, "seo_title": p["title"], "desc": tidy(ld.get("description", ""))[:155],
            "date": ld.get("datePublished", "")[:10], "updated": ld.get("dateModified", "")[:10],
            "author": "Michele Silvers", "cats": cats, "cover": cover or img(p.get("ogimg"), title, title), "body": body}

# ------------------------------------------------------------------ run
SERVICE_PAGES = ["/facials", "/japaneseheadspa", "/daypackages", "/asmr", "/blowout-bar", "/foot-spa", "/massage",
                 "/browandlash", "/hairrestoration", "/microneedling", "/permanentmakeup", "/scalpcare", "/spraytan"]

def dump(path, var, obj, doc):
    txt = f'"""{doc}"""\n\n{var} = ' + pprint.pformat(obj, width=118, sort_dicts=False) + "\n"
    path.write_text(txt)

out = {}
for u in SERVICE_PAGES:
    page = convert_service_page(u, u.strip("/"))
    page["path"] = u
    page["seo_title"] = P[u]["title"]
    page["desc"] = tidy(P[u]["desc"])
    out[u] = page
    name = u.strip("/").replace("-", "_")
    dump(CONTENT / f"{name}.py", "PAGE", page,
         f"Content for {u}. Imported from Wix; edit freely, then run python3 _build/build.py")

posts = []
for u in [k for k in P if k.startswith("/post/")]:
    post = convert_post(u)
    posts.append(post)
    dump(CONTENT / "posts" / f"{post['slug'].replace('-', '_')}.py", "POST", post,
         f"Blog post /post/{post['slug']}. Imported from Wix.")

# images used anywhere else in the export (home, facilities, team, experiences...) get named on demand by build.py;
# register the ones we know now so names are stable
for u in ["/", "/experiences", "/facilities", "/omegateam", "/careers", "/contact", "/add-ons", "/waxing", "/blog"]:
    for b in P[u]["blocks"]:
        if b["t"] == "img" and b.get("id"):
            img(b["id"], b.get("alt"), u.strip("/") or "home")
for b in P["/"]["header"] + P["/"]["footer"]:
    if b["t"] == "img":
        img(b["id"], b.get("alt"), "logo")

# copy originals with friendly names
src_dir = SRC / "images"
files = {f.stem: f for f in src_dir.iterdir()}
imgdir = ROOT / "_src/images"
imgdir.mkdir(parents=True, exist_ok=True)
mapping = {}
for s, name in NAMES.items():
    f = files.get(s)
    if not f:
        print("MISSING", s, name); continue
    dst = imgdir / f"{name}{f.suffix.lower().replace('.jpeg', '.jpg')}"
    shutil.copyfile(f, dst)
    mapping[s] = dst.name
(ROOT / "_build/wix_image_map.json").write_text(json.dumps(mapping, indent=1, sort_keys=True))
print(len(out), "service pages,", len(posts), "posts,", len(mapping), "images")
