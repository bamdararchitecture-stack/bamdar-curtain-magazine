from pathlib import Path
from datetime import datetime, timezone
import html
import json
import re
import xml.etree.ElementTree as ET

SITE_DIR = Path("public") / "bamdar-curtain-magazine"
BASE = "https://bamdarparde.ir"
SERVICE = SITE_DIR / "services" / "installation-pardis.html"
TODAY = datetime.now(timezone.utc).date().isoformat()
SERVICE_URL = BASE + "/services/installation-pardis.html"
ARTICLE_URL = BASE + "/articles/installation.html"
PHONE = "09102193090"
BALAD = "https://balad.ir/p/3rrlpNqnpZBqeM"
ADDRESS = "فاز ۱۱ پردیس، خیابان هنر، پاساژ بیستون، طبقه اول"

TITLE = "نصب پرده در پردیس | هماهنگی نصب با پرده‌سرای بامدار"
DESCRIPTION = (
    "برای نصب پرده در پردیس، درباره اندازه‌گیری پنجره، انتخاب ریل و محل نصب و اجرای اصولی راهنمایی بگیرید. "
    "هماهنگی با پرده‌سرای بامدار در فاز ۱۱ پردیس."
)

def set_meta(doc, key, value, attr="name"):
    pattern = re.compile(
        r'<meta\\b(?=[^>]*\\b' + re.escape(attr) + r'\\s*=\\s*["\\']' +
        re.escape(key) + r'["\\'])[^>]*>', re.I
    )
    tag = '<meta ' + attr + '="' + html.escape(key, quote=True) + '" content="' + html.escape(value, quote=True) + '">'
    if pattern.search(doc):
        return pattern.sub(tag, doc, count=1)
    return re.sub(r'</head\\s*>', tag + "\\n</head>", doc, count=1, flags=re.I)

def set_canonical(doc, url):
    pattern = re.compile(r'<link\\b(?=[^>]*\\brel\\s*=\\s*["\\'][^"\\']*canonical[^"\\']*["\\'])[^>]*>', re.I)
    tag = '<link rel="canonical" href="' + url + '">'
    if pattern.search(doc):
        return pattern.sub(tag, doc, count=1)
    return re.sub(r'</head\\s*>', tag + "\\n</head>", doc, count=1, flags=re.I)

if not SERVICE.is_file():
    raise SystemExit("Installation service SEO failed: services/installation-pardis.html is missing")

service_html = SERVICE.read_text(encoding="utf-8")
service_html = re.sub(r'<title\\b[^>]*>.*?</title\\s*>', '<title>' + TITLE + '</title>', service_html, count=1, flags=re.I | re.S)
service_html = set_meta(service_html, "description", DESCRIPTION)
service_html = set_meta(service_html, "og:title", TITLE, "property")
service_html = set_meta(service_html, "og:description", DESCRIPTION, "property")
service_html = set_meta(service_html, "og:url", SERVICE_URL, "property")
service_html = set_meta(service_html, "twitter:title", TITLE)
service_html = set_meta(service_html, "twitter:description", DESCRIPTION)
service_html = set_meta(service_html, "robots", "index,follow")
service_html = set_canonical(service_html, SERVICE_URL)

# Keep the service landing page commercial/local in purpose; keep the article educational.
h1 = re.compile(r'<h1\\b[^>]*>.*?</h1\\s*>', re.I | re.S)
if h1.search(service_html):
    service_html = h1.sub('<h1>نصب پرده در پردیس</h1>', service_html, count=1)

if 'id="installation-service-local-intro"' not in service_html:
    local_block = """
<section id="installation-service-local-intro">
<h2>هماهنگی نصب پرده در پردیس</h2>
<p>اگر برای خانه یا محل کار خود به نصاب پرده در پردیس نیاز دارید، پیش از اجرا باید نوع پرده، ابعاد پنجره، محل نصب ریل یا میل‌پرده و جنس دیوار یا سقف بررسی شود. برای دریافت راهنمایی و بررسی امکان هماهنگی اجرا، اطلاعات پنجره و محدوده خود را با پرده‌سرای بامدار در میان بگذارید.</p>
<p>برای شروع، نوع پرده (پارچه‌ای، پانچ، زبرا یا شید)، تعداد پنجره‌ها، حدود ابعاد و محل نصب را آماده کنید. در صورت امکان عکس پنجره نیز کمک‌کننده است؛ هزینه و زمان اجرا پس از بررسی جزئیات اعلام می‌شود.</p>
<div class="actions"><a class="btn" href="tel:09102193090">تماس برای هماهنگی نصب: ۰۹۱۰۲۱۹۳۰۹۰</a><a class="btn alt" href="https://balad.ir/p/3rrlpNqnpZBqeM" target="_blank" rel="noopener noreferrer">نشانی و مسیر فروشگاه در بلد</a></div>
<p>نشانی پرده‌سرای بامدار: فاز ۱۱ پردیس، خیابان هنر، پاساژ بیستون، طبقه اول.</p>
<p><a href="/#gallery">دیدن نمونه‌کارهای پرده بامدار</a> · <a href="/articles/installation.html">مطالعه راهنمای آموزشی اندازه‌گیری و نصب پرده</a></p>
</section>
"""
    service_html, count = re.subn(r'<main\\b[^>]*>', lambda m: m.group(0) + local_block, service_html, count=1, flags=re.I)
    if count != 1:
        raise SystemExit("Installation service SEO failed: main container not found")

if 'id="installation-service-jsonld"' not in service_html:
    schema = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": "خدمات نصب پرده در پردیس",
        "serviceType": "نصب پرده",
        "description": DESCRIPTION,
        "url": SERVICE_URL,
        "areaServed": {"@type": "City", "name": "پردیس"},
        "provider": {
            "@type": "LocalBusiness",
            "name": "پرده‌سرای بامدار",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": ADDRESS,
                "addressLocality": "پردیس",
                "addressCountry": "IR"
            },
            "telephone": "+989102193090",
            "url": BASE
        }
    }
    breadcrumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "خانه", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "خدمات نصب پرده در پردیس", "item": SERVICE_URL}
        ]
    }
    tags = '<script id="installation-service-jsonld" type="application/ld+json">' + json.dumps([schema, breadcrumb], ensure_ascii=False) + '</script>'
    service_html = re.sub(r'</head\\s*>', tags + "\\n</head>", service_html, count=1, flags=re.I)

SERVICE.write_text(service_html, encoding="utf-8")

# A crawlable homepage service hub links the commercial landing page, guide and real project gallery.
HOME = SITE_DIR / "index.html"
if not HOME.is_file():
    raise SystemExit("Installation service SEO failed: homepage is missing")
home_html = HOME.read_text(encoding="utf-8")
if 'id="pardis-installation-seo-links"' not in home_html:
    home_block = """
<section id="pardis-installation-seo-links" class="section" aria-label="خدمات نصب پرده در پردیس">
<div class="sectionHead"><h2>خدمات نصب پرده در پردیس</h2><p>برای هماهنگی نصب و دیدن نمونه‌کارها</p></div>
<p>پرده‌سرای بامدار برای بررسی اندازه پنجره، انتخاب محل نصب و هماهنگی اجرای پرده در پردیس پاسخ‌گوست.</p>
<p><a href="/services/installation-pardis.html">نصب پرده در پردیس و هماهنگی با نصاب</a> · <a href="/articles/installation.html">راهنمای آموزشی اندازه‌گیری و نصب پرده</a> · <a href="/#gallery">مشاهده نمونه‌های اجراشده پرده</a></p>
</section>
"""
    if re.search(r'<footer\\b', home_html, re.I):
        home_html = re.sub(r'<footer\\b', home_block + '\\n<footer', home_html, count=1, flags=re.I)
    else:
        home_html = re.sub(r'</body\\s*>', home_block + '\\n</body>', home_html, count=1, flags=re.I)

# Add a single contextual service link to the relevant educational articles only.
for filename in ("installation.html", "buying-guide.html", "cleaning.html"):
    article = SITE_DIR / "articles" / filename
    if not article.is_file():
        continue
    source = article.read_text(encoding="utf-8")
    relative = "../services/installation-pardis.html"
    if relative not in source:
        nav = '<nav class="related-articles" aria-label="خدمات نصب پرده در پردیس"><p><a href="' + relative + '">برای هماهنگی نصب پرده در پردیس، صفحه خدمات بامدار را ببینید.</a></p></nav>'
        source, count = re.subn(r'</main\\s*>', nav + '</main>', source, count=1, flags=re.I)
        if count != 1:
            source = re.sub(r'</body\\s*>', nav + '</body>', source, count=1, flags=re.I)
        article.write_text(source, encoding="utf-8")

HOME.write_text(home_html, encoding="utf-8")

# Update the service URL's sitemap lastmod without adding duplicates or changing other URLs.
sitemap = SITE_DIR / "sitemap.xml"
if not sitemap.is_file():
    raise SystemExit("Installation service SEO failed: sitemap.xml is missing")
ET.register_namespace("", "http://www.sitemaps.org/schemas/sitemap/0.9")
tree = ET.parse(sitemap)
root = tree.getroot()
ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
nodes = [node for node in root.findall(ns + "url") if (node.findtext(ns + "loc") or "").strip() == SERVICE_URL]
if not nodes:
    node = ET.SubElement(root, ns + "url")
    ET.SubElement(node, ns + "loc").text = SERVICE_URL
    nodes = [node]
if len(nodes) > 1:
    raise SystemExit("Installation service SEO failed: duplicate service URLs in sitemap")
lastmod = nodes[0].find(ns + "lastmod")
if lastmod is None:
    lastmod = ET.SubElement(nodes[0], ns + "lastmod")
lastmod.text = TODAY
tree.write(sitemap, encoding="utf-8", xml_declaration=True)

# Validate the intended separation and all crawl paths; gallery assets are not modified.
check = SERVICE.read_text(encoding="utf-8")
for token in ('<title>' + TITLE + '</title>', 'name="description"', 'rel="canonical"', 'نصب پرده در پردیس', 'installation-service-jsonld', 'tel:09102193090', BALAD, 'id="installation-service-local-intro"'):
    if token not in check:
        raise SystemExit("Installation service SEO validation failed: " + token)
for filename in ("installation.html", "buying-guide.html", "cleaning.html"):
    article = SITE_DIR / "articles" / filename
    if article.is_file() and '../services/installation-pardis.html' not in article.read_text(encoding="utf-8"):
        raise SystemExit("Installation service internal link missing from " + filename)
home_check = HOME.read_text(encoding="utf-8")
if 'id="pardis-installation-seo-links"' not in home_check or '/services/installation-pardis.html' not in home_check or '/#gallery' not in home_check:
    raise SystemExit("Installation service homepage links validation failed")
print("INSTALLATION_SERVICE_COMMERCIAL_INTENT=PASS")
print("INSTALLATION_ARTICLE_INFORMATIONAL_INTENT=PRESERVED")
print("INSTALLATION_SERVICE_SCHEMA=Service+BreadcrumbList")
print("INSTALLATION_INTERNAL_LINKS=PASS")
print("INSTALLATION_GALLERY_ASSETS=UNCHANGED")
