"""Image pipeline. Originals live in _src/images/ (any size, jpg/png). Each build writes web copies to images/:
    images/<name>-480.webp, -960.webp, -1600.webp   (never upscaled)
    images/<name>.jpg                              (1200px, for social share previews)
Only new or changed originals are processed, so re-running is quick.
To add a photo: drop it in _src/images/ with a descriptive file name (e.g. glass-skin-facial.jpg) and use
pic("glass-skin-facial", "alt text") in build.py.
"""
import json, pathlib
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src/images"
WIDTHS = (480, 960, 1600)
CACHE = ROOT / "_build/image_sizes.json"


def process(out_root):
    out = pathlib.Path(out_root) / "images"
    out.mkdir(parents=True, exist_ok=True)
    try:
        cache = json.loads(CACHE.read_text())
    except Exception:
        cache = {}
    sizes = {}
    for src in sorted(SRC.iterdir()):
        if src.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        name = src.stem
        key = f"{src.stat().st_size}:{int(src.stat().st_mtime)}"
        c = cache.get(name, {})
        if c.get("key") == key and (out / f"{name}.jpg").exists() and all(
                (out / f"{name}-{w}.webp").exists() for w in c.get("widths", [0])):
            sizes[name] = c
            continue
        im = ImageOps.exif_transpose(Image.open(src))
        has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        im = im.convert("RGBA" if has_alpha else "RGB")
        W, H = im.size
        made = []
        for w in WIDTHS:
            if w > W and made:
                break
            ww = min(w, W)
            r = im.resize((ww, round(H * ww / W)), Image.LANCZOS) if ww != W else im
            r.save(out / f"{name}-{w}.webp", "WEBP", quality=80, method=6)
            made.append(w)
        og = im.convert("RGB")
        if W > 1200:
            og = og.resize((1200, round(H * 1200 / W)), Image.LANCZOS)
        og.save(out / f"{name}.jpg", "JPEG", quality=82, optimize=True, progressive=True)
        cache[name] = sizes[name] = {"key": key, "w": W, "h": H, "widths": made}
    CACHE.write_text(json.dumps(cache, indent=0, sort_keys=True))
    return sizes
