import argparse
import difflib
import logging

from rich.console import Console
from rich.panel import Panel

from Bot.client import get_mark_price
from Bot.logger import setup_logger
from Bot.order_service import OrderService
from Bot.validators import validate_order


def _interactive_prompt() -> dict:
    console = Console()
    console.print(Panel.fit("Interactive Order Entry", title="CLI", border_style="cyan"))

    symbol = input("Enter symbol (e.g., BTCUSDT): ").strip().upper()
    side = input("Enter side (BUY/SELL): ").strip().upper()
    order_type = input("Enter type (MARKET/LIMIT/STOP_LIMIT): ").strip().upper()
    quantity_raw = input("Enter quantity (e.g., 0.01): ").strip()

    stop_price_raw = None
    price_raw = None
    if order_type == "LIMIT":
        price_raw = input("Enter price (required for LIMIT): ").strip()
    elif order_type in {"STOP_LIMIT", "STOP"}:
        stop_price_raw = input("Enter stop price / trigger (required for STOP_LIMIT): ").strip()
        price_raw = input("Enter limit price (required for STOP_LIMIT): ").strip()

    quantity = float(quantity_raw)
    stop_price = float(stop_price_raw) if stop_price_raw not in (None, "") else None
    price = float(price_raw) if price_raw not in (None, "") else None

    return {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price,
    }


def _suggest_symbol(bad_symbol: str) -> str | None:
    # Lightweight suggestion system based on common testnet symbols
    common = [
        "BTCUSDT",
        "ETHUSDT",
        "BNBUSDT",
        "SOLUSDT",
        "XRPUSDT",
        "ADAUSDT",
        "DOGEUSDT",
    ]
    matches = difflib.get_close_matches(bad_symbol.upper(), common, n=1, cutoff=0.6)
    return matches[0] if matches else None


def main():
    setup_logger()
    logging.info("CLI started")

    console = Console()

    parser = argparse.ArgumentParser(description="Place Binance USDT-M Futures testnet orders")

    parser.add_argument("--interactive", action="store_true", help="Interactive mode")
    parser.add_argument("--market-price", metavar="SYMBOL", help="Print current mark price and exit")
    parser.add_argument(
        "--auto-limit",
        type=float,
        metavar="PCT",
        help="For LIMIT orders: set price PCT%% below mark price (e.g., 0.5 for 0.5%%)",
    )

    parser.add_argument("--symbol", help="e.g., BTCUSDT")
    parser.add_argument(
        "--side",
        choices=["BUY", "SELL", "buy", "sell"],
        help="BUY or SELL",
    )
    parser.add_argument(
        "--type",
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "STOP", "market", "limit", "stop_limit", "stop"],
        dest="order_type",
        help="MARKET, LIMIT, or STOP_LIMIT",
    )
    parser.add_argument("--quantity", type=float, help="Order quantity")
    parser.add_argument("--price", type=float, help="LIMIT price (for LIMIT or STOP_LIMIT)")
    parser.add_argument("--stop-price", type=float, dest="stop_price", help="Trigger stop price (required for STOP_LIMIT)")

    args = parser.parse_args()

    # Price fetch only
    if args.market_price:
        symbol = args.market_price.strip().upper()
        try:
            validate_order(order_type="MARKET", price=None, quantity=1, side="BUY", symbol=symbol)
        except ValueError as e:
            suggestion = _suggest_symbol(symbol)
            msg = f"Invalid symbol: {symbol}" + (f". Did you mean {suggestion}?" if suggestion else "")
            console.print(Panel(msg, title="Error", border_style="red"))
            return 2

        try:
            mp = get_mark_price(symbol)
            price = mp.get("markPrice") if isinstance(mp, dict) else mp
            console.print(Panel(f"{symbol} markPrice: {price}", title="Market Price", border_style="green"))
            return 0
        except Exception as e:
            logging.exception("Failed to fetch market price")
            console.print(Panel(f"Failure: {e}", title="Error", border_style="red"))
            return 1

    # Interactive mode
    if args.interactive:
        try:
            payload = _interactive_prompt()
        except Exception as e:
            console.print(Panel(f"Failure: {e}", title="Error", border_style="red"))
            return 2
    else:
        # Non-interactive requires args
        missing = [k for k in ("symbol", "side", "order_type", "quantity") if getattr(args, k) is None]
        if missing:
            console.print(
                Panel(
                    f"Missing required arguments: {', '.join(missing)}",
                    title="Error",
                    border_style="red",
                )
            )
            return 2

        payload = {
            "symbol": args.symbol.strip().upper(),
            "side": args.side.strip().upper(),
            "order_type": args.order_type.strip().upper(),
            "quantity": args.quantity,
            "price": args.price,
            "stop_price": args.stop_price,
        }

    symbol = payload["symbol"]
    side = payload["side"]
    order_type = payload["order_type"]
    quantity = payload["quantity"]
    price = payload.get("price")
    stop_price = payload.get("stop_price")

    # Auto-limit pricing
    if order_type == "LIMIT" and price is None and args.auto_limit is not None:
        try:
            mp = get_mark_price(symbol)
            mark_price = float(mp.get("markPrice"))
            price = mark_price * (1.0 - (args.auto_limit / 100.0))
            logging.info("Auto-limit computed price=%s using markPrice=%s pct=%s", price, mark_price, args.auto_limit)
        except Exception as e:
            logging.exception("Auto-limit price computation failed")
            console.print(Panel(f"Failure: {e}", title="Error", border_style="red"))
            return 1

    # Validate
    try:
        validate_order(
            order_type=order_type,
            price=price,
            stop_price=stop_price,
            quantity=quantity,
            side=side,
            symbol=symbol,
        )
    except ValueError as e:
        suggestion = _suggest_symbol(symbol) if "symbol" in str(e).lower() else None
        msg = str(e) + (f" Did you mean {suggestion}?" if suggestion else "")
        console.print(Panel(msg, title="Invalid input", border_style="red"))
        return 2

    # Request summary
    console.print(
        Panel(
            f"symbol={symbol}\nside={side}\ntype={order_type}\nquantity={quantity}"
            + ((f"\nprice={price}" if order_type in {"LIMIT", "STOP_LIMIT", "STOP"} else "")
            + (f"\nstopPrice={stop_price}" if order_type in {"STOP_LIMIT", "STOP"} else "")),
            title="Order Request Summary",
            border_style="cyan",
        )
    )

    service = OrderService()

    try:
        result = service.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            retries=3,
            retry_delay_seconds=1.0,
        )

        order_id = result.get("orderId") if isinstance(result, dict) else None
        status = result.get("status") if isinstance(result, dict) else None
        executed_qty = result.get("executedQty") if isinstance(result, dict) else None
        avg_price = result.get("avgPrice") or result.get("averagePrice") if isinstance(result, dict) else None

        console.print(Panel("ORDER SUCCESSFUL", title="✅", border_style="green"))
        console.print(
            Panel(
                f"Symbol: {symbol}\nType: {order_type}\nStatus: {status}\nOrder ID: {order_id}\nExecuted Qty: {executed_qty}\nAvg Price: {avg_price}",
                title="Order Summary",
                border_style="green",
            )
        )
        return 0
    except Exception as e:
        # Graceful failure: no stack trace for user
        logging.exception("Order placement failed")
        console.print(Panel(f"ORDER FAILED\nReason: {e}", title="❌", border_style="red"))
        return 1




if __name__ == "__main__":
    raise SystemExit(main())

