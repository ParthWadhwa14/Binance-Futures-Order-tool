import logging
import time
from typing import Any, Dict, Optional

from Bot.orders import place_limit_order, place_market_order
from Bot.validators import validate_order


class OrderService:
    """Abstraction layer for placing orders (production-style)."""

    def place_order(
        self,
        *,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        retries: int = 3,
        retry_delay_seconds: float = 1.0,
    ) -> Dict[str, Any]:
        order_type = order_type.upper().strip()

        validate_order(
            order_type=order_type,
            price=price,
            stop_price=stop_price,
            quantity=quantity,
            side=side,
            symbol=symbol,
        )

        last_exc: Exception | None = None
        for attempt in range(1, retries + 1):
            try:
                if order_type == "MARKET":
                    return place_market_order(symbol, side, quantity)
                if order_type == "LIMIT":
                    return place_limit_order(symbol, side, quantity, price)

                # STOP-LIMIT (alias): Binance Futures type=STOP
                if order_type in {"STOP", "STOP_LIMIT"}:
                    from Bot.orders import place_stop_limit_order

                    return place_stop_limit_order(symbol, side, quantity, stop_price, price)

                raise ValueError(f"Unsupported order_type: {order_type}")
            except Exception as e:
                last_exc = e
                logging.error("Order attempt failed (%s/%s): %s", attempt, retries, e)
                if attempt < retries:
                    logging.info("Retrying (%s/%s)...", attempt, retries)
                    time.sleep(retry_delay_seconds)

        assert last_exc is not None
        raise last_exc
