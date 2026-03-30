"""Input validation for trading bot"""

def validate_symbol(symbol):
    """Validate trading symbol format"""
    if not symbol or not isinstance(symbol, str):
        raise ValueError("Symbol must be a non-empty string")
    
    symbol = symbol.upper()
    
    # Basic validation - should be alphanumeric
    if not symbol.isalnum():
        raise ValueError("Symbol must contain only alphanumeric characters")
    
    # Simple check: should end with USDT for futures
    if not symbol.endswith('USDT'):
        raise ValueError("Symbol must be a USDT futures pair (e.g., BTCUSDT)")
    
    return symbol


def validate_side(side):
    """Validate order side (BUY/SELL)"""
    if not side or not isinstance(side, str):
        raise ValueError("Side must be provided")
    
    side = side.upper()
    
    if side not in ['BUY', 'SELL']:
        raise ValueError("Side must be either 'BUY' or 'SELL'")
    
    return side


def validate_order_type(order_type):
    """Validate order type"""
    if not order_type or not isinstance(order_type, str):
        raise ValueError("Order type must be provided")
    
    order_type = order_type.upper()
    
    if order_type not in ['MARKET', 'LIMIT']:
        raise ValueError("Order type must be either 'MARKET' or 'LIMIT'")
    
    return order_type


def validate_quantity(quantity):
    """Validate order quantity"""
    try:
        qty = float(quantity)
        if qty <= 0:
            raise ValueError("Quantity must be greater than 0")
        return qty
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a valid positive number")


def validate_price(price):
    """Validate order price (for LIMIT orders)"""
    try:
        price_val = float(price)
        if price_val <= 0:
            raise ValueError("Price must be greater than 0")
        return price_val
    except (TypeError, ValueError):
        raise ValueError("Price must be a valid positive number")


def validate_limit_price_required(order_type, price):
    """Ensure LIMIT orders have a price"""
    if order_type == 'LIMIT' and (price is None or price == ''):
        raise ValueError("Price is required for LIMIT orders")
    
    if order_type == 'MARKET' and price is not None:
        return None  # Ignore price for MARKET orders
    
    return price


def validate_stop_price(stop_price):
    """Validate stop price for Stop-Limit orders"""
    try:
        stop = float(stop_price)
        if stop <= 0:
            raise ValueError("Stop price must be greater than 0")
        return stop
    except (TypeError, ValueError):
        raise ValueError("Stop price must be a valid positive number")


def validate_stop_limit_order(symbol, side, quantity, stop_price, limit_price):
    """Validate Stop-Limit order parameters"""
    validate_symbol(symbol)
    validate_side(side)
    validate_quantity(quantity)
    
    stop = validate_stop_price(stop_price)
    limit = validate_price(limit_price)
    
    # Basic logic: for BUY, stop should be below limit
    # for SELL, stop should be above limit
    if side == 'BUY' and stop >= limit:
        raise ValueError("For BUY: stop price must be less than limit price")
    if side == 'SELL' and stop <= limit:
        raise ValueError("For SELL: stop price must be greater than limit price")
    
    return symbol, side, quantity, stop, limit


def validate_oco_order(symbol, side, quantity, stop_price, stop_limit_price, take_profit_price):
    """Validate OCO (One-Cancels-Other) order parameters"""
    validate_symbol(symbol)
    validate_side(side)
    validate_quantity(quantity)
    
    stop = validate_stop_price(stop_price)
    stop_limit = validate_price(stop_limit_price)
    take_profit = validate_price(take_profit_price)
    
    # Validate order logic
    if side == 'BUY':
        if stop >= stop_limit:
            raise ValueError("For BUY OCO: stop price must be less than stop limit")
        if take_profit <= stop_limit:
            raise ValueError("For BUY OCO: take profit must be greater than entry price")
    
    if side == 'SELL':
        if stop <= stop_limit:
            raise ValueError("For SELL OCO: stop price must be greater than stop limit")
        if take_profit >= stop_limit:
            raise ValueError("For SELL OCO: take profit must be less than entry price")
    
    return symbol, side, quantity, stop, stop_limit, take_profit
