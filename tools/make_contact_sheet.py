#!/usr/bin/env python3
"""Build a contact sheet for reviewing product source images."""

from __future__ import annotations

import argparse
import math
import shutil
import subprocess
from pathlib import Path


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".tif", ".tiff"}


def source_images(source_dir: Path) -> list[Path]:
    return sorted(
        p
        for p in source_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS and "/webp/" not in str(p)
    )


def montage_command() -> list[str]:
    magick = shutil.which("magick")
    if magick:
        return [magick, "montage"]
    montage = shutil.which("montage")
    if montage:
        return [montage]
    raise SystemExit("ImageMagick montage was not found. Install ImageMagick or skip contact sheet generation.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source_dir")
    parser.add_argument("output")
    parser.add_argument("--thumb", default="260x220")
    args = parser.parse_args()

    src = Path(args.source_dir)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    images = source_images(src)
    if not images:
        raise SystemExit(f"No images found: {src}")

    cols = 3
    rows = math.ceil(len(images) / cols)
    geometry = f"{args.thumb}+12+36"
    cmd = [
        *montage_command(),
        *[str(image) for image in images],
        "-thumbnail",
        args.thumb,
        "-set",
        "label",
        "%f",
        "-background",
        "white",
        "-fill",
        "black",
        "-pointsize",
        "11",
        "-geometry",
        geometry,
        "-tile",
        f"{cols}x{rows}",
        str(out),
    ]
    subprocess.run(cmd, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
