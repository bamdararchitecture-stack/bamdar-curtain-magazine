from pathlib import Path
import json
import re
import xml.etree.ElementTree as ET
from datetime import date

SITE_DIR = Path("public/bamdar-curtain-magazine")
ARTICLE_DIR = SITE_DIR / "articles"
ARTICLE_DIR.mkdir(parents=True, exist_ok=True)
ARTICLE_PATH = ARTICLE_DIR / "pardis-city-phases.html"
CANONICAL = "https://bamdarparde.ir/articles/pardis-city-phases.html"
TODAY = "2026-12-26"
PUBLISHED = "2026-12-25"

if not (SITE_DIR / "index.html").is_file():
    raise SystemExit("Pardis guide builder: published homepage is missing.")
if not (SITE_DIR / "sitemap.xml").is_file():
    raise SystemExit("Pardis guide builder: sitemap.xml is missing.")

title = "شهر پردیس کجاست؟ معرفی فازهای ۱ تا ۱۲ و نقشه پردیس | بامدار"
description = "شهر پردیس کجاست؟ راهنمای نقشه شهر پردیس، معرفی فازهای ۱ تا ۱۲، تفاوت مناطق مسکونی و صنعتی، امکانات شهری، مسیرهای دسترسی و نکات انتخاب محل سکونت در پردیس."

body = r"""
<article class="pardis-city-guide" dir="rtl" lang="fa">
<header class="article-header">
<p class="eyebrow">راهنمای زندگی و محله‌های پردیس</p>
<h1>شهر پردیس کجاست؟ نقشه و معرفی فازهای ۱ تا ۱۲، امکانات و دسترسی‌ها</h1>
<p class="lead">اگر می‌خواهید شهر جدید پردیس را بهتر بشناسید، این راهنما موقعیت شهر در شرق استان تهران، نقشه و محدوده فازهای ۱ تا ۱۲، تفاوت فازهای مسکونی و غیرمسکونی، مسیرهای دسترسی و نکاتی برای بررسی امکانات و زندگی روزمره را مرور می‌کند. در پایان نیز راهنمای کوتاهی برای انتخاب خدمات و دکوراسیون خانه در پردیس آمده است.</p>
<p class="updated">آخرین بازبینی محتوایی: ۶ دی ۱۴۰۵</p>
</header>

<nav class="article-toc" aria-label="فهرست مطالب">
<strong>در این راهنما می‌خوانید</strong>
<ul>
<li><a href="#pardis-location">پردیس کجاست؟</a></li>
<li><a href="#pardis-map">نقشه جامع و راهنمای موقعیت فازها</a></li>
<li><a href="#phase-numbering">پردیس چند فاز دارد؟</a></li>
<li><a href="#phases">معرفی فازهای پردیس</a></li>
<li><a href="#access">دسترسی و رفت‌وآمد</a></li>
<li><a href="#pardis-local-searches">امکانات و خدمات در پردیس</a></li>
<li><a href="#living">نکات انتخاب خانه و دکوراسیون</a></li>
<li><a href="#faq">پرسش‌های متداول</a></li>
</ul>
</nav>

<section id="pardis-location">
<h2>شهر پردیس کجاست و چه ویژگی‌هایی دارد؟</h2>
<p>شهر جدید پردیس در شرق استان تهران و در مسیر تهران به دماوند قرار دارد و مرکز شهرستان پردیس است. این شهر در دامنه‌های جنوبی البرز و در محدوده‌ای کوهپایه‌ای شکل گرفته است. فاصله و زمان رفت‌وآمد به تهران با توجه به نقطه شروع و پایان مسیر، مسیر انتخابی و وضعیت ترافیک تغییر می‌کند؛ بنابراین برای برنامه‌ریزی سفر، زمان و مسیر روز را در نقشه مسیریابی بررسی کنید.</p>
<p>ارتفاع نسبتاً زیاد و قرارگیری در دامنه کوهستان باعث می‌شود شرایط آب‌وهوایی پردیس با بخش‌های مرکزی تهران یکسان نباشد؛ زمستان‌ها معمولاً سردتر است و در انتخاب مصالح، پنجره، پوشش کف و پرده بهتر است به عایق‌بودن و کنترل نور توجه شود. پردیس در کنار بافت‌های مسکونی، بخش‌های آموزشی، پژوهشی و صنعتی نیز دارد؛ بنابراین همه فازها ماهیت یکسانی ندارند.</p>
<p>نکته مهم این است که «شهر پردیس» را نباید با «شهرستان پردیس» یکی دانست. شهرستان، محدوده اداری بزرگ‌تری است و شهرهای دیگری مانند بومهن و نواحی پیرامونی را نیز در بر می‌گیرد؛ اما وقتی ساکنان از فازهای پردیس صحبت می‌کنند، معمولاً منظورشان فازهای شهر جدید پردیس است.</p>
</section>

<section id="pardis-map" class="pardis-map-section">
<h2>نقشه جامع شهر پردیس و راهنمای موقعیت فازها</h2>
<p>برای دیدن بافت شهری، خیابان‌ها و موقعیت کلی پردیس، نقشه تعاملی زیر را باز کنید. می‌توانید روی نقشه بزرگ‌نمایی کنید و با جابه‌جایی نقشه، محدوده‌های اطراف شهر را هم ببینید.</p>
<div class="pardis-map-frame" role="group" aria-label="نقشه تعاملی شهر پردیس">
<iframe title="نقشه تعاملی شهر پردیس بر پایه OpenStreetMap" src="https://www.openstreetmap.org/export/embed.html?bbox=51.77%2C35.70%2C51.87%2C35.79&amp;layer=mapnik&amp;marker=35.7411%2C51.8155" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
</div>
<p class="map-caption">نمای کلی شهر پردیس؛ برای دیدن نقشه در صفحه‌ای بزرگ‌تر از <a href="https://www.openstreetmap.org/#map=13/35.7411/51.8155" target="_blank" rel="noopener noreferrer">نقشه کامل پردیس در OpenStreetMap</a> استفاده کنید.</p>
<h3>جست‌وجوی سریع هر فاز روی نقشه</h3>
<p>برای رفتن به نقشه هر محدوده، روی نام فاز بزنید. نتیجه جست‌وجو ممکن است نقطه‌ای عمومی در همان فاز باشد؛ برای مسیریابی تا ساختمان یا بلوک مشخص، نام خیابان، مجتمع، زون و ورودی را نیز بررسی کنید.</p>
<ul class="phase-map-links">
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۱+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۱</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۲+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۲</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۳+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۳</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۴+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۴</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۵+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۵</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۶+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۶</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۷+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۷</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۸+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۸</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۹+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۹</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۱۰+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۱۰</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۱۱+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۱۱</a></li>
<li><a href="https://www.google.com/maps/search/?api=1&amp;query=فاز+۱۲+پردیس+تهران" target="_blank" rel="noopener noreferrer">فاز ۱۲</a></li>
</ul>
<p class="map-disclaimer">توجه: این نقشه برای آشنایی و مسیریابی عمومی است و مرز رسمی، ثبتی یا تفکیک دقیق کاربری فازها را نشان نمی‌دهد. موقعیت فازها و پروژه‌های توسعه‌ای را پیش از تصمیم ملکی یا اداری با نقشه‌ها و اطلاعیه‌های رسمی شرکت عمران شهر جدید پردیس تطبیق دهید.</p>
</section>

<section id="phase-numbering">
<h2>فازهای شهر پردیس چندتا هستند؟ تفاوت فازهای مسکونی و غیرمسکونی</h2>
<p>در معرفی‌های عمومی، نام فازهای شماره‌گذاری‌شده تا فاز ۱۲ دیده می‌شود؛ با این حال، عبارت «۱۲ فاز مسکونی» دقیق نیست. برخی فازها کاربری غالب مسکونی ندارند و برای فعالیت‌های آموزشی، فناوری یا صنعتی در نظر گرفته شده‌اند. از سوی دیگر، محدوده‌های توسعه‌ای و پروژه‌های در حال آماده‌سازی ممکن است در منابع مختلف با شیوه‌های متفاوت معرفی شوند.</p>
<p>برای همین، بهتر است به‌جای فرض اینکه تمام فازها محله‌های مسکونی مشابهی هستند، کاربری غالب و موقعیت هر فاز را جداگانه بررسی کنیم. توضیحات زیر یک راهنمای شناخت عمومی است؛ جزئیات پروژه‌ها، نام مجتمع‌ها، خدمات فعال و وضعیت ساخت‌وساز ممکن است با گذشت زمان تغییر کند.</p>
</section>

<section id="phases">
<h2>معرفی کامل فازهای پردیس از فاز ۱ تا ۱۲</h2>

<h3>فاز ۱ پردیس؛ از بخش‌های قدیمی‌تر و جاافتاده شهر</h3>
<p>فاز ۱ از قدیمی‌ترین بخش‌های توسعه‌یافته پردیس به شمار می‌آید. بافت آن در مقایسه با بسیاری از پروژه‌های جدیدتر، سابقه سکونت طولانی‌تری دارد و ترکیبی از واحدهای مسکونی و خدمات محلی در آن دیده می‌شود. در ساختمان‌های قدیمی‌تر، سن بنا، وضعیت تأسیسات، آسانسور، پارکینگ و ابعاد پنجره‌ها را باید موردی بررسی کرد. هنگام سفارش پرده برای این واحدها، اندازه‌گیری دقیق هر پنجره اهمیت زیادی دارد؛ حتی پنجره‌های یک ساختمان هم ممکن است پس از بازسازی یکسان نباشند.</p>

<h3>فاز ۲ پردیس؛ محدوده‌ای با کاربری شهری و خدمات عمومی</h3>
<p>فاز ۲ از بخش‌های شناخته‌شده شهر است و برخی مراکز اداری و مذهبی شهر در این محدوده قرار گرفته‌اند. در معرفی‌های عمومی، شهرداری و مسجد جامع پردیس از نشانه‌های شاخص این فاز ذکر می‌شوند. برای شناخت دقیق‌تر محل سکونت یا یک نشانی، بهتر است نام خیابان، میدان و مجتمع را در کنار شماره فاز بررسی کنید؛ شماره فاز به‌تنهایی نشانی کامل محسوب نمی‌شود.</p>

<h3>فاز ۳ پردیس؛ ترکیب سکونت و خدمات تجاری</h3>
<p>فاز ۳ در شرق فاز ۱ قرار گرفته و در کنار ساختمان‌های مسکونی، بخش‌هایی با فعالیت تجاری و خدماتی دارد. در این فاز و محدوده‌های پیرامونی آن، نوع ساختمان‌ها و مجتمع‌ها یکسان نیست؛ بنابراین هنگام انتخاب خانه، فاصله تا خدمات روزمره، دسترسی ورودی ساختمان و وضعیت پارکینگ و مشاعات را جداگانه بسنجید. برای دکوراسیون نیز بهتر است مدل پرده با نورگیری واقعی و جهت پنجره هماهنگ شود.</p>

<h3>فاز ۴ پردیس؛ در بخش شرقی شهر و نزدیک بومهن</h3>
<p>فاز ۴ در بخش شرقی پردیس قرار دارد و از نظر موقعیت به محدوده بومهن نزدیک است. اگر مقصد شما در این فاز است، هنگام مسیریابی حتماً نام مجتمع یا خیابان را هم وارد کنید؛ انتخاب صرفِ عبارت «فاز ۴ پردیس» ممکن است شما را به نقطه‌ای عمومی در همان محدوده برساند، نه ورودی دقیق ساختمان.</p>

<h3>فاز ۵ پردیس؛ محدوده‌ای با پروژه‌های مسکونی و بخش‌های شمالی و جنوبی</h3>
<p>فاز ۵ در بخش غربی شهر و در محدوده شمالی آزادراه تهران–پردیس قرار دارد و در معرفی‌های عمومی به بخش‌های شمالی و جنوبی تقسیم می‌شود. بخشی از ساخت‌وسازهای آن با پروژه‌های مسکن مهر پیوند دارد. به دلیل تفاوت میان بلوک‌ها و مراحل ساخت، وضعیت مشاعات، آسانسور، پارکینگ، محوطه و دسترسی هر مجتمع را باید به‌صورت مستقل بررسی کرد.</p>

<h3>فاز ۶ پردیس؛ کاربری آموزشی، پژوهشی و فناوری</h3>
<p>فاز ۶ در جنوب آزادراه تهران–پردیس قرار دارد و بیشتر با کاربری‌های آموزشی، پژوهشی و فناوری شناخته می‌شود. دانشگاه آزاد اسلامی و مجموعه‌های مرتبط با پارک فناوری پردیس از نام‌هایی هستند که در معرفی این محدوده مطرح می‌شوند. بنابراین نباید آن را مانند یک فاز مسکونی معمولی ارزیابی کرد؛ مقصدهای آموزشی و سازمانی ممکن است نشانی و ورودی اختصاصی داشته باشند.</p>

<h3>فاز ۷ پردیس؛ محدوده صنعتی و کارگاهی</h3>
<p>فاز ۷ عمدتاً با فعالیت‌های صنعتی، تولیدی و کارگاهی شناخته می‌شود و بافت آن با محله‌های مسکونی تفاوت دارد. اگر برای مراجعه کاری یا ارسال کالا به این محدوده می‌روید، نام شرکت، کارگاه یا واحد صنعتی و نشانی دقیق آن را همراه داشته باشید. توصیف فاز ۷ به‌عنوان یک منطقه مسکونی، تصویر درستی از کاربری غالب آن ارائه نمی‌کند.</p>

<h3>فاز ۸ پردیس؛ محدوده مسکونی شناخته‌شده در جنوب آزادراه</h3>
<p>فاز ۸ که در برخی معرفی‌ها با نام «دره بهشت» نیز شناخته می‌شود، در جنوب آزادراه تهران–پردیس قرار دارد و بخش‌هایی از آن شامل مجتمع‌های مسکونی چندطبقه است. در انتخاب خانه در این محدوده، علاوه بر متراژ، به ارتفاع طبقه، جهت پنجره، فاصله ساختمان‌های روبه‌رو و میزان نور طبیعی توجه کنید. این عوامل در انتخاب پرده پذیرایی و اتاق خواب اثر مستقیم دارند.</p>

<h3>فاز ۹ پردیس؛ پروژه‌های مسکونی در بخش غربی</h3>
<p>فاز ۹ در بخش غربی فاز ۵ و در محدوده توسعه مسکونی شهر قرار دارد. پروژه‌ها و بلوک‌های مختلف این محدوده ممکن است از نظر زمان ساخت، تکمیل محوطه و امکانات مشترک با یکدیگر تفاوت داشته باشند. پیش از اجاره یا خرید، وضعیت واقعی همان بلوک را بررسی کنید و اطلاعات کلی یک پروژه را به تمام ساختمان‌های فاز تعمیم ندهید.</p>

<h3>فاز ۱۰ پردیس؛ در شمال فاز ۴ و مجاورت بومهن</h3>
<p>فاز ۱۰ در بخش شمالی فاز ۴ و در محدوده شمال‌شرقی شهر معرفی می‌شود. به دلیل نزدیکی جغرافیایی به بومهن، در جست‌وجوی مسیر و خدمات باید دقت کرد که مقصد در محدوده شهر پردیس است یا در محدوده شهر بومهن؛ این دو نام گاهی در آدرس‌های غیررسمی به‌جای یکدیگر به کار می‌روند، اما از نظر تقسیمات شهری یکسان نیستند.</p>

<h3>فاز ۱۱ پردیس؛ مجتمع‌های مسکونی پرتراکم و نشانی فروشگاه بامدار</h3>
<p>فاز ۱۱ در بخش شمالی آزادراه تهران–پردیس قرار دارد و به‌ویژه با مجتمع‌های مسکونی بلندمرتبه شناخته می‌شود. در این محدوده، بلوک، زون و ورودی ساختمان می‌تواند برای پیدا کردن نشانی دقیق ضروری باشد. برای نصب تجهیزات داخلی مانند ریل پرده نیز جنس دیوار یا سقف، ارتفاع پنجره، محل عبور تأسیسات و دسترسی ایمن باید پیش از اجرا بررسی شود.</p>
<p>پرده‌سرای بامدار در فاز ۱۱ پردیس، خیابان هنر، پاساژ بیستون، طبقه اول قرار دارد. برای دریافت اطلاعات درباره مدل‌ها و هماهنگی سفارش، می‌توانید با فروشگاه تماس بگیرید یا موقعیت آن را در بلد مشاهده کنید.</p>
<h3>فاز ۱۲ پردیس؛ محدوده توسعه‌ای در نزدیکی واصفجان</h3>
<p>فاز ۱۲ در معرفی‌های توسعه شهری، در نزدیکی روستای واصفجان و در شمال‌شرق پردیس جانمایی شده است. این محدوده در مقایسه با فازهای قدیمی‌تر، ماهیت توسعه‌ای و مراحل آماده‌سازی و اجرای متفاوتی دارد. از آنجا که وضعیت زیرساخت، دسترسی و تحویل پروژه‌ها ممکن است تغییر کند، برای تصمیم‌گیری درباره خرید یا سکونت باید آخرین اطلاعیه‌های شرکت عمران شهر جدید پردیس و بازدید میدانی را ملاک قرار داد؛ اطلاعات قدیمی را نباید به‌عنوان وضعیت قطعی امروز در نظر گرفت.</p>
</section>

<section id="access">
<h2>دسترسی به شهر پردیس؛ آزادراه تهران–پردیس و مسیرهای رفت‌وآمد</h2>
<p>آزادراه تهران–پردیس محور مهم ارتباطی شهر با تهران است و مسیرهای ارتباطی داخلی، ورودی مجتمع‌ها و راه‌های دسترسی میان فازها در تجربه رفت‌وآمد روزانه نقش دارند. زمان سفر ثابت نیست و به ساعت حرکت، ترافیک، شرایط جوی و محل دقیق مبدأ و مقصد بستگی دارد. برای مراجعه به یک واحد مسکونی، مرکز خدماتی یا فروشگاه، آدرس کامل و نشانی نقشه را با هم تطبیق دهید.</p>
<ul>
<li>شماره فاز را همراه نام خیابان، میدان، مجتمع یا بلوک جست‌وجو کنید.</li>
<li>برای ساختمان‌های بزرگ، شماره زون و ورودی را از میزبان یا مدیریت مجتمع بپرسید.</li>
<li>در روزهای برفی یا بارانی، شرایط مسیرهای شیب‌دار و زمان سفر را در نظر بگیرید.</li>
<li>برای مراجعه به محدوده‌های صنعتی و آموزشی، نام دقیق مجموعه مقصد را وارد کنید.</li>
</ul>
</section>

<section id="pardis-local-searches">
<h2>امکانات شهری و خدمات موردنیاز ساکنان پردیس</h2>
<p>امکانات شهر پردیس در همه فازها یکسان و هم‌زمان نیست. برای پیدا کردن خدمات نزدیک محل سکونت، نام خدمت را همراه شماره فاز، خیابان یا نام مجتمع جست‌وجو کنید. دسته‌های مهم برای بررسی عبارت‌اند از:</p>
<ul><li>خدمات درمانی و داروخانه‌ها؛ نشانی و ساعت فعالیت را پیش از مراجعه بررسی کنید.</li><li>مدارس، مراکز آموزشی و خدمات فرهنگی؛ محدوده ثبت‌نام و دسترسی هر مرکز را جداگانه بسنجید.</li><li>فروشگاه‌ها، مراکز خرید و خدمات روزمره؛ نزدیک‌ترین گزینه ممکن است با توجه به زون و ورودی مجتمع متفاوت باشد.</li><li>پارک‌ها، فضاهای سبز و مراکز محله؛ وضعیت بهره‌برداری و امکانات فعال را از اطلاعات به‌روز محلی بررسی کنید.</li><li>حمل‌ونقل و مسیرهای رفت‌وآمد؛ زمان سفر به ساعت حرکت و محل دقیق مبدأ و مقصد وابسته است.</li></ul>
<h3>خدمات ساختمان، دکوراسیون و پرده در پردیس</h3>
<p>برخی خدمات و پروژه‌های روبنایی در فازهای مختلف به‌صورت مرحله‌ای اجرا یا تکمیل می‌شوند؛ بنابراین نباید صرفاً بر اساس نقشه یا خبر قدیمی، فعال بودن یک مرکز را قطعی فرض کرد. برای تصمیم‌گیری، نشانی و وضعیت فعلی مرکز را از مرجع مربوط یا تماس مستقیم تأیید کنید.</p>
<p>اگر جست‌وجوی شما درباره «نصب پرده در پردیس» یا «شستشوی پرده در پردیس» است، صفحه راهنمای همان خدمت را ببینید تا اطلاعات مرتبط با روش اجرا و نگهداری را پیدا کنید. برای شناخت محل فروشگاه بامدار نیز نشانی کامل فاز ۱۱ و نقشه بلد در بخش پایانی همین مقاله درج شده است.</p>
</section>

<section id="living">
<h2>نکات کاربردی برای انتخاب خانه، پرده و دکوراسیون در فازهای پردیس</h2>
<p>تفاوت فازها فقط به موقعیت جغرافیایی محدود نمی‌شود. سن ساختمان، نوع پنجره، ارتفاع طبقه، تراکم بلوک‌ها، جهت نورگیری و میزان دید ساختمان‌های روبه‌رو در هر واحد می‌تواند متفاوت باشد. بنابراین انتخاب پرده را بهتر است بر اساس ویژگی واقعی خانه انجام دهید، نه فقط نام فاز.</p>
<h3>۱. اندازه‌گیری دقیق پنجره</h3>
<p>عرض و ارتفاع پنجره، فاصله تا سقف، محل نصب ریل و فضای کنار پنجره را اندازه بگیرید. در پنجره‌های سرتاسری یا مرتفع مجتمع‌های بلند، خطای چند سانتی‌متری می‌تواند روی چین پرده و عملکرد باز و بسته شدن آن اثر بگذارد.</p>
<h3>۲. کنترل نور و حفظ حریم خصوصی</h3>
<p>در واحدهایی که ساختمان روبه‌رو نزدیک است، پرده‌های دو لایه یا ترکیب تور و پارچه ضخیم می‌تواند امکان تنظیم نور و دید را بهتر کند. برای اتاق خواب، میزان تاریکی موردنیاز را در نظر بگیرید؛ برای پذیرایی، هماهنگی رنگ و بافت پرده با نور روز و مبلمان اهمیت بیشتری دارد.</p>
<h3>۳. توجه به سرما و عایق پنجره</h3>
<p>با توجه به شرایط کوهپایه‌ای و زمستان‌های سردتر پردیس، در پنجره‌هایی که نفوذ هوای سرد دارند، انتخاب پارچه مناسب و نصب درست می‌تواند به بهبود آسایش کمک کند؛ البته پرده جایگزین پنجره استاندارد یا عایق‌کاری اصولی نیست. ابتدا درزها و وضعیت پنجره را بررسی کنید.</p>
<h3>۴. انتخاب ریل و شیوه نصب متناسب با ساختمان</h3>
<p>نوع سقف، جنس دیوار، وزن پرده و محل عبور سیم یا لوله باید پیش از سوراخ‌کاری مشخص شود. در ساختمان‌های بلندمرتبه و پنجره‌های بزرگ، استفاده از ریل متناسب با وزن پرده و نصب ایمن اهمیت بیشتری دارد.</p>
<h3>۵. نگهداری و شست‌وشوی متناسب با جنس پارچه</h3>
<p>روش شست‌وشو برای همه پارچه‌ها یکسان نیست. برچسب مراقبت، نوع آستر، آلودگی و ظرافت بافت را بررسی کنید و از شست‌وشوی پرخطر پارچه‌های حساس بدون شناخت جنس آن‌ها خودداری کنید.</p>
<p>برای جزئیات بیشتر می‌توانید راهنمای <a href="buying-guide.html">خرید و انتخاب پرده</a>، <a href="installation.html">اندازه‌گیری و نصب پرده</a>، <a href="cleaning.html">شست‌وشوی پرده</a> و <a href="pricing-guide.html">عوامل مؤثر بر قیمت پرده در پردیس</a> را بخوانید.</p>
</section>


<section id="choosing-phase">
<h2>برای زندگی در پردیس کدام فاز مناسب‌تر است؟</h2>
<p>پاسخ یکسانی برای همه وجود ندارد؛ بهترین فاز پردیس برای سکونت به محل کار یا تحصیل، بودجه، نوع ساختمان، دسترسی روزانه و امکانات موردنیاز خانواده بستگی دارد. به‌جای انتخاب صرفاً بر اساس شماره فاز، چند معیار را در همان خیابان و مجتمع بررسی کنید.</p>
<h3>مقایسه اولیه فازها بر اساس کاربری غالب</h3>
<table>
<thead><tr><th>محدوده</th><th>شناخت کلی</th><th>چه چیزی را بررسی کنیم؟</th></tr></thead>
<tbody>
<tr><td>فازهای ۱ تا ۴</td><td>بخش‌هایی از بافت قدیمی‌تر و خدمات شهری پردیس</td><td>سن بنا، وضعیت تأسیسات، پارکینگ، دسترسی به خدمات و شرایط واقعی واحد</td></tr>
<tr><td>فازهای ۵، ۸، ۹ و ۱۱</td><td>دارای مجتمع‌ها و پروژه‌های مسکونی شناخته‌شده</td><td>زون و بلوک، تکمیل مشاعات، آسانسور، ورودی، فاصله تا خدمات و مسیر رفت‌وآمد</td></tr>
<tr><td>فاز ۶</td><td>شناخته‌شده با کاربری آموزشی، پژوهشی و فناوری</td><td>نزدیکی به مقصد آموزشی یا کاری و مسیر دسترسی روزانه</td></tr>
<tr><td>فاز ۷</td><td>شناخته‌شده با کاربری صنعتی و کارگاهی</td><td>نوع مقصد و ضوابط دسترسی؛ آن را با محله مسکونی معمولی یکسان فرض نکنید</td></tr>
<tr><td>فاز ۱۰ و ۱۲</td><td>محدوده‌هایی که برای نشانی و وضعیت توسعه باید جزئی‌تر بررسی شوند</td><td>نشانی دقیق، وضعیت فعلی پروژه، زیرساخت و اطلاعیه‌های رسمی</td></tr>
</tbody>
</table>
<p class="source-note">این جدول راهنمای اولیه برای شناخت کاربری غالب است، نه رتبه‌بندی کیفیت زندگی یا تأیید وضعیت فعلی همه پروژه‌ها. امکانات، خدمات و شرایط هر بلوک ممکن است متفاوت باشد.</p>
<h3>چک‌لیست بازدید از خانه در پردیس</h3>
<ul>
<li>مسیر واقعی خانه تا محل کار، مدرسه یا مقصد پرتکرار را در ساعت رفت‌وآمد خود امتحان کنید.</li>
<li>وضعیت آب، برق، گاز، فشار آب، آسانسور، پارکینگ و مشاعات را در همان ساختمان بررسی کنید.</li>
<li>نام فاز را کافی ندانید؛ نشانی خیابان، مجتمع، زون، بلوک و ورودی را ثبت کنید.</li>
<li>فاصله تا فروشگاه، درمانگاه، مدرسه، فضای سبز و ایستگاه یا مسیر حمل‌ونقل مورد استفاده خود را بسنجید.</li>
<li>در واحد مسکونی، جهت پنجره، نورگیری، دید ساختمان روبه‌رو، عایق پنجره و سروصدای محیط را در ساعات مختلف بررسی کنید.</li>
</ul>
<h3>چطور آدرس دقیق یک فاز را پیدا کنیم؟</h3>
<p>برای مسیریابی، عبارت‌هایی مانند «فاز ۱۱ پردیس» یا «فاز ۸ پردیس» ممکن است فقط نقطه‌ای عمومی نشان دهند. نام خیابان، نام مجتمع، زون، بلوک و ورودی را نیز اضافه کنید و پیش از حرکت، نقطه مقصد را با میزبان یا مدیریت ساختمان تطبیق دهید.</p>
</section>

<section id="faq">
<h2>سؤالات متداول درباره شهر پردیس و فازهای آن</h2>
<h3>شهر پردیس کجاست؟</h3>
<p>شهر جدید پردیس در شرق استان تهران و در مسیر تهران به دماوند قرار دارد و مرکز شهرستان پردیس است.</p>
<h3>شهر پردیس چند فاز دارد؟</h3>
<p>فازهای شماره‌گذاری‌شده شهر جدید پردیس تا فاز ۱۲ معرفی می‌شوند؛ اما همه این فازها کاربری مسکونی ندارند.</p>
<h3>آیا همه فازهای پردیس مسکونی هستند؟</h3>
<p>خیر. فاز ۶ بیشتر با کاربری فناوری و پژوهشی و فاز ۷ با کاربری صنعتی و کارگاهی شناخته می‌شود؛ کاربری غالب و وضعیت هر محدوده را باید جداگانه بررسی کرد.</p>
<h3>قدیمی‌ترین فاز پردیس کدام است؟</h3>
<p>فاز ۱ از بخش‌های قدیمی‌تر توسعه‌یافته شهر پردیس به شمار می‌آید.</p>
<h3>فاز ۱۱ پردیس کجاست؟</h3>
<p>فاز ۱۱ در شمال آزادراه تهران–پردیس قرار دارد و با مجتمع‌های مسکونی بلندمرتبه شناخته می‌شود. برای یافتن ساختمان دقیق، زون، بلوک و ورودی را هم بررسی کنید.</p>
<h3>فاز ۱۲ پردیس ساخته شده و آماده سکونت است؟</h3>
<p>فاز ۱۲ به‌عنوان محدوده توسعه‌ای معرفی شده است؛ وضعیت آماده‌سازی و تحویل هر پروژه را باید از اطلاعیه‌های جدید شرکت عمران و بازدید میدانی بررسی کرد.</p>
<h3>برای انتخاب پرده در پردیس چه چیزی از همه مهم‌تر است؟</h3>
<p>اندازه پنجره، جهت نورگیری، ارتفاع سقف، جنس محل نصب ریل و نیاز به حفظ حریم خصوصی از عوامل مهم انتخاب پرده هستند.</p>
<h3>پرده‌سرای بامدار در کدام فاز قرار دارد؟</h3>
<p>پرده‌سرای بامدار در فاز ۱۱، خیابان هنر، پاساژ بیستون، طبقه اول قرار دارد.</p>
</section>

<section class="business-cta" aria-labelledby="bamdar-cta-heading">
<h2 id="bamdar-cta-heading">راهنمای انتخاب پرده برای خانه شما در پردیس</h2>
<p>اگر در یکی از فازهای پردیس زندگی می‌کنید و برای انتخاب مدل، پارچه، اندازه یا ریل پرده به راهنمایی نیاز دارید، با پرده‌سرای بامدار تماس بگیرید و پیش از سفارش درباره جزئیات کار هماهنگ کنید.</p>
<p><strong>نشانی:</strong> پردیس، فاز ۱۱، خیابان هنر، پاساژ بیستون، طبقه اول</p>
<p><a href="tel:+989102193090">تماس: ۰۹۱۰۲۱۹۳۰۹۰</a></p>
<p><a href="https://balad.ir/p/3rrlpNqnpZBqeM" target="_blank" rel="noopener noreferrer">مشاهده موقعیت پرده‌سرای بامدار در بلد</a></p>
</section>

<section class="sources" aria-label="منابع و مطالعه بیشتر">
<h2>منابع و مطالعه بیشتر</h2>
<ul>
<li><a href="https://wikijoo.ir/index.php/پردیس،_شهر" target="_blank" rel="noopener noreferrer">مدخل شهر پردیس در دانشنامه آزاد پارسی ویکی‌جو</a>؛ برای موقعیت و معرفی کاربری عمومی فازها.</li>
<li><a href="https://pardis.ntdc.ir/" target="_blank" rel="noopener noreferrer">پایگاه اطلاع‌رسانی شرکت عمران شهر جدید پردیس</a>؛ برای پیگیری اطلاعیه‌ها و آخرین وضعیت پروژه‌های توسعه شهری.</li>
<li><a href="https://www.openstreetmap.org/#map=13/35.7411/51.8155" target="_blank" rel="noopener noreferrer">OpenStreetMap؛ نقشه پایه تعاملی شهر پردیس</a>؛ برای مشاهده خیابان‌ها و جست‌وجوی محدوده‌های شهری.</li>
<li><a href="https://www.irna.ir/news/83661672/" target="_blank" rel="noopener noreferrer">خبرگزاری ایرنا؛ گزارش بهره‌برداری از واحدهای مسکن مهر پردیس</a>.</li>
<li><a href="https://economic24.ir/n/badzZY" target="_blank" rel="noopener noreferrer">گزارش بازنشرشده از خبر ایسنا درباره جانمایی فازهای پردیس، پارک فناوری و ناحیه صنعتی</a></li>
</ul>
<p class="source-note">بخشی از اطلاعات جانمایی فازها بر پایه گزارش‌های منتشرشده در سال‌های گذشته است و لزوماً وضعیت اجرایی امروز را نشان نمی‌دهد. این مطلب نقشه ثبتی یا اعلامیه رسمی کاربری زمین نیست؛ برای تصمیم‌های ملکی، اداری و بررسی وضعیت ساخت‌وساز، اطلاعیه‌های جدید شرکت عمران شهر جدید پردیس و بازدید میدانی را ملاک قرار دهید.</p>
</section>
</article>
"""

faq_items = [
    ("شهر پردیس کجاست؟", "شهر جدید پردیس در شرق استان تهران و در مسیر تهران به دماوند قرار دارد و مرکز شهرستان پردیس است."),
    ("شهر پردیس چند فاز دارد؟", "فازهای شماره‌گذاری‌شده شهر جدید پردیس تا فاز ۱۲ معرفی می‌شوند؛ اما همه این فازها کاربری مسکونی ندارند."),
    ("آیا همه فازهای پردیس مسکونی هستند؟", "خیر. فاز ۶ بیشتر با کاربری فناوری و پژوهشی و فاز ۷ با کاربری صنعتی و کارگاهی شناخته می‌شود؛ کاربری غالب و وضعیت هر محدوده را باید جداگانه بررسی کرد."),
    ("قدیمی‌ترین فاز پردیس کدام است؟", "فاز ۱ از بخش‌های قدیمی‌تر توسعه‌یافته شهر پردیس به شمار می‌آید."),
    ("فاز ۱۱ پردیس کجاست؟", "فاز ۱۱ در شمال آزادراه تهران–پردیس قرار دارد و با مجتمع‌های مسکونی بلندمرتبه شناخته می‌شود. برای یافتن ساختمان دقیق، زون، بلوک و ورودی را هم بررسی کنید."),
    ("فاز ۱۲ پردیس ساخته شده و آماده سکونت است؟", "فاز ۱۲ به‌عنوان محدوده توسعه‌ای معرفی شده است؛ وضعیت آماده‌سازی و تحویل هر پروژه را باید از اطلاعیه‌های جدید شرکت عمران و بازدید میدانی بررسی کرد."),
    ("برای انتخاب پرده در پردیس چه چیزی از همه مهم‌تر است؟", "اندازه پنجره، جهت نورگیری، ارتفاع سقف، جنس محل نصب ریل و نیاز به حفظ حریم خصوصی از عوامل مهم انتخاب پرده هستند."),
    ("پرده‌سرای بامدار در کدام فاز قرار دارد؟", "پرده‌سرای بامدار در فاز ۱۱، خیابان هنر، پاساژ بیستون، طبقه اول قرار دارد.")

]
faq_items.extend([
    ("بهترین فاز پردیس برای زندگی کدام است؟", "بهترین فاز به بودجه، محل کار یا تحصیل، دسترسی و وضعیت همان ساختمان بستگی دارد؛ پیش از انتخاب، مسیر رفت‌وآمد و امکانات واقعی مجتمع را بررسی کنید."),
    ("برای پیدا کردن آدرس دقیق در فازهای پردیس چه اطلاعاتی لازم است؟", "علاوه بر شماره فاز، نام خیابان، مجتمع، زون، بلوک و ورودی ساختمان را بررسی کنید؛ شماره فاز به‌تنهایی نشانی دقیق نیست."),
    ("آیا امکانات همه فازهای شهر پردیس یکسان است؟", "خیر. نوع کاربری و میزان دسترسی به خدمات در فازها و حتی مجتمع‌های یک فاز متفاوت است؛ وضعیت خدمات نزدیک نشانی موردنظر را جداگانه بررسی کنید."),
    ("فاصله پردیس تا تهران چقدر است؟", "مسافت و زمان سفر به مبدأ و مقصد دقیق، مسیر انتخابی و ترافیک بستگی دارد؛ برای زمان روز سفر از نقشه مسیریابی استفاده کنید.")
])
graph = [
    {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "شهر پردیس کجاست؟ نقشه و معرفی فازهای ۱ تا ۱۲",
        "description": description,
        "inLanguage": "fa-IR",
        "mainEntityOfPage": CANONICAL,
        "author": {"@type": "Organization", "name": "مجله تخصصی پرده بامدار"},
        "publisher": {"@type": "Organization", "name": "مجله تخصصی پرده بامدار", "url": "https://bamdarparde.ir/"},
        "datePublished": PUBLISHED,
        "dateModified": TODAY,
        "articleSection": ["راهنمای شهر پردیس", "معرفی فازهای پردیس", "زندگی و امکانات شهری"],
        "keywords": ["شهر پردیس", "شهر جدید پردیس", "شهر پردیس کجاست", "نقشه پردیس", "نقشه شهر پردیس", "فازهای پردیس", "معرفی فازهای پردیس", "فازهای ۱ تا ۱۲ پردیس", "فاز ۱۱ پردیس", "فاز ۱۲ پردیس", "امکانات شهر پردیس", "دسترسی به پردیس", "زندگی در پردیس", "بهترین فاز پردیس برای زندگی", "آدرس فازهای پردیس", "فازهای مسکونی پردیس", "فاز صنعتی پردیس", "پارک فناوری پردیس"]
    },
    {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "خانه", "item": "https://bamdarparde.ir/"},
            {"@type": "ListItem", "position": 2, "name": "مجله پرده بامدار", "item": "https://bamdarparde.ir/articles/"},
            {"@type": "ListItem", "position": 3, "name": "راهنمای شهر پردیس و فازها", "item": CANONICAL}
        ]
    },
    {
        "@context": "https://schema.org",
        "@type": "FAQPage",        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq_items
        ]
    }
]
jsonld = "\n".join('<script type="application/ld+json">' + json.dumps(item, ensure_ascii=False) + '</script>' for item in graph)

html = f"""<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{CANONICAL}">
<meta property="og:type" content="article">
<meta property="og:locale" content="fa_IR">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{CANONICAL}">
<meta name="twitter:card" content="summary">
{jsonld}
<style>
:root{{color-scheme:light;--ink:#183c39;--gold:#bd9140;--paper:#fffefa;--line:#e7e2d7;--muted:#65716c}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth;scroll-padding-top:18px}}
body{{margin:0;background:#f7f5ef;color:#26332f;font-family:Tahoma,Arial,sans-serif;line-height:2}}
main{{max-width:980px;margin:0 auto;padding:18px 14px 40px}}
.pardis-city-guide{{background:#fff;border:1px solid var(--line);border-radius:18px;padding:clamp(18px,4vw,42px);box-shadow:0 8px 28px rgba(24,60,57,.05)}}
h1,h2,h3{{color:var(--ink);line-height:1.75}}h1{{font-size:clamp(25px,4vw,36px);margin:8px 0}}h2{{font-size:clamp(21px,3vw,27px);margin-top:36px;border-bottom:1px solid var(--line);padding-bottom:8px}}h3{{font-size:19px;margin:25px 0 4px}}
p,li{{font-size:16px}}a{{color:#17665b;text-decoration:underline;text-underline-offset:3px}}a:focus-visible{{outline:3px solid var(--gold);outline-offset:3px}}
.eyebrow,.updated,.source-note{{color:var(--muted);font-size:13px}}.lead{{font-size:18px;color:#42524c}}.article-toc{{background:#f7f3e9;border:1px solid var(--line);border-radius:14px;padding:16px 22px;margin:25px 0}}.article-toc ul{{columns:2;padding-right:20px;margin-bottom:0}}.article-toc li{{break-inside:avoid}}.business-cta{{background:#f7f3e9;border:1px solid #e8ddc6;border-radius:14px;padding:18px 22px;margin-top:35px}}.pardis-map-frame{{position:relative;width:100%;height:clamp(300px,58vw,520px);overflow:hidden;border:1px solid var(--line);border-radius:14px;background:#eef1ed}}.pardis-map-frame iframe{{display:block;width:100%;height:100%;border:0}}.map-caption,.map-disclaimer{{font-size:13px;color:var(--muted)}}.phase-map-links{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px 18px;padding-right:22px}}.phase-map-links li{{padding:5px 0}}.map-disclaimer{{background:#f7f5ef;border-right:3px solid var(--gold);padding:10px 14px;border-radius:8px}}.sources{{margin-top:30px;padding-top:10px;border-top:1px solid var(--line)}}.sources li{{margin:8px 0}}footer{{max-width:980px;margin:20px auto;padding:0 16px 30px;text-align:center}}@media(max-width:600px){{main{{padding:8px}}.pardis-city-guide{{padding:18px 15px;border-radius:12px}}.article-toc ul{{columns:1}}p,li{{font-size:15px}}}}
</style>
</head>
<body>
<main>
{body}
</main>
<footer><a href="../index.html">بازگشت به صفحه اصلی پرده بامدار</a></footer>
</body>
</html>
"""
ARTICLE_PATH.write_text(html, encoding="utf-8")

# Add a prominent but lightweight homepage link without changing the existing gallery.
home_path = SITE_DIR / "index.html"
home = home_path.read_text(encoding="utf-8")
home_link = '<section id="pardis-city-guide-link" aria-labelledby="pardis-city-guide-heading" style="max-width:1040px;margin:24px auto;padding:18px 20px;border:1px solid #e7e2d7;border-radius:16px;background:#f7f3e9;direction:rtl;text-align:right;line-height:2"><h2 id="pardis-city-guide-heading" style="color:#183c39;font-size:21px;margin:0 0 8px">راهنمای جامع شهر پردیس و فازهای آن</h2><p style="margin:0 0 8px">با موقعیت فازهای ۱ تا ۱۲، تفاوت مناطق مسکونی و صنعتی و نکات زندگی و دکوراسیون در پردیس آشنا شوید.</p><a href="articles/pardis-city-phases.html">مطالعه راهنمای کامل فازهای پردیس</a></section>'
if 'id="pardis-city-guide-link"' not in home:
    match = re.search(r"</main\s*>", home, flags=re.I)
    if match:
        home = home[:match.start()] + home_link + "\n" + home[match.start():]
    else:
        match = re.search(r"</body\s*>", home, flags=re.I)
        if not match:
            raise SystemExit("Could not find a safe homepage insertion point.")
        home = home[:match.start()] + home_link + "\n" + home[match.start():]
    home_path.write_text(home, encoding="utf-8")

# Add contextual internal links from every editorial and service page.
targets = list(ARTICLE_DIR.glob("*.html")) + list((SITE_DIR / "services").glob("*.html"))
for page in targets:
    if page.resolve() == ARTICLE_PATH.resolve():
        continue
    source = page.read_text(encoding="utf-8")
    relative = Path(__import__("os").path.relpath(ARTICLE_PATH, page.parent)).as_posix()
    anchor = f'<li><a href="{relative}">راهنمای شهر پردیس و معرفی فازهای آن</a></li>'
    if relative in source:
        continue
    related = re.search(r"<nav\b[^>]*(?:related|مطالب)[^>]*>[\s\S]*?</nav>", source, flags=re.I)
    if related:
        ul_end = re.search(r"</ul\s*>", source[related.start():related.end()], flags=re.I)
        if ul_end:
            insert_at = related.start() + ul_end.start()
            source = source[:insert_at] + anchor + source[insert_at:]
        else:
            source = source[:related.end()] + '<nav class="related"><ul>' + anchor + '</ul></nav>' + source[related.end():]
    else:
        block = '<nav class="related-articles" aria-label="مطالب مرتبط با شهر پردیس"><h2>راهنمای مرتبط</h2><ul>' + anchor + '</ul></nav>'
        footer_match = re.search(r"<footer\b", source, flags=re.I)
        insert_at = footer_match.start() if footer_match else re.search(r"</body\s*>", source, flags=re.I).start()
        source = source[:insert_at] + block + "\n" + source[insert_at:]
    page.write_text(source, encoding="utf-8")

# Register the canonical page in the existing XML sitemap exactly once.
tree = ET.parse(SITE_DIR / "sitemap.xml")
root = tree.getroot()
ns = root.tag.split("}")[0] + "}" if "}" in root.tag else ""
loc_tag, url_tag = ns + "loc", ns + "url"
existing_nodes = [
    node for node in root.iter(url_tag)
    if (loc := node.find(loc_tag)) is not None and (loc.text or "").strip() == CANONICAL
]
if len(existing_nodes) > 1:
    raise SystemExit("Pardis guide appears more than once in sitemap.xml.")
if existing_nodes:
    node = existing_nodes[0]
else:
    node = ET.SubElement(root, url_tag)
    ET.SubElement(node, loc_tag).text = CANONICAL

lastmod_nodes = node.findall(ns + "lastmod")
if lastmod_nodes:
    lastmod_nodes[0].text = TODAY
    for duplicate in lastmod_nodes[1:]:
        node.remove(duplicate)
else:
    ET.SubElement(node, ns + "lastmod").text = TODAY

tree.write(SITE_DIR / "sitemap.xml", encoding="utf-8", xml_declaration=True)

# Validate SEO essentials, structured data, internal links and sitemap inclusion.
check = ARTICLE_PATH.read_text(encoding="utf-8")
if 'id="pardis-map"' not in check or "openstreetmap.org/export/embed.html" not in check:
    raise SystemExit("Pardis interactive city map is missing.")
if len(re.findall(r'class="phase-map-links"', check)) != 1 or len(re.findall(r'google.com/maps/search/', check)) != 12:
    raise SystemExit("Pardis phase map shortcuts validation failed.")
if check.count("<h1") != 1 or title not in check or CANONICAL not in check:
    raise SystemExit("Pardis guide title, H1 or canonical validation failed.")
if len(re.findall(r"<h3\b", check)) < 17:
    raise SystemExit("Pardis guide is missing phase-by-phase or FAQ sections.")
phase_labels = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹", "۱۰", "۱۱", "۱۲"]
for phase_label in phase_labels[1:]:
    if f"فاز {phase_label}" not in check:
        raise SystemExit(f"Pardis guide is missing phase {phase_label}.")
for phrase in ("application/ld+json", "Article", "BreadcrumbList", "FAQPage"):
    if phrase not in check:
        raise SystemExit(f"Pardis guide structured data missing: {phrase}")
for item in re.findall(r'<script type="application/ld\+json">(.*?)</script>', check, flags=re.S):
    json.loads(item)
if 'articles/pardis-city-phases.html' not in home_path.read_text(encoding="utf-8"):
    raise SystemExit("Homepage link to Pardis guide is missing.")
sitemap_urls = {node.text.strip() for node in ET.parse(SITE_DIR / "sitemap.xml").getroot().iter(loc_tag) if node.text}
if CANONICAL not in sitemap_urls:
    raise SystemExit("Pardis guide URL is missing from sitemap.")
for page in list(ARTICLE_DIR.glob("*.html")) + list((SITE_DIR / "services").glob("*.html")):
    if page.resolve() != ARTICLE_PATH.resolve() and page.exists():
        relative = Path(__import__("os").path.relpath(ARTICLE_PATH, page.parent)).as_posix()
        if relative not in page.read_text(encoding="utf-8"):
            raise SystemExit(f"Internal link to Pardis guide missing in {page.name}")
print("Pardis city guide validated: 12 phases, expanded local keyword coverage, metadata, structured data, homepage link, contextual links and sitemap.")