import os
import sys
import argparse
from dotenv import load_dotenv

from bot.logging_config import logger
from bot.validators import validate_order, ValidationError
from bot.client import BinanceFuturesClient, BinanceAPIError, BinanceNetworkError
from bot.orders import place_market_order, place_limit_order, place_stop_limit_order


def main() -> None:
    # Safely reconfigure standard output and error to UTF-8 to handle Unicode on Windows
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    if hasattr(sys.stderr, "reconfigure"):
        try:
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass

    # Load credentials from .env if present
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet (USDT-M) CLI Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--symbol", required=True, help="Symbol to trade (e.g. BTCUSDT)")
    parser.add_argument("--side", required=True, help="Order side: BUY or SELL")
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        help="Order type: MARKET, LIMIT, or STOP_LIMIT"
    )
    parser.add_argument("--quantity", required=True, help="Quantity to trade")
    parser.add_argument("--price", help="Limit price (required for LIMIT and STOP_LIMIT)")
    parser.add_argument("--stop-price", help="Stop trigger price (required for STOP_LIMIT)")

    args = parser.parse_args()

    # 1. Validation (No network calls here)
    try:
        validated = validate_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price
        )
    except ValidationError as e:
        logger.error(str(e))
        print(f"Validation Error: {e}")
        print("✗ Order failed")
        sys.exit(1)

    # 2. Display Order Request Summary
    print("Order Request Summary")
    print("---------------------")
    print(f"Symbol: {validated['symbol']}")
    print(f"Side: {validated['side']}")
    print(f"Type: {validated['type']}")
    print(f"Quantity: {validated['quantity']}")
    
    if validated['price'] is not None:
        print(f"Price: {validated['price']}")
    else:
        print("Price: N/A")

    if validated['stop_price'] is not None:
        print(f"Stop Price: {validated['stop_price']}")
    print()

    # Retrieve and verify credentials
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")

    if not api_key or not api_secret:
        msg = "Missing API credentials. BINANCE_API_KEY and BINANCE_API_SECRET environment variables must be set."
        logger.error(msg)
        print(f"Configuration Error: {msg}")
        print("✗ Order failed")
        sys.exit(1)

    # Log order creation initiation
    logger.info(f"Creating {validated['type']} {validated['side']} order")

    # 3. Connection and Execution
    try:
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        # Verify connectivity and auth credentials before placing order
        client.test_connection()
    except BinanceAPIError as e:
        logger.error(f"Authentication failure: {e.message}")
        print(f"Binance API Error: {e.message}")
        print("✗ Order failed")
        sys.exit(1)
    except BinanceNetworkError as e:
        logger.error(f"Network error during authentication test: {e}")
        print(f"Network Error: {e}")
        print("✗ Order failed")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error during client initialization: {e}", exc_info=True)
        print(f"Unexpected Error: {e}")
        print("✗ Order failed")
        sys.exit(1)

    # Send the order request
    try:
        if validated["type"] == "MARKET":
            response = place_market_order(
                client=client,
                symbol=validated["symbol"],
                side=validated["side"],
                quantity=validated["quantity"]
            )
        elif validated["type"] == "LIMIT":
            response = place_limit_order(
                client=client,
                symbol=validated["symbol"],
                side=validated["side"],
                quantity=validated["quantity"],
                price=validated["price"]
            )
        elif validated["type"] == "STOP_LIMIT":
            response = place_stop_limit_order(
                client=client,
                symbol=validated["symbol"],
                side=validated["side"],
                quantity=validated["quantity"],
                price=validated["price"],
                stop_price=validated["stop_price"]
            )
        else:
            # Fallback (validation prevents this)
            raise ValueError(f"Unsupported order type: {validated['type']}")

        # 4. Display & Log Success Response
        logger.info("Order placed successfully")

        print("Order Response")
        print("--------------")
        print(f"Order ID: {response['order_id']}")
        print(f"Status: {response['status']}")
        print(f"Executed Quantity: {response['executed_qty']}")
        print(f"Average Price: {response['avg_price']}")
        print()
        print("✓ Order placed successfully")

    except BinanceAPIError as e:
        logger.error(f"Order placement failed: Binance API Error Code={e.code}, Msg={e.message}")
        print(f"Binance API Error: {e.message}")
        print("✗ Order failed")
        sys.exit(1)
    except BinanceNetworkError as e:
        logger.error(f"Order placement failed: Network Error: {e}")
        print(f"Network Error: {e}")
        print("✗ Order failed")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Order placement failed: Unexpected Error: {e}", exc_info=True)
        print(f"Unexpected Error: {e}")
        print("✗ Order failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
