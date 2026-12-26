#!/usr/bin/env python3
"""Build exactly 20 single-image installation strips, each containing five ordered steps."""
from pathlib import Path
import re
import hashlib
from bs4 import BeautifulSoup
from PIL import Image, ImageOps, ImageDraw, ImageFont

SITE = Path("public/bamdar-curtain-magazine")
ASSETS = SITE / "assets" / "installation"
PAGE = SITE / "articles" / "installation.html"
OUT = ASSETS / "strips"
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
# Remove previous fixed-name and stale fingerprinted outputs before rebuilding.
for stale in OUT.glob("installation-strip-*"):
    if stale.is_file():
        stale.unlink()
strips = []
panel_w, panel_h, gap = 480, 320, 8
for group in range(20):
    sources = images[group * 5:(group + 1) * 5]
    expected_numbers = list(range(group * 5 + 1, group * 5 + 6))
    actual_numbers = [source_number(path) for path in sources]
    if actual_numbers != expected_numbers:
        raise SystemExit(f"Method {group + 1} must use source steps {expected_numbers}; got {actual_numbers}")
    canvas = Image.new("RGB", (panel_w * 5 + gap * 4, panel_h), "#f2eee6")
    draw = ImageDraw.Draw(canvas)
    for step, source in enumerate(sources, 1):
        with Image.open(source) as im:
            panel = ImageOps.fit(im.convert("RGB"), (panel_w, panel_h),
                                 method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        x = (step - 1) * (panel_w + gap)
        canvas.paste(panel, (x, 0))
        # Clear step marker, consistently placed on each panel.
        draw.rounded_rectangle((x + 14, 14, x + 62, 62), radius=20, fill="#173c39")
        draw.text((x + 38, 38), str(step), fill="white", anchor="mm")
    temp_webp = OUT / f"installation-strip-{group + 1:02d}.tmp.webp"
    temp_fallback = OUT / f"installation-strip-{group + 1:02d}.tmp.jpg"
    canvas.save(temp_webp, "WEBP", quality=84, method=6)
    canvas.save(temp_fallback, "JPEG", quality=88, optimize=True, progressive=True)
    webp_version = hashlib.sha256(temp_webp.read_bytes()).hexdigest()[:12]
    jpg_version = hashlib.sha256(temp_fallback.read_bytes()).hexdigest()[:12]
    # Fingerprint actual asset paths so CDNs cannot reuse an old image when query keys are ignored.
    webp = OUT / f"installation-strip-{group + 1:02d}-{webp_version}.webp"
    fallback = OUT / f"installation-strip-{group + 1:02d}-{jpg_version}.jpg"
    temp_webp.replace(webp)
    temp_fallback.replace(fallback)
    strips.append((webp, fallback, sources, webp_version, jpg_version))
    if webp.stat().st_size > 900_000:
        raise SystemExit(f"Strip too large for mobile delivery: {webp.name} ({webp.stat().st_size} bytes)")

soup = BeautifulSoup(PAGE.read_text(encoding="utf-8"), "html.parser")
section = soup.select_one("#bamdar-installation-tutorials")
if section is None:
    raise SystemExit("Installation tutorials section was not found")
cards = section.select(".bamdar-installation-tutorial")
if len(cards) != 20:
    raise SystemExit(f"Expected 20 installation method cards; found {len(cards)}")

for index, (card, (webp, fallback, sources, webp_version, jpg_version)) in enumerate(zip(cards, strips), 1):
    for child in list(card.find_all(class_="bamdar-installation-collage")):
        child.decompose()
    figure = soup.new_tag("figure", attrs={"class": "bamdar-installation-strip", "data-source-steps": ",".join(source.name for source in sources)})
    webp_url = "../assets/installation/strips/" + webp.name + "?v=" + webp_version
    jpg_url = "../assets/installation/strips/" + fallback.name + "?v=" + jpg_version
    link = soup.new_tag("a", href=webp_url, target="_blank", rel="noopener")
    img = soup.new_tag("img")
    img["src"] = webp_url
    img["data-original-src"] = jpg_url
    img["alt"] = f"استریپ آموزش نصب پرده، روش {index}، شامل پنج مرحله به‌ترتیب"
    img["title"] = f"روش نصب پرده {index}؛ پنج مرحله تصویری"
    img["loading"] = "eager" if index == 1 else "lazy"
    img["decoding"] = "async"
    img["fetchpriority"] = "high" if index == 1 else "auto"
    img["onerror"] = "if(this.dataset.originalSrc&&!this.dataset.fallback){this.dataset.fallback='1';this.src=this.dataset.originalSrc;}else{this.onerror=null;}"
    link.append(img)
    figure.append(link)
    caption = soup.new_tag("figcaption")
    caption.string = f"پنج مرحله روش نصب {index}"
    figure.append(caption)
    card.append(figure)

style = """
<style id="bamdar-installation-strip-style">
#bamdar-installation-tutorials .bamdar-installation-strip{margin:0;overflow-x:auto;overflow-y:hidden;border-radius:14px;background:#eee9df;max-width:100%;-webkit-overflow-scrolling:touch}
#bamdar-installation-tutorials .bamdar-installation-strip a{display:block;line-height:0;width:100%}
#bamdar-installation-tutorials .bamdar-installation-strip img{display:block;width:100%;max-width:100%;height:auto;aspect-ratio:7.55/1;object-fit:contain;background:#eee9df}
#bamdar-installation-tutorials .bamdar-installation-strip figcaption{padding:7px 10px;text-align:center;font-size:12px;color:#59645e}
@media(max-width:600px){#bamdar-installation-tutorials .bamdar-installation-strip{border-radius:9px}#bamdar-installation-tutorials .bamdar-installation-strip a,#bamdar-installation-tutorials .bamdar-installation-strip img{width:1000px;max-width:none}#bamdar-installation-tutorials .bamdar-installation-strip{scroll-snap-type:x proximity}#bamdar-installation-tutorials .bamdar-installation-strip img{scroll-snap-align:start}}
</style>
"""
for old in soup.find_all("style", id="bamdar-installation-strip-style"):
    old.decompose()
soup.head.append(BeautifulSoup(style, "html.parser"))
# Replace the old 100-image prefetch observer with a lightweight 20-strip observer.
for old in soup.find_all("script", id="bamdar-installation-prefetch"):
    old.decompose()
prefetch = soup.new_tag("script", id="bamdar-installation-prefetch")
prefetch.string = """(function(){var s=document.getElementById('bamdar-installation-tutorials');if(!s||!('IntersectionObserver'in window))return;var o=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){var i=e.target.querySelector('img');if(i)i.loading='eager';o.unobserve(e.target);}});},{rootMargin:'1400px 0px'});s.querySelectorAll('.bamdar-installation-tutorial').forEach(function(c){o.observe(c);});})();"""
soup.body.append(prefetch)
PAGE.write_text(str(soup), encoding="utf-8")

# Structural and metadata assertions: exactly one strip image per method.
check = BeautifulSoup(PAGE.read_text(encoding="utf-8"), "html.parser")
cards = check.select("#bamdar-installation-tutorials .bamdar-installation-tutorial")
assert len(cards) == 20
for i, card in enumerate(cards, 1):
    imgs = card.select("img")
    assert len(imgs) == 1, (i, len(imgs))
    assert "installation-strip-" in imgs[0].get("src", "")
    assert imgs[0].get("alt") and imgs[0].get("title")
assert len(list(OUT.glob("installation-strip-*.webp"))) == 20
assert len(list(OUT.glob("installation-strip-*.jpg"))) == 20
assert all(webp.stat().st_size <= 900_000 for webp in OUT.glob("installation-strip-*.webp"))
assert all(len(soup.select(f'#bamdar-installation-tutorials .bamdar-installation-tutorial:nth-of-type({i}) img')) == 1 for i in range(1, 21))
print("INSTALLATION_STRIPS=20")
print("INSTALLATION_SOURCE_STEPS=100")
print("IMAGES_PER_STRIP=5")
print("PAGE_STRIP_IMAGES=20")
print("PAGE_IMAGES_PER_METHOD=1")
print("STRIP_ALT_TITLE=PASS")
print("STRIP_FILES_WEBP_JPEG=PASS")
print("STRIP_TOTAL_BYTES=" + str(sum(p.stat().st_size for p in OUT.iterdir() if p.is_file())))
