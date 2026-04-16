# Binance Futures Testnet Trading Bot (USDT-M)

This repository is a small, well-structured Python application that places MARKET and LIMIT orders on Binance USDT‑M Futures Testnet and provides a clean CLI with validation, retry behavior, and structured logging.

---

## Task & Objective

This project implements the hiring task: build a simplified trading bot that can place orders on Binance Futures Testnet (USDT‑M). The app demonstrates:
- placing MARKET and LIMIT orders
- supporting BUY and SELL
- CLI input validation and interactive mode
- separation of concerns (client, orders, validation, CLI)
- structured logging (info and error logs)
- graceful error handling and retry system

Note: A bonus STOP_LIMIT (stop-limit) order type is also included for demonstration, but the assignment requirements are fully satisfied by MARKET and LIMIT.


## Project Structure

```
trading-bot/
├─ Bot/
│  ├─ __init__.py
│  ├─ client.py         # Binance client + mark price helper
│  ├─ orders.py         # low-level order requests and request/response logging
│  ├─ order_service.py  # OrderService abstraction with retries
│  ├─ validators.py     # input validation
│  └─ logger.py         # logging setup (info.log / error.log)
├─ cli.py               # CLI entrypoint (flags + interactive)
├─ README.md
├─ requirements.txt
├─ .env                 # example env (do NOT commit real keys)
└─ logs/
   ├─ info.log          # generated when running the app
   ├─ error.log         # generated when errors occur
   ├─ market_order_example.log  # sample format
   └─ limit_order_example.log   # sample format
```


## Setup

1. Clone the repo / unzip the folder.

2. Create a `.env` file at the repo root with your testnet credentials (the repo already contains an example `.env`):

```properties
API_KEY=your_testnet_api_key
API_SECRET=your_testnet_api_secret
FUTURES_BASE_URL=https://testnet.binancefuture.com/fapi
```

3. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Requirements (requirements.txt):
- python-binance
- python-dotenv
- rich


## Usage

There are two modes: non-interactive (flags) and interactive.

### Non-interactive (flags)

MARKET order example:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

LIMIT order example:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
```

STOP_LIMIT (bonus) example:

```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.01 --stop-price 64500 --price 64400
```

### Interactive

Run:

```bash
python cli.py --interactive
```

You will be prompted for symbol, side, type, quantity and price (if LIMIT).

### Market price / auto-limit

Get current mark price and exit:

```bash
python cli.py --market-price BTCUSDT
```

Auto compute LIMIT price percentage below mark price:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --auto-limit 0.5
# sets price to 0.5% below current mark price
```


## Output

The CLI prints a clear request summary and a response summary containing:
- orderId
- status
- executedQty
- avgPrice (if available)

On success, a green "ORDER SUCCESSFUL" panel is shown (when `rich` is installed). On failure, a red panel with a friendly message is shown.


## Logging

The app writes structured single-line logs to files:
- `logs/info.log` — INFO and above
- `logs/error.log` — ERROR and above

Logs record API request payloads, API responses (orderId/status/executedQty/avgPrice), retry attempts, and stack traces for errors.

Example sample logs are included:
- `logs/market_order_example.log`
- `logs/limit_order_example.log`


## Validation & Error Handling

- `Bot/validators.py` enforces:
  - `LIMIT` orders require `price` and `price > 0`
  - `quantity > 0`
  - `side` must be `BUY` or `SELL`
  - `symbol` is alphanumeric, no spaces, sanity length
- CLI prints friendly error messages and exits with non-zero codes on failure.
- `OrderService.place_order(...)` retries transient failures (default 3 attempts) and logs attempts.


## Assumptions

- You will run this only on Binance Futures Testnet (USDT-M). Production mainnet requires changing `FUTURES_BASE_URL` and caution with real funds.
- `.env` is used for credentials; DO NOT commit real API keys.
- `rich` is used for pretty output but core functions do not depend on it for correctness.


## Deliverables for the hiring task

- Source code (this repo)
- `README.md` (this file)
- `requirements.txt`
- Example logs for one MARKET and one LIMIT order (`logs/market_order_example.log`, `logs/limit_order_example.log`).


## Running the acceptance tests manually

1. Ensure `.env` contains valid testnet credentials.
2. Run a MARKET order:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

3. Run a LIMIT order (choose a safe price on testnet):

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
```

4. Inspect logs:

```bash
tail -n 100 logs/info.log
tail -n 100 logs/error.log
```


## Notes for reviewers

- The code is intentionally modular to demonstrate separation of concerns.
- The CLI is deterministic: same inputs produce same outputs (assuming the same market state).
- The app handles invalid input gracefully and logs stack traces to `logs/error.log`.


## Next steps / possible improvements

- Add unit tests and integration tests (mock Binance responses).
- Add a CI job to run linters and tests.
- Add more order types (stop-limit, OCO) or execution strategies (TWAP, Grid).
- Add a lightweight UI (Streamlit) for easier demos.


## Web UI (Streamlit)

A lightweight UI is included for demo/testing.

### Run the UI

```bash
streamlit run ui.py
```

### How to use the UI

1. Ensure `.env` is set with valid testnet credentials (`API_KEY`, `API_SECRET`).
2. Open the Streamlit URL shown in your terminal (usually `http://localhost:8501`).
3. Fill in:
   - **Symbol** (e.g., `BTCUSDT`)
   - **Side** (`BUY` or `SELL`)
   - **Type** (`MARKET` or `LIMIT`)
   - **Quantity`
   - **Price** (only shown/required for LIMIT)
4. Optional:
   - Click **Fetch Mark Price** to see current mark price.
   - Set **Auto-Limit % below mark price** to automatically compute a LIMIT price.
5. Click **Place Order**.
6. Check the result:
   - Success shows order summary + `orderId`, `status`, `executedQty`, `avgPrice`.
   - Failure shows a clean message; detailed stack traces are in `logs/error.log`.
