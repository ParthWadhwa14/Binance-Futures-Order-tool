import os

try:
    # Load .env automatically if present (keeps secrets out of source control)
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    # If python-dotenv isn't installed, config will still work with exported env vars
    pass


def _get_required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable {name}. "
            "Create a .env file or export it in your shell."
        )
    return value


API_KEY = _get_required("API_KEY")
API_SECRET = _get_required("API_SECRET")

# Base URL for Binance USDT-M Futures REST endpoints.
# Note: python-binance expects the futures base URL to include the `/fapi` path.
# Keep this as: https://testnet.binancefuture.com/fapi
FUTURES_BASE_URL = os.getenv("FUTURES_BASE_URL", "https://testnet.binancefuture.com/fapi")
