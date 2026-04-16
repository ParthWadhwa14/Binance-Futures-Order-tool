import logging

from Bot.client import get_client
from Bot.logger import setup_logger
from Bot.validators import validate_order

setup_logger()


def place_market_order(symbol, side, quantity):
    client = get_client()
    logging.info("Initialized Binance client")

    validate_order(order_type="MARKET", price=None, quantity=quantity, side=side, symbol=symbol)

    request = {
        "symbol": symbol,
        "side": side.upper(),
        "type": "MARKET",
        "quantity": float(quantity),
    }

    logging.info(
        "API request futures_create_order symbol=%s side=%s type=%s qty=%s",
        request["symbol"],
        request["side"],
        request["type"],
        request["quantity"],
    )

    try:
        result = client.futures_create_order(**request)

        if isinstance(result, dict):
            logging.info(
                "API response futures_create_order orderId=%s status=%s executedQty=%s avgPrice=%s",
                result.get("orderId"),
                result.get("status"),
                result.get("executedQty"),
                result.get("avgPrice") or result.get("averagePrice"),
            )
        else:
            logging.info("API response futures_create_order %s", result)

        logging.info(
            "Placed MARKET order symbol=%s side=%s qty=%s",
            request["symbol"],
            request["side"],
            request["quantity"],
        )
    except Exception:
        logging.exception("API error futures_create_order (MARKET)")
        raise

    # Return a stable, UI-friendly payload (so the UI doesn't show null fields)
    return {
        "symbol": symbol,
        "side": side.upper(),
        "type": "MARKET",
        "quantity": float(quantity),
        "orderId": result.get("orderId") if isinstance(result, dict) else None,
        "status": result.get("status") if isinstance(result, dict) else None,
        "executedQty": result.get("executedQty") if isinstance(result, dict) else None,
        "avgPrice": (result.get("avgPrice") or result.get("averagePrice")) if isinstance(result, dict) else None,
        "raw": result,
    }


def place_limit_order(symbol, side, quantity, price):
    client = get_client()
    logging.info("Initialized Binance client")

    validate_order(order_type="LIMIT", price=price, quantity=quantity, side=side, symbol=symbol)

    request = {
        "symbol": symbol,
        "side": side.upper(),
        "type": "LIMIT",
        "quantity": float(quantity),
        "price": str(price),
        "timeInForce": "GTC",
    }

    logging.info(
        "API request futures_create_order symbol=%s side=%s type=%s qty=%s price=%s tif=%s",
        request["symbol"],
        request["side"],
        request["type"],
        request["quantity"],
        request.get("price"),
        request.get("timeInForce"),
    )

    try:
        result = client.futures_create_order(**request)

        if isinstance(result, dict):
            logging.info(
                "API response futures_create_order orderId=%s status=%s executedQty=%s avgPrice=%s",
                result.get("orderId"),
                result.get("status"),
                result.get("executedQty"),
                result.get("avgPrice") or result.get("averagePrice"),
            )
        else:
            logging.info("API response futures_create_order %s", result)

        logging.info(
            "Placed LIMIT order symbol=%s side=%s qty=%s price=%s",
            request["symbol"],
            request["side"],
            request["quantity"],
            request.get("price"),
        )
    except Exception:
        logging.exception("API error futures_create_order (LIMIT)")
        raise

    return {
        "symbol": symbol,
        "side": side.upper(),
        "type": "LIMIT",
        "quantity": float(quantity),
        "price": float(price),
        "orderId": result.get("orderId") if isinstance(result, dict) else None,
        "status": result.get("status") if isinstance(result, dict) else None,
        "executedQty": result.get("executedQty") if isinstance(result, dict) else None,
        "avgPrice": (result.get("avgPrice") or result.get("averagePrice")) if isinstance(result, dict) else None,
        "raw": result,
    }


def place_stop_limit_order(symbol, side, quantity, stop_price, limit_price):
    """Place a Futures STOP (stop-limit) order.

    When mark price hits stop_price, a LIMIT order at limit_price is placed.
    """
    client = get_client()
    logging.info("Initialized Binance client")

    validate_order(
        order_type="STOP_LIMIT",
        price=limit_price,
        stop_price=stop_price,
        quantity=quantity,
        side=side,
        symbol=symbol,
    )

    request = {
        "symbol": symbol,
        "side": side.upper(),
        # Binance Futures stop-limit uses type=STOP with stopPrice + price
        "type": "STOP",
        "quantity": float(quantity),
        "stopPrice": str(stop_price),
        "price": str(limit_price),
        "timeInForce": "GTC",
    }

    logging.info(
        "API request futures_create_order symbol=%s side=%s type=%s qty=%s stopPrice=%s price=%s tif=%s",
        request["symbol"],
        request["side"],
        request["type"],
        request["quantity"],
        request.get("stopPrice"),
        request.get("price"),
        request.get("timeInForce"),
    )

    try:
        result = client.futures_create_order(**request)

        if isinstance(result, dict):
            logging.info(
                "API response futures_create_order orderId=%s status=%s executedQty=%s avgPrice=%s",
                result.get("orderId"),
                result.get("status"),
                result.get("executedQty"),
                result.get("avgPrice") or result.get("averagePrice"),
            )
        else:
            logging.info("API response futures_create_order %s", result)

        logging.info(
            "Placed STOP-LIMIT order symbol=%s side=%s qty=%s stopPrice=%s limitPrice=%s",
            request["symbol"],
            request["side"],
            request["quantity"],
            request.get("stopPrice"),
            request.get("price"),
        )
    except Exception:
        logging.exception("API error futures_create_order (STOP-LIMIT)")
        raise

    return {
        "symbol": symbol,
        "side": side.upper(),
        "type": "STOP_LIMIT",
        "quantity": float(quantity),
        "stopPrice": float(stop_price),
        "price": float(limit_price),
        "orderId": result.get("orderId") if isinstance(result, dict) else None,
        "status": result.get("status") if isinstance(result, dict) else None,
        "executedQty": result.get("executedQty") if isinstance(result, dict) else None,
        "avgPrice": (result.get("avgPrice") or result.get("averagePrice")) if isinstance(result, dict) else None,
        "raw": result,
    }
