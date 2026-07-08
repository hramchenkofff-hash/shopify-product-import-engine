# Shopify Product Import Engine

A lightweight Python toolkit for generating a realistic demo product catalog and
importing it into Shopify through the Admin GraphQL API.

The project is self-contained, runs from the repository root, and uses only
Python standard library modules.

## Features

- Generate 300 realistic HORECA and food packaging demo products.
- Export generated products as JSON and CSV.
- Start a local Shopify OAuth callback server.
- Build a Shopify OAuth authorization URL.
- Save the Shopify access token locally for later imports.
- Preview product import operations with a dry run.
- Import generated products into Shopify with duplicate checks by SKU and title.

## Project Structure

```text
.
├── catalog_config.json              # Source catalog categories and options
├── generate_shopify_products_demo.py # Demo product generator
├── shopify_oauth_start.py           # OAuth authorization URL generator
├── shopify_oauth_server.py          # Local OAuth callback server
├── sync_products_to_shopify.py      # Shopify product import script
├── .env.example                     # Environment variable template
├── .gitignore                       # Local, secret, and generated file ignores
├── requirements.txt                 # Python dependency note
└── README.md                        # Project documentation
```

Generated local files are intentionally ignored by Git:

```text
generated_products.json
generated_products.csv
shopify_token.json
shopify_import_results.json
```

## Quick Start

Use Python 3.10 or newer from the repository root.

```bash
cp .env.example .env
python generate_shopify_products_demo.py
```

Fill `.env` with your Shopify app credentials before running the OAuth flow.

## OAuth Setup

Create or configure a Shopify app with a redirect URL matching:

```text
http://localhost:8000/callback
```

Set the required environment variables:

```bash
export SHOPIFY_CLIENT_ID=your_client_id
export SHOPIFY_CLIENT_SECRET=your_client_secret
export SHOPIFY_STORE_DOMAIN=your-store.myshopify.com
export SHOPIFY_REDIRECT_URI=http://localhost:8000/callback
export SHOPIFY_SCOPES=read_products,write_products,read_inventory,write_inventory,read_locations
```

Start the local callback server:

```bash
python shopify_oauth_server.py
```

In another terminal, generate the authorization URL:

```bash
python shopify_oauth_start.py
```

Open the printed URL in a browser and approve the app. After Shopify redirects
back to the local callback server, the access token is saved to:

```text
shopify_token.json
```

Do not commit this file.

## Generate Demo Products

Generate the demo catalog from `catalog_config.json`:

```bash
python generate_shopify_products_demo.py
```

The command creates:

```text
generated_products.json
generated_products.csv
```

Each file contains 300 generated Packora demo products with Shopify-friendly
fields such as title, handle, description, SKU, pricing, tags, features, and
collections.

## Dry Run Import

Preview the import without calling the Shopify API:

```bash
python sync_products_to_shopify.py --dry-run
```

Limit the preview to a subset of generated products:

```bash
python sync_products_to_shopify.py --dry-run --limit 10
```

The dry run requires both `generated_products.json` and `shopify_token.json` to
exist, but it does not create or update products in Shopify.

## Import Products

Import generated products into Shopify:

```bash
python sync_products_to_shopify.py --apply
```

Import only the first N products:

```bash
python sync_products_to_shopify.py --apply --limit 10
```

The script asks for explicit confirmation before creating products. Type
`IMPORT` when prompted to continue.

Import results are written to:

```text
shopify_import_results.json
```

## Project Workflow

1. Configure Shopify app credentials in `.env` or export them in the shell.
2. Run `python generate_shopify_products_demo.py`.
3. Run `python shopify_oauth_server.py`.
4. Run `python shopify_oauth_start.py` and approve the generated OAuth URL.
5. Run `python sync_products_to_shopify.py --dry-run`.
6. Run `python sync_products_to_shopify.py --apply` when the preview looks correct.

## Dependencies

This project uses only Python standard library modules. No third-party packages
are required.
