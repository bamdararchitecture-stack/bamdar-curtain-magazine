from pathlib import Path
import re
import zipfile

ARCHIVE = Path("bamdar-curtain-magazine-seo.zip")
PUBLISH_DIR = Path("public")
SITE_DIR = PUBLISH_DIR / "bamdar-curtain-magazine"

OLD_BALAD_URL = "https://balad.ir/p/3rrlpNqnpZBqeM"
NEW_BALAD_URL = (
    "https://balad.ir/location?latitude=35.774495"
    "&amp;longitude=51.771466&amp;zoom=16.500000"
)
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
            r"</head\\s*>",
            lambda match: GOOGLE_VERIFICATION_TAG + chr(10) + match.group(0),
            source,
            count=1,
            flags=re.IGNORECASE,
        )
        if GOOGLE_VERIFICATION_TAG not in source:
            raise SystemExit("Could not insert Google verification tag.")
    html_file.write_text(source, encoding="utf-8")

if replacement_count == 0:
    raise SystemExit(
        "No previous Balad URL found; refusing to publish without a verified replacement."
    )

print(f"Balad destination updated {replacement_count} time(s).")
print("Updated HTML files:")
for name in updated_files:
    print(name)
print("Google verification tag preserved/added.")
