# Binance Futures (USDT-M) Testnet CLI Trading Bot

A clean, robust, production-grade Python CLI trading bot designed to place orders on the Binance USDT-Margined Futures Testnet. Built as a lightweight, dependency-minimal solution, it uses direct signed REST API requests to communicate with Binance.

---

## Features

- **USDT-Margined Futures Testnet Integration**: Fully supports testnet operations using custom base URLs to ensure zero-risk live testing.
- **Supported Order Types**:
  - `MARKET` (BUY and SELL)
  - `LIMIT` (BUY and SELL, Good 'Til Canceled)
  - `STOP_LIMIT` (BUY and SELL, Good 'Til Canceled) - *Bonus Feature*
- **Strict Input Validation**: Pre-checks parameters (symbols, quantities, prices, sides, stop prices) locally before sending requests to the API, avoiding unnecessary network calls or bad requests.
- **Robust Exception Handling**: Differentiates and logs validation, API/authentication, and network errors.
- **File Logging**: Automatically records requests, responses, network issues, and error stack traces to a local log file.

---

## Project Structure

```text
trading_bot/
│
├── bot/
│   ├── __init__.py
│   ├── client.py
│   ├── orders.py
│   ├── validators.py
│   ├── logging_config.py
│   └── cli.py
│
├── logs/
│   └── trading.log
│
├── .env.example
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Installation

1. Clone or copy this repository to your local machine.
2. Navigate to the root directory `trading_bot`.
3. Install dependencies using pip:

```bash
pip install -r requirements.txt
```

*(Note: Python 3.10+ is required).*

---

## Environment Setup

Create a `.env` file in the project root directory using the `.env.example` template:

```env
BINANCE_API_KEY=your_actual_testnet_api_key
BINANCE_API_SECRET=your_actual_testnet_api_secret
```

> [!IMPORTANT]
> Make sure to get your API keys from the [Binance Futures Testnet Portal](https://testnet.binancefuture.com/) and not your live production account.

---

## Usage Examples

Execute orders using the CLI by running the `bot.cli` module.

### 1. MARKET BUY Order
Execute a Market order immediately at the current market price:

```bash
python -m bot.cli \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

### 2. LIMIT SELL Order
Execute a Limit order at a specific price:

```bash
python -m bot.cli \
  --symbol BTCUSDT \
  --side SELL \
  --type LIMIT \
  --quantity 0.001 \
  --price 105000
```

### 3. STOP-LIMIT Order (Bonus Feature)
Place a conditional Limit order that is added to the order book only when a specified stop price is triggered:

```bash
python -m bot.cli \
  --symbol BTCUSDT \
  --side BUY \
  --type STOP_LIMIT \
  --quantity 0.001 \
  --price 105000 \
  --stop-price 104500
```

---

## Logging

All requests, validations, raw API responses, network timeouts, and unexpected errors are captured and written to the file:
```text
logs/trading.log
```

Log formatting matches the required specification:
```text
2026-06-01 10:15:32 INFO Creating MARKET BUY order
2026-06-01 10:15:33 INFO Order placed successfully
2026-06-01 10:15:35 ERROR Invalid quantity
```

---

## Assumptions & Design Choices

1. **Direct REST API vs. `python-binance`**: We use standard, signed HTTP request creation via the Python `requests` library to guarantee control over request timing, credentials, and error formatting. It keeps dependencies light and avoids third-party API version drift.
2. **Account Connection Test**: Before making any order placement request, the client calls `GET /fapi/v2/account` to verify that API keys are valid and authentication succeeds, returning clear errors for invalid credentials or DNS/timeout issues.
3. **STOP-LIMIT mapping**: In the Binance Futures API, a Stop-Limit order is represented by `type="STOP"`. The bot maps the user-friendly `--type STOP_LIMIT` from the command-line argument parser to the API's expected `"STOP"` parameter while enforcing validation on both `--price` and `--stop-price`.
4. **Time in Force**: Limit and Stop-Limit orders defaults to `GTC` (Good 'Til Canceled) execution mode.
5. **Precision & Filters**: Symbol quantity and price precision filters (e.g. tick size, lot size) are assumed to be handled by the user input conforming to the symbol's market rules.
