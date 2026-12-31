from pathlib import Path
import re
import shutil

SOURCE = Path(__file__).with_name("curtain-studio.html")

SITE = Path("public/bamdar-curtain-magazine")
PAGE = SITE / "curtain-studio.html"
if not SITE.is_dir():
    raise SystemExit("Published site directory is missing.")
if not SOURCE.is_file():
    raise SystemExit("Curtain studio source file is missing.")
shutil.copy2(SOURCE, PAGE)
home = SITE / "index.html"
html = home.read_text(encoding="utf-8")
link = '<a href="/curtain-studio.html" aria-label="مدل‌ساز پرده بامدار">مدل‌ساز پرده</a>'
if "/curtain-studio.html" not in html:
    # Prefer the existing navigation; fall back to the header without disturbing page content.
    nav = re.search(r"<nav\b[^>]*>", html, flags=re.I)
    if nav:
        pos = nav.end()
        html = html[:pos] + link + html[pos:]
    else:
        header = re.search(r"</header\s*>", html, flags=re.I)
        if not header:
            raise SystemExit("Could not locate homepage navigation or header.")
        html = html[:header.start()] + link + html[header.start():]
    home.write_text(html, encoding="utf-8")
# Add the tool to the sitemap so search engines can discover the standalone page.
sitemap = SITE / "sitemap.xml"
if sitemap.is_file():
    xml = sitemap.read_text(encoding="utf-8")
    url = "https://bamdarparde.ir/curtain-studio.html"
    if url not in xml:
        xml = xml.replace("</urlset>", f"<url><loc>{url}</loc></url>\n</urlset>", 1)
        sitemap.write_text(xml, encoding="utf-8")
print("Curtain studio page and homepage navigation link are ready.")
