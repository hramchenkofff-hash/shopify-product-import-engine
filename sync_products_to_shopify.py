import argparse
import json
import os
import sys
import time
from urllib import error, request


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_PATH = os.path.join(BASE_DIR, "shopify_token.json")
PRODUCTS_PATH = os.path.join(BASE_DIR, "generated_products.json")
RESULTS_PATH = os.path.join(BASE_DIR, "shopify_import_results.json")
SHOPIFY_API_VERSION = "2026-07"


def print_missing_token_message():
    print("Shopify access token not found.", file=sys.stderr)
    print("To authorize this application, start the callback server:", file=sys.stderr)
    print("python shopify_oauth_server.py", file=sys.stderr)
    print("Then, in another terminal, run:", file=sys.stderr)
    print("python shopify_oauth_start.py", file=sys.stderr)
    print(
        "After successful authorization a shopify_token.json file will be "
        "created automatically.",
        file=sys.stderr,
    )
    print("Then run:", file=sys.stderr)
    print("python sync_products_to_shopify.py --dry-run", file=sys.stderr)


def load_token():
    if not os.path.exists(TOKEN_PATH):
        print_missing_token_message()
        sys.exit(1)

    with open(TOKEN_PATH, "r", encoding="utf-8") as file:
        token_data = json.load(file)

    required_fields = ["shop", "access_token"]
    missing = [field for field in required_fields if not token_data.get(field)]
    if missing:
        raise RuntimeError(f"Missing fields in {TOKEN_PATH}: {', '.join(missing)}")

    return token_data


def load_products():
    with open(PRODUCTS_PATH, "r", encoding="utf-8") as file:
        products = json.load(file)

    if not isinstance(products, list):
        raise RuntimeError(f"{PRODUCTS_PATH} must contain a JSON array")

    return products


def build_product_mutation(product):
    product_status = str(product.get("status") or "active").upper()
    if product_status not in {"ACTIVE", "DRAFT", "ARCHIVED"}:
        product_status = "ACTIVE"

    tags = product.get("tags") or []
    if isinstance(tags, str):
        tags = [tag.strip() for tag in tags.split(",") if tag.strip()]

    product_input = {
        "title": product.get("title", ""),
        "descriptionHtml": product.get("description", ""),
        "vendor": product.get("vendor", ""),
        "productType": product.get("product_type", ""),
        "tags": tags,
        "status": product_status,
    }

    variant_input = {
        "price": str(product.get("price", "")),
        "inventoryPolicy": "DENY",
        "inventoryItem": {
            "sku": product.get("sku", ""),
            "tracked": False,
        },
    }
    barcode = product.get("barcode")
    if barcode:
        variant_input["barcode"] = str(barcode)

    compare_at_price = product.get("compare_at_price")
    if compare_at_price:
        variant_input["compareAtPrice"] = str(compare_at_price)

    product_mutation = """
    mutation CreateProduct($product: ProductCreateInput!) {
      productCreate(product: $product) {
        product {
          id
          title
        }
        userErrors {
          field
          message
        }
      }
    }
    """

    variant_update_mutation = """
    mutation UpdateProductVariant($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
      productVariantsBulkUpdate(
        productId: $productId,
        variants: $variants,
        allowPartialUpdates: true
      ) {
        product {
          id
        }
        productVariants {
          id
          sku
          barcode
          price
          compareAtPrice
          inventoryItem {
            id
            sku
            tracked
          }
        }
        userErrors {
          field
          message
        }
      }
    }
    """

    return {
        "product_mutation": product_mutation,
        "product_variables": {
            "product": product_input,
        },
        "variant_update_mutation": variant_update_mutation,
        "variant_input": variant_input,
    }


def shopify_graphql_request(shop, access_token, query, variables):
    endpoint = f"https://{shop}/admin/api/{SHOPIFY_API_VERSION}/graphql.json"
    payload = json.dumps(
        {
            "query": query,
            "variables": variables,
        }
    ).encode("utf-8")
    graphql_request = request.Request(
        endpoint,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "X-Shopify-Access-Token": access_token,
        },
        method="POST",
    )

    try:
        with request.urlopen(graphql_request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        body = exc.read().decode("utf-8")
        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            payload = {"errors": [{"message": body}]}
        return payload
    except error.URLError as exc:
        return {"errors": [{"message": str(exc)}]}


def graphql_errors(response):
    return response.get("errors") or []


def user_errors(response, mutation_name):
    return response.get("data", {}).get(mutation_name, {}).get("userErrors") or []


def first_node(connection):
    nodes = connection.get("nodes")
    if nodes:
        return nodes[0]

    edges = connection.get("edges") or []
    if edges:
        return edges[0].get("node")

    return None


def find_existing_by_sku(shop, access_token, sku):
    if not sku:
        return None

    query = """
    query FindVariantBySku($query: String!) {
      productVariants(first: 1, query: $query) {
        nodes {
          id
          sku
          product {
            id
            title
          }
          inventoryItem {
            id
            sku
          }
        }
      }
    }
    """
    response = shopify_graphql_request(
        shop,
        access_token,
        query,
        {"query": f"sku:{sku}"},
    )
    if graphql_errors(response):
        return {"errors": graphql_errors(response)}

    variant = first_node(response.get("data", {}).get("productVariants", {}))
    if not variant:
        return None

    product = variant.get("product") or {}
    return {
        "product_id": product.get("id", ""),
        "product_title": product.get("title", ""),
        "variant_id": variant.get("id", ""),
        "inventory_item_id": (variant.get("inventoryItem") or {}).get("id", ""),
    }


def find_existing_by_title(shop, access_token, title):
    if not title:
        return None

    safe_title = title.replace('"', '\\"')
    query = """
    query FindProductByTitle($query: String!) {
      products(first: 1, query: $query) {
        nodes {
          id
          title
          variants(first: 1) {
            nodes {
              id
              sku
              inventoryItem {
                id
              }
            }
          }
        }
      }
    }
    """
    response = shopify_graphql_request(
        shop,
        access_token,
        query,
        {"query": f'title:"{safe_title}"'},
    )
    if graphql_errors(response):
        return {"errors": graphql_errors(response)}

    product = first_node(response.get("data", {}).get("products", {}))
    if not product:
        return None

    variant = first_node(product.get("variants", {})) or {}
    return {
        "product_id": product.get("id", ""),
        "product_title": product.get("title", ""),
        "variant_id": variant.get("id", ""),
        "inventory_item_id": (variant.get("inventoryItem") or {}).get("id", ""),
        "sku": variant.get("sku", ""),
    }


def get_default_variant(shop, access_token, product_id):
    query = """
    query GetProductDefaultVariant($id: ID!) {
      product(id: $id) {
        id
        variants(first: 1) {
          nodes {
            id
            sku
            inventoryItem {
              id
              sku
            }
          }
        }
      }
    }
    """
    response = shopify_graphql_request(
        shop,
        access_token,
        query,
        {"id": product_id},
    )
    if graphql_errors(response):
        return None, graphql_errors(response)

    product = response.get("data", {}).get("product") or {}
    variant = first_node(product.get("variants", {}))
    if not variant:
        return None, [{"message": "No default variant found for created product"}]

    return variant, []


def skip_existing_result(product, existing, reason):
    product_id = existing.get("product_id", "")
    variant_id = existing.get("variant_id", "")
    errors = []
    if reason:
        errors.append({"message": reason})

    return {
        "sku": product.get("sku", ""),
        "title": product.get("title", ""),
        "shopify_product_id": product_id,
        "shopify_variant_id": variant_id,
        "status": "skipped_existing",
        "errors": errors,
    }


def create_product(shop, access_token, product):
    sku = product.get("sku", "")
    title = product.get("title", "")
    mutation = build_product_mutation(product)

    result = {
        "sku": sku,
        "title": title,
        "shopify_product_id": "",
        "shopify_variant_id": "",
        "status": "failed",
        "errors": [],
    }

    existing_by_sku = find_existing_by_sku(shop, access_token, sku)
    if existing_by_sku:
        if existing_by_sku.get("errors"):
            result["errors"].extend(existing_by_sku["errors"])
            return result
        return skip_existing_result(product, existing_by_sku, "")

    existing_by_title = find_existing_by_title(shop, access_token, title)
    if existing_by_title:
        if existing_by_title.get("errors"):
            result["errors"].extend(existing_by_title["errors"])
            return result
        return skip_existing_result(
            product,
            existing_by_title,
            "Existing product found by title before SKU was assigned",
        )

    product_response = shopify_graphql_request(
        shop,
        access_token,
        mutation["product_mutation"],
        mutation["product_variables"],
    )
    if graphql_errors(product_response):
        result["errors"].extend(graphql_errors(product_response))
        return result

    product_errors = user_errors(product_response, "productCreate")
    if product_errors:
        result["errors"].extend(product_errors)
        return result

    shopify_product = (
        product_response.get("data", {})
        .get("productCreate", {})
        .get("product")
        or {}
    )
    product_id = shopify_product.get("id")
    result["shopify_product_id"] = product_id or ""
    if not product_id:
        result["errors"].append({"message": "Shopify did not return product id"})
        return result

    variant, variant_lookup_errors = get_default_variant(shop, access_token, product_id)
    if variant_lookup_errors:
        result["status"] = "partial_failed"
        result["errors"].extend(variant_lookup_errors)
        return result

    variant_id = variant.get("id")
    result["shopify_variant_id"] = variant_id or ""
    if not variant_id:
        result["status"] = "partial_failed"
        result["errors"].append({"message": "Shopify did not return default variant id"})
        return result

    variant_input = mutation["variant_input"].copy()
    variant_input["id"] = variant_id
    variant_response = shopify_graphql_request(
        shop,
        access_token,
        mutation["variant_update_mutation"],
        {
            "productId": product_id,
            "variants": [variant_input],
        },
    )
    if graphql_errors(variant_response):
        result["status"] = "partial_failed"
        result["errors"].extend(graphql_errors(variant_response))
        return result

    variant_errors = user_errors(variant_response, "productVariantsBulkUpdate")
    if variant_errors:
        result["status"] = "partial_failed"
        result["errors"].extend(variant_errors)
        return result

    result["status"] = "created"
    return result


def save_results(results):
    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)
        file.write("\n")


def dry_run(token_data, products, limit):
    selected_products = products[:limit] if limit else products
    preview_products = selected_products[:5]

    print("DRY RUN - Shopify API will not be called")
    print(f"Shop: {token_data['shop']}")
    print(f"Scopes: {token_data.get('scope', '')}")
    print(f"Products found: {len(products)}")
    print(f"Products selected: {len(selected_products)}")
    print()
    print("Operations that would be called in apply mode:")
    print("- query productVariants by SKU")
    print("- query products by title if SKU is not found")
    print("- mutation productCreate")
    print("- query default variant")
    print("- mutation productVariantsBulkUpdate")
    print()
    print("First products to import:")
    for product in preview_products:
        mutation = build_product_mutation(product)
        print(
            f"- {product.get('sku', '')}: {product.get('title', '')} "
            f"(${product.get('price', '')})"
        )
        print("  product payload:")
        print(json.dumps(mutation["product_variables"]["product"], indent=2))
        print("  variant payload:")
        print(json.dumps(mutation["variant_input"], indent=2))


def apply_import(token_data, products, limit):
    selected_products = products[:limit] if limit else products
    print(f"Shop: {token_data['shop']}")
    print(f"Products selected for import: {len(selected_products)}")
    confirmation = input("Type IMPORT to continue: ")
    if confirmation != "IMPORT":
        print("Import cancelled")
        return []

    results = []
    for product in selected_products:
        result = create_product(
            token_data["shop"],
            token_data["access_token"],
            product,
        )
        results.append(result)
        print(f"{result['status']}: {result['sku']} - {result['title']}")
        time.sleep(0.3)

    save_results(results)
    return results


def parse_args():
    parser = argparse.ArgumentParser(
        description="Import generated Packora demo products into Shopify."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Preview import without API calls")
    mode.add_argument("--apply", action="store_true", help="Create products in Shopify")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of products")
    return parser.parse_args()


def count_status(results, status):
    return len([result for result in results if result["status"] == status])


def print_summary(results, attempted):
    print()
    print("Summary")
    print(f"attempted: {attempted}")
    print(f"created: {count_status(results, 'created')}")
    print(f"skipped_existing: {count_status(results, 'skipped_existing')}")
    print(f"partial_failed: {count_status(results, 'partial_failed')}")
    print(f"failed: {count_status(results, 'failed')}")
    print(f"results file path: {RESULTS_PATH}")


def main():
    if not os.path.exists(TOKEN_PATH) and not any(
        arg in {"-h", "--help"} for arg in sys.argv[1:]
    ):
        print_missing_token_message()
        sys.exit(1)

    args = parse_args()
    token_data = load_token()
    products = load_products()

    if args.limit is not None and args.limit <= 0:
        print("--limit must be greater than 0", file=sys.stderr)
        sys.exit(1)

    selected_count = min(args.limit, len(products)) if args.limit else len(products)

    if args.dry_run:
        dry_run(token_data, products, args.limit)
        print_summary([], 0)
        return

    results = apply_import(token_data, products, args.limit)
    print_summary(results, selected_count if results else 0)


if __name__ == "__main__":
    main()
