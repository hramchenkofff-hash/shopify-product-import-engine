import hashlib
import hmac
import json
import os
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib import parse, request


# Run:
# python shopify_oauth_server.py
#
# Required env:
# SHOPIFY_CLIENT_ID
# SHOPIFY_CLIENT_SECRET
# SHOPIFY_SCOPES
# SHOPIFY_REDIRECT_URI

HOST = "localhost"
PORT = 8000
ENV_PATH = Path(__file__).resolve().parent / ".env"
TOKEN_PATH = Path(__file__).resolve().parent / "shopify_token.json"


def load_env_file(path=ENV_PATH):
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        name, value = line.split("=", 1)
        name = name.strip()
        value = value.strip().strip('"').strip("'")
        if name:
            os.environ.setdefault(name, value)


def get_required_env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def verify_hmac(query_params, api_secret):
    received_hmac = query_params.get("hmac", [""])[0]
    if not received_hmac:
        return False

    pairs = []
    for key in sorted(query_params):
        if key in {"hmac", "signature"}:
            continue
        for value in query_params[key]:
            pairs.append(f"{key}={value}")

    message = "&".join(pairs)
    digest = hmac.new(
        api_secret.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(digest, received_hmac)


def exchange_code_for_token(shop, code, api_key, api_secret):
    url = f"https://{shop}/admin/oauth/access_token"
    payload = json.dumps(
        {
            "client_id": api_key,
            "client_secret": api_secret,
            "code": code,
        }
    ).encode("utf-8")
    token_request = request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with request.urlopen(token_request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def save_token(shop, token_payload):
    token_data = {
        "shop": shop,
        "access_token": token_payload["access_token"],
        "scope": token_payload.get("scope", ""),
        "created_at": int(time.time()),
    }
    with TOKEN_PATH.open("w", encoding="utf-8") as file:
        json.dump(token_data, file, indent=2)
        file.write("\n")


class ShopifyOAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = parse.urlparse(self.path)
        if parsed_url.path != "/callback":
            self.send_text(404, "Not Found")
            return

        query_params = parse.parse_qs(parsed_url.query, keep_blank_values=True)
        shop = query_params.get("shop", [""])[0]
        code = query_params.get("code", [""])[0]
        state = query_params.get("state", [""])[0]
        received_hmac = query_params.get("hmac", [""])[0]

        if not shop or not code or not state or not received_hmac:
            self.send_text(400, "Missing required OAuth callback parameters")
            return

        client_id = get_required_env("SHOPIFY_CLIENT_ID")
        client_secret = get_required_env("SHOPIFY_CLIENT_SECRET")
        get_required_env("SHOPIFY_SCOPES")
        get_required_env("SHOPIFY_REDIRECT_URI")

        if not verify_hmac(query_params, client_secret):
            self.send_text(400, "Invalid Shopify HMAC")
            return

        try:
            token_payload = exchange_code_for_token(shop, code, client_id, client_secret)
        except Exception:
            self.send_text(502, "Failed to exchange Shopify code for token")
            return

        if not token_payload.get("access_token"):
            self.send_text(502, "Shopify did not return access_token")
            return

        save_token(shop, token_payload)
        self.send_text(
            200,
            "Shopify token saved successfully. You can close this window.",
        )

    def log_message(self, format, *args):
        return

    def send_text(self, status_code, message):
        body = message.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    load_env_file()

    server = HTTPServer((HOST, PORT), ShopifyOAuthHandler)
    print(f"Shopify OAuth callback server listening on http://{HOST}:{PORT}")
    print("Callback path: /callback")
    server.serve_forever()


if __name__ == "__main__":
    main()
