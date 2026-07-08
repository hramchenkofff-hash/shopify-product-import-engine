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
The OAuth scripts read `.env` automatically.

## First-time Setup

Start from a fresh clone with no local token file:

```bash
cp .env.example .env
```

Fill `.env` with your Shopify app credentials:

```text
SHOPIFY_CLIENT_ID=your_client_id
SHOPIFY_CLIENT_SECRET=your_client_secret
SHOPIFY_STORE_DOMAIN=your-store.myshopify.com
SHOPIFY_REDIRECT_URI=http://localhost:8000/callback
SHOPIFY_SCOPES=read_products,write_products,read_inventory,write_inventory,read_locations
```

Generate the demo product catalog:

```bash
python generate_shopify_products_demo.py
```

Start the local OAuth callback server:

```bash
python shopify_oauth_server.py
```

In another terminal, generate and open the Shopify authorization URL:

```bash
python shopify_oauth_start.py
```

After successful authorization, `shopify_token.json` is created automatically in
the project root. The import script can use it immediately:

```bash
python sync_products_to_shopify.py --dry-run
python sync_products_to_shopify.py --apply
```

## OAuth Setup

Create or configure a Shopify app with a redirect URL matching:

```text
http://localhost:8000/callback
```

Set the required values in `.env` or export them in your shell:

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

## Using ngrok for Local Development

Some Shopify app setups do not accept `http://localhost:8000/callback` as a
valid Redirect URI. In that case, expose the local callback server through an
HTTPS tunnel with ngrok.

Start the local callback server:

```bash
python shopify_oauth_server.py
```

In a separate terminal, start ngrok for port `8000`:

```bash
ngrok http 8000
```

Copy the HTTPS Forwarding URL from ngrok. It will look similar to:

```text
https://xxxxx.ngrok-free.app
```

Update `.env` so the redirect URI uses the ngrok domain:

```text
SHOPIFY_REDIRECT_URI=https://xxxxx.ngrok-free.app/callback
```

In the Shopify Dev Dashboard, add the same Redirect URL to the Shopify app
version:

```text
https://xxxxx.ngrok-free.app/callback
```

Release the updated app version. Shopify will not accept the OAuth redirect
until the Redirect URL is included in a released app version.

After that, generate the authorization URL:

```bash
python shopify_oauth_start.py
```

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

1. Copy `.env.example` to `.env`.
2. Fill `SHOPIFY_CLIENT_ID` and `SHOPIFY_CLIENT_SECRET`.
3. Fill `SHOPIFY_STORE_DOMAIN`, `SHOPIFY_REDIRECT_URI`, and `SHOPIFY_SCOPES`.
4. Run `python shopify_oauth_server.py`.
5. If Shopify requires HTTPS, run `ngrok http 8000` in another terminal.
6. If using ngrok, update `SHOPIFY_REDIRECT_URI` in `.env`.
7. Add the same Redirect URL in the Shopify Dev Dashboard.
8. Release a new Shopify app version with that Redirect URL.
9. Run `python shopify_oauth_start.py`.
10. Open the generated URL and complete OAuth.
11. Confirm that `shopify_token.json` was created in the project root.
12. Run `python generate_shopify_products_demo.py`.
13. Run `python sync_products_to_shopify.py --dry-run`.
14. Run `python sync_products_to_shopify.py --apply` when the preview looks correct.

## Common Issues

### Missing required environment variable

Cause: `.env` is missing, incomplete, or the required variable is empty.

Fix: copy `.env.example` to `.env` and fill all Shopify values before running
the OAuth scripts.

### redirect_uri is not whitelisted

Cause: `SHOPIFY_REDIRECT_URI` is not listed in the released Shopify app version.

Fix: add the exact Redirect URL to the Shopify Dev Dashboard and release a new
app version. If using ngrok, include the full `/callback` URL.

### shopify_token.json not found

Cause: OAuth has not been completed yet, so the access token file has not been
created.

Fix: run `python shopify_oauth_server.py`, then run
`python shopify_oauth_start.py` in another terminal and complete OAuth.

### Invalid Shopify HMAC

Cause: the callback is being handled with the wrong Client Secret, or the
callback URL does not match the current Shopify app configuration.

Fix: verify `SHOPIFY_CLIENT_SECRET`, `SHOPIFY_REDIRECT_URI`, and the Redirect
URL in the released Shopify app version.

## Dependencies

This project uses only Python standard library modules. No third-party packages
are required.
