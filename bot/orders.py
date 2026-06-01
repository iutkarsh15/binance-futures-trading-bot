from typing import Any, Dict
from bot.client import BinanceFuturesClient


def format_order_response(response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extracts and normalizes the required order fields from the Binance JSON response.
    
    Returns:
        dict: Normalized response with order_id, status, executed_qty, and avg_price.
    """
    return {
        "order_id": str(response.get("orderId", "N/A")),
        "status": str(response.get("status", "UNKNOWN")),
        "executed_qty": str(response.get("executedQty", "0.0")),
        "avg_price": str(response.get("avgPrice", "0.0")),
    }


def place_market_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float
) -> Dict[str, Any]:
    """
    Places a MARKET order on Binance Futures Testnet.
    
    Args:
        client: The BinanceFuturesClient instance.
        symbol: The contract symbol (e.g. BTCUSDT).
        side: The order side (BUY or SELL).
        quantity: The quantity to trade.
        
    Returns:
        dict: Formatted response.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
        "newOrderRespType": "RESULT"
    }
    raw_response = client.send_signed_request("POST", "/fapi/v1/order", params)
    return format_order_response(raw_response)


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float
) -> Dict[str, Any]:
    """
    Places a LIMIT order on Binance Futures Testnet.
    
    Args:
        client: The BinanceFuturesClient instance.
        symbol: The contract symbol (e.g. BTCUSDT).
        side: The order side (BUY or SELL).
        quantity: The quantity to trade.
        price: The limit price.
        
    Returns:
        dict: Formatted response.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": "GTC",
        "newOrderRespType": "RESULT"
    }
    raw_response = client.send_signed_request("POST", "/fapi/v1/order", params)
    return format_order_response(raw_response)


def place_stop_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float
) -> Dict[str, Any]:
    """
    Places a STOP-LIMIT order on Binance Futures Testnet.
    Uses 'STOP' type under the hood.
    
    Args:
        client: The BinanceFuturesClient instance.
        symbol: The contract symbol (e.g. BTCUSDT).
        side: The order side (BUY or SELL).
        quantity: The quantity to trade.
        price: The limit price to trigger.
        stop_price: The stop trigger price.
        
    Returns:
        dict: Formatted response.
    """
    params = {
        "symbol": symbol,
        "side": side,
        "type": "STOP",
        "quantity": quantity,
        "price": price,
        "stopPrice": stop_price,
        "timeInForce": "GTC",
        "newOrderRespType": "RESULT"
    }
    raw_response = client.send_signed_request("POST", "/fapi/v1/order", params)
    return format_order_response(raw_response)
