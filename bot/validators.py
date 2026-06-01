class ValidationError(ValueError):
    """Raised when trading bot input parameters fail validation."""
    pass


def validate_order(
    symbol: str | None,
    side: str | None,
    order_type: str | None,
    quantity: str | float | None,
    price: str | float | None = None,
    stop_price: str | float | None = None
) -> dict:
    """
    Validates the order parameters before any API call is made.
    
    Returns:
        dict: Parsed and clean values of the order.
    Raises:
        ValidationError: If any validation rule is violated.
    """
    # 1. Symbol Validation
    if not symbol or not isinstance(symbol, str) or not symbol.strip():
        raise ValidationError("Missing symbol. Symbol is required.")
    
    clean_symbol = symbol.strip().upper()

    # 2. Side Validation
    if not side or not isinstance(side, str) or not side.strip():
        raise ValidationError("Missing side. Side is required.")
    
    clean_side = side.strip().upper()
    if clean_side not in ("BUY", "SELL"):
        raise ValidationError(f"Invalid side '{side}'. Supported values are BUY or SELL.")

    # 3. Order Type Validation
    if not order_type or not isinstance(order_type, str) or not order_type.strip():
        raise ValidationError("Missing order type. Order type is required.")
    
    clean_order_type = order_type.strip().upper()
    if clean_order_type not in ("MARKET", "LIMIT", "STOP_LIMIT"):
        raise ValidationError(
            f"Invalid order type '{order_type}'. Supported values are MARKET, LIMIT, or STOP_LIMIT."
        )

    # 4. Quantity Validation
    if quantity is None:
        raise ValidationError("Missing quantity. Quantity is required.")
    
    try:
        parsed_qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(f"Invalid quantity '{quantity}'. Quantity must be a valid number.")

    if parsed_qty <= 0:
        raise ValidationError(f"Invalid quantity {parsed_qty}. Quantity must be greater than zero.")

    # 5. Price Validation (Required for LIMIT and STOP-LIMIT orders)
    parsed_price = None
    if clean_order_type in ("LIMIT", "STOP_LIMIT"):
        if price is None or (isinstance(price, str) and not price.strip()):
            raise ValidationError(f"Missing price. Price is required for {clean_order_type} orders.")
        
        try:
            parsed_price = float(price)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid price '{price}'. Price must be a valid number.")

        if parsed_price <= 0:
            raise ValidationError(f"Invalid price {parsed_price}. Price must be greater than zero.")

    # 6. Stop Price Validation (Required for STOP-LIMIT orders)
    parsed_stop_price = None
    if clean_order_type == "STOP_LIMIT":
        if stop_price is None or (isinstance(stop_price, str) and not stop_price.strip()):
            raise ValidationError("Missing stop price. Stop price is required for STOP_LIMIT orders.")
        
        try:
            parsed_stop_price = float(stop_price)
        except (ValueError, TypeError):
            raise ValidationError(f"Invalid stop price '{stop_price}'. Stop price must be a valid number.")

        if parsed_stop_price <= 0:
            raise ValidationError(f"Invalid stop price {parsed_stop_price}. Stop price must be greater than zero.")

    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "type": clean_order_type,
        "quantity": parsed_qty,
        "price": parsed_price,
        "stop_price": parsed_stop_price
    }
