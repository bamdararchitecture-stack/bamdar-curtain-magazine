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
<a id="bamdar-home-navigation" href="https://balad.ir/location?latitude=35.774495&longitude=51.771466&zoom=16.500000" target="_blank" rel="noopener noreferrer" aria-label="مسیریابی به پرده‌سرای بامدار" style="position:fixed;left:16px;right:auto;top:16px;z-index:99999;display:inline-flex;align-items:center;justify-content:center;gap:9px;padding:13px 20px;border-radius:999px;background:#043f43;color:#fff;text-decoration:none;font-family:inherit;font-size:15px;font-weight:700;line-height:1.5;box-shadow:0 0 12px #00fff0;border:1px solid #8ffff8;">⌖ مسیریابی تا فروشگاه</a>"""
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
if 'id="bamdar-navigation-neon-style"' not in home_html:
    raise SystemExit("Homepage navigation neon style is missing.")
if "top: max(16px, env(safe-area-inset-top))" not in home_html:
    raise SystemExit("Homepage navigation button is not configured at the top.")
if "left: 16px !important" not in home_html or "right: auto !important" not in home_html:
    raise SystemExit("Homepage navigation button is not configured at the top-left.")

print("Homepage navigation button destination and top neon style verified.")

print(f"Approved Balad destination retained in {replacement_count} location(s).")
print("Updated HTML files:")
for name in updated_files:
    print(name)
print("Google verification tag preserved/added.")
