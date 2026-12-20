from pathlib import Path
import re
import zipfile

ARCHIVE = Path("bamdar-curtain-magazine-seo.zip")
PUBLISH_DIR = Path("public")
SITE_DIR = PUBLISH_DIR / "bamdar-curtain-magazine"

OLD_BALAD_URL = "https://balad.ir/p/3rrlpNqnpZBqeM"
NEW_BALAD_URL = "https://balad.ir/location?latitude=35.774495&longitude=51.771466&zoom=16.500000"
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

updated_files = []
replacement_count = 0

for html_file in SITE_DIR.rglob("*.html"):
    source = html_file.read_text(encoding="utf-8")
    count = source.count(OLD_BALAD_URL)
    if count:
        source = source.replace(OLD_BALAD_URL, NEW_BALAD_URL)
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
    if html_file == SITE_DIR / "index.html":
        navigation_button = """<a id="bamdar-home-navigation" href="https://balad.ir/location?latitude=35.774495&longitude=51.771466&zoom=16.500000" target="_blank" rel="noopener noreferrer" aria-label="مسیریابی به پرده‌سرای بامدار" style="position:fixed;right:18px;bottom:calc(18px + env(safe-area-inset-bottom));z-index:9999;display:inline-flex;align-items:center;justify-content:center;gap:9px;padding:13px 20px;border-radius:999px;background:#075b50;color:#fff;text-decoration:none;font-family:inherit;font-size:15px;font-weight:700;line-height:1.5;box-shadow:0 5px 20px rgba(0,0,0,.24);border:1px solid #d5b66b;">⌖ مسیریابی تا فروشگاه</a>"""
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
if OLD_BALAD_URL in home_html:
    raise SystemExit("Old Balad destination remains on the homepage.")

print("Homepage navigation button destination verified.")

print(f"Approved Balad destination retained in {replacement_count} location(s).")
print("Updated HTML files:")
for name in updated_files:
    print(name)
print("Google verification tag preserved/added.")
