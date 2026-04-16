import logging

from binance.client import Client

from Bot.logger import setup_logger
from config import API_KEY, API_SECRET, FUTURES_BASE_URL


def get_client():
    setup_logger()
    logging.info("Creating Binance client (USDT-M Futures testnet)")

    # python-binance Client() pings spot base URL by default.
    # On some networks / environments this can fail SSL handshake.
    # `ping=False` avoids the initial connectivity check.
    client = Client(API_KEY, API_SECRET, ping=False)

    # Ensure ALL futures calls use the testnet base URL.
    client.FUTURES_URL = FUTURES_BASE_URL

    logging.info("Binance client created; FUTURES_URL=%s", client.FUTURES_URL)
    return client


def get_mark_price(symbol: str):
    """Fetch current mark price for a symbol on USDT-M futures."""
    client = get_client()
    logging.info("Fetching mark price symbol=%s", symbol)
    result = client.futures_mark_price(symbol=symbol)
    logging.info("Mark price response: %s", result)
    return result
