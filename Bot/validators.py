import logging


def validate_order(order_type: str, price, quantity=None, side: str | None = None, symbol: str | None = None, stop_price=None):
    """Basic validation for order inputs.

    Raises:
        ValueError: if any input is invalid
    """

    if not order_type:
        raise ValueError("order_type is required")

    order_type = order_type.upper().strip()

    if side is not None:
        side_norm = side.upper().strip()
        if side_norm not in {"BUY", "SELL"}:
            raise ValueError("side must be BUY or SELL")

    if symbol is not None:
        sym = symbol.strip().upper()
        if not sym:
            raise ValueError("symbol is required")

        # Basic symbol validation: uppercase alnum, no spaces, and typical lengths (e.g., BTCUSDT)
        if " " in sym:
            raise ValueError("symbol must not contain spaces")
        if not sym.isalnum():
            raise ValueError("symbol must be alphanumeric (e.g., BTCUSDT)")
        if len(sym) < 6 or len(sym) > 20:
            raise ValueError("symbol length looks invalid (expected 6-20 characters)")

    if quantity is not None:
        try:
            q = float(quantity)
        except Exception:
            raise ValueError("quantity must be a number")
        if q <= 0:
            raise ValueError("quantity must be > 0")

    if order_type == "MARKET":
        # price not required for MARKET; ignore if supplied
        logging.info("Validated MARKET order")
        return

    if order_type == "LIMIT":
        if price is None:
            raise ValueError("LIMIT order requires price")
        try:
            p = float(price)
        except Exception:
            raise ValueError("price must be a number")
        if p <= 0:
            raise ValueError("price must be > 0")
        logging.info("Validated LIMIT order")
        return

    # Stop-Limit (Futures): STOP order with stopPrice(trigger) and price(limit)
    if order_type in {"STOP", "STOP_LIMIT"}:
        if stop_price is None:
            raise ValueError("STOP-LIMIT order requires stopPrice (trigger)")
        try:
            sp = float(stop_price)
        except Exception:
            raise ValueError("stopPrice must be a number")
        if sp <= 0:
            raise ValueError("stopPrice must be > 0")

        if price is None:
            raise ValueError("STOP-LIMIT order requires limit price (price)")
        try:
            p = float(price)
        except Exception:
            raise ValueError("price must be a number")
        if p <= 0:
            raise ValueError("price must be > 0")

        logging.info("Validated STOP-LIMIT order")
        return

    raise ValueError("order_type must be MARKET, LIMIT, STOP, or STOP_LIMIT")
