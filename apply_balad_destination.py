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

# Generate compact WebP display copies for mobile while keeping every original untouched.
import sys
import subprocess
from urllib.parse import urlsplit, unquote

try:
    from PIL import Image, ImageOps
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "Pillow"])
    from PIL import Image, ImageOps

optimized_count = 0
optimized_saved = 0

def optimize_img_tag(match, html_file):
    global optimized_count, optimized_saved
    tag = match.group(0)
    attr_match = re.search(r'(?i)\b(?:src|data-src|data-lazy-src|data-original)\s*=\s*(["\'])(.*?)\1', tag)
    if not attr_match:
        return tag
    raw_url = attr_match.group(2).strip()
    if not raw_url or raw_url.startswith(("data:", "blob:", "//")) or re.match(r"(?i)^https?://", raw_url):
        return tag
    parsed = urlsplit(raw_url)
    image_path = unquote(parsed.path)
    if not image_path or Path(image_path).suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        return tag
    original = (SITE_DIR / image_path.lstrip("/")) if image_path.startswith("/") else (html_file.parent / image_path)
    try:
        original = original.resolve()
        original.relative_to(SITE_DIR.resolve())
    except (ValueError, OSError):
        return tag
    if not original.is_file():
        return tag
    try:
        with Image.open(original) as source:
            source = ImageOps.exif_transpose(source)
            source.load()
            original_width, original_height = source.size
            relative = original.relative_to(SITE_DIR.resolve())
            generated = []
            for target_width in (480, 960):
                copy = source.copy()
                copy.thumbnail((target_width, target_width), Image.Resampling.LANCZOS)
                if copy.mode not in ("RGB", "RGBA"):
                    copy = copy.convert("RGBA" if "transparency" in copy.info else "RGB")
                thumbnail_path = SITE_DIR.resolve() / "_optimized" / relative.with_suffix(f".{target_width}.webp")
                thumbnail_path.parent.mkdir(parents=True, exist_ok=True)
                copy.save(thumbnail_path, "WEBP", quality=76, method=5)
                generated.append((target_width, thumbnail_path))
        small_url = "/" + generated[0][1].relative_to(SITE_DIR.resolve()).as_posix()
        large_url = "/" + generated[1][1].relative_to(SITE_DIR.resolve()).as_posix()
        srcset = f'{small_url} 480w, {large_url} 960w'
        # Rewrite all lazy-source aliases and add responsive choices for mobile/desktop.
        tag = re.sub(
            r'(?i)\b(src|data-src|data-lazy-src|data-original)\s*=\s*(["\']).*?\2',
            lambda m: m.group(1) + "=" + m.group(2) + small_url + m.group(2),
            tag,
        )
        tag = re.sub(r'(?i)\s+(?:srcset|data-srcset|sizes)\s*=\s*(["\']).*?\1', '', tag)
        tag = tag[:-1] + f' srcset="{srcset}" sizes="(max-width: 700px) 50vw, 33vw">'
        optimized_count += 1
        optimized_saved += max(0, original.stat().st_size - generated[0][1].stat().st_size)
        return tag
    except Exception as error:
        print(f"Image optimization skipped for {original}: {error}")
        return tag

for html_file in SITE_DIR.rglob("*.html"):
    source = html_file.read_text(encoding="utf-8")
    source = re.sub(
        r'(?is)<img\b[^>]*>',
        lambda match, page=html_file: optimize_img_tag(match, page),
        source,
    )
    html_file.write_text(source, encoding="utf-8")

print(f"Generated {optimized_count} compact WebP display copies; estimated saved bytes: {optimized_saved}.")

updated_files = []
replacement_count = 0

for html_file in SITE_DIR.rglob("*.html"):
    source = html_file.read_text(encoding="utf-8")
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
<a id="bamdar-home-navigation" href="__BALAD_URL__" target="_blank" rel="noopener noreferrer" aria-label="مسیریابی به پرده‌سرای بامدار" style="position:fixed;left:16px;right:auto;top:16px;z-index:99999;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:9px 14px;border-radius:999px;background:#043f43;color:#fff;text-decoration:none;font-family:inherit;font-size:13px;font-weight:700;line-height:1.5;box-shadow:0 0 12px #00fff0;border:1px solid #8ffff8;">⌖ مسیریابی تا فروشگاه</a>""".replace("__BALAD_URL__", NEW_BALAD_URL)
        # Center the homepage brand block horizontally without changing the navigation links.
        brand_centering = """<style id="bamdar-centered-home-brand">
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
    html_file.write_text(source, encoding="utf-8")

if replacement_count == 0:
    raise SystemExit(
        "No previous Balad URL found; refusing to publish without a verified replacement."
    )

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

if replacement_count == 0:
    raise SystemExit("Store profile URL was not found in the published HTML.")
print(f"Balad store profile URL preserved in {replacement_count} location(s).")
print("Homepage navigation button uses the same user-approved Balad store profile link.")
print("Updated HTML files:")
for name in updated_files:
    print(name)
print("Google verification tag preserved/added.")
