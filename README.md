# WordPress Catalog Workflow Toolkit

English | [中文](#中文介绍)

A lightweight Python toolkit for product catalog operations: asset organization, image coverage checks, WooCommerce upload planning, and review receipts.

The original workflow was built for a real international commerce catalog with many SKUs. Each product needed SEO copy, a clean white-background main image, lifestyle imagery, detail shots, variant handling, WebP output, and WooCommerce draft creation. This repository keeps the public, reusable part of that workflow while keeping private assets, credentials, generated drafts, and production-only scripts out of Git.

## What It Does

- Reads a product manifest from JSON.
- Inspects each product image folder.
- Classifies images into practical catalog roles such as `white_bg`, `lifestyle`, `detail`, `variant`, and `spec`.
- Reports missing required image roles before upload.
- Builds a dry-run upload plan that a production publisher can consume.
- Keeps generated drafts, private assets, credentials, and client-specific production scripts out of the public repository by default.

## Repository Layout

```text
.
├── config/
│   ├── categories.example.json
│   └── site.example.json
├── data/
│   └── products.example.json
├── docs/
│   └── WORKFLOW.md
├── review/
│   └── .gitkeep
├── tools/
│   ├── catalog_cli.py
│   └── make_contact_sheet.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

Local production folders such as `drafts/`, `webp/`, and generated `review/` outputs are intentionally ignored.

## Requirements

- Python 3.10 or newer.
- No required Python package dependencies for the public CLI.
- Optional: ImageMagick for image dimensions in reports.
- Optional: `cwebp` for local WebP conversion pipelines.

Check your environment:

```bash
python3 tools/catalog_cli.py doctor
```

## Quick Start

Create local working copies of the example config:

```bash
cp config/site.example.json config/site.local.json
cp config/categories.example.json config/categories.local.json
cp data/products.example.json data/products.local.json
cp .env.example .env
```

Edit `data/products.local.json` so each product points to a local image folder:

```json
[
  {
    "sku": "SKU-1001",
    "category": "collection-a",
    "name": "Sample Product",
    "focus_keyword": "sample product keyword",
    "source_dir": "/absolute/path/to/SKU-1001",
    "status": "draft"
  }
]
```

Analyze image coverage:

```bash
python3 tools/catalog_cli.py analyze \
  --site-config config/site.local.json \
  --category-config config/categories.local.json \
  --products data/products.local.json \
  --out review/image-analysis.json
```

Build a dry-run upload plan:

```bash
python3 tools/catalog_cli.py plan \
  --site-config config/site.local.json \
  --category-config config/categories.local.json \
  --products data/products.local.json \
  --out review/upload-plan.json
```

## Image Role Rules

The analyzer uses folder and filename hints, so consistent naming matters.

| Role | Typical Filename Hints | Purpose |
| --- | --- | --- |
| `white_bg` | `white`, `main`, `front`, `cutout`, `packshot`, `product`, `白底`, `主图` | Main product image |
| `lifestyle` | `room`, `scene`, `living`, `space`, `ambient`, `hero`, `氛围`, `场景` | Context imagery |
| `detail` | `detail`, `closeup`, `texture`, `fabric`, `corner`, `leg`, `细节`, `详情` | Construction and material proof |
| `variant` | `color`, `pink`, `gray`, `grey`, `swatch`, `变体`, `颜色` | Color or configuration variant |
| `spec` | `dimension`, `size`, `measurement`, `尺寸`, `规格` | Size or technical image |

For production work, the role report should be reviewed by a human before upload. A watermarked supplier image may still be valid as a detail shot, and a color variant should be included when it represents an actual sellable option.

## WooCommerce Integration

`tools/catalog_cli.py` does not upload anything. It creates a JSON plan that an upload integration can consume. A production publisher should:

1. Read the upload plan.
2. Upload selected images to WordPress media.
3. Create WooCommerce products as drafts.
4. Attach image galleries and SEO metadata.
5. Write a local receipt with SKU, WordPress product ID, media IDs, status, and timestamp.

Keep WooCommerce credentials in `.env`:

```bash
WORDPRESS_BASE_URL=https://example.com
WOOCOMMERCE_CONSUMER_KEY=ck_your_key_here
WOOCOMMERCE_CONSUMER_SECRET=cs_your_secret_here
```

## Public vs Local Files

The public repository is designed to avoid leaking private operational data.

Ignored by default:

- `.env` and other local environment files.
- Generated Markdown drafts.
- Generated WebP assets.
- Review JSON files and contact sheets.
- Legacy production scripts with hardcoded local paths, private URLs, product IDs, or client-specific batch data.

Safe to publish:

- Generic CLI tools.
- Example configuration.
- Workflow documentation.
- Empty output directories represented by `.gitkeep`.

## Development Checks

Run the lightweight local checks:

```bash
python3 -m py_compile tools/catalog_cli.py tools/make_contact_sheet.py
python3 tools/catalog_cli.py doctor
python3 tools/catalog_cli.py analyze --out review/example-image-analysis.json
python3 tools/catalog_cli.py plan --out review/example-upload-plan.json
```

## 中文介绍

本项目是一个面向外贸独立站产品目录运营的轻量级 Python 工具包，用来整理产品素材、检查图片是否齐全、生成 WooCommerce 上传计划，并保留人工复核记录。

它来自一个真实的外贸独立站工作流：产品通常需要白底主图、场景图、细节图、颜色或款式变体、WebP 图片、SEO 文案，以及 WooCommerce 草稿发布流程。这个仓库只保留适合公开发布和复用的部分；私有图片、账号密钥、生成草稿、客户数据和生产环境脚本默认不会进入 GitHub。

## 主要功能

- 从 JSON 产品清单读取 SKU、品类、名称、关键词和图片目录。
- 扫描每个产品的本地图片文件夹。
- 按文件名和目录线索识别图片角色，例如 `white_bg`、`lifestyle`、`detail`、`variant`、`spec`。
- 在上传前报告缺失的必要图片类型。
- 生成 dry-run 上传计划，供后续 WooCommerce 发布脚本读取。
- 通过 `.gitignore` 默认隔离本地凭据、生成文件、图片资产和生产专用脚本。

## 快速开始

复制示例配置为本地配置：

```bash
cp config/site.example.json config/site.local.json
cp config/categories.example.json config/categories.local.json
cp data/products.example.json data/products.local.json
cp .env.example .env
```

在 `data/products.local.json` 中填写产品信息和图片目录：

```json
[
  {
    "sku": "SKU-1001",
    "category": "collection-a",
    "name": "Sample Product",
    "focus_keyword": "sample product keyword",
    "source_dir": "/absolute/path/to/SKU-1001",
    "status": "draft"
  }
]
```

检查图片覆盖情况：

```bash
python3 tools/catalog_cli.py analyze \
  --site-config config/site.local.json \
  --category-config config/categories.local.json \
  --products data/products.local.json \
  --out review/image-analysis.json
```

生成上传计划：

```bash
python3 tools/catalog_cli.py plan \
  --site-config config/site.local.json \
  --category-config config/categories.local.json \
  --products data/products.local.json \
  --out review/upload-plan.json
```

## 适合公开的内容

- 通用 CLI 工具。
- 示例站点配置和品类配置。
- 示例产品清单。
- 工作流文档。
- 空的输出目录占位文件。

## 不应公开的内容

- `.env` 或任何真实账号密钥。
- 已生成的 Markdown 产品草稿。
- WebP 产品图片和供应商素材。
- 复核截图、上传回执和审计 JSON。
- 带有本地路径、真实站点地址、产品 ID 或客户数据的生产脚本。

## License

MIT. See `LICENSE`.
