# Product Catalog Publishing Workflow

This project supports a repeatable workflow for turning supplier image folders and product notes into WooCommerce-ready catalog drafts.

## 1. Prepare Images

Each SKU should have its own folder. A complete product folder normally includes:

- A clean white-background product image for the main gallery image.
- One or more lifestyle images that show the product in a real usage context.
- Detail images for material, finish, construction, hardware, or scale.
- Variant images when the same product has different colors, configurations, or materials.

When assets are incomplete, keep the SKU out of the upload queue and record the missing role in the analysis report.

## 2. Configure The Catalog

Copy the example files before using real data:

```bash
cp config/site.example.json config/site.local.json
cp config/categories.example.json config/categories.local.json
cp data/products.example.json data/products.local.json
```

The local files can contain private product names, source paths, and WordPress category mappings. They are safe to keep out of Git when paired with the provided `.gitignore` patterns.

## 3. Analyze Assets

Run the image role analyzer:

```bash
python3 tools/catalog_cli.py analyze \
  --site-config config/site.local.json \
  --category-config config/categories.local.json \
  --products data/products.local.json \
  --out review/image-analysis.json
```

The analyzer classifies files by filename and folder hints. If ImageMagick is installed, it also includes dimensions.

## 4. Build An Upload Plan

Create a dry-run plan:

```bash
python3 tools/catalog_cli.py plan \
  --site-config config/site.local.json \
  --category-config config/categories.local.json \
  --products data/products.local.json \
  --out review/upload-plan.json
```

The plan marks each product as ready only when it has images and all required roles.

## 5. Publish

Production upload scripts should consume `review/upload-plan.json`, upload images to WordPress, create WooCommerce drafts, and write a posted-products log. Keep credentials in `.env`, never in source files.

Recommended publication order:

1. Upload media and capture media IDs.
2. Create or update the WooCommerce product as `draft`.
3. Attach gallery images in the chosen order.
4. Set SEO metadata.
5. Save a local JSON receipt with SKU, product ID, URL, image IDs, and timestamp.

## 6. Review

Before publishing a draft, verify:

- The main image is the processed white-background image.
- Detail images are not discarded just because they include annotations or watermarks.
- Variant images are included when they represent a real color or configuration option.
- Product copy and SEO keywords match the actual product.
- The draft is not accidentally published before visual review.
