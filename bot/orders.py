"""Order placement logic for trading bot"""

from .client import BinanceClient
from .validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_limit_price_required,
    validate_stop_price,
    validate_stop_limit_order,
    validate_oco_order
)
from .logging_config import logger


class OrderManager:
    """Manages order placement and validation"""
    
    def __init__(self):
        """Initialize order manager with client"""
        self.client = BinanceClient()
    
    def place_market_order(self, symbol, side, quantity):
        """Place a MARKET order"""
        try:
            # Validate inputs
            symbol = validate_symbol(symbol)
            side = validate_side(side)
            quantity = validate_quantity(quantity)
            
            logger.info(f"Placing MARKET order - Symbol: {symbol}, Side: {side}, Qty: {quantity}")
            
            # Place order
            response = self.client.place_order(
                symbol=symbol,
                side=side,
                order_type='MARKET',
                quantity=quantity
            )
            
            return self._format_response(response, 'MARKET')
        
        except ValueError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Failed to place MARKET order: {str(e)}")
            raise
    
    def place_limit_order(self, symbol, side, quantity, price):
        """Place a LIMIT order"""
        try:
            # Validate inputs
            symbol = validate_symbol(symbol)
            side = validate_side(side)
            quantity = validate_quantity(quantity)
            price = validate_price(price)
            validate_limit_price_required('LIMIT', price)
            
            logger.info(f"Placing LIMIT order - Symbol: {symbol}, Side: {side}, Qty: {quantity}, Price: {price}")
            
            # Place order
            response = self.client.place_order(
                symbol=symbol,
                side=side,
                order_type='LIMIT',
                quantity=quantity,
                price=price
            )
            
            return self._format_response(response, 'LIMIT')
        
        except ValueError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Failed to place LIMIT order: {str(e)}")
            raise
    
    def place_stop_limit_order(self, symbol, side, quantity, stop_price, limit_price):
        """Place a STOP-LIMIT order"""
        try:
            # Validate inputs
            symbol, side, quantity, stop_price, limit_price = validate_stop_limit_order(
                symbol, side, quantity, stop_price, limit_price
            )
            
            logger.info(f"Placing STOP-LIMIT order - Symbol: {symbol}, Side: {side}, Qty: {quantity}, "
                       f"Stop: {stop_price}, Limit: {limit_price}")
            
            # Place order
            response = self.client.place_stop_limit_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
                stop_price=stop_price,
                limit_price=limit_price
            )
            
            return self._format_response(response, 'STOP-LIMIT')
        
        except ValueError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Failed to place STOP-LIMIT order: {str(e)}")
            raise
    
    def place_oco_order(self, symbol, side, quantity, stop_price, stop_limit_price, take_profit_price):
        """Place an OCO (One-Cancels-Other) order"""
        try:
            # Validate inputs
            symbol, side, quantity, stop_price, stop_limit_price, take_profit_price = validate_oco_order(
                symbol, side, quantity, stop_price, stop_limit_price, take_profit_price
            )
            
            logger.info(f"Placing OCO order - Symbol: {symbol}, Side: {side}, Qty: {quantity}, "
                       f"Stop: {stop_price}, Stop-Limit: {stop_limit_price}, TP: {take_profit_price}")
            
            # Place order
            response = self.client.place_oco_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
                stop_price=stop_price,
                stop_limit_price=stop_limit_price,
                take_profit_price=take_profit_price
            )
            
            return self._format_response(response, 'OCO')
        
        except ValueError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Failed to place OCO order: {str(e)}")
            raise
    
    def _format_response(self, response, order_type):
        """Format API response for display"""
        return {
            'symbol': response.get('symbol'),
            'orderId': response.get('orderId'),
            'clientOrderId': response.get('clientOrderId'),
            'transactTime': response.get('transactTime'),
            'side': response.get('side'),
            'type': response.get('type'),
            'status': response.get('status'),
            'quantity': response.get('origQty'),
            'executedQty': response.get('executedQty'),
            'price': response.get('price') if order_type == 'LIMIT' else None,
            'avgPrice': response.get('avgPrice') if response.get('avgPrice') else None,
            'raw': response
        }
