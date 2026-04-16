import logging

import streamlit as st

from Bot.client import get_mark_price
from Bot.logger import setup_logger
from Bot.order_service import OrderService
from Bot.validators import validate_order


def main():
    setup_logger()
    logging.info("UI started")

    st.set_page_config(page_title="Binance Futures Testnet Bot", page_icon="📈", layout="centered")

    st.title("Binance Futures Testnet Trading Bot (USDT-M)")
    st.caption("Place MARKET/LIMIT orders on Binance USDT‑M Futures Testnet with validation + logs.")

    with st.expander("Environment", expanded=False):
        st.write("API keys are read from `.env` (API_KEY / API_SECRET).")
        st.write("Logs are written to `logs/info.log` and `logs/error.log`.")

    col1, col2, col3 = st.columns(3)
    with col1:
        symbol = st.text_input("Symbol", value="BTCUSDT", help="Example: BTCUSDT")
    with col2:
        side = st.selectbox("Side", options=["BUY", "SELL"], index=0)
    with col3:
        order_type = st.selectbox("Type", options=["MARKET", "LIMIT", "STOP_LIMIT"], index=0)

    quantity = st.number_input("Quantity", min_value=0.0, value=0.01, step=0.01, format="%.8f")

    stop_price = None
    price = None
    if order_type == "LIMIT":
        price = st.number_input("Price (required for LIMIT)", min_value=0.0, value=70000.0, step=1.0)
    elif order_type == "STOP_LIMIT":
        stop_price = st.number_input("Stop Price / Trigger (required for STOP_LIMIT)", min_value=0.0, value=64500.0, step=1.0)
        price = st.number_input("Limit Price (required for STOP_LIMIT)", min_value=0.0, value=64400.0, step=1.0)

    c1, c2 = st.columns(2)
    with c1:
        if st.button("Fetch Mark Price", use_container_width=True):
            try:
                sym = symbol.strip().upper()
                mp = get_mark_price(sym)
                st.info(f"Mark price for {sym}: {mp.get('markPrice')}")
            except Exception as e:
                st.error(f"Failed to fetch mark price: {e}")

    with c2:
        auto_limit_pct = st.number_input(
            "Auto-Limit % below mark price (optional)",
            min_value=0.0,
            value=0.0,
            step=0.1,
            help="If > 0 and you are placing a LIMIT order, price will be computed as markPrice*(1-pct/100)",
        )

    st.divider()
    st.subheader("Order Summary")
    st.code(
        f"symbol={symbol.strip().upper()}\nside={side}\ntype={order_type}\nquantity={quantity}"
        + (f"\nstopPrice={stop_price}" if order_type == "STOP_LIMIT" else "")
        + (f"\nprice={price}" if order_type in {"LIMIT", "STOP_LIMIT"} else ""),
        language="text",
    )

    if st.button("Place Order", type="primary", use_container_width=True, key="h9a6fy"):
        sym = symbol.strip().upper()
        svc = OrderService()

        try:
            final_price = price
            if order_type == "LIMIT" and (final_price is None or float(final_price) == 0.0) and auto_limit_pct > 0:
                mp = get_mark_price(sym)
                mark_price = float(mp.get("markPrice"))
                final_price = mark_price * (1.0 - (auto_limit_pct / 100.0))

            validate_order(
                order_type=order_type,
                price=final_price,
                stop_price=stop_price,
                quantity=quantity,
                side=side,
                symbol=sym,
            )

            result = svc.place_order(
                symbol=sym,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=final_price,
                stop_price=stop_price,
                retries=3,
                retry_delay_seconds=1.0,
            )

            # `place_order` returns a stable dict from Bot/orders.py
            st.success("ORDER SUCCESSFUL")
            st.json(result)
        except Exception as e:
            logging.exception("UI order placement failed")
            st.error(f"ORDER FAILED: {e}")
            st.info("See logs/error.log for details")


if __name__ == "__main__":
    main()
