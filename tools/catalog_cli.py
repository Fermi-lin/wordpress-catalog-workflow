#!/usr/bin/env python3
"""Public CLI for planning product catalog publishing workflows.

This script is intentionally safe for an open repository: it reads local image
folders, validates configuration, and writes dry-run plans. It does not upload
to WordPress or WooCommerce. Production upload scripts can build on the JSON
plan emitted here.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".tif", ".tiff"}
ROLE_KEYWORDS = {
    "white_bg": {
        "white",
        "main",
        "front",
        "cutout",
        "packshot",
        "product",
        "whitebg",
        "白底",
        "主图",
    },
    "lifestyle": {
        "scene",
        "room",
        "lifestyle",
        "ambient",
        "hero",
        "living",
        "space",
        "氛围",
        "场景",
    },
    "detail": {
        "detail",
        "close",
        "closeup",
        "texture",
        "fabric",
        "corner",
        "leg",
        "细节",
        "详情",
    },
    "variant": {
        "variant",
        "color",
        "swatch",
        "pink",
        "green",
        "gray",
        "grey",
        "black",
        "white",
        "blue",
        "变体",
        "颜色",
        "粉",
    },
    "spec": {
        "dimension",
        "size",
        "spec",
        "measurement",
        "尺寸",
        "规格",
    },
}


@dataclass(frozen=True)
class Product:
    sku: str
    category: str
    name: str
    source_dir: Path
    focus_keyword: str = ""
    status: str = "draft"


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def image_files(source_dir: Path) -> list[Path]:
    if not source_dir.exists():
        return []
    return sorted(
        path
        for path in source_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTS and not path.name.startswith(".")
    )


def classify_image(path: Path) -> set[str]:
    text = " ".join(part.lower() for part in path.parts[-4:])
    roles = {
        role
        for role, keywords in ROLE_KEYWORDS.items()
        if any(keyword.lower() in text for keyword in keywords)
    }
    if not roles:
        roles.add("unclassified")
    return roles


def dimensions_with_imagemagick(path: Path) -> dict[str, int] | None:
    identify = shutil.which("magick") or shutil.which("identify")
    if not identify:
        return None
    cmd = [identify, "identify", "-format", "%w %h", str(path)] if identify.endswith("magick") else [
        identify,
        "-format",
        "%w %h",
        str(path),
    ]
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    match = re.search(r"(\d+)\s+(\d+)", result.stdout)
    if not match:
        return None
    return {"width": int(match.group(1)), "height": int(match.group(2))}


def analyze_product(product: Product, required_roles: list[str]) -> dict[str, Any]:
    files = image_files(product.source_dir)
    assets = []
    role_counts: dict[str, int] = {}
    for file_path in files:
        roles = sorted(classify_image(file_path))
        for role in roles:
            role_counts[role] = role_counts.get(role, 0) + 1
        assets.append(
            {
                "path": str(file_path),
                "filename": file_path.name,
                "roles": roles,
                "dimensions": dimensions_with_imagemagick(file_path),
            }
        )

    missing = [role for role in required_roles if role_counts.get(role, 0) == 0]
    return {
        "sku": product.sku,
        "category": product.category,
        "name": product.name,
        "source_dir": str(product.source_dir),
        "image_count": len(files),
        "role_counts": role_counts,
        "missing_required_roles": missing,
        "assets": assets,
    }


def load_products(path: Path) -> list[Product]:
    rows = read_json(path)
    products = []
    for row in rows:
        products.append(
            Product(
                sku=row["sku"],
                category=row["category"],
                name=row.get("name") or row["sku"],
                source_dir=Path(row["source_dir"]).expanduser(),
                focus_keyword=row.get("focus_keyword", ""),
                status=row.get("status", "draft"),
            )
        )
    return products


def required_roles_for(category_config: dict[str, Any], product: Product, site_config: dict[str, Any]) -> list[str]:
    category = category_config.get(product.category, {})
    return list(
        category.get("required_image_roles")
        or site_config.get("image_policy", {}).get("required_roles")
        or ["white_bg", "lifestyle", "detail"]
    )


def command_doctor(args: argparse.Namespace) -> int:
    checks = [
        {
            "name": "WORDPRESS_BASE_URL",
            "ok": bool(os.getenv("WORDPRESS_BASE_URL")),
            "required": False,
            "detail": "Needed only for upload integrations.",
        },
        {
            "name": "WOOCOMMERCE_CONSUMER_KEY",
            "ok": bool(os.getenv("WOOCOMMERCE_CONSUMER_KEY")),
            "required": False,
            "detail": "Needed only for upload integrations.",
        },
        {
            "name": "ImageMagick",
            "ok": bool(shutil.which("magick") or shutil.which("identify")),
            "required": False,
            "detail": "Enables image dimensions in analysis reports.",
        },
        {
            "name": "cwebp",
            "ok": bool(shutil.which("cwebp")),
            "required": False,
            "detail": "Useful for local WebP conversion workflows.",
        },
    ]
    print(json.dumps(checks, ensure_ascii=False, indent=2) if args.json else format_checks(checks))
    return 0 if all(check["ok"] or not check["required"] for check in checks) else 1


def format_checks(checks: list[dict[str, Any]]) -> str:
    lines = []
    for check in checks:
        marker = "ok" if check["ok"] else "missing"
        lines.append(f"{marker:7} {check['name']} - {check['detail']}")
    return "\n".join(lines)


def command_analyze(args: argparse.Namespace) -> int:
    site_config = read_json(Path(args.site_config))
    category_config = read_json(Path(args.category_config))
    products = load_products(Path(args.products))
    rows = [
        analyze_product(product, required_roles_for(category_config, product, site_config))
        for product in products
        if args.category is None or product.category == args.category
    ]
    write_json(Path(args.out), rows)
    print(f"Wrote image analysis for {len(rows)} products to {args.out}")
    return 0


def command_plan(args: argparse.Namespace) -> int:
    site_config = read_json(Path(args.site_config))
    category_config = read_json(Path(args.category_config))
    products = load_products(Path(args.products))
    rows = []
    for product in products:
        if args.category is not None and product.category != args.category:
            continue
        required_roles = required_roles_for(category_config, product, site_config)
        analysis = analyze_product(product, required_roles)
        category = category_config.get(product.category, {})
        rows.append(
            {
                "sku": product.sku,
                "status": product.status,
                "name": product.name,
                "slug": slugify(f"{product.sku}-{product.name}"),
                "category": category.get("woocommerce_category", product.category),
                "focus_keyword": product.focus_keyword,
                "ready_for_upload": analysis["image_count"] > 0 and not analysis["missing_required_roles"],
                "missing_required_roles": analysis["missing_required_roles"],
                "image_count": analysis["image_count"],
                "recommended_gallery_limit": site_config.get("image_policy", {}).get("max_gallery_images", 8),
            }
        )
    write_json(Path(args.out), rows)
    ready = sum(1 for row in rows if row["ready_for_upload"])
    print(f"Wrote upload plan for {len(rows)} products to {args.out}; ready={ready}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Plan catalog publishing workflows.")
    sub = parser.add_subparsers(dest="command", required=True)

    doctor = sub.add_parser("doctor", help="Check local optional tooling and environment variables.")
    doctor.add_argument("--json", action="store_true")
    doctor.set_defaults(func=command_doctor)

    for name, help_text, func, default_out in [
        ("analyze", "Analyze source images and required visual roles.", command_analyze, "review/image-analysis.json"),
        ("plan", "Create a dry-run upload plan from product and image data.", command_plan, "review/upload-plan.json"),
    ]:
        command = sub.add_parser(name, help=help_text)
        command.add_argument("--site-config", default="config/site.example.json")
        command.add_argument("--category-config", default="config/categories.example.json")
        command.add_argument("--products", default="data/products.example.json")
        command.add_argument("--category", help="Limit to one logical category, such as collection-a.")
        command.add_argument("--out", default=default_out)
        command.set_defaults(func=func)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
