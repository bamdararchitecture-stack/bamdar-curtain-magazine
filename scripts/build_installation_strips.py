#!/usr/bin/env python3
"""Build 20 installation tutorials with clear desktop and mobile step layouts."""
from pathlib import Path
import re
import hashlib
from bs4 import BeautifulSoup
from PIL import Image, ImageOps, ImageDraw

SITE = Path("public/bamdar-curtain-magazine")
ASSETS = SITE / "assets" / "installation"
PAGE = SITE / "articles" / "installation.html"
OUT = ASSETS / "strips"
MOBILE_OUT = OUT / "mobile"
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".avif"}

def natural_key(path):
    return re.sub(r"(\d+)", lambda m: m.group(1).zfill(12),
                  path.relative_to(ASSETS).as_posix().lower())

images = sorted((p for p in ASSETS.rglob("*")
                 if p.is_file() and p.suffix.lower() in EXTS
                 and OUT not in p.parents
                 and not p.stem.lower().endswith(".optimized")), key=natural_key)
if len(images) != 100:
    raise SystemExit(f"Expected 100 original installation step images; found {len(images)}")

def source_number(path):
    match = re.fullmatch(r"installation-(\d+)", path.stem.lower())
    if not match:
        raise SystemExit(f"Unexpected installation source filename: {path.name}")
    return int(match.group(1))

source_numbers = [source_number(path) for path in images]
if source_numbers != list(range(1, 101)):
    raise SystemExit(f"Installation sources must be exactly installation-01 through installation-100 in order; got {source_numbers}")
if not PAGE.is_file():
    raise SystemExit("Installation article is missing")

OUT.mkdir(parents=True, exist_ok=True)
MOBILE_OUT.mkdir(parents=True, exist_ok=True)
for folder in (OUT, MOBILE_OUT):
    for stale in folder.glob("installation-strip-*"):
        if stale.is_file():
            stale.unlink()

strips = []
# Preflight every original before producing anything. This prevents a mixed
# output where early methods are rebuilt but later low-resolution photos pass unnoticed.
panel_w, panel_h, gap = 900, 600, 12
MIN_SOURCE_LONG_EDGE, MIN_SOURCE_SHORT_EDGE = 900, 600
source_sizes = {}
low_quality = []
for source in images:
    with Image.open(source) as raw:
        im = ImageOps.exif_transpose(raw)
        width, height = im.size
    source_sizes[source] = (width, height)
    print(f"SOURCE_AUDIT file={source.name} size={width}x{height}")
    if max(width, height) < MIN_SOURCE_LONG_EDGE or min(width, height) < MIN_SOURCE_SHORT_EDGE:
        low_quality.append(f"{source.name}={width}x{height}")
if low_quality:
    raise SystemExit(
        f"LOW_QUALITY_SOURCES={len(low_quality)}/100; "
        f"minimum long edge {MIN_SOURCE_LONG_EDGE}px and short edge {MIN_SOURCE_SHORT_EDGE}px. "
        "Replace these originals with higher-resolution photos before rebuilding. "
        + "; ".join(low_quality)
    )

for group in range(20):
    sources = images[group * 5:(group + 1) * 5]
    expected_numbers = list(range(group * 5 + 1, group * 5 + 6))
    actual_numbers = [source_number(path) for path in sources]
    if actual_numbers != expected_numbers:
        raise SystemExit(f"Method {group + 1} must use source steps {expected_numbers}; got {actual_numbers}")

    panels = []
    for step, source in enumerate(sources, 1):
        with Image.open(source) as raw:
            im = ImageOps.exif_transpose(raw).convert("RGB")
            width, height = im.size
            scale = min(1.0, panel_w / width, panel_h / height)
            fitted = im.resize((max(1, round(width * scale)), max(1, round(height * scale))), Image.Resampling.LANCZOS) if scale < 1.0 else im.copy()
            panel = Image.new("RGB", (panel_w, panel_h), "#f2eee6")
            panel.paste(fitted, ((panel_w - fitted.width) // 2, (panel_h - fitted.height) // 2))
            panels.append(panel)

    desktop = Image.new("RGB", (panel_w * 5 + gap * 4, panel_h), "#f2eee6")
    desktop_draw = ImageDraw.Draw(desktop)
    for step, panel in enumerate(panels, 1):
        x = (step - 1) * (panel_w + gap)
        desktop.paste(panel, (x, 0))
        desktop_draw.rounded_rectangle((x + 14, 14, x + 62, 62), radius=20, fill="#173c39")
        desktop_draw.text((x + 38, 38), str(step), fill="white", anchor="mm")

    mobile = Image.new("RGB", (panel_w, panel_h * 5 + gap * 4), "#f2eee6")
    mobile_draw = ImageDraw.Draw(mobile)
    for step, panel in enumerate(panels, 1):
        y = (step - 1) * (panel_h + gap)
        mobile.paste(panel, (0, y))
        mobile_draw.rounded_rectangle((14, y + 14, 62, y + 62), radius=20, fill="#173c39")
        mobile_draw.text((38, y + 38), str(step), fill="white", anchor="mm")

    desktop_webp_tmp = OUT / f"installation-strip-{group + 1:02d}.tmp.webp"
    desktop_jpg_tmp = OUT / f"installation-strip-{group + 1:02d}.tmp.jpg"
    mobile_webp_tmp = MOBILE_OUT / f"installation-strip-{group + 1:02d}.tmp.webp"
    mobile_jpg_tmp = MOBILE_OUT / f"installation-strip-{group + 1:02d}.tmp.jpg"
    desktop.save(desktop_webp_tmp, "WEBP", quality=94, method=6)
    desktop.save(desktop_jpg_tmp, "JPEG", quality=94, optimize=True, progressive=True)
    mobile.save(mobile_webp_tmp, "WEBP", quality=94, method=6)
    mobile.save(mobile_jpg_tmp, "JPEG", quality=94, optimize=True, progressive=True)

    def fingerprint(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()[:12]

    dwv, djv = fingerprint(desktop_webp_tmp), fingerprint(desktop_jpg_tmp)
    mwv, mjv = fingerprint(mobile_webp_tmp), fingerprint(mobile_jpg_tmp)
    desktop_webp = OUT / f"installation-strip-{group + 1:02d}-{dwv}.webp"
    desktop_jpg = OUT / f"installation-strip-{group + 1:02d}-{djv}.jpg"
    mobile_webp = MOBILE_OUT / f"installation-strip-{group + 1:02d}-{mwv}.webp"
    mobile_jpg = MOBILE_OUT / f"installation-strip-{group + 1:02d}-{mjv}.jpg"
    desktop_webp_tmp.replace(desktop_webp)
    desktop_jpg_tmp.replace(desktop_jpg)
    mobile_webp_tmp.replace(mobile_webp)
    mobile_jpg_tmp.replace(mobile_jpg)

    for path in (desktop_webp, mobile_webp):
        if path.stat().st_size > 1_800_000:
            raise SystemExit(f"Image too large for delivery: {path.name} ({path.stat().st_size} bytes)")
    strips.append((desktop_webp, desktop_jpg, mobile_webp, mobile_jpg, sources))

soup = BeautifulSoup(PAGE.read_text(encoding="utf-8"), "html.parser")
section = soup.select_one("#bamdar-installation-tutorials")
if section is None:
    raise SystemExit("Installation tutorials section was not found")
cards = section.select(".bamdar-installation-tutorial")
if len(cards) != 20:
    raise SystemExit(f"Expected 20 installation method cards; found {len(cards)}")

for index, (card, (desktop_webp, desktop_jpg, mobile_webp, mobile_jpg, sources)) in enumerate(zip(cards, strips), 1):
    for child in list(card.find_all(class_="bamdar-installation-collage")):
        child.decompose()
    figure = soup.new_tag("figure", attrs={"class": "bamdar-installation-strip", "data-source-steps": ",".join(source.stem for source in sources)})
    picture = soup.new_tag("picture")
    mobile_webp_source = soup.new_tag("source", media="(max-width: 600px)", type="image/webp")
    mobile_webp_source["srcset"] = "/assets/installation/strips/mobile/" + mobile_webp.name
    picture.append(mobile_webp_source)
    mobile_jpg_source = soup.new_tag("source", media="(max-width: 600px)", type="image/jpeg")
    mobile_jpg_source["srcset"] = "/assets/installation/strips/mobile/" + mobile_jpg.name
    picture.append(mobile_jpg_source)
    img = soup.new_tag("img")
    img["src"] = "/assets/installation/strips/" + desktop_webp.name
    img["data-original-src"] = "/assets/installation/strips/" + desktop_jpg.name
    img["data-mobile-original-src"] = "/assets/installation/strips/mobile/" + mobile_jpg.name
    img["alt"] = f"آموزش تصویری نصب پرده، روش {index}، پنج مرحله کامل و به‌ترتیب"
    img["title"] = f"روش نصب پرده {index}؛ پنج مرحله تصویری"
    img["loading"] = "eager" if index == 1 else "lazy"
    img["decoding"] = "async"
    img["fetchpriority"] = "high" if index == 1 else "auto"
    img["onerror"] = "if(!this.dataset.fallback){this.dataset.fallback='1';this.src=(window.matchMedia&&window.matchMedia('(max-width: 600px)').matches&&this.dataset.mobileOriginalSrc)?this.dataset.mobileOriginalSrc:this.dataset.originalSrc;}else{this.onerror=null;}"
    picture.append(img)
    figure.append(picture)
    caption = soup.new_tag("figcaption")
    caption.string = f"پنج مرحله روش نصب {index}"
    figure.append(caption)
    card.append(figure)

style = """
<style id="bamdar-installation-strip-style">
#bamdar-installation-tutorials .bamdar-installation-tutorial{height:auto!important;max-height:none!important;overflow:visible!important}\n#bamdar-installation-tutorials .bamdar-installation-strip{display:block!important;visibility:visible!important;opacity:1!important;position:relative!important;height:auto!important;max-height:none!important;overflow:visible!important;margin:18px 0 0;border-radius:14px;background:#eee9df;max-width:100%;clear:both}
#bamdar-installation-tutorials .bamdar-installation-strip picture{display:block!important;visibility:visible!important;width:100%;line-height:0}
#bamdar-installation-tutorials .bamdar-installation-strip img{display:block!important;visibility:visible!important;opacity:1!important;width:100%;max-width:100%;height:auto!important;min-height:1px;object-fit:contain;background:#eee9df}
#bamdar-installation-tutorials .bamdar-installation-strip figcaption{padding:9px 10px;text-align:center;font-size:13px;color:#59645e}
@media(max-width:600px){#bamdar-installation-tutorials .bamdar-installation-strip{border-radius:10px}#bamdar-installation-tutorials .bamdar-installation-strip img{width:100%;height:auto;aspect-ratio:auto}}
</style>
"""
for old in soup.find_all("style", id="bamdar-installation-strip-style"):
    old.decompose()
soup.head.append(BeautifulSoup(style, "html.parser"))
for old in soup.find_all("script", id="bamdar-installation-prefetch"):
    old.decompose()
prefetch = soup.new_tag("script", id="bamdar-installation-prefetch")
prefetch.string = """(function(){var s=document.getElementById('bamdar-installation-tutorials');if(!s||!('IntersectionObserver'in window))return;var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){var i=e.target.querySelector('img');if(i)i.loading='eager';o.unobserve(e.target);}});},{rootMargin:'1400px 0px'});s.querySelectorAll('.bamdar-installation-tutorial').forEach(function(c){o.observe(c);});})();"""
soup.body.append(prefetch)
PAGE.write_text(str(soup), encoding="utf-8")

check = BeautifulSoup(PAGE.read_text(encoding="utf-8"), "html.parser")
cards = check.select("#bamdar-installation-tutorials .bamdar-installation-tutorial")
assert len(cards) == 20
for i, card in enumerate(cards, 1):
    imgs = card.select("img")
    assert len(imgs) == 1, (i, len(imgs))
    assert imgs[0].find_parent("picture") is not None
    assert "installation-strip-" in imgs[0].get("src", "")
    assert imgs[0].get("alt") and imgs[0].get("title")
assert len(list(OUT.glob("installation-strip-*.webp"))) == 20
assert len(list(OUT.glob("installation-strip-*.jpg"))) == 20
assert len(list(MOBILE_OUT.glob("installation-strip-*.webp"))) == 20
assert len(list(MOBILE_OUT.glob("installation-strip-*.jpg"))) == 20
print("INSTALLATION_METHODS=20")
print("SOURCE_STEPS=100")
print("STEPS_PER_METHOD=5")
print("DESKTOP_STRIPS=20")
print("MOBILE_VERTICAL_STRIPS=20")
print("MOBILE_LAYOUT=FULL_WIDTH_NO_HORIZONTAL_SCROLL")
print("PAGE_CARDS=20")
print("ONE_IMG_PER_CARD=PASS")
print("ALT_TITLE=PASS")
