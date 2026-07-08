import os
import secrets
from pathlib import Path
from urllib import parse


# Run:
# python shopify_oauth_start.py

ENV_PATH = Path(__file__).resolve().parent / ".env"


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


def normalize_shop_domain(value):
    shop = value.strip()
    shop = shop.removeprefix("https://").removeprefix("http://").strip("/")
    return shop


def main():
    load_env_file()

    client_id = get_required_env("SHOPIFY_CLIENT_ID")
    scopes = get_required_env("SHOPIFY_SCOPES")
    redirect_uri = get_required_env("SHOPIFY_REDIRECT_URI")
    shop = normalize_shop_domain(get_required_env("SHOPIFY_STORE_DOMAIN"))
    state = secrets.token_urlsafe(24)

    query = parse.urlencode(
        {
            "client_id": client_id,
            "scope": scopes,
            "redirect_uri": redirect_uri,
            "state": state,
        }
    )
    oauth_url = f"https://{shop}/admin/oauth/authorize?{query}"

    print("First start the callback server:")
    print("python shopify_oauth_server.py")
    print()
    print("Then open this OAuth URL:")
    print(oauth_url)


if __name__ == "__main__":
    main()
