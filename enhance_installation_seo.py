from pathlib import Path
from datetime import date
import json
import re
import xml.etree.ElementTree as ET

BASE = "https://bamdarparde.ir"
SITE_DIR = Path("public") / "bamdar-curtain-magazine"
PAGE = SITE_DIR / "articles" / "installation.html"
PHONE = "09102193090"
ADDRESS = "فاز ۱۱ پردیس، خیابان هنر، پاساژ بیستون، طبقه اول"
TITLE = "نصب پرده در پردیس | نصاب پرده بامدار"
DESCRIPTION = (
    "راهنمای نصب پرده در پردیس؛ از اندازه‌گیری و انتخاب محل ریل تا نصب پرده‌های پارچه‌ای، "
    "پانچ، زبرا و شید. برای هماهنگی بررسی و نصب با پرده‌سرای بامدار تماس بگیرید."
)
H1 = "نصب پرده در پردیس؛ راهنمای انتخاب نصاب، اندازه‌گیری و اجرا"


def set_tag(html: str, pattern: str, replacement: str) -> str:
    rx = re.compile(pattern, re.I)
    if rx.search(html):
        return rx.sub(replacement, html, count=1)
    marker = re.search(r"</head\s*>", html, re.I)
    if not marker:
        raise SystemExit("SEO update failed: </head> not found")
    return html[:marker.start()] + replacement + "\n" + html[marker.start():]


def set_meta_name(html: str, name: str, content: str) -> str:
    tag = f'<meta name="{name}" content="{content}">'
    pattern = r'<meta\b(?=[^>]*\bname\s*=\s*["\']' + re.escape(name) + r'["\'])[^>]*>'
    return set_tag(html, pattern, tag)


def set_meta_property(html: str, prop: str, content: str) -> str:
    tag = f'<meta property="{prop}" content="{content}">'
    pattern = r'<meta\b(?=[^>]*\bproperty\s*=\s*["\']' + re.escape(prop) + r'["\'])[^>]*>'
    return set_tag(html, pattern, tag)


def main_content() -> str:
    return f'''<div class="breadcrumb"><a href="../index.html">خانه</a> ← <a href="../index.html#articles">مقالات</a> ← نصب پرده در پردیس</div>
<h1>{H1}</h1>
<div class="article-meta">راهنمای خدمات نصب پرده در پردیس · پرده‌سرای بامدار</div>
<p class="lead">برای نتیجه تمیز و ایمن، نصب پرده باید با نوع پرده، جنس دیوار یا سقف، ابعاد پنجره و مسیر حرکت بازشو هماهنگ باشد. این راهنما مراحل مهمی را توضیح می‌دهد تا پیش از سفارش یا حضور نصاب، بدانید چه چیزهایی باید بررسی شود.</p>
<h2>خدمات نصب پرده در پردیس؛ از کجا شروع کنیم؟</h2>
<p>اگر برای خانه یا محل کار خود به نصاب پرده در پردیس نیاز دارید، ابتدا نوع پرده و محل نصب را مشخص کنید. پرده‌سرای بامدار در پردیس آماده پاسخ‌گویی و هماهنگی بررسی و اجرای سفارش است. زمان مراجعه، نوع کار و امکان اجرا با توجه به نشانی و شرایط پنجره هنگام تماس هماهنگ می‌شود.</p>
<h2>۱. نوع پرده و یراق‌آلات را پیش از اندازه‌گیری مشخص کنید</h2>
<p>ریل و اتصالات پرده پارچه‌ای، پانچ، زبرا و شید یکسان نیستند. وزن پرده، تعداد لایه‌ها، شیوه جمع‌شدن و نوع مکانیزم باید پیش از انتخاب پایه و محل نصب مشخص شود. برای پرده‌های سنگین یا مکانیزم‌دار، ظرفیت تحمل اتصالات و استحکام سطح نصب اهمیت ویژه دارد.</p>
<h2>۲. عرض و ارتفاع پنجره را اصولی اندازه بگیرید</h2>
<ul>
<li>عرض پنجره و محدوده‌ای را که قرار است پرده بپوشاند، جداگانه اندازه بگیرید.</li>
<li>ارتفاع را از محل واقعی نصب ریل تا نقطه پایان دلخواه پرده ثبت کنید.</li>
<li>برای نصب داخل قاب، عمق قاب و وجود دستگیره یا مانع را هم بررسی کنید.</li>
<li>برای نصب بیرون قاب، فضای لازم در دو طرف پنجره و محل جمع‌شدن پرده را در نظر بگیرید.</li>
<li>اندازه‌ها را در چند نقطه کنترل کنید؛ دیوار، سقف و کف همیشه کاملاً تراز نیستند.</li>
</ul>
<p>مقدار اضافه برای پوشش یا چین پرده نسخه ثابتی ندارد و به مدل، پارچه و روش نصب بستگی دارد؛ اندازه نهایی باید با مشخصات همان پرده تطبیق داده شود.</p>
<h2>۳. محل نصب ریل را با شرایط ساختمان هماهنگ کنید</h2>
<p>نصب روی سقف، دیوار یا داخل قاب پنجره هرکدام به پایه و اتصال مناسب نیاز دارد. پیش از سوراخ‌کاری باید جنس سطح، وجود کناف یا پوشش کاذب، استحکام محل اتصال و احتمال عبور سیم یا لوله بررسی شود. تراز بودن ریل نیز به حرکت روان پرده و ظاهر مرتب آن کمک می‌کند.</p>
<h2>۴. نکات نصب انواع پرده</h2>
<p><strong>پرده پارچه‌ای و پانچ:</strong> فاصله پایه‌ها، تحمل وزن ریل، فضای برگشت پارچه در طرفین و آزاد بودن مسیر حرکت را بررسی کنید.</p>
<p><strong>پرده زبرا و شید:</strong> محل نصب مکانیزم، تراز بودن دو سمت، فاصله از دستگیره پنجره و حرکت بدون گیرکردن زنجیر یا قطعات کنترل اهمیت دارد.</p>
<p><strong>ریل سقفی و پرده‌های چندلایه:</strong> نوع زیرسازی و وزن مجموعه باید پیش از انتخاب پیچ و رول‌پلاک مشخص شود؛ در سقف کاذب، اتصال باید به زیرسازی مناسب برسد.</p>
<h2>۵. کنترل نهایی پس از نصب</h2>
<ul>
<li>ریل یا مکانیزم محکم و تراز باشد.</li>
<li>پرده بدون گیرکردن باز و بسته شود.</li>
<li>پارچه با دستگیره، رادیاتور، در یا وسایل اطراف برخورد نکند.</li>
<li>اتصالات و زنجیرهای کنترلی در وضعیت ایمن قرار داشته باشند.</li>
<li>قد نهایی، چین و پوشش پنجره از داخل اتاق بررسی شود.</li>
</ul>
<h2>برای هماهنگی نصاب پرده در پردیس چه اطلاعاتی بدهیم؟</h2>
<p>هنگام تماس، محدوده یا نشانی، نوع پرده، تعداد پنجره‌ها، محل احتمالی نصب (سقف، دیوار یا داخل قاب) و در صورت امکان عکس پنجره را آماده داشته باشید. این اطلاعات به بررسی اولیه و هماهنگی دقیق‌تر کمک می‌کند؛ قیمت و زمان اجرا پس از مشخص‌شدن جزئیات کار اعلام می‌شود.</p>
<div class="article-callout"><strong>هماهنگی خدمات نصب پرده در پردیس</strong><br>پرده‌سرای بامدار · مدیریت لواسانی<br>نشانی فروشگاه: {ADDRESS}<br>تماس: <a href="tel:{PHONE}">۰۹۱۰۲۱۹۳۰۹۰</a></div>
<h2>پرسش‌های متداول نصب پرده در پردیس</h2>
<details><summary>برای نصب پرده در پردیس چطور هماهنگ کنم؟</summary><p>با پرده‌سرای بامدار تماس بگیرید و نوع پرده، تعداد پنجره‌ها و محدوده خود را اعلام کنید تا امکان و زمان بررسی یا اجرا هماهنگ شود.</p></details>
<details><summary>آیا قبل از نصب باید پرده را خریده باشم؟</summary><p>خیر؛ بهتر است پیش از سفارش نهایی، نوع پرده، محل نصب و ابعاد بررسی شوند تا ریل، یراق‌آلات و اندازه با یکدیگر سازگار باشند.</p></details>
<details><summary>اندازه‌گیری برای پرده زبرا و پرده پارچه‌ای یکسان است؟</summary><p>خیر. محل نصب و اندازه‌گیری به نوع مکانیزم، داخل یا بیرون قاب بودن نصب و میزان پوشش موردنظر بستگی دارد.</p></details>
<details><summary>برای نصب روی سقف کاذب چه نکته‌ای مهم است؟</summary><p>باید زیرسازی و ظرفیت تحمل وزن بررسی شود. اتصال صرفاً به یک لایه پوششی بدون زیرسازی مناسب می‌تواند ناایمن باشد.</p></details>
<nav class="related-articles"><strong>مطالب مرتبط:</strong> <a href="buying-guide.html">راهنمای خرید پرده</a> · <a href="cleaning.html">شست‌وشو و نگهداری پرده</a> · <a href="../index.html#gallery">مشاهده گالری مدل‌های پرده</a></nav>
<p><a class="read-more" href="../index.html">← بازگشت به صفحه اصلی مجله</a></p>'''


def main():
    if not PAGE.is_file():
        raise SystemExit(f"SEO update failed: installation article missing: {PAGE}")
    html = PAGE.read_text(encoding="utf-8")
    html = re.sub(r"<title\b[^>]*>.*?</title\s*>", f"<title>{TITLE}</title>", html, count=1, flags=re.I | re.S)
    if "<title>" not in html.lower():
        html = set_tag(html, r"(?!)", f"<title>{TITLE}</title>")
    html = set_meta_name(html, "description", DESCRIPTION)
    html = set_meta_name(html, "robots", "index,follow")
    html = set_meta_property(html, "og:title", TITLE)
    html = set_meta_property(html, "og:description", DESCRIPTION)
    html = set_meta_property(html, "og:url", f"{BASE}/articles/installation.html")
    html = set_meta_property(html, "og:type", "article")
    html = set_meta_name(html, "twitter:card", "summary")
    html = set_meta_name(html, "twitter:title", TITLE)
    html = set_meta_name(html, "twitter:description", DESCRIPTION)
    canonical = f'<link rel="canonical" href="{BASE}/articles/installation.html">'
    canonical_pattern = r'<link\b(?=[^>]*\brel\s*=\s*["\']canonical["\'])[^>]*>'
    html = set_tag(html, canonical_pattern, canonical)

    main_pattern = re.compile(r'<main\b(?=[^>]*\bclass\s*=\s*["\'][^"\']*\barticle-page\b[^"\']*["\'])[^>]*>[\s\S]*?</main>', re.I)
    match = main_pattern.search(html)
    if not match:
        raise SystemExit("SEO update failed: expected main.article-page container not found")
    opening = re.match(r"<main\b[^>]*>", match.group(0), re.I).group(0)
    html = html[:match.start()] + opening + main_content() + "</main>" + html[match.end():]

    schemas = [
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": H1,
            "description": DESCRIPTION,
            "mainEntityOfPage": f"{BASE}/articles/installation.html",
            "author": {"@type": "Organization", "name": "مجله تخصصی پرده بامدار"},
            "publisher": {"@type": "Organization", "name": "پرده‌سرای بامدار", "url": BASE},
            "dateModified": date.today().isoformat(),
            "inLanguage": "fa-IR",
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "خانه", "item": BASE + "/"},
                {"@type": "ListItem", "position": 2, "name": "نصب پرده در پردیس", "item": BASE + "/articles/installation.html"},
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "Service",
            "name": "خدمات نصب پرده در پردیس",
            "serviceType": "نصب پرده",
            "areaServed": {"@type": "City", "name": "پردیس"},
            "provider": {
                "@type": "LocalBusiness",
                "name": "پرده‌سرای بامدار",
                "url": BASE,
                "telephone": "+98-910-219-3090",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": ADDRESS,
                    "addressLocality": "پردیس",
                    "addressCountry": "IR",
                },
            },
        },
    ]
    html = re.sub(r"<script\b[^>]*type\s*=\s*[\"']application/ld\+json[\"'][^>]*>[\s\S]*?</script>", "", html, flags=re.I)
    schema_tags = "\n".join('<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False) + "</script>" for s in schemas)
    html = re.sub(r"</head\s*>", schema_tags + "\n</head>", html, count=1, flags=re.I)
    PAGE.write_text(html, encoding="utf-8")

    # Update only this article's sitemap lastmod; do not add or remove URLs.
    sitemap_path = SITE_DIR / "sitemap.xml"
    if not sitemap_path.is_file():
        raise SystemExit("SEO update failed: sitemap.xml is missing")
    ET.register_namespace("", "http://www.sitemaps.org/schemas/sitemap/0.9")
    sitemap_tree = ET.parse(sitemap_path)
    sitemap_root = sitemap_tree.getroot()
    ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    entries = [
        item for item in sitemap_root.findall(ns + "url")
        if (item.findtext(ns + "loc") or "").strip() == BASE + "/articles/installation.html"
    ]
    if len(entries) != 1:
        raise SystemExit(f"SEO update failed: expected one installation sitemap entry, found {len(entries)}")
    lastmod = entries[0].find(ns + "lastmod")
    if lastmod is None:
        lastmod = ET.SubElement(entries[0], ns + "lastmod")
    lastmod.text = date.today().isoformat()
    sitemap_tree.write(sitemap_path, encoding="utf-8", xml_declaration=True)

    final = PAGE.read_text(encoding="utf-8")
    required = ["نصب پرده در پردیس", "نصاب پرده در پردیس", "۰۹۱۰۲۱۹۳۰۹۰", "BreadcrumbList", "LocalBusiness"]
    missing = [term for term in required if term not in final]
    if missing:
        raise SystemExit("SEO update validation failed; missing: " + ", ".join(missing))
    if re.search(r"<img\b|assets/installation/|installation-strip-", final, re.I):
        raise SystemExit("SEO update validation failed: installation article must remain text-only")
    if final.count("<h1") != 1:
        raise SystemExit("SEO update validation failed: expected exactly one H1")
    print("INSTALLATION_LOCAL_SEO=PASS")
    print("INSTALLATION_TARGET_TERMS=PASS")
    print("INSTALLATION_ARTICLE_TEXT_ONLY=PASS")
    print("INSTALLATION_SCHEMA=Article+BreadcrumbList+Service")


if __name__ == "__main__":
    main()
