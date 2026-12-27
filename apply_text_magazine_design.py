from pathlib import Path
from bs4 import BeautifulSoup
import re
import xml.etree.ElementTree as ET

ROOT = Path("public/bamdar-curtain-magazine")
HOME = ROOT / "index.html"
INSTALL = ROOT / "articles" / "installation.html"
SITEMAP = ROOT / "sitemap.xml"

if not HOME.is_file() or not INSTALL.is_file():
    raise SystemExit("Required homepage or installation article is missing.")

CSS = r"""
/* BAMDAR TEXT MAGAZINE — editorial layout; interactive controls intentionally untouched */
:root{--bm-ink:#202a35;--bm-muted:#647181;--bm-paper:#fbfaf7;--bm-line:#e6e1d8;--bm-accent:#9a6b32;--bm-soft:#f2eee7}
html{scroll-behavior:smooth}
body{background:var(--bm-paper)!important;color:var(--bm-ink)!important;font-family:Tahoma,"Vazirmatn",Arial,sans-serif!important;line-height:2!important}
header{border-bottom:1px solid var(--bm-line)!important;background:rgba(251,250,247,.97)!important}
main{width:min(100% - 32px,1120px)!important;margin-inline:auto!important}
main h1{font-size:clamp(1.8rem,4vw,2.7rem)!important;line-height:1.55!important;letter-spacing:-.035em}
main h2{font-size:clamp(1.35rem,3vw,1.8rem)!important;line-height:1.65!important;border-bottom:1px solid var(--bm-line);padding-bottom:.45rem;margin-top:2.2rem}
main h3{font-size:1.12rem!important;line-height:1.8!important}
main p,main li{font-size:1rem!important;line-height:2.15!important}
main p{max-width:78ch}
main article,main section,main .article-content,main .content{border-color:var(--bm-line)}
main article{max-width:900px;margin-inline:auto}
main article img,main section img{max-width:100%;height:auto}
main a:not([class*="button"]){text-underline-offset:4px;text-decoration-thickness:1px}
.bm-magazine-intro{max-width:1120px;margin:1.25rem auto 2rem;padding:clamp(1.2rem,4vw,2.4rem);background:linear-gradient(135deg,#f3eee5,#fffdfa);border:1px solid var(--bm-line);border-right:4px solid var(--bm-accent);border-radius:16px}
.bm-magazine-kicker{font-size:.78rem;letter-spacing:.08em;color:var(--bm-accent);font-weight:700}
.bm-magazine-intro h2{border:0;margin:.35rem 0;font-size:clamp(1.45rem,3vw,2rem)}
.bm-magazine-intro p{margin:.35rem 0;color:var(--bm-muted)}
.bm-magazine-index{max-width:1120px;margin:2rem auto;padding:0}
.bm-magazine-index h2{font-size:1.35rem;border-bottom:2px solid var(--bm-ink);padding-bottom:.5rem}
.bm-magazine-index-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:12px}
.bm-magazine-index a{display:block;padding:1rem 1.1rem;background:#fff;border:1px solid var(--bm-line);border-radius:12px;color:var(--bm-ink);text-decoration:none;font-weight:700;transition:border-color .15s,transform .15s}
.bm-magazine-index a:hover{border-color:var(--bm-accent);transform:translateY(-2px)}
.bm-magazine-index a small{display:block;color:var(--bm-muted);font-weight:400;margin-top:.25rem}
.bm-guide{max-width:900px;margin:2.5rem auto;padding:clamp(1rem,3vw,2rem);background:#fff;border:1px solid var(--bm-line);border-radius:16px}
.bm-guide .bm-guide-lead{font-size:1.08rem;color:#465363}
.bm-guide h2{margin-top:2rem}
.bm-guide h3{margin-top:1.35rem}
.bm-guide table{width:100%;border-collapse:collapse;display:block;overflow-x:auto}
.bm-guide th,.bm-guide td{border:1px solid var(--bm-line);padding:.65rem;text-align:right;vertical-align:top}
.bm-guide th{background:var(--bm-soft)}
.bm-guide li{margin:.35rem 0}
@media(max-width:600px){main{width:min(100% - 22px,1120px)!important}.bm-magazine-intro{margin:1rem 0 1.5rem;border-radius:12px}.bm-magazine-index{margin:1.5rem 0}.bm-guide{padding:1rem;border-radius:12px}}
"""

def ensure_style(soup):
    head = soup.head
    if head is None:
        raise SystemExit("HTML head element is missing.")
    old = head.find("style", id="bamdar-text-magazine-theme")
    if old:
        old.string = CSS
    else:
        style = soup.new_tag("style", id="bamdar-text-magazine-theme")
        style.string = CSS
        head.append(style)

def control_fingerprint(soup):
    selectors = ["button", "input[type=button]", "input[type=submit]", "[role=button]", "[data-bs-toggle]", "[aria-controls]"]
    return sorted((el.name, el.get("id",""), el.get("class",[]).__str__(), el.get("aria-label",""), el.get("href","")) for sel in selectors for el in soup.select(sel))

def page_entries():
    entries=[]
    if SITEMAP.is_file():
        try:
            root=ET.parse(SITEMAP).getroot()
            for node in root.iter():
                if node.tag.endswith("}loc") and node.text:
                    url=node.text.strip()
                    if url.rstrip("/")=="https://bamdarparde.ir" or url.rstrip("/")=="https://bamdarparde.ir/index.html":
                        continue
                    if url.startswith("https://bamdarparde.ir/") and url.lower().endswith(".html"):
                        path=ROOT / url.split("https://bamdarparde.ir/",1)[1]
                        if path.is_file():
                            page=BeautifulSoup(path.read_text(encoding="utf-8"),"html.parser")
                            title=(page.title.get_text(" ",strip=True) if page.title else "")
                            h1=page.find("h1")
                            label=(h1.get_text(" ",strip=True) if h1 else title) or path.stem
                            entries.append((url,label))
        except Exception as exc:
            raise SystemExit(f"Cannot read article sitemap: {exc}")
    seen=set(); result=[]
    for item in entries:
        if item[0] not in seen:
            seen.add(item[0]); result.append(item)
    return result

def build_home():
    soup=BeautifulSoup(HOME.read_text(encoding="utf-8"),"html.parser")
    before=control_fingerprint(soup)
    ensure_style(soup)
    if not soup.select_one(".bm-magazine-intro"):
        intro=BeautifulSoup("""
<section class="bm-magazine-intro" aria-label="معرفی مجله">
 <div class="bm-magazine-kicker">مجله فروشگاه پرده بامدار · راهنمای انتخاب و نگهداری پرده</div>
 <h2>دانشنامه کاربردی پرده و دکوراسیون پنجره</h2>
 <p>راهنماهای تخصصی و کاربردی برای انتخاب، اندازه‌گیری، خرید، نصب، شست‌وشو و نگهداری پرده؛ با تمرکز بر نیازهای خانه‌ها و خدمات پرده در پردیس.</p>
</section>
""","html.parser").section
        main=soup.find("main") or soup.body
        if main:
            main.insert(0,intro)
    entries=page_entries()
    if entries and not soup.select_one(".bm-magazine-index"):
        cards="".join(f'<a href="{url}">{label}<small>مطالعه مقاله و راهنمای تخصصی</small></a>' for url,label in entries)
        block=BeautifulSoup(f'<section class="bm-magazine-index" aria-label="فهرست مقالات"><h2>فهرست مطالب مجله</h2><div class="bm-magazine-index-grid">{cards}</div></section>',"html.parser").section
        main=soup.find("main") or soup.body
        if main: main.append(block)
    after=control_fingerprint(soup)
    if before!=after:
        raise SystemExit("Interactive controls changed while applying magazine layout.")
    HOME.write_text(str(soup),encoding="utf-8")
    print(f"TEXT_MAGAZINE_HOME=PASS; article_links={len(entries)}; existing_controls_preserved={len(before)}")

GUIDE = r"""
<section class="bm-guide" id="bamdar-complete-installation-guide" aria-label="راهنمای جامع متنی نصب پرده">
 <div class="bm-magazine-kicker">راهنمای فنی و اجرایی · آموزش گام‌به‌گام</div>
 <h2>آموزش جامع نصب پرده؛ از اندازه‌گیری تا تنظیم نهایی</h2>
 <p class="bm-guide-lead">نصب دقیق پرده فقط به سوراخ‌کاری و بستن پایه محدود نیست. انتخاب محل درست، اندازه‌گیری اصولی، شناخت نوع دیوار و یراق‌آلات و کنترل تراز، هم ظاهر پرده را بهتر می‌کند و هم از افتادگی، گیرکردن و آسیب به دیوار جلوگیری می‌کند. این راهنما مراحل عمومی نصب را توضیح می‌دهد و تفاوت روش‌های رایج را جداگانه بررسی می‌کند.</p>

 <h2>۱. شناخت نوع پرده و سازوکار آن</h2>
 <p>پیش از خرید یراق یا شروع کار، نوع پرده را مشخص کنید؛ زیرا محل پایه‌ها، فاصله از دیوار، نوع پیچ و روش تنظیم در مدل‌های مختلف یکسان نیست.</p>
 <ul>
  <li><strong>پرده پارچه‌ای ریلی:</strong> پارچه روی قلاب یا گیره به ریل متصل می‌شود و حرکت آن با قرقره یا کشش دستی انجام می‌گیرد. ریل باید در تمام طول، تراز و بدون پیچش باشد.</li>
  <li><strong>پرده پانچ:</strong> حلقه‌های پانچ از میل‌پرده عبور می‌کنند. قطر میل‌پرده باید با حلقه‌ها سازگار باشد و بست‌های انتهایی مانع خروج پرده شوند.</li>
  <li><strong>پرده زبرا:</strong> دو لایه پارچه با نوارهای شفاف و مات در کنار هم حرکت می‌کنند. تراز بودن قاب و نصب صحیح زنجیر یا مکانیزم، برای حرکت یکنواخت ضروری است.</li>
  <li><strong>پرده شید و رول:</strong> پارچه به دور لوله جمع می‌شود. جهت نصب، محل براکت‌ها و فضای لازم برای حرکت زنجیر یا موتور باید پیش از سوراخ‌کاری بررسی شود.</li>
  <li><strong>پرده مینیمال و دکوراتیو:</strong> ظاهر ساده به اجرای دقیق نیاز دارد؛ هم‌راستایی ریل، فاصله یکنواخت از سقف و جمع‌شدن مرتب پارچه اهمیت زیادی دارد.</li>
  <li><strong>پرده کرکره‌ای:</strong> تیغه‌ها باید آزادانه بچرخند و بالا و پایین رفتن مجموعه بدون گیر انجام شود. مکانیزم کنترل و سمت نصب آن را از ابتدا تعیین کنید.</li>
 </ul>

 <h2>۲. ابزار و لوازم مورد نیاز</h2>
 <ul>
  <li>متر فلزی سالم و مداد برای اندازه‌گذاری؛</li>
  <li>تراز دستی یا تراز لیزری برای تعیین خط افقی؛</li>
  <li>دریل مناسب جنس دیوار، مته متناسب با رول‌پلاک و پیچ‌گوشتی؛</li>
  <li>پیچ و رول‌پلاک متناسب با بتن، آجر، بلوک یا نوع زیرسازی؛</li>
  <li>نردبان ایمن، عینک محافظ و در صورت نیاز ماسک گردوغبار؛</li>
  <li>براکت، ریل یا میل‌پرده، اتصالات، درپوش و قطعات کنترل مخصوص همان مدل.</li>
 </ul>
 <p>پیچ و رول‌پلاک را صرفاً بر اساس ظاهر انتخاب نکنید. برای سقف کاذب، دیوار توخالی یا محل‌هایی که بار بیشتری تحمل می‌کنند، باید زیرسازی و اتصال مناسب وجود داشته باشد. در صورت نامشخص بودن مسیر سیم برق یا لوله، پیش از سوراخ‌کاری از دستگاه آشکارساز یا نظر متخصص استفاده کنید.</p>

 <h2>۳. اندازه‌گیری صحیح پنجره</h2>
 <h3>عرض نصب</h3>
 <p>عرض پنجره را در بالا، وسط و پایین اندازه بگیرید؛ دیوارها همیشه کاملاً گونیا نیستند. برای نصب بیرون قاب، فضای کناری لازم برای پوشاندن لبه‌ها و جلوگیری از ورود نور را در نظر بگیرید. برای نصب داخل قاب، کوچک‌ترین اندازه قابل استفاده را مبنا قرار دهید و فضای لازم برای حرکت آزاد پرده و براکت‌ها را از دستور سازنده کم کنید.</p>
 <h3>ارتفاع نصب</h3>
 <p>ارتفاع را از محل واقعی نصب ریل یا براکت تا نقطه پایان مورد نظر اندازه بگیرید. برای پرده بلند، فاصله از کف را در چند نقطه بررسی کنید؛ کف ممکن است شیب داشته باشد. پیش از سفارش دوخت، نوع سربند، نوار، حلقه، چین و میزان جمع‌شدن پارچه را مشخص کنید.</p>
 <h3>ثبت اندازه‌ها</h3>
 <p>اندازه نهایی را همراه با محل اندازه‌گیری، نوع نصب (داخل قاب، روی دیوار یا سقف)، سمت بازشو و سمت زنجیر یادداشت کنید. اندازه‌گیری را دوباره کنترل کنید و اندازه خام را با اندازه سفارش پارچه یا ریل اشتباه نگیرید؛ مقدار اضافه یا کسر باید مطابق نوع پرده و دستور سازنده تعیین شود.</p>

 <h2>۴. انتخاب محل نصب و آماده‌سازی</h2>
 <ol>
  <li>پنجره، دستگیره، بازشوها، شوفاژ، قرنیز و مسیر رفت‌وآمد پرده را بررسی کنید.</li>
  <li>مشخص کنید ریل روی سقف، دیوار یا داخل قاب نصب می‌شود و فضای کافی برای حرکت پرده وجود دارد.</li>
  <li>محل براکت‌ها را با توجه به دستور سازنده و وزن مجموعه علامت بزنید؛ فاصله تکیه‌گاه‌ها نباید از حد مجاز ریل بیشتر باشد.</li>
  <li>با تراز، خط نصب را کنترل کنید و فاصله دو انتها تا لبه پنجره را مقایسه کنید.</li>
  <li>پیش از سوراخ‌کاری، محل عبور احتمالی سیم، لوله و تأسیسات را بررسی کنید.</li>
  <li>سطح کار را خلوت کنید و نردبان را روی سطح محکم و هموار قرار دهید.</li>
 </ol>

 <h2>۵. نصب ریل و میل‌پرده پارچه‌ای</h2>
 <ol>
  <li>براکت‌ها و نقاط اتصال را طبق الگوی سازنده علامت‌گذاری کنید.</li>
  <li>با مته مناسب، سوراخ‌ها را عمود و در عمق لازم ایجاد کنید؛ قطر مته باید با رول‌پلاک هماهنگ باشد.</li>
  <li>رول‌پلاک مناسب را بدون آسیب به دیوار در محل قرار دهید و براکت‌ها را محکم کنید.</li>
  <li>ریل را در بست‌ها جا بزنید و قفل‌ها یا پیچ‌های نگهدارنده را ببندید.</li>
  <li>قرقره‌ها، استاپرها و قطعات انتهایی را کنترل کنید تا از خروج ناخواسته گیره‌ها جلوگیری شود.</li>
  <li>پارچه را با فاصله‌های یکنواخت آویزان کنید و حرکت آن را در تمام طول آزمایش کنید.</li>
 </ol>
 <p>در میل‌پرده پانچ، ابتدا پایه‌ها را تراز کنید، سپس میل را در پایه قرار دهید و حلقه‌های پانچ را بدون فشار از آن عبور دهید. وزن پارچه نباید باعث خمیدگی میل یا لق‌شدن پایه‌ها شود.</p>

 <h2>۶. نصب پرده زبرا و شید</h2>
 <ol>
  <li>جهت نصب و محل کنترل زنجیر یا موتور را پیش از نصب مشخص کنید.</li>
  <li>براکت‌های چپ و راست را مطابق علامت‌های سازنده و در یک راستا نصب کنید.</li>
  <li>مجموعه لوله و پارچه را در براکت‌ها جا بزنید و قفل ایمنی را فعال کنید.</li>
  <li>زنجیر، گیربکس یا موتور را بدون پیچ‌خوردگی و کشش نامتعارف تنظیم کنید.</li>
  <li>پرده را چند بار تا انتها پایین و بالا ببرید و از حرکت مستقیم و بدون تماس با دستگیره یا قاب مطمئن شوید.</li>
  <li>در زبرا، هم‌پوشانی نوارهای مات و شفاف را بررسی کنید؛ در شید، جمع‌شدن پارچه باید صاف و بدون انحراف باشد.</li>
 </ol>
 <p>اگر پرده برقی است، اتصال برق و تنظیم حد توقف باید مطابق دفترچه همان موتور و توسط فرد دارای صلاحیت انجام شود. سیم را در معرض کشش، لبه تیز یا رطوبت قرار ندهید.</p>

 <h2>۷. نصب کرکره و پرده‌های خاص</h2>
 <p>در کرکره افقی یا عمودی، ابتدا جهت بازشو و سمت کنترل را مشخص کنید. براکت‌ها باید هم‌راستا باشند و بدنه یا ریل بالایی بدون تاب در جای خود قفل شود. پس از نصب، تیغه‌ها را با کنترل مخصوص بچرخانید و بالا و پایین رفتن را آزمایش کنید. در پرده‌های سنگین، سقفی یا دهانه‌های عریض، تعداد و نوع تکیه‌گاه باید بر اساس وزن و دستور سازنده تعیین شود؛ از افزایش خودسرانه فاصله پایه‌ها خودداری کنید.</p>

 <h2>۸. کنترل کیفیت پس از نصب</h2>
 <ul>
  <li>ریل یا قاب در تمام طول تراز و بدون لقی باشد.</li>
  <li>پیچ‌ها و براکت‌ها محکم باشند و دیوار اطراف اتصال ترک نخورده باشد.</li>
  <li>پرده بدون گیرکردن، صدای غیرعادی یا انحراف حرکت کند.</li>
  <li>پارچه در حالت بسته، چین و افتادگی یکنواخت داشته باشد و با کف یا شوفاژ برخورد نکند.</li>
  <li>زنجیر و طناب کنترل در دسترس کودک نباشد؛ تجهیزات ایمنی مهار زنجیر طبق استاندارد محصول نصب شوند.</li>
  <li>تمام قطعات اضافه، لبه‌های تیز و گردوغبار محل کار جمع‌آوری شوند.</li>
 </ul>

 <h2>۹. خطاهای رایج و روش پیشگیری</h2>
 <ul>
  <li><strong>اندازه‌گیری فقط در یک نقطه:</strong> عرض و ارتفاع را در چند نقطه کنترل کنید.</li>
  <li><strong>نصب بدون تراز:</strong> پیش از سوراخ‌کاری خط نصب را کنترل کنید؛ اصلاح کجی پس از نصب دشوارتر است.</li>
  <li><strong>رول‌پلاک نامناسب:</strong> اتصال باید با جنس دیوار و وزن پرده سازگار باشد.</li>
  <li><strong>فاصله نامناسب براکت‌ها:</strong> الگوی سازنده و وزن واقعی پرده را مبنا قرار دهید.</li>
  <li><strong>نادیده گرفتن دستگیره و بازشو:</strong> حرکت پرده را پیش از تثبیت محل پایه‌ها شبیه‌سازی کنید.</li>
  <li><strong>کشیدن پرده از پارچه یا تیغه:</strong> از زنجیر، بند یا دسته کنترل مخصوص استفاده کنید.</li>
  <li><strong>تنظیم خودسرانه موتور:</strong> حدود حرکت و اتصالات برقی را مطابق دستورالعمل محصول تنظیم کنید.</li>
 </ul>

 <h2>۱۰. نگهداری و عیب‌یابی اولیه</h2>
 <p>گردوغبار ریل و قطعات متحرک را به‌صورت دوره‌ای با برس نرم یا دستمال مناسب پاک کنید. برای شست‌وشوی پارچه، دستور مراقبت همان پارچه را رعایت کنید و از مواد شوینده قوی یا خیس‌کردن مکانیزم خودداری کنید. اگر ریل صدا می‌دهد، ابتدا وجود گردوغبار، جسم خارجی یا تراز نبودن را بررسی کنید؛ روغن‌کاری فقط در صورت توصیه سازنده انجام شود. اگر پایه لق شده، استفاده را متوقف کنید تا اتصال و زیرسازی بررسی شود.</p>

 <h2>۱۱. نکات ایمنی مهم</h2>
 <p>هنگام کار در ارتفاع از نردبان سالم استفاده کنید و روی صندلی یا وسایل ناپایدار نایستید. عینک محافظ بزنید و پیش از سوراخ‌کاری مسیر تأسیسات را بررسی کنید. نصب روی سقف کاذب یا دیوارهای ضعیف نیازمند اتصال به زیرسازی مناسب است. پرده‌های زنجیردار باید تجهیزات مهار و ایمنی کودک داشته باشند. برای پرده‌های برقی، کار روی سیم‌کشی و تنظیم موتور را به متخصص بسپارید.</p>

 <h2>۱۲. چه زمانی نصب را به نصاب بسپاریم؟</h2>
 <p>اگر دهانه بزرگ یا مرتفع است، پرده وزن زیادی دارد، سقف کاذب یا دیوار توخالی است، محل عبور تأسیسات مشخص نیست، یا پرده موتور برقی دارد، اجرای کار توسط نصاب حرفه‌ای ایمن‌تر است. نصاب می‌تواند نوع اتصال را متناسب با زیرسازی انتخاب کند و پس از نصب، حرکت و تراز مجموعه را کنترل کند.</p>
 <p><strong>جمع‌بندی:</strong> نتیجه تمیز و بادوام از سه اصل به دست می‌آید: اندازه‌گیری دقیق، انتخاب اتصال متناسب با محل نصب و کنترل عملکرد پس از اجرا. اگر در هر مرحله درباره جنس دیوار، نوع یراق یا ایمنی اتصال تردید دارید، پیش از سوراخ‌کاری از متخصص کمک بگیرید.</p>
</section>
"""

def build_installation():
    soup=BeautifulSoup(INSTALL.read_text(encoding="utf-8"),"html.parser")
    before=control_fingerprint(soup)
    ensure_style(soup)
    old=soup.select_one("#bamdar-complete-installation-guide")
    if old: old.decompose()
    guide=BeautifulSoup(GUIDE,"html.parser").section
    article=soup.find("article") or soup.find("main") or soup.body
    if article is None:
        raise SystemExit("Installation article content container is missing.")
    article.append(guide)
    after=control_fingerprint(soup)
    if before!=after:
        raise SystemExit("Interactive controls changed while adding installation guide.")
    INSTALL.write_text(str(soup),encoding="utf-8")
    text_content=guide.get_text(" ",strip=True)
    if len(text_content)<6500:
        raise SystemExit("Installation text guide unexpectedly short.")
    print(f"COMPLETE_TEXT_INSTALLATION_GUIDE=PASS; chars={len(text_content)}; existing_controls_preserved={len(before)}")

build_home()
build_installation()
print("TEXT_MAGAZINE_TRANSFORMATION=PASS; all original article pages retained; interactive controls preserved.")
