from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "curtain-studio.html"
ASSET_SOURCE = ROOT / "assets"
SITE = Path("public/bamdar-curtain-magazine")
PAGE = SITE / "curtain-studio.html"

if not SITE.is_dir():
    raise SystemExit("Published site directory is missing.")
if not SOURCE.is_file():
    raise SystemExit("Curtain studio source file is missing.")

# Publish the complete standalone tool, including its visual configurator assets.
shutil.copy2(SOURCE, PAGE)
asset_names = (
    "curtain-studio-pro.css",
    "curtain-studio-pro.js",
    "curtain-studio-reference.js",
    "curtain-studio-materials.js",
)
asset_target = SITE / "assets"
asset_target.mkdir(parents=True, exist_ok=True)
for name in asset_names:
    source_asset = ASSET_SOURCE / name
    if not source_asset.is_file():
        raise SystemExit(f"Required curtain studio asset is missing: {name}")
    shutil.copy2(source_asset, asset_target / name)

home = SITE / "index.html"
html = home.read_text(encoding="utf-8")

# Put the new action directly below the existing smart-curtain selector button.
modeler_button = """
<style id="bamdar-curtain-studio-home-button-style">
#bamdar-curtain-studio-home-button{
  position:fixed!important;
  top:max(104px,calc(env(safe-area-inset-top) + 104px))!important;
  left:12px!important;right:auto!important;bottom:auto!important;
  z-index:99997!important;display:inline-flex!important;
  align-items:center!important;justify-content:center!important;
  min-height:40px!important;padding:7px 13px!important;
  border:1px solid #d9c08d!important;border-radius:999px!important;
  background:#173b38!important;color:#fff!important;
  text-decoration:none!important;font-family:inherit!important;
  font-size:12px!important;font-weight:800!important;line-height:1.4!important;
  white-space:nowrap!important;box-shadow:0 5px 16px rgba(23,59,56,.28)!important;
}
#bamdar-curtain-studio-home-button:focus-visible{outline:3px solid #00fff0;outline-offset:3px}
@media(max-width:560px){
  #bamdar-curtain-studio-home-button{
    top:max(96px,calc(env(safe-area-inset-top) + 96px))!important;
    left:10px!important;min-height:36px!important;padding:6px 10px!important;
    font-size:11px!important;
  }
}
</style>
<a id="bamdar-curtain-studio-home-button" href="/curtain-studio.html"
   aria-label="ورود به مدل‌ساز پرده بامدار">▧ مدل‌ساز پرده</a>
"""

if 'id="bamdar-curtain-studio-home-button"' not in html:
    smart_button = re.search(
        r'<a\b(?=[^>]*\bid=["\']bamdar-curtain-selector-button["\'])[^>]*>.*?</a>',
        html,
        flags=re.I | re.S,
    )
    if smart_button:
        html = html[:smart_button.end()] + modeler_button + html[smart_button.end():]
    else:
        # Fail-safe: locate the visible smart-selector link before adding the new button.
        smart_button = re.search(
            r'<a\b[^>]*>[^<]*انتخاب\s*هوشمند\s*پرده[^<]*</a>',
            html,
            flags=re.I | re.S,
        )
        if not smart_button:
            raise SystemExit("Could not find the homepage smart-curtain selector button.")
        html = html[:smart_button.end()] + modeler_button + html[smart_button.end():]

# Keep a regular navigation link as an accessible fallback inside the site's menu.
if "/curtain-studio.html" not in html:
    link = '<a href="/curtain-studio.html" aria-label="مدل‌ساز پرده بامدار">مدل‌ساز پرده</a>'
    nav = re.search(r"<nav\\b[^>]*>", html, flags=re.I)
    if nav:
        html = html[:nav.end()] + link + html[nav.end():]
    else:
        header = re.search(r"</header\\s*>", html, flags=re.I)
        if not header:
            raise SystemExit("Could not locate homepage navigation or header.")
        html = html[:header.start()] + link + html[header.start():]

home.write_text(html, encoding="utf-8")

# Add the standalone configurator to the sitemap.
sitemap = SITE / "sitemap.xml"
if sitemap.is_file():
    xml = sitemap.read_text(encoding="utf-8")
    url = "https://bamdarparde.ir/curtain-studio.html"
    if url not in xml:
        if "</urlset>" not in xml:
            raise SystemExit("Sitemap has no closing urlset element.")
        xml = xml.replace("</urlset>", f"<url><loc>{url}</loc></url>\\n</urlset>", 1)
        sitemap.write_text(xml, encoding="utf-8")

print("Curtain studio page, assets, and homepage CTA are ready.")
