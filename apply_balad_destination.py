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


# Restore gallery and installation assets, then fail the build if local image URLs are broken.
IMAGE_ARCHIVES = [
    Path("bamdar-consolidated-image-package-2026-12-20-1.zip"),
    Path("bamdar-gallery-crops-086-upscaled.zip"),
    Path("bamdar-100-cropped-installation-images.zip"),
]
IMAGE_EXTENSIONS = {".avif", ".gif", ".jpeg", ".jpg", ".png", ".svg", ".webp"}
image_candidates = {}
extracted_images = 0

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
    if Path(path).suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"} or Path(path).stem.lower().endswith(".optimized"):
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
<a id="bamdar-home-navigation" href="__BALAD_URL__" target="_blank" rel="noopener noreferrer" aria-label="مسیریابی به پرده‌سرای بامدار" style="position:fixed;left:16px;right:auto;top:16px;z-index:99999;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:9px 14px;border-radius:999px;background:#043f43;color:#fff;text-decoration:none;font-family:inherit;font-size:13px;font-weight:700;line-height:1.5;box-shadow:0 0 12px #00fff0;border:1px solid #8ffff8;">⌖ مسیریابی</a>""".replace("__BALAD_URL__", NEW_BALAD_URL)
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
    var brand = candidates[0];
    if (!brand) return;
    var host = brand.closest('header') || brand.parentElement;
    if (host && window.getComputedStyle(host).position === 'static') host.style.setProperty('position', 'relative');
    brand.style.setProperty('position', 'absolute', 'important');
    brand.style.setProperty('left', '50%', 'important');
    brand.style.setProperty('right', 'auto', 'important');
    brand.style.setProperty('top', '50%', 'important');
    brand.style.setProperty('transform', 'translate(-50%, -50%)', 'important');
    brand.style.setProperty('text-align', 'center', 'important');
    brand.style.setProperty('width', 'max-content', 'important');
    brand.style.setProperty('max-width', 'calc(100vw - 32px)', 'important');
    brand.style.setProperty('z-index', '3', 'important');
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', centerBrand); else centerBrand();
  window.addEventListener('load', centerBrand);
})();
</script>""";
        # Group all primary navigation links in a responsive hamburger menu.
        hamburger_menu = """
<style id="bamdar-hamburger-menu-style">
#bamdar-menu-toggle{position:fixed!important;top:max(16px,env(safe-area-inset-top))!important;right:16px!important;left:auto!important;z-index:100002!important;width:46px;height:46px;border:1px solid #8ffff8;border-radius:14px;background:#043f43;color:#fff;box-shadow:0 0 12px #00fff0;display:flex;align-items:center;justify-content:center;font:inherit;font-size:25px;cursor:pointer}
#bamdar-menu-panel{position:fixed!important;top:calc(max(16px,env(safe-area-inset-top)) + 56px)!important;right:16px!important;left:auto!important;z-index:100001!important;width:min(290px,calc(100vw - 32px));max-height:72vh;overflow-y:auto;padding:12px;border:1px solid #b9e8df;border-radius:18px;background:#fff;box-shadow:0 12px 35px #0003;direction:rtl;text-align:right;display:none}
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
#bamdar-menu-toggle{width:44px!important;height:44px!important;right:12px!important;top:max(10px,env(safe-area-inset-top))!important;border-radius:13px!important}
#bamdar-menu-panel{top:calc(max(10px,env(safe-area-inset-top)) + 52px)!important;right:12px!important}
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
  .neonCall{left:auto!important;right:12px!important;bottom:calc(10px + env(safe-area-inset-bottom))!important;width:48px;height:48px;max-width:48px;padding:0!important;font-size:0!important;gap:0;justify-content:center}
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

    html_file.write_text(source, encoding="utf-8")

print(f"Generated {converted_count} optimized WebP images; estimated source-size reduction: {saved_bytes / 1024 / 1024:.2f} MB.")

home_html = (SITE_DIR / "index.html").read_text(encoding="utf-8")
expected_button = f'id="bamdar-home-navigation" href="{NEW_BALAD_URL}"'
if expected_button not in home_html:
    raise SystemExit("Homepage navigation button is missing or points to the wrong Balad destination.")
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


# Build the installation tutorial page from the complete, verified 100-image set.
# Each consecutive set of five source images becomes one tutorial collage.
import html as html_escape
import re as _re

installation_dir = SITE_DIR / "assets" / "installation"
installation_images = sorted(
    (path for path in installation_dir.rglob("*")
     if path.is_file()
     and path.suffix.lower() in IMAGE_EXTENSIONS
     and not path.stem.lower().endswith(".optimized")),
    key=lambda path: _re.sub(r"(\d+)", lambda match: match.group(1).zfill(12), path.relative_to(installation_dir).as_posix().lower())
)
if len(installation_images) != 100:
    raise SystemExit(f"Expected exactly 100 original installation images, found {len(installation_images)}")

installation_page = SITE_DIR / "articles" / "installation.html"
if not installation_page.is_file():
    raise SystemExit("The installation tutorial page articles/installation.html is missing")

collage_style = r"""
<style id="bamdar-installation-collage-style">
#bamdar-installation-tutorials{margin:34px auto;max-width:1100px;padding:0 clamp(12px,3vw,24px);direction:rtl;color:#263532}
#bamdar-installation-tutorials .bamdar-installation-intro{text-align:center;margin:0 auto 24px;max-width:720px}
#bamdar-installation-tutorials h2{font-size:clamp(22px,3vw,30px);line-height:1.6;color:#183c39;margin:0 0 8px}
#bamdar-installation-tutorials .bamdar-installation-intro p{font-size:14px;line-height:2;color:#68736e;margin:0}
#bamdar-installation-tutorials .bamdar-installation-tutorial{margin:24px 0 30px;padding:14px;border:1px solid #e8e1d3;border-radius:20px;background:linear-gradient(145deg,#fffefa,#f6f1e7);box-shadow:0 10px 28px rgba(34,54,46,.07)}
#bamdar-installation-tutorials .bamdar-installation-tutorial h3{font-size:17px;color:#183c39;margin:0 0 12px;text-align:right}
#bamdar-installation-tutorials .bamdar-installation-collage{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:repeat(2,minmax(120px,1fr));gap:10px;direction:ltr}
#bamdar-installation-tutorials figure{position:relative;min-width:0;margin:0;border-radius:13px;overflow:hidden;background:#eee9df}
#bamdar-installation-tutorials figure:first-child{grid-column:1/3;grid-row:1/3}
#bamdar-installation-tutorials figure a{display:block;width:100%;height:100%}
#bamdar-installation-tutorials img{display:block;width:100%;height:100%;min-height:0;object-fit:cover}
#bamdar-installation-tutorials figure:first-child img{aspect-ratio:auto}
#bamdar-installation-tutorials figure:not(:first-child) img{aspect-ratio:1/1}
#bamdar-installation-tutorials figcaption{position:absolute;inset:auto 0 0;padding:9px 11px;background:linear-gradient(transparent,rgba(0,0,0,.76));color:#fff;font-size:12px;font-weight:700;text-align:right}
#bamdar-installation-tutorials figure.image-error{min-height:110px;display:grid;place-items:center}
#bamdar-installation-tutorials figure.image-error:after{content:"تصویر موقتاً در دسترس نیست";position:absolute;inset:0;display:grid;place-items:center;padding:10px;color:#625b50;background:#eee9df;font-size:12px;text-align:center}
@media(max-width:600px){
 #bamdar-installation-tutorials{margin:24px auto;padding:0 12px}
 #bamdar-installation-tutorials .bamdar-installation-tutorial{padding:8px;margin:17px 0 22px;border-radius:16px}
 #bamdar-installation-tutorials .bamdar-installation-tutorial h3{font-size:15px;margin:0 0 9px}
 #bamdar-installation-tutorials .bamdar-installation-collage{grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:auto;gap:7px}
 #bamdar-installation-tutorials figure:first-child{grid-column:1/3;grid-row:auto}
 #bamdar-installation-tutorials figure:first-child img{aspect-ratio:16/9}
 #bamdar-installation-tutorials figure:not(:first-child) img{aspect-ratio:1/1}
 #bamdar-installation-tutorials figure{border-radius:10px}
}
</style>
"""
cards = []
for group_index in range(20):
    group = installation_images[group_index * 5:(group_index + 1) * 5]
    figures = []
    for step_index, image_path in enumerate(group, start=1):
        relative_url = "../" + image_path.relative_to(SITE_DIR).as_posix()
        # Serve a compressed WebP derivative in the collage while retaining the
        # original full-resolution file as the tap-to-open destination.
        optimized_url = optimized_image_url(relative_url, installation_page.parent)
        safe_url = html_escape.escape(relative_url, quote=True)
        # Add content-based cache keys so CDN/browser caches cannot keep stale 404s
        # when a new optimized image is deployed at the same path.
        optimized_path = image_path.with_name(image_path.stem + ".optimized.webp")
        served_path = optimized_path if optimized_path.is_file() else image_path
        optimized_version = __import__("hashlib").sha256(served_path.read_bytes()).hexdigest()[:12]
        original_version = __import__("hashlib").sha256(image_path.read_bytes()).hexdigest()[:12]
        optimized_url_versioned = optimized_url + ("&" if "?" in optimized_url else "?") + "v=" + optimized_version
        fallback_url = relative_url + ("&" if "?" in relative_url else "?") + "v=" + original_version
        safe_optimized_url = html_escape.escape(optimized_url_versioned, quote=True)
        safe_fallback_url = html_escape.escape(fallback_url, quote=True)
        alt = html_escape.escape(f"آموزش نصب پرده، روش {group_index + 1}، مرحله {step_index}", quote=True)
        eager_attrs = ' loading="eager" fetchpriority="high"' if group_index == 0 else (' loading="lazy" fetchpriority="high"' if step_index == 1 else ' loading="lazy" fetchpriority="auto"')
        figures.append(
            f'<figure><a href="{safe_url}" target="_blank" rel="noopener">'
            f'<img src="{safe_optimized_url}" data-original-src="{safe_fallback_url}" alt="{alt}"{eager_attrs} decoding="async" '
            f'onerror="if(this.dataset.originalSrc&&!this.dataset.fallback){{this.dataset.fallback=\'1\';this.src=this.dataset.originalSrc;}}else{{this.onerror=null;this.closest(\'figure\').classList.add(\'image-error\');}}">'
            f'<figcaption>مرحله {step_index}</figcaption></a></figure>'
        )
    cards.append(
        f'<article class="bamdar-installation-tutorial">'
        f'<h3>روش نصب {group_index + 1}</h3>'
        f'<div class="bamdar-installation-collage" role="group" '
        f'aria-label="پنج مرحله روش نصب {group_index + 1}">'
        + "".join(figures) + "</div></article>"
    )

tutorial_section = (
    '<section id="bamdar-installation-tutorials" aria-labelledby="bamdar-installation-title">'
    '<div class="bamdar-installation-intro">'
    '<h2 id="bamdar-installation-title">آموزش تصویری مراحل نصب پرده</h2>'
    '<p>۲۰ آموزش تصویری، هر آموزش شامل ۵ مرحله؛ برای دیدن تصویر با اندازه کامل، روی آن بزنید.</p>'
    '</div>' + "".join(cards) + '</section>'
)
# Promote the five images in a collage to eager loading shortly before the
# collage approaches the viewport. This avoids blanks during fast scrolling
# without downloading all 100 images at initial page load.
prefetch_script = r"""
<script id="bamdar-installation-prefetch">
(function () {
  var section = document.getElementById('bamdar-installation-tutorials');
  if (!section) return;
  var cards = Array.prototype.slice.call(section.querySelectorAll('.bamdar-installation-tutorial'));
  if (!('IntersectionObserver' in window)) return;
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      var images = entry.target.querySelectorAll('img');
      images.forEach(function (img, index) {
        img.loading = 'eager';
        img.fetchPriority = index === 0 ? 'high' : 'auto';
      });
      observer.unobserve(entry.target);
    });
  }, { rootMargin: '3200px 0px 3200px 0px', threshold: 0 });
  cards.forEach(function (card) { observer.observe(card); });
})();
</script>
"""
page = installation_page.read_text(encoding="utf-8")
page = _re.sub(
    r'<section id="bamdar-installation-tutorials"[\s\S]*?</section>',
    '',
    page,
    flags=_re.IGNORECASE,
)
page = _re.sub(
    r'<script id="bamdar-installation-prefetch">[\s\S]*?</script>',
    '',
    page,
    flags=_re.IGNORECASE,
)
page, style_added = _re.subn(
    r'</head\s*>',
    lambda match: collage_style + chr(10) + match.group(0),
    page,
    count=1,
    flags=_re.IGNORECASE,
)
page, section_added = _re.subn(
    r'</body\s*>',
    lambda match: tutorial_section + chr(10) + prefetch_script + chr(10) + match.group(0),
    page,
    count=1,
    flags=_re.IGNORECASE,
)
if style_added != 1 or section_added != 1:
    raise SystemExit("Could not add the complete installation collage section to articles/installation.html")
installation_page.write_text(page, encoding="utf-8")
if page.count('<figure>') < 100 or page.count('class="bamdar-installation-tutorial"') != 20:
    raise SystemExit("Installation collage output did not contain 20 groups of five images")
print("Installation tutorial page now contains 20 collages and all 100 original images (5 steps per tutorial).")


# --- BAMDAR image SEO + structured-data validation ---
# Run after all gallery/tutorial image archives have been extracted and optimized.
import json as _seo_json
import xml.etree.ElementTree as _seo_et
from urllib.parse import urljoin as _seo_urljoin, urlparse as _seo_urlparse, unquote as _seo_unquote
try:
    from bs4 import BeautifulSoup as _seo_soup
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "beautifulsoup4"], check=True)
    from bs4 import BeautifulSoup as _seo_soup

SEO_ORIGIN = "https://bamdarparde.ir"
SEO_SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
SEO_IMAGE_NS = "http://www.google.com/schemas/sitemap-image/1.1"
_seo_et.register_namespace("", SEO_SITEMAP_NS)
_seo_et.register_namespace("image", SEO_IMAGE_NS)

image_url_count = 0
page_reports = []
image_sitemap_root = _seo_et.Element(f"{{{SEO_SITEMAP_NS}}}urlset")
all_html_pages = sorted(SITE_DIR.rglob("*.html"))

def _seo_page_url(path):
    relative = path.relative_to(SITE_DIR).as_posix()
    return SEO_ORIGIN + ("/" if relative == "index.html" else "/" + relative)

def _seo_image_candidates(element):
    values = []
    for key in ("src", "data-src", "data-lazy-src", "data-original", "poster"):
        value = element.get(key)
        if value:
            values.append(value.strip())
    for key in ("srcset", "data-srcset"):
        value = element.get(key)
        if value:
            for candidate in value.split(","):
                parts = candidate.strip().split()
                if parts:
                    values.append(parts[0])
    return values

def _seo_local_image_path(page, image_url):
    parsed = _seo_urlparse(image_url)
    if parsed.scheme and parsed.netloc:
        if parsed.netloc.lower() not in ("bamdarparde.ir", "www.bamdarparde.ir"):
            return None
        raw_path = _seo_unquote(parsed.path)
    else:
        raw_path = _seo_unquote(parsed.path or image_url.split("?", 1)[0].split("#", 1)[0])
    if not raw_path:
        return None
    candidate = (SITE_DIR / raw_path.lstrip("/")) if raw_path.startswith("/") else (page.parent / raw_path)
    try:
        candidate = candidate.resolve()
        candidate.relative_to(SITE_DIR.resolve())
    except ValueError:
        return None
    return candidate if candidate.is_file() else None

for html_path in all_html_pages:
    raw_html = html_path.read_text(encoding="utf-8", errors="replace")
    soup = _seo_soup(raw_html, "html.parser")
    canonical_url = _seo_page_url(html_path)
    image_map = {}
    missing_alt = 0
    repaired_alt = 0

    for img_index, img in enumerate(soup.find_all("img")):
        # Preserve intentional alt="" on decorative images. Repair only a missing attribute.
        if not img.has_attr("alt"):
            figure = img.find_parent("figure")
            caption = figure.find("figcaption") if figure else None
            nearby_heading = img.find_previous(["h1", "h2", "h3"])
            inferred = (
                caption.get_text(" ", strip=True) if caption else
                (img.get("title", "").strip() or
                 (nearby_heading.get_text(" ", strip=True) if nearby_heading else ""))
            )
            if not inferred:
                inferred = "تصویر مرتبط با پرده در مجله تخصصی بامدار"
            img["alt"] = inferred[:180]
            repaired_alt += 1
        alt_text = str(img.get("alt", "")).strip()
        if not alt_text:
            missing_alt += 1
        elif not img.get("title"):
            img["title"] = alt_text[:180]
        if not img.get("decoding"):
            img["decoding"] = "async"
        if not img.get("loading"):
            img["loading"] = "eager" if img_index < 2 else "lazy"
        if img_index < 2 and not img.get("fetchpriority"):
            img["fetchpriority"] = "high"

    # Reparse after image metadata edits; collect img and picture/source image URLs.
    for element in soup.find_all(["img", "source"]):
        alt_text = str(element.get("alt", "")).strip()
        for candidate in _seo_image_candidates(element):
            candidate = candidate.strip()
            if not candidate or candidate.startswith(("data:", "blob:", "#")):
                continue
            absolute = _seo_urljoin(canonical_url, candidate)
            parsed = _seo_urlparse(absolute)
            if parsed.scheme not in ("http", "https"):
                continue
            if parsed.netloc.lower() not in ("bamdarparde.ir", "www.bamdarparde.ir"):
                continue
            if not _seo_local_image_path(html_path, absolute):
                continue
            title = alt_text or str(element.get("title", "")).strip()
            if not title:
                figure = element.find_parent("figure")
                caption = figure.find("figcaption") if figure else None
                title = caption.get_text(" ", strip=True) if caption else "تصویر پرده از مجله بامدار"
            stable_image_url = parsed._replace(query="", fragment="").geturl()
            image_map[stable_image_url] = title[:180]

    # Validate JSON-LD without inventing business facts or duplicating existing schema nodes.
    schema_types = set()
    schema_errors = []
    article_nodes = []
    def _seo_collect_schema(value):
        if isinstance(value, list):
            for child in value:
                _seo_collect_schema(child)
        elif isinstance(value, dict):
            node_type = value.get("@type")
            if isinstance(node_type, list):
                schema_types.update(str(x) for x in node_type)
            elif node_type:
                schema_types.add(str(node_type))
            if str(node_type) == "Article" or (isinstance(node_type, list) and "Article" in node_type):
                article_nodes.append(value)
            if isinstance(value.get("@graph"), (dict, list)):
                _seo_collect_schema(value["@graph"])
    for script in soup.find_all("script", attrs={"type": "application/ld+json"}):
        try:
            _seo_collect_schema(_seo_json.loads(script.string or script.get_text()))
        except Exception as exc:
            schema_errors.append(str(exc))

    if html_path == SITE_DIR / "index.html":
        for required in ("Organization", "WebSite"):
            if required not in schema_types:
                schema_errors.append("Homepage missing " + required + " structured data")
    elif html_path.parent.name == "articles" and "Article" not in schema_types:
        schema_errors.append("Article page missing Article structured data")

    # Add semantic ImageObject nodes for real, published images (no invented metadata).
    if image_map and not soup.find("script", attrs={"id": "bamdar-imageobject-schema"}):
        image_graph = []
        for image_index, (image_url, image_title) in enumerate(sorted(image_map.items())[:30]):
            image_graph.append({
                "@type": "ImageObject",
                "@id": image_url + "#image",
                "url": image_url,
                "contentUrl": image_url,
                "name": image_title,
                "caption": image_title,
                "inLanguage": "fa",
                "representativeOfPage": image_index == 0,
            })
        image_schema_script = soup.new_tag("script", attrs={
            "type": "application/ld+json",
            "id": "bamdar-imageobject-schema",
        })
        image_schema_script.string = _seo_json.dumps({
            "@context": "https://schema.org",
            "@graph": image_graph,
        }, ensure_ascii=False, separators=(",", ":"))
        (soup.head or soup).append(image_schema_script)
        schema_types.add("ImageObject")

    # Google image sitemap: only include images that are actually present in the published site.
    url_node = _seo_et.SubElement(image_sitemap_root, f"{{{SEO_SITEMAP_NS}}}url")
    _seo_et.SubElement(url_node, f"{{{SEO_SITEMAP_NS}}}loc").text = canonical_url
    for image_url, title in sorted(image_map.items()):
        image_node = _seo_et.SubElement(url_node, f"{{{SEO_IMAGE_NS}}}image")
        _seo_et.SubElement(image_node, f"{{{SEO_IMAGE_NS}}}loc").text = image_url
        _seo_et.SubElement(image_node, f"{{{SEO_IMAGE_NS}}}title").text = title
        image_url_count += 1

    page_reports.append({
        "page": canonical_url,
        "image_count": len(image_map),
        "images_missing_alt": missing_alt,
        "missing_alt_attributes_repaired": repaired_alt,
        "jsonld_types": sorted(schema_types),
        "jsonld_errors": schema_errors,
    })
    html_path.write_text(str(soup), encoding="utf-8")

image_sitemap_path = SITE_DIR / "image-sitemap.xml"
_seo_et.ElementTree(image_sitemap_root).write(image_sitemap_path, encoding="utf-8", xml_declaration=True)

robots_path = SITE_DIR / "robots.txt"
if not robots_path.is_file():
    raise SystemExit("robots.txt is missing from the published magazine package")
robots_text = robots_path.read_text(encoding="utf-8", errors="replace")
image_sitemap_directive = "Sitemap: https://bamdarparde.ir/image-sitemap.xml"
if image_sitemap_directive not in robots_text:
    robots_text = robots_text.rstrip() + "\n" + image_sitemap_directive + "\n"
robots_path.write_text(robots_text, encoding="utf-8")

# Re-open the XML to catch malformed output before Render publishes the site.
parsed_image_sitemap = _seo_et.parse(image_sitemap_path).getroot()
published_image_urls = [
    node.text for node in parsed_image_sitemap.iter(f"{{{SEO_IMAGE_NS}}}loc") if node.text
]
if len(published_image_urls) != image_url_count:
    raise SystemExit("Image sitemap validation failed: image URL count mismatch")
for page_node in parsed_image_sitemap.findall(f"{{{SEO_SITEMAP_NS}}}url"):
    page_images = [node.text for node in page_node.findall(f"{{{SEO_IMAGE_NS}}}image/{{{SEO_IMAGE_NS}}}loc") if node.text]
    if len(page_images) != len(set(page_images)):
        raise SystemExit("Image sitemap validation failed: duplicate image URL on one page")
if image_url_count == 0:
    raise SystemExit("Image sitemap validation failed: no published local images were discovered")
if len(all_html_pages) < 4:
    raise SystemExit(f"Expected at least four published HTML pages, found {len(all_html_pages)}")
schema_failures = [
    {"page": report["page"], "errors": report["jsonld_errors"]}
    for report in page_reports if report["jsonld_errors"]
]
if schema_failures:
    raise SystemExit("Structured-data validation failed: " + _seo_json.dumps(schema_failures, ensure_ascii=False))

seo_report = {
    "site": SEO_ORIGIN,
    "html_pages": len(all_html_pages),
    "image_urls_in_sitemap": image_url_count,
    "image_sitemap": str(image_sitemap_path),
    "robots_image_sitemap_declared": image_sitemap_directive in robots_text,
    "schema_validation": "passed",
    "pages": page_reports,
}
Path("image-seo-schema-audit.json").write_text(_seo_json.dumps(seo_report, ensure_ascii=False, indent=2), encoding="utf-8")
print("BAMDAR_IMAGE_SEO_SCHEMA_AUDIT=" + _seo_json.dumps(seo_report, ensure_ascii=False))
print(f"Google Image sitemap generated with {image_url_count} verified local image URLs.")
print("JSON-LD syntax and required page schema types validated on every published HTML page.")
