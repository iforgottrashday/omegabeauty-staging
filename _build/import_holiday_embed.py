"""One-time converter: turns the Holiday Collection landing page that was embedded on Wix
(_src/holiday-wix-embed.html) into
    _build/content/holiday.html   the page body (classes prefixed hx-, images pointed at /images/)
    assets/holiday.css            its styles, scoped under .hx so they never clash with the main site
Run again only if you replace _src/holiday-wix-embed.html with a new version:
    python3 _build/import_holiday_embed.py
After that, edit _build/content/holiday.html and assets/holiday.css directly.
"""
import base64, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "_src/holiday-wix-embed.html").read_text()

W = "https://static.wixstatic.com/media/"
IMAGES = {  # Wix image -> our image name (from _src/images)
    "b39ed6_9df1fe915e2d426a8538ba157e924b4b~mv2.jpg": "holiday-winter-solstice-head-spa",
    "b39ed6_6819e1c16ae94a54a70cebfce441b64e~mv2.jpg": "holiday-merry-and-bright-facial",
    "b39ed6_612992efab3741b89d8696ccbe469304~mv2.jpg": "holiday-merry-and-bright-express-facial",
    "b39ed6_d479a36f3ed84e9280dfb5765194951c~mv2.jpg": "holiday-silent-night-asmr-hair-ritual",
    "b39ed6_47bc3ecc672745be9414e2264f85d128~mv2.jpg": "holiday-lip-sugar-scrub",
    "b39ed6_f0abf26c822943529177c50fbf2b83a2~mv2.jpg": "holiday-hero",
}

css = re.search(r"<style[^>]*>(.*?)</style>", src, re.S).group(1)
body = re.search(r"<body[^>]*>(.*)</body>", src, re.S).group(1)
script = "".join(re.findall(r"<script[^>]*>(.*?)</script>", body, re.S))
body = re.sub(r"<script[^>]*>.*?</script>", "", body, flags=re.S)
script = re.sub(r"(['\"])\.([a-zA-Z][\w-]*)", r"\1.hx-\2", script)  # class selectors used by the script

# the closing section's background was inlined as base64: save it as a normal photo
m = re.search(r'url\("data:image/(jpe?g|png);base64,([^"]+)"\)', css)
if m:
    (ROOT / "_src/images/holiday-closing.jpg").write_bytes(base64.b64decode(m.group(2)))
    css = css.replace(m.group(0), 'url("/images/holiday-closing-1600.webp")')

# images
for wix, name in IMAGES.items():
    css = css.replace(f'url("{W}{wix}")', f'url("/images/{name}-1600.webp")')
    body = re.sub(rf'<img src="{re.escape(W + wix)}"', f'<img src="/images/{name}-960.webp" loading="lazy" decoding="async"', body)
body = re.sub(r'<img class="gc-logo" src="[^"]+"', '<img class="gc-logo" src="/assets/omega-logo.webp"', body)
assert "wixstatic" not in body and "wixstatic" not in css, "an image is still on Wix"

# prefix every class with hx- (HTML and CSS), protecting url(...) in the CSS
body = re.sub(r'class="([^"]+)"', lambda m: 'class="' + " ".join("hx-" + c for c in m.group(1).split()) + '"', body)
urls = []
def keep(m):
    urls.append(m.group(0)); return f"__URL{len(urls) - 1}__"
css = re.sub(r"url\([^)]*\)", keep, css)
css = re.sub(r"\.([a-zA-Z][\w-]*)", r".hx-\1", css)

def scope(selectors):
    out = []
    for s in selectors.split(","):
        s = s.strip()
        if not s:
            continue
        if s in (":root", "body"):
            out.append(".hx")
        elif s.startswith("body "):
            out.append(".hx " + s[5:])
        else:
            out.append(".hx " + s)
    return ", ".join(out)

def process(block):
    """Scope selectors in a block of rules (handles nested @media; leaves @keyframes alone)."""
    res, i = "", 0
    while i < len(block):
        j = block.find("{", i)
        if j < 0:
            res += block[i:]; break
        head = block[i:j]
        # find matching brace
        depth, k = 1, j + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(block[k], 0); k += 1
        inner = block[j + 1:k - 1]
        pre = head[: len(head) - len(head.lstrip())]
        h = head.strip()
        comment = ""
        cm = re.match(r"((?:/\*.*?\*/\s*)+)(.*)", h, re.S)
        if cm:
            comment, h = cm.group(1), cm.group(2).strip()
        if h.startswith("@media") or h.startswith("@supports"):
            res += f"{pre}{comment}{h} {{{process(inner)}}}"
        elif h.startswith("@"):
            res += f"{pre}{comment}{h} {{{inner}}}"
        else:
            res += f"{pre}{comment}{scope(h)} {{{inner}}}"
        i = k
    return res

css = process(css)
for n, u in enumerate(urls):
    css = css.replace(f"__URL{n}__", u)

reset = """/* Holiday Collection page (/holiday). Imported from the Wix embed by _build/import_holiday_embed.py, scoped under .hx.
   Undo the main site's element styles inside .hx so this page looks exactly like the original. */
.hx section { padding: 0; border: 0; }
.hx h1, .hx h2, .hx h3, .hx h4 { letter-spacing: normal; }
"""
(ROOT / "assets/holiday.css").write_text(reset + css.strip() + "\n")
(ROOT / "_build/content/holiday.html").write_text(
    "<!-- Holiday Collection page body. Edit freely; styles are in assets/holiday.css (all classes start with hx-). -->\n"
    f'<div class="hx">\n{body.strip()}\n</div>\n<script>{script.strip()}</script>\n')
print("wrote assets/holiday.css and _build/content/holiday.html")
