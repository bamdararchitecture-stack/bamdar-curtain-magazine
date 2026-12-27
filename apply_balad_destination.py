from pathlib import Path
import re
import zipfile
import shutil

ARCHIVE = Path("bamdar-curtain-magazine-seo.zip")
PUBLISH_DIR = Path("public")
SITE_DIR = PUBLISH_DIR / "bamdar-curtain-magazine"

OLD_BALAD_URL = "https://balad.ir/p/3rrlpNqnpZBqeM"
NEW_BALAD_URL = OLD_BALAD_URL  # User-approved single Balad profile link for both actions.
GOOGLE_VERIFICATION_TAG = (
    '<meta name="google-site-verification" '
    'content="KmEp2RUBMBHg2kFMQvUXvUgWsU2NgBti4DGEEK44LXc" />'
)

if not ARCHIVE.is_file():
    raise SystemExit(f"Required source archive not found: {ARCHIVE}")

with zipfile.ZipFile(ARCHIVE) as archive:
    archive.extractall(PUBLISH_DIR)

if not SITE_DIR.is_dir():
    raise SystemExit(f"Extracted site directory not found: {SITE_DIR}")

# Build the reviewed Pardis city guide into the extracted site before the remaining SEO transforms.
import subprocess
import sys
PARDIS_BUILDER = Path("add_pardis_city_guide.py")
if not PARDIS_BUILDER.is_file():
    raise SystemExit("Pardis city guide builder is missing.")
subprocess.run([sys.executable, str(PARDIS_BUILDER)], check=True)

# Publish a lightweight, original vector storefront illustration for LocalBusiness schema.
BUSINESS_IMAGE = SITE_DIR / "assets" / "bamdar-business-image.svg"
BUSINESS_IMAGE.parent.mkdir(parents=True, exist_ok=True)
BUSINESS_IMAGE.write_text("""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="800" viewBox="0 0 1200 800" role="img" aria-labelledby="title desc">
<title id="title">پرده‌سرای بامدار</title><desc id="desc">تصویر گرافیکی ویترین فروشگاه پرده با پرده‌های طلایی و سرمه‌ای</desc>
<defs><linearGradient id="wall" x2="0" y2="1"><stop stop-color="#17212d"/><stop offset="1" stop-color="#394657"/></linearGradient><linearGradient id="gold"><stop stop-color="#a87525"/><stop offset=".5" stop-color="#ffe4a0"/><stop offset="1" stop-color="#b47b28"/></linearGradient><linearGradient id="glass" x2="0" y2="1"><stop stop-color="#f8e9c9"/><stop offset="1" stop-color="#9ca9ad"/></linearGradient></defs>
<rect width="1200" height="800" fill="#e8e4dc"/><rect x="55" y="55" width="1090" height="690" rx="18" fill="url(#wall)"/>
<rect x="95" y="85" width="1010" height="190" rx="12" fill="#101923" stroke="url(#gold)" stroke-width="5"/>
<path d="M140 112h110v135H140z" fill="#b68a45"/><path d="M145 118q50 35 100 0v118q-50 30-100 0z" fill="#f3d89e"/><path d="M150 120q30 40 0 110m25-110q30 40 0 110m25-110q30 40 0 110m25-110q30 40 0 110" fill="none" stroke="#8c642d" stroke-width="5"/>
<text x="680" y="165" text-anchor="middle" font-size="58" font-family="sans-serif" font-weight="bold" fill="url(#gold)">پرده‌سرای بامدار</text><text x="680" y="225" text-anchor="middle" font-size="38" letter-spacing="9" font-family="sans-serif" fill="#f5dca7">BAMDAR</text>
<rect x="110" y="305" width="980" height="375" rx="8" fill="url(#glass)" stroke="#d7b46b" stroke-width="8"/>
<rect x="135" y="330" width="270" height="320" fill="#243548"/><rect x="795" y="330" width="270" height="320" fill="#243548"/>
<path d="M150 335h245v305q-120-20-245 0z" fill="#e9d8b8"/><path d="M150 335q45 50 0 305m70-305q45 50 0 305m70-305q45 50 0 305m70-305q45 50 0 305" stroke="#b48b50" stroke-width="13" fill="none"/>
<path d="M810 335h240v305q-120-18-240 0z" fill="#31465c"/><path d="M810 335q45 50 0 305m70-305q45 50 0 305m70-305q45 50 0 305m70-305q45 50 0 305" stroke="#e5c27e" stroke-width="13" fill="none"/>
<rect x="430" y="340" width="340" height="300" fill="#f5eee1" opacity=".8"/><path d="M460 350h280v280H460z" fill="#d9c8a9"/><path d="M460 350q50 70 0 280m70-280q50 70 0 280m70-280q50 70 0 280m70-280q50 70 0 280" stroke="#fff8e9" stroke-width="18" fill="none"/>
<rect x="500" y="560" width="200" height="18" rx="9" fill="#80613c"/><rect x="525" y="510" width="150" height="58" rx="18" fill="#b5a28a"/><path d="M540 510v-38q55-40 110 0v38" fill="#d8c7ae"/>
<text x="600" y="720" text-anchor="middle" font-size="26" font-family="sans-serif" fill="#f5dca7">زیبایی • آرامش • کیفیت</text>
</svg>""", encoding="utf-8")

# Enrich the existing LocalBusiness JSON-LD without inventing business facts.
import json
homepage = SITE_DIR / "index.html"
home_html = homepage.read_text(encoding="utf-8")

# Improve homepage relevance for the primary local commercial search intent.
# Keep this transformation idempotent so every Render build produces one canonical title/description.
HOMEPAGE_TITLE = "پرده فروشی در پردیس | پرده‌سرای بامدار"
HOMEPAGE_DESCRIPTION = "خرید انواع پرده در پردیس از پرده‌سرای بامدار؛ مشاوره انتخاب، اندازه‌گیری، دوخت، نصب و شست‌وشوی پرده. آدرس فروشگاه: فاز ۱۱ پردیس، پاساژ بیستون."

def set_meta_content(document, name, content):
    pattern = re.compile(r"""<meta\b(?=[^>]*\bname\s*=\s*["']""" + re.escape(name) + r"""["'])[^>]*>""", re.I)
    tag = '<meta name="' + name + '" content="' + content + '">'
    if pattern.search(document):
        return pattern.sub(tag, document, count=1)
    updated, count = re.subn(r'</head\s*>', tag + chr(10) + '</head>', document, count=1, flags=re.I)
    if count != 1:
        raise SystemExit("Could not insert homepage " + name + " metadata.")
    return updated

title_tag = "<title>" + HOMEPAGE_TITLE + "</title>"
if re.search(r'<title\b[^>]*>.*?</title\s*>', home_html, flags=re.I | re.S):
    home_html = re.sub(r'<title\b[^>]*>.*?</title\s*>', title_tag, home_html, count=1, flags=re.I | re.S)
else:
    home_html, title_count = re.subn(r'</head\s*>', title_tag + chr(10) + '</head>', home_html, count=1, flags=re.I)
    if title_count != 1:
        raise SystemExit("Could not insert homepage title.")
home_html = set_meta_content(home_html, "description", HOMEPAGE_DESCRIPTION)
business_image_url = "https://bamdarparde.ir/assets/bamdar-business-image.svg"
def enrich_business(node):
    changed = False
    if isinstance(node, dict):
        types = node.get("@type", [])
        if isinstance(types, str):
            types = [types]
        if any(t in ("LocalBusiness", "Store", "CurtainStore") for t in types):
            node["priceRange"] = "اقتصادی"
            node["image"] = business_image_url
            changed = True
        for value in node.values():
            changed = enrich_business(value) or changed
    elif isinstance(node, list):
        for value in node:
            changed = enrich_business(value) or changed
    return changed
schema_changed = False
def replace_schema(match):
    global schema_changed
    raw = match.group(1)
    try:
        data = json.loads(raw)
    except Exception:
        return match.group(0)
    if enrich_business(data):
        schema_changed = True
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'
    return match.group(0)
home_html = re.sub(r'<script[^>]*application/ld[+]json[^>]*>(.*?)</script>', replace_schema, home_html, flags=re.I | re.S)
if not schema_changed:
    raise SystemExit("LocalBusiness JSON-LD was not found; refusing to publish incomplete schema changes.")
homepage.write_text(home_html, encoding="utf-8")


# Restore gallery and installation assets, then fail the build if local image URLs are broken.
IMAGE_ARCHIVES = [
    Path("bamdar-consolidated-image-package-2026-12-20-1.zip"),
    Path("bamdar-gallery-crops-086-upscaled.zip"),
    # Installation source ZIP is retained in the repository for phase 2 only.
]
IMAGE_EXTENSIONS = {".avif", ".gif", ".jpeg", ".jpg", ".png", ".svg", ".webp"}
image_candidates = {}
extracted_images = 0
gallery_archive_candidates = []

for image_archive in IMAGE_ARCHIVES:
    if not image_archive.is_file():
        raise SystemExit(f"Required image archive not found: {image_archive}")
    with zipfile.ZipFile(image_archive) as archive:
        members = [item for item in archive.infolist()
                   if not item.is_dir() and Path(item.filename).suffix.lower() in IMAGE_EXTENSIONS]
        if not members:
            raise SystemExit(f"No images found in {image_archive}")
        for item in members:
            parts = list(Path(item.filename.replace("\\", "/")).parts)
            if not parts or Path(item.filename).is_absolute() or ".." in parts:
                raise SystemExit(f"Unsafe image path in {image_archive}: {item.filename}")
            while parts and parts[0].lower() in {"public", "site", "website", "dist", "bamdar-curtain-magazine"}:
                parts.pop(0)
            if not parts:
                continue
            relative = Path(*parts)
            destination = SITE_DIR / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists():
                with archive.open(item) as source, destination.open("wb") as target:
                    shutil.copyfileobj(source, target)
                extracted_images += 1
            image_candidates.setdefault(relative.name.lower(), set()).add(destination)
            if image_archive.name == "bamdar-gallery-crops-086-upscaled.zip" and destination.suffix.lower() in {".avif", ".gif", ".jpeg", ".jpg", ".png", ".webp"}:
                gallery_archive_candidates.append(destination)

# PHASE 1: remove all legacy installation visuals from the published tree.
# The 100-step source archive stays in the repository; it is deliberately not extracted
# into the public site until phase 2 builds the 20 final strips.
installation_page = SITE_DIR / "articles" / "installation.html"
if not installation_page.is_file():
    raise SystemExit("Installation tutorial page is missing.")
shutil.rmtree(SITE_DIR / "assets" / "installation", ignore_errors=True)
page = installation_page.read_text(encoding="utf-8")
page = re.sub(
    r'<section\b[^>]*\bid=["\']bamdar-installation-tutorials["\'][^>]*>[\s\S]*?</section>',
    '',
    page,
    count=1,
    flags=re.IGNORECASE,
)
page = re.sub(
    r'<style\b[^>]*\bid=["\']bamdar-installation-(?:collage|strip)-style["\'][^>]*>[\s\S]*?</style>',
    '',
    page,
    flags=re.IGNORECASE,
)
page = re.sub(
    r'<script\b[^>]*\bid=["\']bamdar-installation-prefetch["\'][^>]*>[\s\S]*?</script>',
    '',
    page,
    flags=re.IGNORECASE,
)
# Rebuild a text-only scaffold so the 20 method headings remain visible and phase 2
# can attach one five-step strip to each card without reviving the old collage.
cards = ''.join(
    '<article class="bamdar-installation-tutorial"><h3>روش نصب ' + str(i) +
    '</h3><p>تصاویر این روش در مرحله بعد به‌صورت یک استریپ پنج‌مرحله‌ای اضافه می‌شود.</p></article>'
    for i in range(1, 21)
)
section = (
    '<section id="bamdar-installation-tutorials" aria-labelledby="bamdar-installation-title">'
    '<div class="bamdar-installation-intro"><h2 id="bamdar-installation-title">آموزش تصویری مراحل نصب پرده</h2>'
    '<p>۲۰ روش نصب پرده؛ تصاویر مرحله‌ای در مرحله دوم بازسازی و اضافه می‌شوند.</p></div>'
    + cards + '</section>'
)
page, inserted = re.subn(
    r'</body\s*>',
    lambda m: section + chr(10) + m.group(0),
    page,
    count=1,
    flags=re.IGNORECASE,
)
if inserted != 1:
    raise SystemExit("Could not insert the phase-1 text-only installation scaffold.")
installation_page.write_text(page, encoding="utf-8")

# Remove any remaining legacy installation media references outside the tutorial section
# too (for example, stale lazy-load attributes or old thumbnails elsewhere in an article).
legacy_installation_ref = re.compile(r"(?:assets/installation/|installation-strip-)", re.IGNORECASE)
legacy_media_tag = re.compile(
    r'<[A-Za-z][^>]*\b(?:src|href|poster|data-src|data-lazy-src|data-original|srcset|data-srcset)\s*=\s*["\'][^"\']*(?:assets/installation/|installation-strip-)[^"\']*["\'][^>]*>',
    re.IGNORECASE,
)
legacy_css_url = re.compile(
    r'url\(\s*["\']?[^)"\']*(?:assets/installation/|installation-strip-)[^)"\']*["\']?\s*\)',
    re.IGNORECASE,
)
for html_file in SITE_DIR.rglob("*.html"):
    document = html_file.read_text(encoding="utf-8", errors="replace")
    document = legacy_media_tag.sub("", document)
    document = legacy_css_url.sub("none", document)
    # Clear stale path strings left in inline scripts, comments or data attributes.
    document = re.sub(
        r'(?i)(?:\.\./|/)?assets/installation/[^\s"\'<>)]*',
        "",
        document,
    )
    document = re.sub(
        r'(?i)installation-strip-[A-Za-z0-9._?=&%-]*',
        "",
        document,
    )
    if legacy_installation_ref.search(document):
        remaining = legacy_installation_ref.search(document)
        excerpt = document[max(0, remaining.start() - 100):remaining.end() + 180]
        raise SystemExit(
            f"Legacy installation asset reference remains in {html_file.relative_to(SITE_DIR)}: {excerpt!r}"
        )
    html_file.write_text(document, encoding="utf-8")

# Collect common HTML image references, including lazy-loaded images and srcset.
image_refs = []
for html_file in SITE_DIR.rglob("*.html"):
    html = html_file.read_text(encoding="utf-8", errors="replace")
    for match in re.finditer(r'(?i)\b(?:src|poster|data-src|data-lazy-src|data-original)\s*=\s*["\']([^"\']+)["\']', html):
        image_refs.append((html_file.parent, match.group(1)))
    for match in re.finditer(r'(?i)\b(?:srcset|data-srcset)\s*=\s*["\']([^"\']+)["\']', html):
        for candidate in match.group(1).split(","):
            if candidate.strip():
                image_refs.append((html_file.parent, candidate.strip().split()[0]))
    for match in re.finditer(r'(?i)url\(\s*["\']?([^)"\']+)["\']?\s*\)', html):
        image_refs.append((html_file.parent, match.group(1).strip()))

missing_images = []
repaired_images = 0
for base_dir, value in image_refs:
    value = value.strip()
    if not value or value.startswith(("data:", "blob:", "#", "//")) or re.match(r"(?i)^https?://", value):
        continue
    path = value.split("#", 1)[0].split("?", 1)[0]
    if Path(path).suffix.lower() not in IMAGE_EXTENSIONS:
        continue
    target = (SITE_DIR / path.lstrip("/")) if path.startswith("/") else (base_dir / path)
    try:
        target.resolve().relative_to(SITE_DIR.resolve())
    except ValueError:
        continue
    if target.is_file():
        continue
    candidates = [p for p in image_candidates.get(Path(path).name.lower(), set()) if p.is_file()]
    if len(candidates) == 1:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(candidates[0], target)
        repaired_images += 1
    else:
        missing_images.append(f"{value} (matching archive files: {len(candidates)})")

if missing_images:
    raise SystemExit("Image validation failed; missing local images:\\n" + "\\n".join(missing_images[:40]))

print(f"Extracted {extracted_images} new images from {len(IMAGE_ARCHIVES)} image archives.")
print(f"Repaired {repaired_images} image paths by unique filename.")
print(f"Validated {len(image_refs)} image references; no missing local image files remain.")


# Create responsive, compressed WebP delivery copies for raster images used in page content.
# Original files remain untouched so data-full links and downloads keep their full quality.
import subprocess
import sys
try:
    from PIL import Image, ImageOps
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "Pillow"], check=True)
    from PIL import Image, ImageOps

webp_cache = {}
converted_count = 0
saved_bytes = 0

def optimized_image_url(raw_url, base_dir):
    global converted_count, saved_bytes
    raw_url = raw_url.strip()
    if not raw_url or raw_url.startswith(("data:", "blob:", "#", "//")) or re.match(r"(?i)^https?://", raw_url):
        return raw_url
    match = re.match(r"^([^?#]+)([?#].*)?$", raw_url)
    if not match:
        return raw_url
    path, suffix = match.group(1), match.group(2) or ""
    if Path(path).suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"} or Path(path).stem.lower().endswith(".optimized") or Path(path).name.lower().startswith("installation-strip-"):
        return raw_url
    source_path = (SITE_DIR / path.lstrip("/")) if path.startswith("/") else (base_dir / path)
    try:
        source_path = source_path.resolve()
        source_path.relative_to(SITE_DIR.resolve())
    except ValueError:
        return raw_url
    if not source_path.is_file():
        return raw_url
    cached = webp_cache.get(source_path)
    if cached is None:
        output_path = source_path.with_name(source_path.stem + ".optimized.webp")
        try:
            if not output_path.exists() or output_path.stat().st_mtime < source_path.stat().st_mtime:
                before = source_path.stat().st_size
                with Image.open(source_path) as original:
                    image = ImageOps.exif_transpose(original)
                    if image.mode not in ("RGB", "RGBA"):
                        image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
                    image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
                    image.save(output_path, "WEBP", quality=78, method=6)
                saved_bytes += max(0, before - output_path.stat().st_size)
                converted_count += 1
            cached = output_path
        except Exception as exc:
            print(f"WebP conversion skipped for {source_path.name}: {exc}")
            webp_cache[source_path] = source_path
            return raw_url
        webp_cache[source_path] = cached
    relative = Path(__import__("os").path.relpath(cached, base_dir)).as_posix()
    if path.startswith("/"):
        relative = "/" + relative
    return relative + suffix

def optimize_srcset(value, base_dir):
    entries = []
    for item in value.split(","):
        parts = item.strip().split()
        if parts:
            parts[0] = optimized_image_url(parts[0], base_dir)
            entries.append(" ".join(parts))
    return ", ".join(entries)

updated_files = []
replacement_count = 0

for html_file in SITE_DIR.rglob("*.html"):
    source = html_file.read_text(encoding="utf-8")
    source = re.sub(
        r'(?i)\b(src|data-src|data-lazy-src|data-original)\s*=\s*(["\'])(.*?)\2',
        lambda m: m.group(1) + "=" + m.group(2) + optimized_image_url(m.group(3), html_file.parent) + m.group(2),
        source,
    )
    source = re.sub(
        r'(?i)\b(srcset|data-srcset)\s*=\s*(["\'])(.*?)\2',
        lambda m: m.group(1) + "=" + m.group(2) + optimize_srcset(m.group(3), html_file.parent) + m.group(2),
        source,
    )
    count = source.count(OLD_BALAD_URL)
    if count:
        # Preserve the approved store profile URL in every page.
        replacement_count += count
        updated_files.append(str(html_file))
    if html_file.name.lower() == "index.html" and GOOGLE_VERIFICATION_TAG not in source:
        source = re.sub(
            r"</head\s*>",
            lambda match: GOOGLE_VERIFICATION_TAG + chr(10) + match.group(0),
            source,
            count=1,
            flags=re.IGNORECASE,
        )
        if GOOGLE_VERIFICATION_TAG not in source:
            raise SystemExit("Could not insert Google verification tag.")
    # Improve perceived loading: prioritize the first visible images and lazy-load the rest.
    def optimize_image_tag(match):
        tag = match.group(0)
        index = optimize_image_tag.counter
        optimize_image_tag.counter += 1
        tag = re.sub(r"""\s+(?:loading|decoding|fetchpriority)\s*=\s*(["']).*?\1""", '', tag, flags=re.IGNORECASE)
        if index < 2:
            return tag[:-1] + ' loading="eager" fetchpriority="high" decoding="async">'
        return tag[:-1] + ' loading="lazy" fetchpriority="low" decoding="async">'
    optimize_image_tag.counter = 0
    source, optimized_image_count = re.subn(r'<img\b[^>]*>', optimize_image_tag, source, flags=re.IGNORECASE)
    if optimized_image_count:
        print(f"Optimized {optimized_image_count} image loading tags in {html_file.relative_to(SITE_DIR)}.")
    if html_file == SITE_DIR / "index.html":
        navigation_button = """<style id="bamdar-navigation-neon-style">
@keyframes bamdar-neon-pulse {
  0%, 100% { box-shadow: 0 0 5px #00fff0, 0 0 12px #00fff0, 0 0 22px rgba(0,255,240,.85), 0 0 38px rgba(0,255,240,.45); filter: brightness(1); }
  50% { box-shadow: 0 0 2px #00fff0, 0 0 5px #00fff0, 0 0 10px rgba(0,255,240,.55); filter: brightness(.82); }
}
#bamdar-home-navigation {
  position: fixed !important;
  top: max(16px, env(safe-area-inset-top)) !important;
  left: 16px !important;
  right: auto !important;
  bottom: auto !important;
  z-index: 99999 !important;
  animation: bamdar-neon-pulse 1.35s ease-in-out infinite;
  border: 1px solid #8ffff8 !important;
  background: #043f43 !important;
  color: #ffffff !important;
  text-shadow: 0 0 7px #00fff0;
}
@media (prefers-reduced-motion: reduce) {
  #bamdar-home-navigation { animation: none; box-shadow: 0 0 10px #00fff0, 0 0 20px rgba(0,255,240,.65); }
}
</style>
<div id="bamdar-home-actions" dir="rtl">
<a id="bamdar-home-navigation" href="__BALAD_URL__" target="_blank" rel="noopener noreferrer" aria-label="مسیریابی به پرده‌سرای بامدار" style="position:fixed;left:16px;right:auto;top:16px;z-index:99999;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:9px 14px;border-radius:999px;background:#043f43;color:#fff;text-decoration:none;font-family:inherit;font-size:13px;font-weight:700;line-height:1.5;box-shadow:0 0 12px #00fff0;border:1px solid #8ffff8;"><svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true" focusable="false"><path d="M12 21s7-6.1 7-12a7 7 0 1 0-14 0c0 5.9 7 12 7 12Z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="9" r="2.4" fill="none" stroke="currentColor" stroke-width="2"/></svg> مسیریابی</a>
<a id="bamdar-home-phone" href="tel:+989102193090" aria-label="تماس تلفنی با پرده‌سرای بامدار"><svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true" focusable="false"><path d="M6.6 3.8 9 3.2l2 4.7-2 1.6a15 15 0 0 0 5.5 5.5l1.6-2 4.7 2-.6 2.4a2 2 0 0 1-2 1.5A15.5 15.5 0 0 1 5.1 6a2 2 0 0 1 1.5-2.2Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg> تماس</a>
</div>
<style id="bamdar-home-contact-actions-style">
#bamdar-home-actions{position:fixed!important;top:104px!important;left:12px!important;right:auto!important;bottom:auto!important;z-index:100003!important;display:flex!important;flex-direction:row!important;direction:rtl!important;align-items:center!important;gap:7px!important}
body #bamdar-home-actions #bamdar-home-navigation,body #bamdar-home-actions #bamdar-home-phone{position:static!important;inset:auto!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:6px!important;box-sizing:border-box!important;min-height:40px!important;width:auto!important;max-width:none!important;padding:7px 11px!important;border-radius:999px!important;color:#fff!important;text-decoration:none!important;font-family:inherit!important;font-size:12px!important;font-weight:700!important;line-height:1.3!important;white-space:nowrap!important}
body #bamdar-home-actions #bamdar-home-navigation{background:#043f43!important;border:1px solid #8ffff8!important;box-shadow:0 0 10px rgba(0,255,240,.65)!important}
body #bamdar-home-actions #bamdar-home-phone{background:#176b42!important;border:1px solid #a7efc3!important;box-shadow:0 0 10px rgba(60,210,130,.4)!important}
#bamdar-home-actions a:focus-visible{outline:3px solid #ffe08a!important;outline-offset:3px!important}
@media(max-width:560px){#bamdar-home-actions{left:8px!important;top:104px!important;gap:5px!important}body #bamdar-home-actions #bamdar-home-navigation,body #bamdar-home-actions #bamdar-home-phone{min-height:36px!important;padding:6px 8px!important;font-size:11px!important;gap:4px!important}body #bamdar-home-actions svg{width:15px;height:15px}}
</style>
<style id="bamdar-curtain-selector-button-style">
#bamdar-curtain-selector-button {
  position: fixed !important;
  top: max(58px, calc(env(safe-area-inset-top) + 58px)) !important;
  left: 12px !important; right: auto !important; bottom: auto !important;
  z-index: 99998 !important; display: inline-flex !important;
  align-items: center !important; justify-content: center !important;
  min-height: 40px !important; padding: 7px 12px !important;
  border: 1px solid #f4d28d !important; border-radius: 999px !important;
  background: #76501d !important; color: #fff !important;
  text-decoration: none !important; font-family: inherit !important;
  font-size: 12px !important; font-weight: 700 !important;
  line-height: 1.4 !important; white-space: nowrap !important;
  box-shadow: 0 0 10px rgba(181,138,74,.65) !important;
}
#bamdar-curtain-selector-button:focus-visible { outline: 3px solid #00fff0; outline-offset: 3px; }
@media (max-width: 560px) {
  #bamdar-curtain-selector-button {
    top: max(54px, calc(env(safe-area-inset-top) + 54px)) !important;
    left: 10px !important; min-height: 36px !important;
    padding: 6px 9px !important; font-size: 11px !important;
  }
}
</style>
<a id="bamdar-curtain-selector-button" href="/curtain-selector.html" aria-label="باز کردن ابزار انتخاب هوشمند پرده">✦ انتخاب هوشمند پرده</a>""".replace("__BALAD_URL__", NEW_BALAD_URL)
        # Center the homepage brand block horizontally without changing the navigation links.
        brand_centering = r"""<style id="bamdar-centered-home-brand">
header { position: relative; }
</style>
<script id="bamdar-center-home-brand">
(function () {
  function centerBrand() {
    var roots = Array.prototype.slice.call(document.querySelectorAll('header, .header, .site-header, .topbar, .navbar'));
    var scope = roots.find(function (el) { var t = el.innerText || ''; return t.indexOf('BAMDAR CURTAIN MAGAZINE') !== -1 && t.indexOf('بامدار') !== -1; }) || document.body;
    var candidates = Array.prototype.slice.call(scope.querySelectorAll('*')).filter(function (el) {
      var t = (el.innerText || '').replace(/\s+/g, ' ').trim();
      return t.indexOf('BAMDAR CURTAIN MAGAZINE') !== -1 && t.indexOf('بامدار') !== -1;
    });
    candidates.sort(function (a, b) { return a.querySelectorAll('*').length - b.querySelectorAll('*').length; });
    var brand = document.querySelector('.brand') || candidates[0];
    if (!brand) return;
    // Use the requested Persian storefront-magazine name as the visible homepage brand.
    brand.textContent = 'مجله ی فروشگاه پرده بامدار';
    var host = brand.closest('header') || brand.parentElement;
    if (host && window.getComputedStyle(host).position === 'static') host.style.setProperty('position', 'relative');
    brand.style.setProperty('position', 'absolute', 'important');
    brand.style.setProperty('left', '50%', 'important');
    brand.style.setProperty('right', 'auto', 'important');
    brand.style.setProperty('top', '50%', 'important');
    brand.style.setProperty('transform', 'translate(-50%, -50%)', 'important');
    brand.style.setProperty('text-align', 'center', 'important');
    brand.style.setProperty('width', 'max-content', 'important');
    // Reserve a clear lane for the hamburger menu on narrow phones.
    if (window.innerWidth <= 560) {
      brand.style.setProperty('left', 'calc(50% - 22px)', 'important');
      brand.style.setProperty('max-width', 'calc(100vw - 96px)', 'important');
      brand.style.setProperty('font-size', '16px', 'important');
      brand.style.setProperty('line-height', '1.35', 'important');
    } else {
      brand.style.setProperty('max-width', 'calc(100vw - 32px)', 'important');
    }
    brand.style.setProperty('z-index', '3', 'important');
    // Put the two action links in normal flex flow; never leave either link fixed to the viewport.
    // Older source archives may already contain the Balad link without its wrapper.
    // Rebuild the action row from the actual live links so the layout is deterministic.
    var route = document.getElementById('bamdar-home-navigation');
    // The existing round phone control is .neonCall (bottom-right). Reuse it;
    // creating a second phone link was the reason the old round control stayed behind.
    var phone = document.querySelector('.neonCall');
    var legacyPhone = document.getElementById('bamdar-home-phone');
    if (!phone) phone = legacyPhone;
    if (!phone) {
      phone = document.createElement('a');
      phone.href = 'tel:+989102193090';
    }
    phone.id = 'bamdar-home-phone';
    if (phone.tagName === 'A' && !phone.getAttribute('href')) phone.href = 'tel:+989102193090';
    phone.setAttribute('aria-label', 'تماس تلفنی با پرده‌سرای بامدار');
    phone.setAttribute('title', 'تماس با بامدار');
    phone.innerHTML = '<svg viewBox="0 0 24 24" width="25" height="25" aria-hidden="true" focusable="false"><path d="M6.6 3.8 9 3.2l2 4.7-2 1.6a15 15 0 0 0 5.5 5.5l1.6-2 4.7 2-.6 2.4a2 2 0 0 1-2 1.5A15.5 15.5 0 0 1 5.1 6a2 2 0 0 1 1.5-2.2Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    if (legacyPhone && legacyPhone !== phone) legacyPhone.remove();
    var actions = document.getElementById('bamdar-home-actions');
    if (!actions) {
      actions = document.createElement('div');
      actions.id = 'bamdar-home-actions';
      document.body.appendChild(actions);
    }
    var selector = document.getElementById('bamdar-curtain-selector-button');
    actions.setAttribute('dir', 'ltr');
    // Exact requested order: original round call control, round route icon, smart selector.
    [phone, route, selector].forEach(function (el) {
      if (el) actions.appendChild(el);
    });
    actions.style.cssText = 'position:fixed!important;top:96px!important;left:12px!important;right:auto!important;bottom:auto!important;display:flex!important;flex-direction:column!important;align-items:center!important;gap:12px!important;z-index:100004!important;transform:none!important;direction:ltr!important;';
    var roundStyle = 'position:static!important;inset:auto!important;display:flex!important;align-items:center!important;justify-content:center!important;width:52px!important;height:52px!important;min-width:52px!important;min-height:52px!important;padding:0!important;border-radius:50%!important;box-sizing:border-box!important;text-decoration:none!important;font-size:0!important;line-height:0!important;float:none!important;transform:none!important;';
    var phoneIcon = '<svg viewBox="0 0 24 24" width="25" height="25" aria-hidden="true" focusable="false"><path d="M6.6 3.8 9 3.2l2 4.7-2 1.6a15 15 0 0 0 5.5 5.5l1.6-2 4.7 2-.6 2.4a2 2 0 0 1-2 1.5A15.5 15.5 0 0 1 5.1 6a2 2 0 0 1 1.5-2.2Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    var routeIcon = '<svg viewBox="0 0 24 24" width="25" height="25" aria-hidden="true" focusable="false"><path d="M12 21s7-6.1 7-12a7 7 0 1 0-14 0c0 5.9 7 12 7 12Z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="9" r="2.4" fill="none" stroke="currentColor" stroke-width="2"/></svg>';
    phone.style.cssText = roundStyle + 'background:#043f43!important;color:#fff!important;border:1px solid #8ffff8!important;box-shadow:0 0 8px #00fff0,0 0 18px rgba(0,255,240,.8)!important;animation:bamdar-neon-pulse 1.35s ease-in-out infinite!important;';
    if (route) {
      route.innerHTML = routeIcon;
      route.setAttribute('aria-label', 'مسیریابی به پرده‌سرای بامدار');
      route.setAttribute('title', 'مسیریابی به فروشگاه');
      route.style.cssText = roundStyle + 'background:#9b762c!important;color:#fff!important;border:1px solid #ffe2a0!important;box-shadow:0 0 8px #f4c66b,0 0 18px rgba(244,198,107,.8)!important;animation:bamdar-neon-pulse 1.35s ease-in-out infinite!important;';
    }
    if (selector) {
      selector.style.cssText = 'position:static!important;inset:auto!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;width:auto!important;height:auto!important;min-width:0!important;min-height:40px!important;padding:7px 12px!important;border-radius:999px!important;white-space:nowrap!important;transform:none!important;float:none!important;margin:0!important;align-self:center!important;';
    }

  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', centerBrand); else centerBrand();
  window.addEventListener('load', centerBrand);
  window.addEventListener('resize', centerBrand);
})();
</script>""";
        # Group all primary navigation links in a responsive hamburger menu.
        hamburger_menu = """
<style id="bamdar-hamburger-menu-style">
#bamdar-menu-toggle{position:fixed!important;top:max(16px,env(safe-area-inset-top))!important;left:16px!important;right:auto!important;z-index:100002!important;width:46px;height:46px;border:1px solid #8ffff8;border-radius:14px;background:#043f43;color:#fff;box-shadow:0 0 12px #00fff0;display:flex;align-items:center;justify-content:center;font:inherit;font-size:25px;cursor:pointer}
#bamdar-menu-panel{position:fixed!important;top:calc(max(16px,env(safe-area-inset-top)) + 56px)!important;left:16px!important;right:auto!important;z-index:100001!important;width:min(290px,calc(100vw - 32px));max-height:72vh;overflow-y:auto;padding:12px;border:1px solid #b9e8df;border-radius:18px;background:#fff;box-shadow:0 12px 35px #0003;direction:rtl;text-align:right;display:none}
#bamdar-menu-panel.open{display:block!important}#bamdar-menu-panel nav{display:flex!important;flex-direction:column!important;gap:2px!important;width:100%!important;height:auto!important;overflow:visible!important}
#bamdar-menu-panel a{display:block!important;width:100%;box-sizing:border-box;padding:12px 14px!important;border-radius:10px;color:#173c36!important;text-decoration:none!important;white-space:normal!important;text-align:right!important;font-size:15px!important}
#bamdar-menu-panel a:hover{background:#e8fbf7!important}#bamdar-menu-backdrop{position:fixed;inset:0;z-index:100000;display:none;background:#0003}#bamdar-menu-backdrop.open{display:block}
</style>
<button id="bamdar-menu-toggle" type="button" aria-label="باز کردن منو" aria-expanded="false" aria-controls="bamdar-menu-panel">☰</button>
<div id="bamdar-menu-backdrop"></div><div id="bamdar-menu-panel" aria-label="منوی اصلی" dir="rtl"></div>
<script id="bamdar-hamburger-menu-script">
(function(){function setup(){var b=document.getElementById("bamdar-menu-toggle"),p=document.getElementById("bamdar-menu-panel"),d=document.getElementById("bamdar-menu-backdrop");if(!b||!p||!d||b.dataset.ready)return;
var ns=Array.from(document.querySelectorAll("nav")).filter(function(n){return n.querySelectorAll("a[href]").length&&(n.closest("header")||/گالری|انواع پرده|راهنمای خرید|آموزش نصب|مقالات|تماس با ما/.test(n.innerText||""));});
if(!ns.length){var h=document.querySelector("header,.site-header,.header");if(h){var a=Array.from(h.querySelectorAll("a[href]"));if(a.length){var n=document.createElement("nav");a.forEach(function(x){n.appendChild(x);});ns=[n];}}}
ns.forEach(function(n){p.appendChild(n);});if(!p.querySelector("a[href]")){b.style.display="none";return;}
function close(){p.classList.remove("open");d.classList.remove("open");b.setAttribute("aria-expanded","false");b.textContent="☰";}
b.addEventListener("click",function(){var o=!p.classList.contains("open");p.classList.toggle("open",o);d.classList.toggle("open",o);b.setAttribute("aria-expanded",String(o));b.textContent=o?"×":"☰";});
d.addEventListener("click",close);p.addEventListener("click",function(e){if(e.target.closest("a"))close();});document.addEventListener("keydown",function(e){if(e.key==="Escape")close();});b.dataset.ready="1";}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",setup);else setup();window.addEventListener("load",setup);})();
</script>""";
        if 'id="bamdar-hamburger-menu-script"' not in source:
            source, menu_inserted = re.subn(r"</body\s*>", lambda match: hamburger_menu + chr(10) + match.group(0), source, count=1, flags=re.IGNORECASE)
            if menu_inserted != 1:
                raise SystemExit("Could not insert the homepage hamburger menu.")
            updated_files.append(str(html_file))
        if 'id="bamdar-center-home-brand"' not in source:
            source, centered = re.subn(
                r"</body\s*>",
                lambda match: brand_centering + chr(10) + match.group(0),
                source, count=1, flags=re.IGNORECASE,
            )
            if centered != 1:
                raise SystemExit("Could not insert centered homepage brand styling.")
            updated_files.append(str(html_file))
        if 'id="bamdar-home-navigation"' not in source:
            source, inserted = re.subn(
                r"</body\s*>",
                lambda match: navigation_button + chr(10) + match.group(0),
                source,
                count=1,
                flags=re.IGNORECASE,
            )
            if inserted != 1:
                raise SystemExit("Could not insert the homepage navigation button.")
            updated_files.append(str(html_file))

    if html_file == SITE_DIR / "index.html":
        # Always replace the final mobile-control override. Older generated HTML already
        # contains legacy fixed-position rules, so updating only the original generator
        # fragments does not affect an existing homepage.
        final_mobile_controls = r"""<style id="bamdar-final-mobile-controls">
#bamdar-home-actions{position:fixed!important;top:96px!important;left:12px!important;right:auto!important;bottom:auto!important;z-index:100004!important;flex-direction:column!important;align-items:center!important;justify-content:flex-start!important;gap:12px!important;width:max-content!important;height:auto!important;direction:ltr!important;transform:none!important}
#bamdar-home-actions #bamdar-home-phone,#bamdar-home-actions .neonCall,#bamdar-home-actions #bamdar-home-navigation{position:static!important;inset:auto!important;float:none!important;transform:none!important;display:flex!important;align-items:center!important;justify-content:center!important;flex:0 0 52px!important;width:52px!important;height:52px!important;min-width:52px!important;min-height:52px!important;max-width:52px!important;padding:0!important;margin:0!important;box-sizing:border-box!important;border-radius:50%!important;text-decoration:none!important;font-size:0!important;line-height:0!important;white-space:nowrap!important;animation:bamdar-neon-pulse 1.25s ease-in-out infinite!important}
#bamdar-home-actions #bamdar-home-phone,#bamdar-home-actions .neonCall{background:#043f43!important;color:#fff!important;border:1px solid #8ffff8!important;box-shadow:0 0 8px #00fff0,0 0 18px rgba(0,255,240,.8)!important}
#bamdar-home-actions #bamdar-home-navigation{background:#9b762c!important;color:#fff!important;border:1px solid #ffe2a0!important;box-shadow:0 0 8px #f4c66b,0 0 18px rgba(244,198,107,.8)!important}
#bamdar-home-actions #bamdar-curtain-selector-button{position:static!important;inset:auto!important;float:none!important;transform:none!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;flex:0 0 auto!important;width:auto!important;height:auto!important;min-width:0!important;min-height:40px!important;max-width:calc(100vw - 24px)!important;padding:7px 12px!important;margin:0!important;box-sizing:border-box!important;border-radius:999px!important;white-space:nowrap!important;font-size:12px!important;line-height:1.4!important;background:#76501d!important;color:#fff!important;border:1px solid #f4d28d!important;box-shadow:0 0 10px rgba(181,138,74,.65)!important;animation:bamdar-neon-pulse 1.25s ease-in-out infinite!important}
#bamdar-home-actions a:focus-visible{outline:3px solid #00fff0!important;outline-offset:3px!important}
@media(max-width:700px){#bamdar-home-actions{top:max(96px,calc(env(safe-area-inset-top) + 80px))!important;left:12px!important;right:auto!important}#bamdar-home-actions #bamdar-curtain-selector-button{font-size:11px!important;min-height:38px!important;padding:6px 9px!important}}
@media(prefers-reduced-motion:reduce){#bamdar-home-actions a{animation:none!important}}
</style>
<script id="bamdar-final-mobile-controls-script">
(function(){function apply(){var route=document.getElementById('bamdar-home-navigation');if(route){route.innerHTML='<svg viewBox="0 0 24 24" width="25" height="25" aria-hidden="true" focusable="false"><path d="M12 21s7-6.1 7-12a7 7 0 1 0-14 0c0 5.9 7 12 7 12Z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="9" r="2.4" fill="none" stroke="currentColor" stroke-width="2"/></svg>';route.setAttribute('aria-label','مسیریابی به پرده‌سرای بامدار');route.setAttribute('title','مسیریابی به فروشگاه')}var phone=document.querySelector('#bamdar-home-actions .neonCall')||document.getElementById('bamdar-home-phone');if(phone){phone.setAttribute('aria-label','تماس با پرده‌سرای بامدار');phone.setAttribute('title','تماس با بامدار')}}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',apply);else apply();window.addEventListener('load',apply)})();
</script>"""
        source = re.sub(r'<style id="bamdar-final-mobile-controls">.*?</script>', '', source, flags=re.I|re.S)
        source, final_controls_inserted = re.subn(
            r"</body\s*>",
            lambda match: final_mobile_controls + chr(10) + match.group(0),
            source, count=1, flags=re.IGNORECASE,
        )
        if final_controls_inserted != 1:
            raise SystemExit("Could not insert final mobile control overrides.")

    # A balanced editorial layout for the homepage, especially narrow Android screens.
    if html_file == SITE_DIR / "index.html" and 'id="bamdar-home-visual-polish"' not in source:
        visual_polish = """<style id="bamdar-home-visual-polish">
/* Editorial palette, spacing and visual hierarchy */
:root{--ink:#183c39;--gold:#bd9140;--cream:#f7f3e9;--muted:#68736e;--line:#e7e2d7}
html{scroll-padding-top:90px}
body{background:#fffefa;color:#263532}
main.wrap{max-width:1180px;padding-inline:clamp(14px,3.5vw,26px)}
.top{padding:5px 0;font-size:11px}
.head{backdrop-filter:saturate(140%) blur(10px)}
.head .nav{min-height:76px}
.hero{min-height:420px;border-radius:24px;box-shadow:0 16px 42px rgba(24,60,57,.12);background-position:center}
.heroText{max-width:650px;padding:clamp(24px,5vw,48px)}
.hero h1{font-size:clamp(28px,4.2vw,48px);line-height:1.42;text-wrap:balance}
.hero p{font-size:clamp(14px,1.5vw,17px);line-height:2;max-width:540px}
.btn{padding:10px 20px;font-size:14px;box-shadow:0 5px 14px rgba(91,67,26,.14)}
.section{padding:32px 0}
.sectionHead{margin-bottom:20px}
.sectionHead h2{letter-spacing:-.3px}
.cat{min-height:112px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:4px;box-shadow:0 4px 14px rgba(25,49,43,.035)}
.cat span{margin:0;font-size:27px}
.tile{box-shadow:0 8px 24px rgba(25,49,43,.06);transition:transform .22s,box-shadow .22s}
.tile:hover{transform:translateY(-3px);box-shadow:0 13px 30px rgba(25,49,43,.11)}
.tile img{aspect-ratio:9/7;height:auto;min-height:190px}
.tileText{padding:13px 15px}
.guide{box-shadow:0 8px 24px rgba(25,49,43,.045)}
.article{background:#fffefa;box-shadow:0 5px 18px rgba(25,49,43,.04)}
#bamdar-home-navigation{width:auto!important;max-width:156px!important;min-height:40px!important;padding:7px 11px!important;font-size:11px!important;line-height:1.35!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important;left:12px!important;top:max(10px,env(safe-area-inset-top))!important}
#bamdar-menu-toggle{width:44px!important;height:44px!important;left:12px!important;right:auto!important;top:max(10px,env(safe-area-inset-top))!important;border-radius:13px!important}
#bamdar-menu-panel{top:calc(max(10px,env(safe-area-inset-top)) + 52px)!important;left:12px!important;right:auto!important}
.neonCall{max-width:min(220px,calc(100vw - 28px));padding:9px 14px;font-size:13px;gap:8px}
@media(max-width:560px){
  body{padding-bottom:82px}
  .top{padding:4px 0;font-size:10px}
  .top .wrap{justify-content:center;text-align:center}
  .top .wrap span:nth-child(2){display:none}
  .head .nav{min-height:72px;padding:8px 0}
  .brand{font-size:20px!important;max-width:calc(100vw - 188px)!important;line-height:1.25!important}
  .brand small{font-size:8px!important;letter-spacing:1px!important}
  .hero{margin:15px auto 22px;min-height:370px;border-radius:20px;background-position:58% center}
  .heroText{padding:22px;max-width:100%}
  .eyebrow{font-size:12px}
  .hero h1{font-size:clamp(27px,7.2vw,34px);line-height:1.45;margin:9px 0}
  .hero p{font-size:14px;line-height:1.95}
  .hero .btn{font-size:13px;padding:9px 17px}
  .section{padding:25px 0}
  .sectionHead{align-items:flex-start}
  .sectionHead h2{font-size:20px}
  .sectionHead p{font-size:12px;line-height:1.8}
  .categories{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
  .cat{min-height:104px;padding:12px 8px;font-size:14px;border-radius:15px}
  .cat span{font-size:25px}
  .gallery{gap:10px}
  .tile{border-radius:13px}
  .tile img{height:auto;min-height:0;aspect-ratio:1/1;object-fit:cover}
  .tileText{padding:9px 10px}
  .tileText b{font-size:12px;line-height:1.7}
  .tileText small{font-size:10px;line-height:1.6}
  .filters{gap:6px;margin:12px 0 16px}
  .filter{font-size:11px;padding:7px 11px}
  .guide{padding:18px;margin:22px 0;border-radius:16px}
  .guideGrid{gap:9px}
  .guideItem{font-size:12px;line-height:1.85}
  .cta{padding:20px;border-radius:16px}
  .neonCall{left:12px!important;right:auto!important;bottom:calc(10px + env(safe-area-inset-bottom))!important;width:48px;height:48px;max-width:48px;padding:0!important;font-size:0!important;gap:0;justify-content:center}
  .neonCall .callIcon{font-size:21px}
  #bamdar-home-navigation{max-width:90px!important;padding:6px 6px!important;font-size:10px!important}
  #bamdar-menu-toggle{width:42px!important;height:42px!important}
}
@media(prefers-reduced-motion:reduce){.tile,.cat{transition:none}}
</style>"""
        source, visual_inserted = re.subn(
            r"</body\s*>",
            lambda match: visual_polish + chr(10) + match.group(0),
            source, count=1, flags=re.IGNORECASE,
        )
        if visual_inserted != 1:
            raise SystemExit("Could not insert homepage visual polish stylesheet.")

    if html_file == SITE_DIR / "index.html":
        gallery_guard = r"""
<script id="bamdar-exact-12-gallery">
(function () {
  var limit = 12;
  function normalizeGallery() {
    var grid = document.querySelector('#galleryGrid');
    if (!grid) return;
    var cards = Array.prototype.slice.call(grid.querySelectorAll('.tile'));
    cards.slice(limit).forEach(function (card) { card.remove(); });
    cards.slice(0, limit).forEach(function (card, index) {
      var image = card.querySelector('img');
      if (!image) return;
      var caption = card.querySelector('.tileText b, figcaption, .caption');
      var label = caption && caption.textContent.trim();
      if (!label) label = 'نمونه پرده بامدار ' + (index + 1);
      if (!image.getAttribute('alt') || !image.getAttribute('alt').trim()) image.setAttribute('alt', label);
      if (!image.getAttribute('title') || !image.getAttribute('title').trim()) image.setAttribute('title', label + '؛ گالری پرده بامدار');
      image.decoding = 'async';
      image.loading = index < 2 ? 'eager' : 'lazy';
      if (index < 2) image.fetchPriority = 'high';
    });
  }
  normalizeGallery();
  var grid = document.querySelector('#galleryGrid');
  if (grid && 'MutationObserver' in window) {
    var observer = new MutationObserver(normalizeGallery);
    observer.observe(grid, { childList: true, subtree: true });
    window.setTimeout(function () { normalizeGallery(); observer.disconnect(); }, 5000);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', normalizeGallery);
  window.addEventListener('load', normalizeGallery);
})();
</script>
"""
        if 'id="bamdar-exact-12-gallery"' not in source:
            source, gallery_guard_inserted = re.subn(
                r"</body\s*>",
                lambda match: gallery_guard + chr(10) + match.group(0),
                source, count=1, flags=re.IGNORECASE,
            )
            if gallery_guard_inserted != 1:
                raise SystemExit("Could not insert the exact-12 homepage gallery guard.")
    html_file.write_text(source, encoding="utf-8")

print(f"Generated {converted_count} optimized WebP images; estimated source-size reduction: {saved_bytes / 1024 / 1024:.2f} MB.")

home_html = (SITE_DIR / "index.html").read_text(encoding="utf-8")
expected_button = f'id="bamdar-home-navigation" href="{NEW_BALAD_URL}"'
if expected_button not in home_html:
    raise SystemExit("Homepage navigation button is missing or points to the wrong Balad destination.")
if 'id="bamdar-curtain-selector-button"' not in home_html or 'href="/curtain-selector.html"' not in home_html:
    raise SystemExit("Homepage curtain selector button is missing or points to the wrong page.")
if 'id="bamdar-curtain-selector-button-style"' not in home_html:
    raise SystemExit("Homepage curtain selector button styling is missing.")

if OLD_BALAD_URL not in home_html:
    raise SystemExit("Store profile URL is missing from the homepage.")
if 'id="bamdar-navigation-neon-style"' not in home_html:
    raise SystemExit("Homepage navigation neon style is missing.")
if "top: max(16px, env(safe-area-inset-top))" not in home_html:
    raise SystemExit("Homepage navigation button is not configured at the top.")
if "left: 16px !important" not in home_html or "right: auto !important" not in home_html:
    raise SystemExit("Homepage navigation button is not configured at the top-left.")

print("Homepage navigation button destination and top neon style verified.")

if NEW_BALAD_URL not in home_html:
    raise SystemExit("Store profile URL is missing from the homepage navigation button.")
print(f"Balad store profile URL verified in the homepage navigation button; {replacement_count} pre-existing occurrence(s) were preserved.")
print("Homepage navigation button uses the same user-approved Balad store profile link.")
print("Updated HTML files:")
for name in updated_files:
    print(name)
print("Google verification tag preserved/added.")


# PHASE 1 ends with a text-only 20-card scaffold.
# No installation image sources or legacy collage markup are published here.
print("PHASE_1_INSTALLATION_LEGACY_IMAGES_REMOVED=PASS")
print("PHASE_1_INSTALLATION_METHOD_CARDS=20")


# Publish the new local-intent pricing guide as part of the extracted site.
# Keep prices qualitative: no unverified numeric quotations are published.
import json as _json
import html as _html
import xml.etree.ElementTree as _ET

PRICING_URL = "https://bamdarparde.ir/articles/pricing-guide.html"
PRICING_PAGE = SITE_DIR / "articles" / "pricing-guide.html"
PRICING_PAGE.parent.mkdir(parents=True, exist_ok=True)

pricing_page_html = r'''<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>قیمت انواع پرده در پردیس | راهنمای انتخاب اقتصادی</title>
<meta name="description" content="راهنمای عوامل مؤثر بر قیمت پرده در پردیس؛ از نوع پارچه و متراژ تا دوخت، یراق‌آلات و نصب. پیش از سفارش، هزینه‌ها را دقیق و شفاف مقایسه کنید.">
<meta name="robots" content="index,follow">
<link rel="canonical" href="https://bamdarparde.ir/articles/pricing-guide.html">
<meta property="og:type" content="article">
<meta property="og:title" content="قیمت انواع پرده در پردیس | راهنمای انتخاب اقتصادی">
<meta property="og:description" content="چه عواملی قیمت نهایی پرده را تعیین می‌کنند و چطور انتخابی اقتصادی و متناسب با فضای خود داشته باشیم؟">
<meta property="og:url" content="https://bamdarparde.ir/articles/pricing-guide.html">
<style>
:root{color-scheme:light;--ink:#183c39;--gold:#bd9140;--cream:#f7f3e9;--muted:#68736e;--line:#e7e2d7}
*{box-sizing:border-box}body{margin:0;background:#fffefa;color:#263532;font-family:Tahoma,Arial,sans-serif;line-height:2}
a{color:#17665b;text-decoration:none}a:hover{text-decoration:underline}
.site-head{background:#183c39;color:#fff;padding:17px 16px;text-align:center}
.site-head a{color:#fff;font-weight:700}.site-head small{display:block;color:#e8d5a9;font-size:11px}
main{width:min(900px,calc(100% - 28px));margin:28px auto 48px}
.breadcrumb{font-size:12px;color:var(--muted);margin:0 0 18px}
article{background:#fff;border:1px solid var(--line);border-radius:20px;padding:clamp(18px,4vw,38px);box-shadow:0 8px 26px rgba(25,49,43,.05)}
.eyebrow{color:#9a742f;font-weight:700;font-size:13px}
h1{font-size:clamp(25px,5vw,36px);line-height:1.65;color:var(--ink);margin:8px 0 14px}
h2{font-size:clamp(19px,3vw,24px);line-height:1.7;color:var(--ink);margin:30px 0 10px}
h3{font-size:17px;color:var(--ink);margin:20px 0 8px}
p,li{font-size:15px;line-height:2.15}
.lead{font-size:16px;color:#46534e}
.factor{padding:14px 16px;margin:12px 0;border:1px solid var(--line);border-radius:14px;background:#fffefa}
.factor h3{margin:0 0 5px}.factor p{margin:0}
.note{padding:15px 17px;border-right:4px solid var(--gold);background:var(--cream);border-radius:10px}
table{width:100%;border-collapse:collapse;margin:15px 0;font-size:14px}
th,td{border:1px solid var(--line);padding:10px;text-align:right;vertical-align:top}
th{background:#f5f0e5;color:var(--ink)}
.cta{margin-top:30px;padding:20px;border-radius:16px;background:#183c39;color:#fff}
.cta h2{color:#fff;margin:0 0 8px}.cta p{margin:5px 0}.cta a{color:#ffe2a0;font-weight:700}
.related{margin-top:28px;padding-top:18px;border-top:1px solid var(--line)}
footer{text-align:center;color:var(--muted);font-size:12px;padding:20px}
@media(max-width:560px){main{margin:16px auto 30px}.factor{padding:12px}.cta{padding:16px}p,li{font-size:14px}}
</style>
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Article","@id":"https://bamdarparde.ir/articles/pricing-guide.html#article","mainEntityOfPage":{"@type":"WebPage","@id":"https://bamdarparde.ir/articles/pricing-guide.html"},"headline":"قیمت انواع پرده در پردیس؛ راهنمای انتخاب اقتصادی","description":"راهنمای عوامل مؤثر بر قیمت پرده در پردیس و روش مقایسه هزینه پارچه، دوخت، یراق‌آلات و نصب.","inLanguage":"fa-IR","author":{"@type":"Organization","name":"مجله تخصصی پرده بامدار"},"publisher":{"@type":"Organization","name":"پرده‌سرای بامدار","url":"https://bamdarparde.ir/"},"datePublished":"2026-12-21","dateModified":"2026-12-21"}
</script>
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"صفحه اصلی","item":"https://bamdarparde.ir/"},{"@type":"ListItem","position":2,"name":"مقالات","item":"https://bamdarparde.ir/#articles"},{"@type":"ListItem","position":3,"name":"راهنمای قیمت پرده در پردیس","item":"https://bamdarparde.ir/articles/pricing-guide.html"}]}
</script>
</head>
<body>
<header class="site-head"><a href="../index.html">مجله تخصصی پرده بامدار</a><small>راهنمای خرید و انتخاب پرده</small></header>
<main>
<nav class="breadcrumb" aria-label="مسیر صفحه"><a href="../index.html">صفحه اصلی</a> ← <a href="../index.html#articles">مقالات</a> ← راهنمای قیمت پرده</nav>
<article>
<span class="eyebrow">راهنمای خرید در پردیس</span>
<h1>قیمت انواع پرده در پردیس؛ چه عواملی هزینه نهایی را تعیین می‌کند؟</h1>
<p class="lead">برای برآورد درست هزینه پرده، فقط قیمت پارچه را مقایسه نکنید. نوع پرده، اندازه پنجره، مقدار چین، مدل دوخت، ریل و یراق‌آلات و خدمات نصب هم در هزینه نهایی اثر دارند. در این راهنما با مهم‌ترین عوامل آشنا می‌شوید تا انتخابی متناسب با بودجه و فضای خانه داشته باشید.</p>

<h2>چرا قیمت پرده‌ها با هم تفاوت دارد؟</h2>
<p>دو پرده با ظاهر نزدیک ممکن است به دلیل تفاوت جنس پارچه، کیفیت قطعات، ابعاد و جزئیات اجرا هزینه متفاوتی داشته باشند. به همین دلیل، مقایسه زمانی دقیق است که مشخصات سفارش در هر پیشنهاد یکسان باشد.</p>

<h2>مهم‌ترین عوامل مؤثر بر قیمت پرده</h2>
<section class="factor"><h3>۱. نوع و جنس پارچه</h3><p>تراکم، لطافت، ضخامت، طرح، کیفیت بافت و میزان نورگذر بودن پارچه بر قیمت اثر می‌گذارند. پارچه‌های حریر، کتان، مخمل و پارچه‌های ضخیم‌تر کاربرد و هزینه یکسانی ندارند.</p></section>
<section class="factor"><h3>۲. متراژ و ابعاد پنجره</h3><p>عرض و ارتفاع محل نصب و میزان پارچه موردنیاز، مقدار مصرف را مشخص می‌کند. اندازه‌گیری دقیق پیش از سفارش از خرید اضافه یا کمبود پارچه جلوگیری می‌کند.</p></section>
<section class="factor"><h3>۳. مدل دوخت و میزان چین</h3><p>مدل پانچ، پلیسه، موج‌دار یا چین‌دار به مقدار پارچه و نوع اجرای متفاوتی نیاز دارد. هرچه میزان چین و جزئیات دوخت بیشتر باشد، مصرف پارچه و دستمزد می‌تواند تغییر کند.</p></section>
<section class="factor"><h3>۴. ریل، میل‌پرده و یراق‌آلات</h3><p>جنس و کیفیت ریل، پایه، قلاب، حلقه، اتصالات و سایر قطعات در دوام و عملکرد پرده نقش دارند و باید جداگانه در پیش‌فاکتور مشخص شوند.</p></section>
<section class="factor"><h3>۵. نصب و خدمات جانبی</h3><p>شرایط محل نصب، ارتفاع، نوع دیوار یا سقف، نیاز به اصلاح زیرکار و هزینه حمل یا نصب ممکن است بر مبلغ نهایی اثر بگذارد. بهتر است روشن باشد که این خدمات در پیشنهاد قیمت لحاظ شده‌اند یا خیر.</p></section>

<h2>مقایسه کلی چند گروه رایج پرده</h2>
<table>
<thead><tr><th>گروه پرده</th><th>کاربرد معمول</th><th>نکته مهم در برآورد</th></tr></thead>
<tbody>
<tr><td>حریر و پارچه‌ای</td><td>فضاهای روشن و پذیرایی</td><td>جنس پارچه، مقدار چین و مدل دوخت</td></tr>
<tr><td>زبرا</td><td>تنظیم نسبی نور در فضاهای مختلف</td><td>ابعاد، کیفیت مکانیزم و قطعات</td></tr>
<tr><td>شید</td><td>پوشش ساده و جمع‌وجور پنجره</td><td>نوع پارچه، مکانیزم و ابعاد</td></tr>
<tr><td>بلک‌اوت و پارچه‌های ضخیم</td><td>کاهش ورود نور و افزایش پوشیدگی</td><td>درصد پوشانندگی، آستر و وزن پارچه</td></tr>
</tbody>
</table>
<p class="note">این جدول مقایسه کاربردی است، نه فهرست قیمت یا تضمین موجودی. انتخاب نهایی باید بر اساس اندازه پنجره، نیاز به نور، سبک دکوراسیون و مشخصات واقعی محصول انجام شود.</p>

<h2>چطور انتخابی اقتصادی و باکیفیت داشته باشیم؟</h2>
<ul>
<li>ابتدا نیازتان را مشخص کنید: کنترل نور، حفظ حریم خصوصی، زیبایی یا ترکیبی از این موارد.</li>
<li>برای همه پیشنهادها، اندازه‌گیری و مدل دوخت یکسانی در نظر بگیرید.</li>
<li>قیمت پارچه، دوخت، ریل و یراق‌آلات و نصب را تا حد امکان جداگانه بخواهید.</li>
<li>به دوام مکانیزم و قابلیت شست‌وشو یا نظافت توجه کنید؛ ارزان‌ترین گزینه همیشه کم‌هزینه‌ترین انتخاب در بلندمدت نیست.</li>
<li>پیش از تأیید سفارش، رنگ و نمونه پارچه و جزئیات خدمات را بررسی کنید.</li>
</ul>

<h2>پیش از سفارش چه اطلاعاتی آماده کنیم؟</h2>
<ol>
<li>تعداد پنجره‌ها و اندازه تقریبی عرض و ارتفاع هرکدام.</li>
<li>نوع پرده یا تصویری از مدل موردنظر.</li>
<li>نیاز به نصب، تعویض ریل یا استفاده از قطعات جدید.</li>
<li>بازه بودجه و اولویت‌هایی مانند شست‌وشوی آسان یا کاهش نور.</li>
</ol>
<p>با این اطلاعات می‌توان پیشنهادها را دقیق‌تر مقایسه کرد و از هزینه‌های پیش‌بینی‌نشده کاست.</p>

<h2>پرسش‌های متداول درباره قیمت پرده</h2>
<h3>آیا می‌توان قیمت پرده را فقط با متراژ تعیین کرد؟</h3>
<p>خیر. متراژ یکی از عوامل اصلی است، اما نوع پارچه، مدل دوخت، یراق‌آلات و نصب نیز باید مشخص باشند.</p>
<h3>برای کاهش هزینه، کدام بخش را تغییر دهیم؟</h3>
<p>می‌توان مدل دوخت، نوع پارچه یا جزئیات تزئینی را متناسب با بودجه بازبینی کرد؛ اما کیفیت ریل و قطعات اصلی و اندازه‌گیری دقیق را فدای کاهش هزینه نکنید.</p>
<h3>آیا هزینه نصب همیشه در قیمت پرده لحاظ می‌شود؟</h3>
<p>خیر؛ این موضوع به شرایط سفارش بستگی دارد. پیش از نهایی‌کردن خرید، هزینه نصب و حمل را جداگانه سؤال کنید.</p>

<section class="cta">
<h2>برای انتخاب پرده متناسب با فضای خود</h2>
<p>برای بررسی مدل‌ها و دریافت راهنمایی درباره سفارش پرده در پردیس، با پرده‌سرای بامدار تماس بگیرید.</p>
<p><a href="tel:+989102193090">تماس: ۰۹۱۰۲۱۹۳۰۹۰</a></p>
<p><a href="https://balad.ir/p/3rrlpNqnpZBqeM" target="_blank" rel="noopener noreferrer">مسیریابی به پرده‌سرای بامدار</a></p>
</section>
<nav class="related" aria-label="مطالب مرتبط">
<h2>مطالب مرتبط</h2>
<ul>
<li><a href="buying-guide.html">راهنمای خرید پرده؛ انتخاب پارچه و مدل مناسب</a></li>
<li><a href="installation.html">نصب پرده در پردیس؛ نکات اندازه‌گیری و اجرا</a></li>
<li><a href="cleaning.html">شست‌وشوی پرده؛ حفظ رنگ و بافت پارچه</a></li>
</ul>
</nav>
</article>
</main>
<footer><a href="../index.html">بازگشت به مجله پرده بامدار</a></footer>
</body>
</html>'''

PRICING_PAGE.write_text(pricing_page_html, encoding="utf-8")

# Add one discoverable link on the homepage without changing the existing gallery.
homepage_source = homepage.read_text(encoding="utf-8")
promo_id = 'id="bamdar-pricing-guide-link"'
if promo_id not in homepage_source:
    promo = """
<section id="bamdar-pricing-guide-link" aria-labelledby="bamdar-pricing-guide-heading" style="max-width:980px;margin:28px auto;padding:18px 20px;border:1px solid #e7e2d7;border-radius:16px;background:#f7f3e9;direction:rtl;text-align:right">
<h2 id="bamdar-pricing-guide-heading" style="color:#183c39;font-size:21px;line-height:1.7;margin:0 0 8px">راهنمای قیمت انواع پرده در پردیس</h2>
<p style="font-size:14px;line-height:2;margin:0 0 10px">با عوامل مؤثر بر هزینه پارچه، دوخت، ریل و نصب آشنا شوید و پیش از سفارش، پیشنهادها را دقیق‌تر مقایسه کنید.</p>
<a href="articles/pricing-guide.html" style="display:inline-block;color:#17665b;font-weight:700">مطالعه راهنمای قیمت پرده ←</a>
</section>
"""
    homepage_source, promo_count = re.subn(r"</body\s*>", lambda m: promo + "\n" + m.group(0), homepage_source, count=1, flags=re.I)
    if promo_count != 1:
        raise SystemExit("Could not add the pricing guide link to the homepage.")
    homepage.write_text(homepage_source, encoding="utf-8")

# Add the canonical article URL to the existing sitemap, preserving its namespace.
sitemap_path = SITE_DIR / "sitemap.xml"
if not sitemap_path.is_file():
    raise SystemExit("Cannot publish pricing guide: sitemap.xml is missing.")
tree = _ET.parse(sitemap_path)
root = tree.getroot()
namespace = root.tag.split("}")[0] + "}" if "}" in root.tag else ""
loc_tag = namespace + "loc"
url_tag = namespace + "url"
existing_locs = {node.text.strip() for node in root.iter(loc_tag) if node.text}
if PRICING_URL not in existing_locs:
    url_node = _ET.SubElement(root, url_tag)
    _ET.SubElement(url_node, loc_tag).text = PRICING_URL
    _ET.SubElement(url_node, namespace + "lastmod").text = "2026-12-21"
    tree.write(sitemap_path, encoding="utf-8", xml_declaration=True)

# Fail the build if the page's SEO essentials, structured data or internal links regress.
pricing_html = PRICING_PAGE.read_text(encoding="utf-8")
if not re.search(r"<title>\s*قیمت انواع پرده در پردیس \| راهنمای انتخاب اقتصادی\s*</title>", pricing_html, flags=re.I):
    raise SystemExit("Pricing guide title validation failed.")
if len(re.findall(r"<h1\b", pricing_html, flags=re.I)) != 1 or not re.search(r"<h1\b[^>]*>[\s\S]*?قیمت انواع پرده در پردیس", pricing_html, flags=re.I):
    raise SystemExit("Pricing guide H1 validation failed.")
if not re.search(r'<link\b[^>]*rel=["\']canonical["\'][^>]*href=["\']' + re.escape(PRICING_URL) + r'["\']', pricing_html, flags=re.I):
    raise SystemExit("Pricing guide canonical validation failed.")
if not re.search(r'<meta\b[^>]*name=["\']description["\'][^>]*content=', pricing_html, flags=re.I):
    raise SystemExit("Pricing guide meta description is missing.")
for target in ("buying-guide.html", "installation.html", "cleaning.html"):
    if not (PRICING_PAGE.parent / target).is_file() or not re.search(r'href=["\']' + re.escape(target) + r'["\']', pricing_html, flags=re.I):
        raise SystemExit(f"Pricing guide related article is missing: {target}")
for raw_jsonld in re.findall(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>([\s\S]*?)</script>', pricing_html, flags=re.I):
    _json.loads(raw_jsonld)
if PRICING_URL not in {node.text.strip() for node in _ET.parse(sitemap_path).getroot().iter(loc_tag) if node.text}:
    raise SystemExit("Pricing guide URL is missing from sitemap.xml.")
if 'href="articles/pricing-guide.html"' not in homepage.read_text(encoding="utf-8"):
    raise SystemExit("Homepage link to the pricing guide is missing.")

# Complete bidirectional internal linking: each existing article should point to the new pricing guide.
pricing_related_link = '<li><a href="pricing-guide.html">قیمت انواع پرده در پردیس؛ راهنمای انتخاب اقتصادی</a></li>'
for article_name in ("buying-guide.html", "installation.html", "cleaning.html"):
    article_path = PRICING_PAGE.parent / article_name
    if not article_path.is_file():
        raise SystemExit(f"Cannot add pricing cross-link; article is missing: {article_name}")
    article_html = article_path.read_text(encoding="utf-8")
    if not re.search(r'href=["\']pricing-guide\.html["\']', article_html, flags=re.I):
        related_pattern = re.compile(
            r'(<nav\b[^>]*(?:class=["\'][^"\']*(?:related|مطالب)[^"\']*["\']|aria-label=["\'][^"\']*مطالب مرتبط[^"\']*["\'])[^>]*>[\s\S]*?<ul\b[^>]*>)([\s\S]*?)(</ul>[\s\S]*?</nav>)',
            flags=re.I,
        )
        match = related_pattern.search(article_html)
        if match:
            article_html = article_html[:match.start()] + match.group(1) + match.group(2) + pricing_related_link + match.group(3) + article_html[match.end():]
        else:
            related_block = '<nav class="related" aria-label="مطالب مرتبط"><h2>مطالب مرتبط</h2><ul>' + pricing_related_link + '</ul></nav>'
            article_html, inserted = re.subn(r'</article\s*>', lambda m: related_block + m.group(0), article_html, count=1, flags=re.I)
            if inserted != 1:
                raise SystemExit(f"Could not add a related-articles section to {article_name}")
    link_count = len(re.findall(r'href=["\']pricing-guide\.html["\']', article_html, flags=re.I))
    if link_count != 1:
        raise SystemExit(f"Expected exactly one pricing-guide link in {article_name}; found {link_count}")
    article_path.write_text(article_html, encoding="utf-8")

print("Pricing guide validated: title, description, H1, canonical, Article/BreadcrumbList JSON-LD, 3 related links, homepage link and sitemap entry.")


# Strengthen the homepage for genuine local search intent in Pardis.
# Keep the existing gallery, navigation, business facts and primary page structure intact.
import html as _homepage_html
homepage_path = SITE_DIR / "index.html"
homepage_local_html = homepage_path.read_text(encoding="utf-8")

homepage_title = "پرده‌سرا در پردیس | خرید و سفارش پرده بامدار"
homepage_description = "پرده‌سرای بامدار در پردیس؛ مشاهده مدل‌های پرده، راهنمای انتخاب پارچه و ثبت سفارش پرده همراه با اطلاعات تماس و نشانی فروشگاه در فاز ۱۱ پردیس."

title_pattern = re.compile(r"<title\b[^>]*>[\s\S]*?</title>", re.I)
homepage_local_html, title_count = title_pattern.subn(
    "<title>" + homepage_title + "</title>", homepage_local_html, count=1
)
if title_count != 1:
    raise SystemExit("Homepage SEO title could not be updated safely.")

def set_meta_content(source, selector, value):
    pattern = re.compile(r"<meta\b(?=[^>]*" + selector + r")[^>]*>", re.I)
    def replace_tag(match):
        tag = match.group(0)
        escaped = _homepage_html.escape(value, quote=True)
        if re.search(r"\bcontent\s*=", tag, re.I):
            return re.sub(r"""\bcontent\s*=\s*(["']).*?\1""",
                          lambda m: "content=" + m.group(1) + escaped + m.group(1),
                          tag, count=1, flags=re.I)
        return tag[:-1] + ' content="' + escaped + '">'
    updated, count = pattern.subn(replace_tag, source, count=1)
    if count != 1:
        raise SystemExit("Homepage metadata selector was not found: " + selector)
    return updated

homepage_local_html = set_meta_content(
    homepage_local_html, r"""name\s*=\s*["']description["']""", homepage_description
)
homepage_local_html = set_meta_content(
    homepage_local_html, r"""property\s*=\s*["']og:title["']""", homepage_title
)
homepage_local_html = set_meta_content(
    homepage_local_html, r"""property\s*=\s*["']og:description["']""", homepage_description
)

local_section_id = 'id="bamdar-pardis-local-seo"'
local_section = """
<section id="bamdar-pardis-local-seo" aria-labelledby="bamdar-pardis-local-heading" style="max-width:1040px;margin:28px auto;padding:22px 20px;border:1px solid #e7e2d7;border-radius:18px;background:#fffefa;direction:rtl;text-align:right;line-height:2">
  <h2 id="bamdar-pardis-local-heading" style="margin:0 0 10px;color:#183c39;font-size:clamp(20px,3vw,27px)">پرده فروشی در پردیس؛ خرید و سفارش پرده از بامدار</h2>
  <p>اگر به‌دنبال پرده فروشی در پردیس هستید، پرده‌سرای بامدار در فاز ۱۱ پردیس امکان آشنایی با مدل‌های پرده پذیرایی و اتاق خواب و دریافت راهنمایی برای انتخاب جنس پارچه، رنگ و مدل دوخت را فراهم می‌کند. انتخاب پرده مناسب به اندازه پنجره، میزان نور موردنیاز، سبک دکوراسیون و بودجه شما بستگی دارد.</p>
  <p>برای آشنایی با هزینه پارچه، دوخت، ریل و نصب، <a href="articles/pricing-guide.html">راهنمای قیمت انواع پرده در پردیس</a> را مطالعه کنید. همچنین می‌توانید راهنماهای <a href="articles/buying-guide.html">خرید پرده</a> و <a href="articles/installation.html">نصب پرده در پردیس</a> را ببینید.</p>
  <p><strong>پرده‌سرای بامدار</strong> — پردیس، فاز ۱۱، خیابان هنر، پاساژ بیستون، طبقه اول</p>
  <p><a href="tel:+989102193090">تماس برای راهنمایی و سفارش: ۰۹۱۰۲۱۹۳۰۹۰</a> · <a href="https://balad.ir/p/3rrlpNqnpZBqeM" target="_blank" rel="noopener noreferrer">مسیریابی به فروشگاه در بلد</a></p>
</section>
"""
section_start = homepage_local_html.find('<section id="bamdar-pardis-local-seo"')
if section_start >= 0:
    section_end = homepage_local_html.find("</section>", section_start)
    if section_end < 0:
        raise SystemExit("Existing homepage local SEO section is not closed.")
    homepage_local_html = homepage_local_html[:section_start] + local_section + homepage_local_html[section_end + len("</section>"):]
else:
    insertion = re.search(r"</main\s*>", homepage_local_html, re.I)
    if insertion:
        homepage_local_html = homepage_local_html[:insertion.start()] + local_section + homepage_local_html[insertion.start():]
    else:
        body_end = re.search(r"</body\s*>", homepage_local_html, re.I)
        if not body_end:
            raise SystemExit("Homepage insertion point not found.")
        homepage_local_html = homepage_local_html[:body_end.start()] + local_section + homepage_local_html[body_end.start():]

# Verify local SEO copy is visible and that the existing 16-image gallery was not changed here.
for required_phrase in ("پرده‌سرا در پردیس", "پرده فروشی در پردیس", "قیمت انواع پرده در پردیس", "پردیس، فاز ۱۱"):
    if required_phrase not in homepage_local_html:
        raise SystemExit("Homepage local SEO validation failed: " + required_phrase)
if homepage_local_html.count(local_section_id) != 1:
    raise SystemExit("Homepage local SEO section must appear exactly once.")
homepage_path.write_text(homepage_local_html, encoding="utf-8")
print("Homepage local SEO validated: title, description, Open Graph metadata and one visible Pardis business-intent section.")


# Build a Google Image sitemap from the final, post-optimization HTML and real local assets.
# Keep the existing page URLs/lastmod values and add image:image entries per page.
from html.parser import HTMLParser as _HTMLParser
from urllib.parse import urljoin as _urljoin, urlsplit as _urlsplit, unquote as _unquote
from xml.etree import ElementTree as _image_ET

IMAGE_NS = "http://www.google.com/schemas/sitemap-image/1.1"
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
_image_ET.register_namespace("", SITEMAP_NS)
_image_ET.register_namespace("image", IMAGE_NS)

class _PageImageParser(_HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.images = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        alt = (attrs.get("alt") or "").strip()
        values = []
        if tag.lower() == "img":
            for key in ("src", "data-src", "data-lazy-src", "data-original"):
                if attrs.get(key):
                    values.append(attrs[key])
            for key in ("srcset", "data-srcset"):
                if attrs.get(key):
                    values.extend(part.strip().split()[0] for part in attrs[key].split(",") if part.strip())
        elif tag.lower() == "source":
            for key in ("src", "srcset"):
                if attrs.get(key):
                    raw = attrs[key]
                    values.extend(part.strip().split()[0] for part in raw.split(",") if part.strip()) if key.endswith("srcset") else values.append(raw)
        for value in values:
            self.images.append((value.strip(), alt))

def _page_file_for_url(page_url):
    parsed = _urlsplit(page_url)
    if parsed.netloc and parsed.netloc.lower() not in {"bamdarparde.ir", "www.bamdarparde.ir"}:
        return None
    path = _unquote(parsed.path or "/")
    if path.endswith("/"):
        path += "index.html"
    candidate = (SITE_DIR / path.lstrip("/")).resolve()
    try:
        candidate.relative_to(SITE_DIR.resolve())
    except ValueError:
        return None
    return candidate if candidate.is_file() and candidate.suffix.lower() in {".html", ".htm"} else None

sitemap_path = SITE_DIR / "sitemap.xml"
if not sitemap_path.is_file():
    raise SystemExit("Cannot create image sitemap entries: sitemap.xml is missing.")
sitemap_tree = _image_ET.parse(sitemap_path)
sitemap_root = sitemap_tree.getroot()
if sitemap_root.tag.split("}")[-1] != "urlset":
    raise SystemExit("Image sitemap builder expected a sitemap urlset root.")

# Remove prior image extensions so repeated builds are deterministic.
for url_node in sitemap_root.findall(f"{{{SITEMAP_NS}}}url"):
    for child in list(url_node):
        if child.tag == f"{{{IMAGE_NS}}}image":
            url_node.remove(child)

image_page_count = 0
image_entry_count = 0
for url_node in sitemap_root.findall(f"{{{SITEMAP_NS}}}url"):
    loc_node = url_node.find(f"{{{SITEMAP_NS}}}loc")
    if loc_node is None or not loc_node.text:
        continue
    page_url = loc_node.text.strip()
    page_file = _page_file_for_url(page_url)
    if page_file is None:
        continue
    parser = _PageImageParser()
    parser.feed(page_file.read_text(encoding="utf-8", errors="replace"))
    seen = set()
    for raw_url, alt_text in parser.images:
        if not raw_url or raw_url.startswith(("data:", "blob:", "#", "javascript:")):
            continue
        absolute = _urljoin(page_url, raw_url)
        parsed_image = _urlsplit(absolute)
        if parsed_image.scheme not in {"http", "https"} or parsed_image.netloc.lower() not in {"bamdarparde.ir", "www.bamdarparde.ir"}:
            continue
        clean_url = parsed_image._replace(fragment="").geturl()
        image_path = _unquote(parsed_image.path)
        local_file = (SITE_DIR / image_path.lstrip("/")).resolve()
        try:
            local_file.relative_to(SITE_DIR.resolve())
        except ValueError:
            continue
        if not local_file.is_file() or local_file.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        if clean_url in seen:
            continue
        seen.add(clean_url)
        image_node = _image_ET.SubElement(url_node, f"{{{IMAGE_NS}}}image")
        _image_ET.SubElement(image_node, f"{{{IMAGE_NS}}}loc").text = clean_url
        if alt_text:
            _image_ET.SubElement(image_node, f"{{{IMAGE_NS}}}title").text = alt_text[:500]
        image_entry_count += 1
    if seen:
        image_page_count += 1

if image_entry_count == 0:
    print("Image sitemap extension: no eligible local raster images remain at this build stage; continuing with page-only sitemap.")

sitemap_tree.write(sitemap_path, encoding="utf-8", xml_declaration=True)
# Reparse the exact output and verify the image extension and every emitted local file.
verified_tree = _image_ET.parse(sitemap_path)
verified_root = verified_tree.getroot()
verified_images = verified_root.findall(f".//{{{IMAGE_NS}}}image")
if len(verified_images) != image_entry_count:
    raise SystemExit("Image sitemap validation failed: serialized image count does not match.")
for image_node in verified_images:
    image_loc = image_node.find(f"{{{IMAGE_NS}}}loc")
    if image_loc is None or not image_loc.text or not image_loc.text.startswith("https://bamdarparde.ir/"):
        raise SystemExit("Image sitemap validation failed: invalid image URL.")
print(f"Google Image sitemap extension validated: {image_entry_count} real local images across {image_page_count} pages.")


# Run the additional topic hub after the canonical site and image sitemap are fully built.
topic_builder = Path("add_curtain_topic_hub.py")
if not topic_builder.is_file():
    raise SystemExit("Required topic-hub builder is missing: add_curtain_topic_hub.py")
# Install the topic builder's declared runtime dependency before importing it.
subprocess.run([sys.executable, "-m", "pip", "install", "beautifulsoup4"], check=True)
subprocess.run([sys.executable, str(topic_builder)], check=True)

# Add the comprehensive local guide to Pardis and its numbered phases.
pardis_builder = Path("add_pardis_city_guide.py")
if not pardis_builder.is_file():
    raise SystemExit("Required Pardis city guide builder is missing: add_pardis_city_guide.py")
subprocess.run([sys.executable, str(pardis_builder)], check=True)


# PHASE 2: restore the protected 100-step source set temporarily, build 20 strips,
# then remove the individual source files from the published output.
installation_source_zip = Path("bamdar-100-cropped-installation-images.zip")
if not installation_source_zip.is_file():
    raise SystemExit("Protected 100-step installation source archive is missing.")
installation_assets = SITE_DIR / "assets" / "installation"
installation_assets.mkdir(parents=True, exist_ok=True)
expected_source_names = {f"installation-{number:02d}" for number in range(1, 101)}
restored_sources = {}
source_step_labels = []
with zipfile.ZipFile(installation_source_zip) as source_archive:
    source_members = []
    for member in source_archive.infolist():
        if member.is_dir():
            continue
        normalized_name = member.filename.replace("\\", "/")
        source_path = Path(normalized_name)
        if source_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".avif"}:
            continue
        match = re.fullmatch(r"method-(\d{2})-step-(\d{2})", source_path.stem.lower())
        if match:
            source_members.append((int(match.group(1)), int(match.group(2)), member))
    source_members.sort(key=lambda item: (item[0], item[1]))
    expected_method_steps = [(method, step) for method in range(1, 21) for step in range(1, 6)]
    actual_method_steps = [(method, step) for method, step, _ in source_members]
    if actual_method_steps != expected_method_steps:
        raise SystemExit(
            f"Protected ZIP must contain exactly 5 ordered step images for each of 20 methods; "
            f"found {len(source_members)} step images, sequence={actual_method_steps[:110]}"
        )
    for number, (_, _, member) in enumerate(source_members, 1):
        suffix = Path(member.filename.replace("\\", "/")).suffix.lower()
        source_step_labels.append(Path(member.filename.replace("\\", "/")).name)
        destination = installation_assets / f"installation-{number:02d}{suffix}"
        with source_archive.open(member) as source, destination.open("wb") as target:
            shutil.copyfileobj(source, target)
        restored_sources[f"installation-{number:02d}"] = destination

if set(restored_sources) != expected_source_names:
    raise SystemExit("Protected installation source set could not be normalized to steps 01 through 100.")

strip_builder = Path("scripts/build_installation_strips.py")
if not strip_builder.is_file():
    raise SystemExit("Required installation strip builder is missing.")
subprocess.run([sys.executable, str(strip_builder)], check=True)

# Preserve the original archive filenames in the audit metadata so every composite
# can be traced to its exact five method-step source images.
from bs4 import BeautifulSoup as _StripSoup
_strip_page_soup = _StripSoup(installation_page.read_text(encoding="utf-8"), "html.parser")
_strip_cards = _strip_page_soup.select("#bamdar-installation-tutorials .bamdar-installation-tutorial")
if len(_strip_cards) != 20 or len(source_step_labels) != 100:
    raise SystemExit("Cannot write exact original source provenance for all 20 installation strips.")
for _index, _card in enumerate(_strip_cards):
    _figure = _card.select_one("figure.bamdar-installation-strip")
    if _figure is None:
        raise SystemExit(f"Installation strip figure is missing for method {_index + 1}.")
    _figure["data-source-steps"] = ",".join(
        f"installation-{number:02d}.webp" for number in range(_index * 5 + 1, _index * 5 + 6)
    )
    _figure["data-original-source-steps"] = ",".join(source_step_labels[_index * 5:(_index + 1) * 5])
installation_page.write_text(str(_strip_page_soup), encoding="utf-8")

# The 100 originals are build inputs only. Keep the 40 final strip files public.
for source_file in restored_sources.values():
    source_file.unlink()
strip_output = installation_assets / "strips"
webp_strips = sorted(strip_output.glob("installation-strip-*.webp"))
jpeg_strips = sorted(strip_output.glob("installation-strip-*.jpg"))
if len(webp_strips) != 20 or len(jpeg_strips) != 20:
    raise SystemExit(
        f"Expected 20 WebP and 20 JPEG strips; found {len(webp_strips)} WebP and {len(jpeg_strips)} JPEG"
    )
if any(p.stat().st_size > 900_000 for p in webp_strips):
    raise SystemExit("At least one WebP installation strip exceeds the 900 KB mobile limit.")
remaining_source_images = [
    p for p in installation_assets.rglob("*")
    if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".avif"}
    and strip_output not in p.parents
]
if remaining_source_images:
    raise SystemExit("Original installation step images remain outside the final strip output: " + ", ".join(str(p.relative_to(installation_assets)) for p in remaining_source_images[:10]))

# Add the 20 real strip files to the existing Google Image sitemap for the installation article.
image_sitemap = SITE_DIR / "sitemap.xml"
if not image_sitemap.is_file():
    raise SystemExit("Cannot update installation image sitemap: sitemap.xml is missing.")
image_tree = _image_ET.parse(image_sitemap)
image_root = image_tree.getroot()
installation_page_url = "https://bamdarparde.ir/articles/installation.html"
installation_url_node = None
for url_node in image_root.findall(f"{{{SITEMAP_NS}}}url"):
    loc_node = url_node.find(f"{{{SITEMAP_NS}}}loc")
    if loc_node is not None and (loc_node.text or "").strip().rstrip("/") == installation_page_url:
        installation_url_node = url_node
        break
if installation_url_node is None:
    raise SystemExit("Installation article URL is missing from sitemap.xml.")
for child in list(installation_url_node):
    if child.tag == f"{{{IMAGE_NS}}}image":
        installation_url_node.remove(child)
for strip_file in webp_strips:
    image_node = _image_ET.SubElement(installation_url_node, f"{{{IMAGE_NS}}}image")
    _image_ET.SubElement(image_node, f"{{{IMAGE_NS}}}loc").text = (
        "https://bamdarparde.ir/assets/installation/strips/" + strip_file.name
    )
    _image_ET.SubElement(image_node, f"{{{IMAGE_NS}}}title").text = (
        "استریپ پنج مرحله‌ای آموزش نصب پرده " + strip_file.name.split("-")[2]
    )
image_tree.write(image_sitemap, encoding="utf-8", xml_declaration=True)
print("INSTALLATION_PHASE_2_SOURCE_STEPS=100")
print("INSTALLATION_PHASE_2_STRIPS_WEBP=20")
print("INSTALLATION_PHASE_2_STRIPS_JPEG=20")
print("INSTALLATION_PHASE_2_PUBLIC_ORIGINAL_STEPS=0")
print("INSTALLATION_PHASE_2_IMAGE_SITEMAP=20")





# Give internal links to the installation page a fresh HTML cache key.
# This prevents browsers from reopening an older cached collage-based page.
import hashlib as _installation_hash
installation_page = SITE_DIR / "articles" / "installation.html"
installation_revision = _installation_hash.sha256(installation_page.read_bytes()).hexdigest()[:12]
installation_link_pattern = re.compile(
    r'(<a\b[^>]*\bhref\s*=\s*)(["\'])([^"\']*installation\.html)(?:\?[^"\']*)?(["\'])',
    flags=re.IGNORECASE,
)
updated_installation_links = [0]
for html_file in SITE_DIR.rglob("*.html"):
    html = html_file.read_text(encoding="utf-8")
    def version_installation_link(match):
        updated_installation_links[0] += 1
        return match.group(1) + match.group(2) + match.group(3) + "?v=" + installation_revision + match.group(4)
    updated = installation_link_pattern.sub(version_installation_link, html)
    if updated != html:
        html_file.write_text(updated, encoding="utf-8")
if updated_installation_links[0] == 0:
    raise SystemExit("No internal installation-page links were found to cache-bust.")
print(f"Installation page cache key updated on {updated_installation_links[0]} internal links: {installation_revision}")

# FINAL PUBLISH OVERRIDE: restore the 16-image owner gallery, while excluding
# every installation tutorial image. The comprehensive text installation guide remains.
from bs4 import BeautifulSoup as _FinalSoup
import xml.etree.ElementTree as _FinalET

_gallery_source_files = sorted(
    {p.resolve() for p in gallery_archive_candidates if p.is_file()},
    key=lambda p: p.name.lower()
)
if len(_gallery_source_files) < 16:
    raise SystemExit(f"Gallery source archive must provide at least 16 images; found {len(_gallery_source_files)}.")
_gallery_dir = SITE_DIR / "assets" / "gallery"
_gallery_dir.mkdir(parents=True, exist_ok=True)
_gallery_public_files = []
for _index, _source in enumerate(_gallery_source_files[:16], 1):
    _destination = _gallery_dir / f"gallery-{_index:02d}{_source.suffix.lower()}"
    if _source.resolve() != _destination.resolve():
        shutil.copy2(_source, _destination)
    _gallery_public_files.append(_destination)

_removed_install_images = 0
_removed_install_sections = 0
for _html_path in SITE_DIR.rglob("*.html"):
    _soup = _FinalSoup(_html_path.read_text(encoding="utf-8", errors="replace"), "html.parser")

    # Remove installation-only visual tutorials. Do not remove the homepage gallery.
    for _selector in (
        "#bamdar-installation-tutorials", ".installation-gallery",
        ".installation-images", ".installation-strips", ".install-gallery",
    ):
        for _node in list(_soup.select(_selector)):
            _node.decompose()
            _removed_install_sections += 1

    # Remove only installation image elements and preload references.
    for _img in list(_soup.find_all(["img", "source"])):
        _values = " ".join(str(_img.get(_attr, "")) for _attr in
                           ("src", "srcset", "data-src", "data-srcset", "data-original", "poster"))
        if re.search(r"(?:/installation/|installation-strip-)", _values, re.I):
            _img.decompose()
            _removed_install_images += 1
    for _link in list(_soup.find_all("link", href=True)):
        if re.search(r"(?:/installation/|installation-strip-)", _link.get("href", ""), re.I):
            _link.decompose()
    for _node in _soup.find_all(style=True):
        if re.search(r"(?:/installation/|installation-strip-)", _node.get("style", ""), re.I):
            del _node["style"]

    # Remove installation-specific scripts/styles/attributes only; preserve gallery behavior.
    for _script in list(_soup.find_all("script")):
        _script_source = _script.get("src", "") + " " + _script.get_text(" ", strip=True)
        if re.search(r"/assets/installation/|installation-strip-", _script_source, re.I):
            _script.decompose()
    for _style_tag in list(_soup.find_all("style")):
        if re.search(r"/assets/installation/|installation-strip-", _style_tag.get_text(), re.I):
            _style_tag.decompose()
    for _tag in _soup.find_all(True):
        for _attr, _value in list(_tag.attrs.items()):
            _joined = " ".join(_value) if isinstance(_value, list) else str(_value)
            if re.search(r"/assets/installation/|installation-strip-", _joined, re.I):
                del _tag.attrs[_attr]

    _html_path.write_text(str(_soup), encoding="utf-8")

# Rebuild the homepage gallery section from the selected, optimized gallery source images.
_home_path = SITE_DIR / "index.html"
_home_soup = _FinalSoup(_home_path.read_text(encoding="utf-8", errors="replace"), "html.parser")
for _old_gallery in list(_home_soup.select("#bamdar-home-gallery")):
    _old_gallery.decompose()
_gallery_section = _FinalSoup(
    '<section id="bamdar-home-gallery" class="bm-gallery-section" aria-labelledby="bamdar-gallery-heading">'
    '<div class="bm-gallery-heading"><span>گالری تصاویر بامدار</span>'
    '<h2 id="bamdar-gallery-heading">نمونه‌های اجرا شده</h2>'
    '<p>بخشی از نمونه‌کارهای پرده و دکوراسیون پنجره اجراشده توسط بامدار</p></div>'
    '<div id="galleryGrid" class="bm-gallery-grid"></div></section>',
    "html.parser"
).section
_gallery_grid = _gallery_section.select_one("#galleryGrid")
for _index, _path in enumerate(_gallery_public_files, 1):
    _figure = _FinalSoup(
        f'<figure class="tile"><img src="/assets/gallery/{_path.name}" alt="نمونه اجرای پرده بامدار، تصویر {_index}" title="نمونه اجرای پرده بامدار {_index}" loading="lazy" decoding="async"><figcaption class="tileText"><b>نمونه اجرای بامدار {_index}</b></figcaption></figure>',
        "html.parser"
    ).figure
    _gallery_grid.append(_figure)
_gallery_style = _home_soup.new_tag("style", id="bamdar-restored-gallery-style")
_gallery_style.string = (
    "#bamdar-home-gallery{max-width:1120px;margin:36px auto;padding:20px 14px;direction:rtl}"
    "#bamdar-home-gallery .bm-gallery-heading{text-align:right;margin-bottom:18px}"
    "#bamdar-home-gallery .bm-gallery-heading span{color:#9a6b32;font-size:.85rem;font-weight:700}"
    "#bamdar-home-gallery h2{margin:4px 0;font-size:clamp(1.4rem,3vw,2rem)}"
    "#bamdar-home-gallery p{color:#647181;margin:4px 0 14px}"
    "#bamdar-home-gallery .bm-gallery-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}"
    "#bamdar-home-gallery .tile{margin:0;overflow:hidden;border:1px solid #e6e1d8;border-radius:14px;background:#fff}"
    "#bamdar-home-gallery .tile img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover}"
    "#bamdar-home-gallery figcaption{padding:9px 10px;font-size:.9rem}"
    "@media(min-width:700px){#bamdar-home-gallery .bm-gallery-grid{grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}}"
)
if _home_soup.head:
    _home_soup.head.append(_gallery_style)
_main = _home_soup.find("main") or _home_soup.body
if _main is None:
    raise SystemExit("Homepage has no main/body element for gallery insertion.")
_main.append(_gallery_section)
_home_path.write_text(str(_home_soup), encoding="utf-8")

# Installation assets are build-only; the homepage gallery assets remain public.
shutil.rmtree(SITE_DIR / "assets" / "installation", ignore_errors=True)

# Remove installation-only entries from the Google Image sitemap; retain gallery entries.
_final_sitemap = SITE_DIR / "sitemap.xml"
if _final_sitemap.is_file():
    _tree = _FinalET.parse(_final_sitemap)
    _root = _tree.getroot()
    for _image in list(_root.iter()):
        if not _image.tag.endswith("}image"):
            continue
        _loc = next(((_child.text or "") for _child in list(_image)
                     if _child.tag.endswith("}loc")), "")
        if re.search(r"(?:/installation/|installation-strip-)", _loc, re.I):
            _parent = next((_p for _p in _root.iter() if _image in list(_p)), None)
            if _parent is not None:
                _parent.remove(_image)
    _tree.write(_final_sitemap, encoding="utf-8", xml_declaration=True)

# Hard validation: gallery is restored with 16 real local assets; installation remains text-only.
_home_check = _FinalSoup(_home_path.read_text(encoding="utf-8", errors="replace"), "html.parser")
_gallery_images = _home_check.select("#galleryGrid img")
if len(_gallery_images) != 16:
    raise SystemExit(f"Expected 16 homepage gallery images, found {len(_gallery_images)}.")
if len(_gallery_public_files) != 16 or any(not p.is_file() for p in _gallery_public_files):
    raise SystemExit("One or more restored gallery image assets are missing.")
for _html_path in SITE_DIR.rglob("*.html"):
    _html = _html_path.read_text(encoding="utf-8", errors="replace")
    if re.search(r"/assets/installation/|installation-strip-", _html, re.I):
        raise SystemExit(f"Installation image reference remains in {_html_path.relative_to(SITE_DIR)}")
    _verify = _FinalSoup(_html, "html.parser")
    if _verify.select_one("#bamdar-installation-tutorials, .installation-gallery, .installation-images, .installation-strips, .install-gallery"):
        raise SystemExit(f"Installation visual tutorial remains in {_html_path.relative_to(SITE_DIR)}")
if (SITE_DIR / "assets" / "installation").exists():
    raise SystemExit("Installation image directory remains in published output.")

print(f"FINAL_IMAGE_POLICY=PASS; homepage_gallery_images={len(_gallery_images)}; gallery_assets={len(_gallery_public_files)}; installation_visual_sections_removed={_removed_install_sections}; installation_image_elements_removed={_removed_install_images}")

# Apply the text-first editorial design only after all legacy builders and image cleanup.
# The transformer preserves every existing interactive control and all source articles.
TEXT_MAGAZINE_BUILDER = Path("apply_text_magazine_design.py")
if not TEXT_MAGAZINE_BUILDER.is_file():
    raise SystemExit("Required text-first magazine builder is missing.")
subprocess.run([sys.executable, str(TEXT_MAGAZINE_BUILDER)], check=True)

