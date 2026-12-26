#!/usr/bin/env python3
"""Safely prune unused homepage gallery source images and audit installation steps."""
from collections import defaultdict
from pathlib import Path, PurePosixPath
from hashlib import sha256
from io import BytesIO
import re
import tempfile
import zipfile

from bs4 import BeautifulSoup

ARCHIVE = Path("bamdar-curtain-magazine-seo.zip")
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif"}
GALLERY_NAME = re.compile(r"^gallery-(\d+)(?:\.optimized)?$", re.I)
INSTALL_NAME = re.compile(r"^installation-\d+(?:-step-\d+)?$", re.I)


def image_id_from_src(src):
    name = PurePosixPath(src.split("?", 1)[0].split("#", 1)[0]).name
    match = GALLERY_NAME.match(PurePosixPath(name).stem)
    return int(match.group(1)) if match else None


def main():
    if not ARCHIVE.is_file():
        raise SystemExit(f"Missing source archive: {ARCHIVE}")

    with zipfile.ZipFile(ARCHIVE, "r") as source:
        entries = {item.filename: source.read(item.filename)
                   for item in source.infolist() if not item.is_dir()}

    index_paths = [name for name in entries
                   if name.lower().endswith("/index.html")
                   and "bamdar-curtain-magazine" in name.lower()]
    if len(index_paths) != 1:
        raise SystemExit(f"Expected one canonical homepage index.html, found: {index_paths}")
    index_path = index_paths[0]
    soup = BeautifulSoup(entries[index_path], "html.parser")
    grid = soup.select_one("#galleryGrid")
    if grid is None:
        raise SystemExit("Homepage archive has no #galleryGrid")

    cards = grid.find_all(class_="tile", recursive=False)
    if not cards:
        cards = grid.select(".tile")
    if len(cards) < 12:
        raise SystemExit(f"Homepage gallery has only {len(cards)} cards; cannot retain 12")
    for card in cards[12:]:
        card.decompose()

    kept_ids = set()
    for card in grid.select(".tile"):
        img = card.find("img")
        if img:
            for attr in ("src", "data-src", "data-original-src"):
                value = img.get(attr)
                if value:
                    gallery_id = image_id_from_src(value)
                    if gallery_id is not None:
                        kept_ids.add(gallery_id)
    if len(grid.select(".tile")) != 12 or not kept_ids:
        raise SystemExit(f"Could not verify 12 retained gallery cards and source IDs: {kept_ids}")

    entries[index_path] = str(soup).encode("utf-8")

    # Any remaining reference in another page, stylesheet, script or data file protects an asset.
    text_blobs = []
    for name, data in entries.items():
        if name == index_path:
            continue
        if PurePosixPath(name).suffix.lower() in IMAGE_EXTS:
            continue
        text_blobs.append(data.decode("utf-8", "ignore"))

    removed = []
    for name in list(entries):
        path = PurePosixPath(name)
        if path.suffix.lower() not in IMAGE_EXTS or "/assets/gallery/" not in ("/" + name):
            continue
        match = GALLERY_NAME.match(path.stem)
        if not match:
            continue
        gallery_id = int(match.group(1))
        if gallery_id in kept_ids:
            continue
        basename = path.name
        referenced_elsewhere = any(basename in blob for blob in text_blobs)
        if not referenced_elsewhere:
            removed.append(name)
            del entries[name]

    # Validate that the retained homepage still references only existing gallery image files.
    gallery_paths = {PurePosixPath(name).name for name in entries}
    for card in grid.select(".tile"):
        img = card.find("img")
        if not img:
            raise SystemExit("A retained gallery card has no image")
        src = img.get("src") or img.get("data-src") or ""
        filename = PurePosixPath(src.split("?", 1)[0]).name
        if filename and filename not in gallery_paths:
            # Optimized images may be generated during the site build; verify their original fallback.
            original = re.sub(r"\.optimized(?=\.[^.]+$)", "", filename)
            if original not in gallery_paths:
                raise SystemExit(f"Retained gallery source missing from archive: {filename}")

    remaining_gallery_assets = [
        name for name in entries
        if "/assets/gallery/" in ("/" + name)
        and PurePosixPath(name).suffix.lower() in IMAGE_EXTS
        and GALLERY_NAME.match(PurePosixPath(name).stem)
    ]
    remaining_gallery_ids = {
        int(GALLERY_NAME.match(PurePosixPath(name).stem).group(1))
        for name in remaining_gallery_assets
    }
    external_gallery_ids = {
        int(match.group(1))
        for name, data in entries.items()
        if name != index_path and PurePosixPath(name).suffix.lower() not in IMAGE_EXTS
        for match in re.finditer(r"gallery-(\\d+)", data.decode("utf-8", "ignore"), re.I)
    }
    allowed_gallery_ids = kept_ids | external_gallery_ids
    if remaining_gallery_ids != allowed_gallery_ids or len(remaining_gallery_assets) != len(allowed_gallery_ids):
        raise SystemExit(
            "Gallery assets must be limited to the 12 homepage images plus assets referenced by other pages; "
            f"found {len(remaining_gallery_assets)} files / IDs {sorted(remaining_gallery_ids)}, "
            f"externally referenced IDs {sorted(external_gallery_ids)}"
        )

    install_files = []
    for name, data in entries.items():
        path = PurePosixPath(name)
        if "/assets/installation/" not in ("/" + name):
            continue
        if path.suffix.lower() not in IMAGE_EXTS:
            continue
        if ".optimized." in path.name.lower():
            continue
        if INSTALL_NAME.match(path.stem):
            install_files.append((name, data))

    install_hashes = defaultdict(list)
    for name, data in install_files:
        install_hashes[sha256(data).hexdigest()].append(name)
    duplicate_groups = [group for group in install_hashes.values() if len(group) > 1]
    if len(install_files) != 100:
        raise SystemExit(
            f"Installation source audit expected 100 original step images, found {len(install_files)}"
        )
    if duplicate_groups:
        raise SystemExit(f"Duplicate installation source images found: {duplicate_groups}")

    with tempfile.NamedTemporaryFile(prefix="bamdar-gallery-pruned-", suffix=".zip",
                                     dir=str(ARCHIVE.parent), delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        with zipfile.ZipFile(temp_path, "w", compression=zipfile.ZIP_DEFLATED,
                             compresslevel=9) as output:
            for name, data in entries.items():
                output.writestr(name, data)
        with zipfile.ZipFile(temp_path, "r") as check:
            bad = check.testzip()
            if bad:
                raise SystemExit(f"Rebuilt ZIP integrity check failed at: {bad}")
        temp_path.replace(ARCHIVE)
    finally:
        if temp_path.exists():
            temp_path.unlink()

    print("GALLERY_CARDS_RETAINED=12")
    print("GALLERY_SOURCE_IDS=" + ",".join(map(str, sorted(kept_ids))))
    print("GALLERY_UNUSED_ASSETS_REMOVED=" + str(len(removed)))
    print("GALLERY_REMAINING_ASSET_FILES=" + str(len(remaining_gallery_assets)))
    print("GALLERY_EXTERNALLY_REFERENCED_IDS=" + ",".join(map(str, sorted(external_gallery_ids))))
    print("GALLERY_REMOVED_PATHS=" + repr(removed))
    print("INSTALLATION_STEP_IMAGES=100")
    print("INSTALLATION_UNIQUE_SHA256=" + str(len(install_hashes)))
    print("INSTALLATION_DUPLICATE_GROUPS=0")
    print("ZIP_INTEGRITY=PASS")
    print("ZIP_SIZE_BYTES=" + str(ARCHIVE.stat().st_size))


if __name__ == "__main__":
    main()
