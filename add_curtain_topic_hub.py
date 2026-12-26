from pathlib import Path
from bs4 import BeautifulSoup
from datetime import date
import json, re, xml.etree.ElementTree as ET

ROOT = Path("public/bamdar-curtain-magazine")
if not (ROOT / "index.html").is_file():
    raise SystemExit("Run apply_balad_destination.py first; generated homepage is missing.")

TODAY = date.today().isoformat()
BASE = "https://bamdarparde.ir"
BALAD = "https://balad.ir/p/3rrlpNqnpZBqeM"

TOPICS = [
{
"slug":"curtains-living-room","title":"راهنمای انتخاب پرده پذیرایی؛ مدل‌های مدرن و کلاسیک","desc":"راهنمای انتخاب پرده پذیرایی بر اساس نور، ابعاد پنجره، رنگ مبلمان و سبک دکوراسیون؛ از حریر و کتان تا مخمل و ترکیب دولایه.","h1":"چطور پرده مناسب پذیرایی را انتخاب کنیم؟",
"intro":"پرده پذیرایی فقط پوششی برای پنجره نیست؛ یکی از عناصر اصلی تعادل رنگ، نور و حس‌وحال خانه است. انتخاب درست باید با اندازه پنجره، ارتفاع سقف، رنگ مبلمان و میزان نور طبیعی هماهنگ باشد.",
"sections":[
("ابتدا نور و حریم خصوصی را مشخص کنید","اگر پذیرایی نورگیر است و منظره بیرون را دوست دارید، حریر یا تور با آستر قابل‌کنترل انتخاب منعطفی است. برای پنجره‌های رو به خیابان یا ساختمان روبه‌رو، ترکیب پرده نازک و لایه ضخیم‌تر حریم خصوصی بیشتری ایجاد می‌کند."),
("مدل پرده را با سبک خانه هماهنگ کنید","در دکوراسیون مینیمال، پارچه‌های ساده و رنگ‌های خنثی معمولاً آرامش بیشتری ایجاد می‌کنند. در فضای کلاسیک، پارچه‌های دارای بافت و والان‌های کنترل‌شده می‌توانند هماهنگ باشند؛ اما شلوغی طرح را با مبلمان طرح‌دار جمع نکنید."),
("رنگ و ارتفاع نصب چه اثری دارند؟","رنگ پرده را در کنار رنگ دیوار و کف بررسی کنید، نه فقط روی کاتالوگ کوچک پارچه. نصب ریل نزدیک سقف و امتداد پرده تا نزدیکی کف، در بسیاری از فضاها پنجره را بلندتر نشان می‌دهد؛ اندازه‌گیری دقیق پیش از سفارش ضروری است."),
("کدام پارچه برای پذیرایی مناسب‌تر است؟","حریر برای عبور نور، کتان برای ظاهر طبیعی و مخمل برای بافت سنگین‌تر و پوشانندگی بیشتر کاربرد دارد. دوام، میزان چروک‌پذیری، قابلیت شست‌وشو و وزن پارچه را هم‌زمان بررسی کنید.")
],
"faq":[("برای پذیرایی کوچک چه پرده‌ای بهتر است؟","پارچه‌های ساده و رنگ‌های روشن یا نزدیک به رنگ دیوار معمولاً فضا را خلوت‌تر نشان می‌دهند. مدل نهایی به نور و ابعاد پنجره بستگی دارد."),
("پرده حریر به‌تنهایی کافی است؟","اگر حریم خصوصی یا کنترل نور در شب مهم است، بهتر است لایه دوم یا آستر مناسب هم در نظر گرفته شود."),
("پرده را تا کف نصب کنیم؟","در بسیاری از فضاها پرده بلند ظاهر یکپارچه‌تری می‌سازد؛ اما فاصله از کف باید با نوع پارچه و نظافت محیط هماهنگ باشد.")
]
},
{
"slug":"curtains-bedroom","title":"راهنمای انتخاب پرده اتاق خواب؛ نور، آرامش و حریم خصوصی","desc":"برای اتاق خواب چه پرده‌ای بخریم؟ مقایسه پرده ضخیم، آستردار، حریر و رنگ‌های مناسب برای خواب و آرامش.","h1":"پرده مناسب اتاق خواب چه ویژگی‌هایی دارد؟",
"intro":"در اتاق خواب، کنترل نور و حفظ حریم خصوصی معمولاً از جلوه تزئینی مهم‌تر است. پرده مناسب باید با جهت پنجره، عادت خواب، رنگ اتاق و میزان سروصدای بصری دکوراسیون هماهنگ باشد.",
"sections":[
("میزان تاریکی موردنیاز را تعیین کنید","اگر صبح زود نور مستقیم وارد اتاق می‌شود، پارچه ضخیم‌تر یا آستر مناسب کمک می‌کند روشنایی کنترل شود. پرده معمولی الزاماً اتاق را کاملاً تاریک نمی‌کند؛ برای تاریکی بیشتر باید نوع پارچه و پوشش کناره‌ها بررسی شود."),
("رنگ‌های آرام و هماهنگ انتخاب کنید","رنگ‌های خنثی، خاکی، سبز ملایم و آبی‌های آرام می‌توانند با فضای استراحت هماهنگ باشند. نمونه پارچه را در نور روز و شب کنار روتختی و دیوار امتحان کنید."),
("برای پنجره‌های کوچک چه کنیم؟","ریل نزدیک سقف و پرده‌ای که کمی عریض‌تر از قاب پنجره باشد، می‌تواند پنجره را بزرگ‌تر نشان دهد. قبل از سفارش، بازشو پنجره، رادیاتور و محل قرارگیری تخت را بررسی کنید."),
("نگهداری آسان را فراموش نکنید","پارچه‌ای انتخاب کنید که دستور شست‌وشو و اتوکشی آن با امکانات شما سازگار باشد. وزن زیاد و پارچه‌های حساس ممکن است نگهداری دشوارتری داشته باشند.")
],
"faq":[("برای اتاق خواب پرده بلک‌اوت لازم است؟","اگر تاریکی زیاد برای خواب ضروری است، گزینه آستردار یا بلک‌اوت را بررسی کنید؛ میزان تاریکی نهایی به نصب و پوشش اطراف پنجره هم بستگی دارد."),
("پرده روشن بهتر است یا تیره؟","هیچ رنگی برای همه اتاق‌ها بهترین نیست. نور طبیعی، رنگ دیوار و اندازه اتاق را در انتخاب لحاظ کنید."),
("پرده دولایه برای اتاق خواب مناسب است؟","بله، چون می‌توان در روز از لایه نازک و هنگام نیاز به حریم خصوصی یا تاریکی از لایه ضخیم‌تر استفاده کرد.")
]
},
{
"slug":"curtains-kitchen","title":"راهنمای انتخاب پرده آشپزخانه؛ کاربردی، روشن و قابل شست‌وشو","desc":"انتخاب پرده آشپزخانه بر اساس محل اجاق و سینک، نور، رطوبت، نظافت و اندازه پنجره.","h1":"برای آشپزخانه چه پرده‌ای مناسب‌تر است؟",
"intro":"پرده آشپزخانه باید علاوه بر زیبایی، با بخار، چربی، رطوبت و نظافت مکرر سازگار باشد. پیش از انتخاب مدل، فاصله پنجره از اجاق و سینک و مسیر بازشدن پنجره را بررسی کنید.",
"sections":[
("ایمنی و محل نصب را در اولویت بگذارید","اگر پنجره نزدیک اجاق یا شعله است، از پرده بلند و آویزان در مجاورت حرارت استفاده نکنید. انتخاب مدل باید با فاصله ایمن از منابع گرما و توصیه‌های ایمنی محل هماهنگ باشد."),
("پارچه قابل شست‌وشو انتخاب کنید","پارچه‌ای با دستور شست‌وشوی روشن و نگهداری ساده انتخاب کنید. بافت‌های بسیار سنگین یا حساس ممکن است بو و آلودگی را بیشتر نگه دارند یا شست‌وشوی دشوارتری داشته باشند."),
("نور روز را حفظ کنید","در آشپزخانه‌های کم‌نور، پارچه‌های سبک و رنگ‌های روشن می‌توانند نور طبیعی را بهتر عبور دهند. اگر دید مستقیم از بیرون وجود دارد، از پوشش قابل تنظیم استفاده کنید."),
("مدل را با ابعاد پنجره هماهنگ کنید","برای پنجره‌های کوچک، مدل‌های جمع‌وجور یا پرده‌های قابل تنظیم می‌توانند فضای کار را آزاد نگه دارند. دستگیره، شیر آب و بازشوی پنجره را پیش از نصب اندازه بگیرید.")
],
"faq":[("پرده بلند برای آشپزخانه مناسب است؟","در نزدیکی اجاق، شعله یا سطح کار معمولاً انتخاب مناسبی نیست. ایمنی و فاصله از منابع حرارت باید تعیین‌کننده باشد."),
("چه پارچه‌ای راحت‌تر تمیز می‌شود؟","پارچه‌ای را انتخاب کنید که برچسب نگهداری آن شست‌وشوی ساده و سازگار با مصرف شما را تأیید کند."),
("پرده زبرا برای آشپزخانه خوب است؟","می‌تواند گزینه‌ای قابل تنظیم باشد؛ اما جنس، شرایط رطوبت و امکان نظافت آن را پیش از خرید بررسی کنید.")
]
},
{
"slug":"curtains-office","title":"راهنمای انتخاب پرده اداری؛ کنترل نور و ظاهر حرفه‌ای","desc":"راهنمای انتخاب پرده دفتر کار و فضای اداری با توجه به تابش مانیتور، حریم خصوصی، نظافت و هماهنگی دکوراسیون.","h1":"پرده مناسب دفتر کار و فضای اداری",
"intro":"در فضای اداری، پرده باید تابش آزاردهنده روی نمایشگرها را کاهش دهد، حریم خصوصی را حفظ کند و ظاهر منظم محیط را به‌هم نزند. انتخاب درست به جهت پنجره و نوع فعالیت وابسته است.",
"sections":[
("تابش روی نمایشگرها را بررسی کنید","در اتاق‌هایی با نور مستقیم، پرده قابل تنظیم کمک می‌کند شدت تابش را در ساعات مختلف کنترل کنید. پیش از انتخاب، محل میزها و مانیتورها را در ساعت‌های پرنور بررسی کنید."),
("مدل ساده و هماهنگ با هویت فضا","رنگ‌های خنثی و بافت‌های ساده معمولاً با محیط‌های رسمی سازگارند. در فضاهای مراجعه‌کننده‌محور، هماهنگی پرده با رنگ سازمانی و مبلمان را هم در نظر بگیرید."),
("نگهداری و دوام","در دفتر پرتردد، نظافت و دوام اهمیت زیادی دارد. روش تمیزکردن، مقاومت در برابر تغییر رنگ و دسترسی برای سرویس دوره‌ای را قبل از سفارش بپرسید."),
("اندازه‌گیری و نصب دقیق","پیش از سفارش، عرض و ارتفاع، محل عبور کابل‌ها، تجهیزات تهویه و بازشوی پنجره بررسی شود. نصب دقیق از برخورد پرده با میز و تجهیزات جلوگیری می‌کند.")
],
"faq":[("برای دفتر کار پرده زبرا بهتر است یا پارچه‌ای؟","به میزان کنترل نور، ظاهر موردنظر، ابعاد پنجره و برنامه نظافت بستگی دارد؛ هر دو می‌توانند در شرایط مناسب کاربردی باشند."),
("چطور بازتاب نور روی مانیتور را کم کنیم؟","جهت پنجره و ساعات تابش را بررسی کنید و مدلی انتخاب کنید که امکان تنظیم نور را فراهم کند."),
("برای شرکت چند پنجره را چطور یکدست کنیم؟","نوع پارچه، رنگ، ارتفاع نصب و مشخصات ریل را یکسان تعریف کنید و پیش از سفارش همه پنجره‌ها را اندازه بگیرید.")
]
},
{
"slug":"curtain-fabrics-guide","title":"راهنمای انواع پارچه پرده؛ حریر، کتان، مخمل و شانل","desc":"تفاوت پارچه‌های حریر، کتان، مخمل و شانل پرده از نظر عبور نور، بافت، پوشانندگی و نگهداری.","h1":"کدام پارچه پرده برای خانه شما مناسب است؟",
"intro":"نام پارچه به‌تنهایی برای تصمیم‌گیری کافی نیست. تراکم بافت، ترکیب الیاف، آستر، رنگ و دستور نگهداری می‌توانند نتیجه نهایی را تغییر دهند. نمونه واقعی پارچه را در نور فضای خود بررسی کنید.",
"sections":[
("حریر و تور؛ برای عبور نور","حریر و تور معمولاً نور را عبور می‌دهند و برای لایه رویی یا پنجره‌هایی که روشنایی مهم است کاربرد دارند. میزان دید از بیرون به تراکم و رنگ پارچه و اختلاف روشنایی داخل و بیرون وابسته است."),
("کتان؛ بافت طبیعی و ساده","پارچه‌های کتان‌نما و کتان می‌توانند ظاهر آرام و طبیعی ایجاد کنند. میزان چروک‌پذیری، آبرفت احتمالی و ترکیب الیاف را از فروشنده بپرسید."),
("مخمل؛ بافت سنگین‌تر","مخمل به دلیل بافت و وزن خود جلوه‌ای پرتر ایجاد می‌کند و می‌تواند پوشانندگی بیشتری داشته باشد. وزن پارچه، نیاز به ریل مناسب و شیوه نظافت آن را بررسی کنید."),
("شانل؛ بافت برجسته","شانل در برخی نمونه‌ها بافتی برجسته و نرم دارد. کیفیت و ترکیب الیاف میان تولیدکنندگان متفاوت است؛ لمس نمونه و مطالعه برچسب نگهداری ضروری است."),
("پیش از خرید چه چیزهایی را مقایسه کنیم؟","عبور نور، میزان دید، وزن، عرض پارچه، آبرفت، ثبات رنگ، روش شست‌وشو و هزینه دوخت و آستر را کنار هم بررسی کنید.")
],
"faq":[("کدام پارچه کمتر چروک می‌شود؟","این ویژگی به ترکیب الیاف و بافت بستگی دارد؛ نام عمومی پارچه به‌تنهایی کافی نیست و باید نمونه و برچسب را بررسی کرد."),
("برای پنجره آفتاب‌گیر چه پارچه‌ای بخریم؟","ثبات رنگ و توصیه سازنده درباره نور مستقیم را بررسی کنید و در صورت نیاز از آستر یا لایه محافظ مناسب کمک بگیرید."),
("آیا پارچه ضخیم همیشه نور را کامل می‌گیرد؟","خیر؛ میزان عبور نور به تراکم، رنگ، آستر و نحوه نصب وابسته است.")
]
}
]

def esc(s):
    return (s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
            .replace('"',"&quot;"))

def article_html(topic):
    url = f'{BASE}/articles/{topic["slug"]}.html'
    sections = "".join(f'<section><h2>{esc(h)}</h2><p>{esc(p)}</p></section>' for h,p in topic["sections"])
    faq = "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in topic["faq"])
    related = [
      ("curtains-living-room.html","پرده پذیرایی"),("curtains-bedroom.html","پرده اتاق خواب"),
      ("curtains-kitchen.html","پرده آشپزخانه"),("curtains-office.html","پرده اداری"),
      ("curtain-fabrics-guide.html","انواع پارچه پرده"),("../curtain-selector.html","ابزار انتخاب پرده"),
      ("installation.html","راهنمای نصب پرده"),("cleaning.html","شست‌وشوی پرده"),("pricing-guide.html","راهنمای قیمت پرده")
    ]
    links = "".join(f'<li><a href="{href}">{label}</a></li>' for href,label in related if not href.endswith(topic["slug"]+".html"))
    schema = {"@context":"https://schema.org","@type":"Article","headline":topic["title"],"description":topic["desc"],"mainEntityOfPage":url,"author":{"@type":"Organization","name":"مجله تخصصی پرده بامدار"},"publisher":{"@type":"Organization","name":"پرده‌سرای بامدار","url":BASE},"datePublished":TODAY,"dateModified":TODAY,"inLanguage":"fa-IR"}
    breadcrumb = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"خانه","item":BASE+"/"},{"@type":"ListItem","position":2,"name":"راهنمای انتخاب پرده","item":BASE+"/#curtain-guides"},{"@type":"ListItem","position":3,"name":topic["h1"],"item":url}]}
    return f'''<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(topic["title"])} | مجله پرده بامدار</title><meta name="description" content="{esc(topic["desc"])}"><link rel="canonical" href="{url}"><meta name="robots" content="index,follow"><meta property="og:type" content="article"><meta property="og:title" content="{esc(topic["title"])}"><meta property="og:description" content="{esc(topic["desc"])}"><meta property="og:url" content="{url}"><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script><script type="application/ld+json">{json.dumps(breadcrumb,ensure_ascii=False)}</script><style>
:root{{--ink:#263342;--muted:#657383;--gold:#b58a4a;--paper:#fbfaf7;--line:#e9e3d8}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font-family:Tahoma,Arial,sans-serif;line-height:2}}a{{color:#805b25}}.wrap{{max-width:900px;margin:auto;padding:22px}}header{{padding:22px 0;border-bottom:1px solid var(--line)}}header a{{text-decoration:none;font-weight:bold}}.hero{{padding:36px 0 18px}}.eyebrow{{color:var(--gold);font-size:13px;font-weight:bold}}h1{{font-size:clamp(25px,5vw,38px);line-height:1.6;margin:8px 0}}.lead{{font-size:18px;color:#465363}}main section{{padding:12px 0}}h2{{font-size:22px;margin-bottom:6px}}p{{margin:8px 0}}.tip{{background:#f1ece2;border-right:4px solid var(--gold);padding:14px 18px;border-radius:10px}}.related{{background:white;border:1px solid var(--line);border-radius:16px;padding:18px;margin:26px 0}}.related ul{{columns:2;padding-right:20px}}details{{background:white;border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:10px 0}}summary{{font-weight:bold;cursor:pointer}}.cta{{display:inline-block;background:#174b4b;color:white;padding:10px 18px;border-radius:10px;text-decoration:none;margin:8px 4px}}footer{{border-top:1px solid var(--line);margin-top:30px;padding:20px 0;color:var(--muted);font-size:14px}}@media(max-width:600px){{.wrap{{padding:16px}}.related ul{{columns:1}}}}
</style></head><body><div class="wrap"><header><a href="/">مجله تخصصی پرده بامدار</a> · <a href="/#curtain-guides">همه راهنماها</a></header><div class="hero"><div class="eyebrow">راهنمای تخصصی انتخاب پرده</div><h1>{esc(topic["h1"])}</h1><p class="lead">{esc(topic["intro"])}</p></div><main>{sections}<div class="tip"><strong>نکته خرید:</strong> پیش از سفارش، نمونه پارچه را در نور واقعی فضا ببینید و اندازه‌گیری نهایی را به فرد باتجربه بسپارید.</div><section><h2>پرسش‌های متداول</h2>{faq}</section></main><nav class="related"><h2>مطالب مرتبط</h2><ul>{links}</ul></nav><p><a class="cta" href="{BALAD}" target="_blank" rel="noopener">مشاهده پرده‌سرای بامدار در بلد</a><a class="cta" href="tel:09102193090">تماس با بامدار</a></p><footer>مجله تخصصی پرده بامدار · راهنمای انتخاب، خرید، نصب و نگهداری پرده</footer></div></body></html>'''

# Add five useful, non-duplicative topic pages.
articles = ROOT / "articles"
articles.mkdir(parents=True, exist_ok=True)
created = []
for topic in TOPICS:
    path = articles / f'{topic["slug"]}.html'
    path.write_text(article_html(topic), encoding="utf-8")
    created.append("/articles/" + path.name)

# Add a functional selector: client-side only, no collection of visitor data.
# Reuse four distinct, existing homepage gallery photographs as room-specific samples.
home_for_samples = BeautifulSoup((ROOT / "index.html").read_text(encoding="utf-8"), "html.parser")
gallery_imgs = home_for_samples.select("#galleryGrid img, .gallery img, .tile img")
if not gallery_imgs:
    gallery_imgs = home_for_samples.find_all("img")
# Keep selector samples aligned with the first 12 gallery tiles retained by the approved homepage policy.
gallery_imgs = gallery_imgs[:12]

sample_candidates = []
seen_sample_src = set()
for img in gallery_imgs:
    src = (img.get("src") or img.get("data-src") or img.get("data-original-src") or "").strip()
    if not src or src.startswith(("data:", "blob:", "javascript:")) or src in seen_sample_src:
        continue
    seen_sample_src.add(src)
    context_parts = [img.get("alt", ""), img.get("title", ""), src]
    parent = img.parent
    for _ in range(3):
        if parent is None:
            break
        context_parts.append(parent.get_text(" ", strip=True))
        context_parts.append(" ".join(parent.get("class", [])))
        parent = parent.parent
    sample_candidates.append({"src": src, "context": " ".join(context_parts).lower()})

if len(sample_candidates) < 4:
    raise SystemExit(f"Selector requires at least four distinct homepage gallery images; found {len(sample_candidates)}.")

room_terms = {
    "living": ["پذیرایی", "living", "salon", "reception"],
    "bedroom": ["اتاق خواب", "bedroom", "bed"],
    "kitchen": ["آشپزخانه", "kitchen"],
    "office": ["اداری", "دفتر کار", "office", "workspace"],
}
style_terms = {
    "modern": ["مدرن", "مینیمال", "modern", "minimal", "ساده"],
    "classic": ["کلاسیک", "سلطنتی", "classic", "luxury", "مخمل"],
    "natural": ["طبیعی", "کتان", "linen", "natural", "حریر", "sheer"],
}
selector_samples = {}
used_sample_src = set()
for room_key, room_keywords in room_terms.items():
    selector_samples[room_key] = {}
    for style_key, style_keywords in style_terms.items():
        ranked = sorted(
            sample_candidates,
            key=lambda item: (
                sum(3 for term in room_keywords if term in item["context"])
                + sum(2 for term in style_keywords if term in item["context"]),
                sum(3 for term in room_keywords if term in item["context"]),
                sum(2 for term in style_keywords if term in item["context"]),
            ),
            reverse=True,
        )
        chosen = next((item for item in ranked if item["src"] not in used_sample_src), None)
        if chosen is None:
            raise SystemExit(
                "Selector needs 12 distinct gallery images for the room/style combinations; "
                f"could not assign {room_key}/{style_key}."
            )
        used_sample_src.add(chosen["src"])
        selector_samples[room_key][style_key] = {
            "src": chosen["src"],
            "alt": (
                "نمونه تصویری پرده برای "
                + {"living": "پذیرایی", "bedroom": "اتاق خواب", "kitchen": "آشپزخانه", "office": "فضای اداری"}[room_key]
                + " با سبک "
                + {"modern": "مدرن", "classic": "کلاسیک", "natural": "طبیعی"}[style_key]
            ),
        }

selector_samples_json = json.dumps(selector_samples, ensure_ascii=False).replace("<", "\\u003c")
selector = ROOT / "curtain-selector.html"
selector.write_text(f'''<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ابزار انتخاب پرده مناسب خانه | بامدار</title><meta name="description" content="با انتخاب فضای خانه، سبک دکوراسیون، میزان نور و رنگ دلخواه، راهنمای اولیه انتخاب پرده مناسب را دریافت کنید."><link rel="canonical" href="{BASE}/curtain-selector.html"><meta name="robots" content="index,follow"><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f8f7f3;color:#263342;font-family:Tahoma,Arial,sans-serif;line-height:2}}.wrap{{max-width:820px;margin:auto;padding:22px}}.panel{{background:white;border:1px solid #e8e1d5;border-radius:18px;padding:22px;box-shadow:0 8px 28px #2633420b}}h1{{font-size:clamp(24px,5vw,34px)}}label{{display:block;font-weight:bold;margin:16px 0 6px}}select{{width:100%;padding:13px;border:1px solid #cfc7ba;border-radius:10px;background:white;font:inherit}}button,.cta{{display:inline-block;margin-top:20px;padding:12px 20px;border:0;border-radius:10px;background:#174b4b;color:white;font:inherit;text-decoration:none;cursor:pointer}}#result{{display:none;margin-top:22px;padding:18px;border-radius:14px;background:#f0ece3;border-right:4px solid #b58a4a}}#result .sample-image{{display:block;width:100%;max-height:360px;object-fit:cover;border-radius:12px;margin:12px 0}}.note{{color:#657383;font-size:14px}}a{{color:#805b25}}
</style></head><body><div class="wrap"><p><a href="/">← بازگشت به مجله بامدار</a></p><div class="panel"><p>راهنمای تعاملی بامدار</p><h1>پرده مناسب فضای خود را پیدا کنید</h1><p>چهار گزینه را انتخاب کنید تا پیشنهاد اولیه متناسب با نیازتان نمایش داده شود. این ابزار بدون ثبت یا ارسال اطلاعات شما کار می‌کند.</p><form id="selector"><label for="room">فضای موردنظر</label><select id="room"><option value="living">پذیرایی</option><option value="bedroom">اتاق خواب</option><option value="kitchen">آشپزخانه</option><option value="office">دفتر کار</option></select><label for="style">سبک دکوراسیون</label><select id="style"><option value="modern">مدرن و مینیمال</option><option value="classic">کلاسیک</option><option value="natural">طبیعی و ساده</option></select><label for="light">میزان نور پنجره</label><select id="light"><option value="high">نور زیاد و مستقیم</option><option value="medium">نور متوسط</option><option value="low">نور کم</option></select><label for="privacy">نیاز به حریم خصوصی</label><select id="privacy"><option value="high">زیاد</option><option value="medium">متوسط</option><option value="low">کم</option></select><button type="submit">نمایش پیشنهاد مناسب</button></form><section id="result" aria-live="polite"></section><p class="note">این پیشنهاد راهنمای اولیه است؛ انتخاب نهایی باید با اندازه پنجره، نمونه واقعی پارچه و شرایط نصب انجام شود.</p></div></div><script>
(function(){{var form=document.getElementById('selector'),out=document.getElementById('result');var samples={selector_samples_json};function safe(v){{return String(v).replace(/[&<>"']/g,function(c){{return {{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}}[c];}});}}form.addEventListener('submit',function(e){{e.preventDefault();var room=document.getElementById('room').value,style=document.getElementById('style').value,light=document.getElementById('light').value,privacy=document.getElementById('privacy').value;var roomText={{living:'پذیرایی',bedroom:'اتاق خواب',kitchen:'آشپزخانه',office:'دفتر کار'}}[room];var fabric=room==='kitchen'?'پارچه سبک و قابل شست‌وشو با مدل جمع‌وجور':room==='office'?'پرده زبرا به‌عنوان گزینه اصلی؛ پرده شید رول به‌عنوان جایگزین ساده و یکدست برای کنترل تابش نمایشگر':'ترکیب پارچه اصلی با یک لایه نازک برای انعطاف در نور';if(room==='bedroom'&&privacy==='high')fabric='پارچه ضخیم‌تر یا آستردار برای کنترل نور و حفظ حریم خصوصی';if(room==='living'&&style==='classic')fabric='پارچه بافت‌دار یا مخمل با چین متناسب و رنگ هماهنگ با مبلمان';if(room==='living'&&style==='modern')fabric='پارچه ساده، حریر یا کتان با خطوط تمیز';if(light==='high'&&room!=='kitchen')fabric+='؛ آستر یا لایه قابل تنظیم را هم بررسی کنید';if(light==='low')fabric+='؛ رنگ‌های روشن و بافت سبک را در نمونه واقعی بررسی کنید';var privacyText=privacy==='high'?'پوشش کناره‌ها و آستر مناسب را بررسی کنید.':privacy==='medium'?'مدل دولایه می‌تواند انعطاف بیشتری بدهد.':'لایه نازک‌تر با عبور نور بیشتر را بررسی کنید.';var officeNote=room==='office'?'<p><strong>پیشنهاد ویژه فضای اداری:</strong> زبرا با تنظیم نوارهای پارچه‌ای، گزینه پیشنهادی اول برای تغییر میزان نور و حفظ دید است؛ شید رول، به‌ویژه در نوع اسکرین برای کاهش تابش و حفظ روشنایی، جایگزین مناسبی است. اگر تاریکی و پوشش بیشتر لازم دارید، شید بلک‌اوت را بررسی کنید. انتخاب نهایی را با جهت پنجره و بازتاب مانیتور بسنجید.</p>':'';var sample=samples[room][style];out.innerHTML='<h2>پیشنهاد اولیه برای '+safe(roomText)+'</h2><p><strong>مدل و جنس پیشنهادی:</strong> '+safe(fabric)+'.</p>'+officeNote+'<p><strong>حریم خصوصی:</strong> '+safe(privacyText)+'</p><img class="sample-image" src="'+safe(sample.src)+'" alt="'+safe(sample.alt)+'" loading="lazy" decoding="async"><p><strong>نمونه تصویری:</strong> تصویری از گالری فعلی بامدار برای الهام از انتخاب پرده.</p><p><strong>قدم بعدی:</strong> اندازه عرض و ارتفاع پنجره را ثبت کنید، نمونه پارچه را در نور واقعی ببینید و روش شست‌وشو را بپرسید.</p><p><a href="/articles/curtain-fabrics-guide.html">مقایسه انواع پارچه پرده</a> · <a href="/articles/'+(room==='bedroom'?'curtains-bedroom':room==='kitchen'?'curtains-kitchen':room==='office'?'curtains-office':'curtains-living-room')+'.html">مطالعه راهنمای '+safe(roomText)+'</a></p>';out.style.display='block';out.scrollIntoView({{behavior:'smooth',block:'nearest'}});}});}})();
</script></body></html>''', encoding="utf-8")
created.append("/curtain-selector.html")
# Add a discoverable hub to the homepage without replacing existing sections or gallery.
home = ROOT / "index.html"
html = home.read_text(encoding="utf-8")
if 'id="curtain-guides"' not in html:
    cards = "".join(f'<a class="bamdar-guide-card" href="{url}"><strong>{label}</strong><span>{desc}</span></a>' for url,label,desc in [
      ("/articles/curtains-living-room.html","پرده پذیرایی","انتخاب مدل، رنگ و پارچه"),
      ("/articles/curtains-bedroom.html","پرده اتاق خواب","کنترل نور و آرامش"),
      ("/articles/curtains-kitchen.html","پرده آشپزخانه","نظافت و انتخاب کاربردی"),
      ("/articles/curtains-office.html","پرده اداری","کنترل تابش و ظاهر حرفه‌ای"),
      ("/articles/curtain-fabrics-guide.html","انواع پارچه پرده","حریر، کتان، مخمل و شانل"),
      ("/curtain-selector.html","ابزار انتخاب پرده","پیشنهاد اولیه در چند مرحله"),
    ])
    hub = f'''<section id="curtain-guides" aria-labelledby="curtain-guides-title" style="max-width:1100px;margin:36px auto;padding:24px;direction:rtl"><style>#curtain-guides .bamdar-guide-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}}#curtain-guides .bamdar-guide-card{{display:flex;flex-direction:column;gap:6px;padding:16px;border:1px solid #e7dfd1;border-radius:14px;background:#fff;color:inherit;text-decoration:none;box-shadow:0 5px 18px #17212d0b}}#curtain-guides .bamdar-guide-card strong{{color:#805b25}}#curtain-guides .bamdar-guide-card span{{font-size:14px;color:#657383}}</style><p>راهنمای تخصصی بامدار</p><h2 id="curtain-guides-title">راهنمای انتخاب پرده بر اساس فضای خانه</h2><p>برای انتخاب دقیق‌تر، راهنمای فضای موردنظر را بخوانید یا از ابزار انتخاب پرده استفاده کنید.</p><div class="bamdar-guide-grid">{cards}</div><p style="margin-top:16px"><a href="/articles/installation.html">نصب پرده</a> · <a href="/articles/cleaning.html">شست‌وشوی پرده</a> · <a href="/articles/pricing-guide.html">راهنمای قیمت پرده در پردیس</a></p></section>'''
    if re.search(r'<footer\b', html, re.I):
        html = re.sub(r'<footer\b', hub + '<footer', html, count=1, flags=re.I)
    elif re.search(r'</body\s*>', html, re.I):
        html = re.sub(r'</body>', hub + '</body>', html, count=1, flags=re.I)
    else:
        raise SystemExit("Homepage has no safe insertion point for the guide hub.")
    home.write_text(html, encoding="utf-8")

# Add contextual links from existing articles to the new topic hub, preserving existing copy.
for filename in ["buying-guide.html","installation.html","cleaning.html","pricing-guide.html"]:
    path = articles / filename
    if not path.is_file():
        continue
    source = path.read_text(encoding="utf-8")
    if 'class="bamdar-topic-links"' in source:
        continue
    links = ''.join(f'<li><a href="{u}">{t}</a></li>' for u,t in [
      ("curtains-living-room.html","راهنمای پرده پذیرایی"),
      ("curtains-bedroom.html","راهنمای پرده اتاق خواب"),
      ("curtains-kitchen.html","راهنمای پرده آشپزخانه"),
      ("curtain-fabrics-guide.html","راهنمای انواع پارچه پرده"),
      ("../curtain-selector.html","ابزار انتخاب پرده")
    ])
    block = '<nav class="bamdar-topic-links" aria-label="راهنماهای انتخاب پرده"><h2>راهنماهای انتخاب پرده</h2><ul>'+links+'</ul></nav>'
    source = re.sub(r'</body\s*>', block+'</body>', source, count=1, flags=re.I)
    path.write_text(source, encoding="utf-8")

# Add the new canonical URLs to the existing sitemap; keep every prior URL and image entry.
sitemap = ROOT / "sitemap.xml"
tree = ET.parse(sitemap)
root = tree.getroot()
ns = {"sm":"http://www.sitemaps.org/schemas/sitemap/0.9"}
existing = {el.text for el in root.findall(".//sm:loc", ns)}
for path in created:
    url = BASE + path
    if url in existing:
        continue
    item = ET.SubElement(root, "{http://www.sitemaps.org/schemas/sitemap/0.9}url")
    ET.SubElement(item, "{http://www.sitemaps.org/schemas/sitemap/0.9}loc").text = url
    ET.SubElement(item, "{http://www.sitemaps.org/schemas/sitemap/0.9}lastmod").text = TODAY
tree.write(sitemap, encoding="utf-8", xml_declaration=True)

# Hard checks: canonical URLs, indexability, structured data and all sitemap entries.
for topic in TOPICS:
    page = articles / f'{topic["slug"]}.html'
    soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
    assert soup.title and soup.find("h1") and soup.find("link", rel="canonical")
    assert soup.find("link", rel="canonical")["href"] == BASE + "/articles/" + page.name
    assert len(soup.find_all("script", type="application/ld+json")) == 2
    assert soup.find("meta", attrs={"name":"description"})
selector_soup = BeautifulSoup(selector.read_text(encoding="utf-8"), "html.parser")
assert selector_soup.find("form", id="selector") and selector_soup.find("script")
selector_script = selector_soup.find("script").get_text()
assert "پرده زبرا به‌عنوان گزینه اصلی" in selector_script
assert "شید رول" in selector_script and "فضای اداری" in selector_script
home_soup = BeautifulSoup(home.read_text(encoding="utf-8"), "html.parser")
assert home_soup.find(id="curtain-guides")
sitemap_urls = {el.text for el in root.findall(".//sm:loc", ns)}
for path in created:
    assert BASE + path in sitemap_urls, "Missing sitemap URL: " + path

report = {"created_pages":created,"topic_guides":len(TOPICS),"interactive_selector":True,"selector_sample_images":len(used_sample_src),"selector_sample_image_sources":sorted(used_sample_src),"homepage_hub":True,"sitemap_urls_added":len(created),"existing_pages_preserved":True}
Path("curtain-topic-hub-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
