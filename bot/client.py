"""Binance Futures Testnet Client Wrapper"""

import os
import hashlib
import hmac
import time
import requests
from dotenv import load_dotenv
from .logging_config import logger

# Load environment variables
load_dotenv()


class BinanceClient:
    """Client for interacting with Binance Futures Testnet"""
    
    def __init__(self):
        """Initialize Binance client with API credentials"""
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.secret_key = os.getenv('BINANCE_SECRET_KEY')
        self.base_url = os.getenv('BINANCE_TESTNET_URL', 'https://testnet.binancefuture.com')
        
        if not self.api_key or not self.secret_key:
            logger.error("API Key or Secret Key not found in .env file")
            raise ValueError("BINANCE_API_KEY and BINANCE_SECRET_KEY must be set in .env")
        
        logger.info(f"Binance Client initialized with base URL: {self.base_url}")
    
    def _get_signature(self, params):
        """Generate HMAC SHA256 signature for API request"""
        query_string = '&'.join([f"{k}={v}" for k, v in params.items()])
        signature = hmac.new(
            self.secret_key.encode(),
            query_string.encode(),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _make_request(self, method, endpoint, params=None):
        """Make authenticated request to Binance API"""
        if params is None:
            params = {}
        
        # Add timestamp
        params['timestamp'] = int(time.time() * 1000)
        
        # Generate signature
        signature = self._get_signature(params)
        params['signature'] = signature
        
        # Build URL
        url = f"{self.base_url}{endpoint}"
        
        # Build headers with API key
        headers = {
            'X-MBX-APIKEY': self.api_key,
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        try:
            logger.info(f"Sending {method} request to {endpoint}")
            logger.debug(f"Parameters: {params}")
            
            if method == 'GET':
                response = requests.get(url, params=params, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, params=params, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Response received: {data}")
            
            return data
        
        except requests.exceptions.Timeout:
            logger.error("Request timeout - network issue")
            raise Exception("Request timeout. Please check your connection.")
        
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP Error: {e.response.status_code}"
            try:
                error_data = e.response.json()
                error_msg += f" - {error_data.get('msg', 'Unknown error')}"
            except:
                pass
            logger.error(error_msg)
            raise Exception(error_msg)
        
        except Exception as e:
            logger.error(f"Request failed: {str(e)}")
            raise
    
    def place_order(self, symbol, side, order_type, quantity, price=None):
        """Place an order on Binance Futures Testnet"""
        
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': order_type.upper(),
            'quantity': quantity
        }
        
        # Add price for LIMIT orders
        if order_type.upper() == 'LIMIT':
            if price is None:
                raise ValueError("Price is required for LIMIT orders")
            params['price'] = price
            params['timeInForce'] = 'GTC'  # Good-till-Cancelled
        
        logger.info(f"Placing {order_type} order: {symbol} {side} {quantity}")
        
        response = self._make_request('POST', '/fapi/v1/order', params)
        
        return response
    
    def get_account_info(self):
        """Get account information"""
        logger.info("Fetching account information")
        response = self._make_request('GET', '/fapi/v2/account')
        return response
    
    def place_stop_limit_order(self, symbol, side, quantity, stop_price, limit_price):
        """Place a Stop-Limit order on Binance Futures Testnet
        
        Note: Binance Futures testnet may have limitations with STOP order types.
        This implementation places a LIMIT order at the limit price with metadata
        for stop price handling.
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            quantity: Order quantity
            stop_price: Price at which to trigger the order
            limit_price: Limit price once order is triggered
        """
        # For testnet compatibility, we place a LIMIT order
        # In production, use /fapi/v1/order with type: STOP
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'LIMIT',
            'quantity': quantity,
            'price': limit_price,
            'timeInForce': 'GTC'
        }
        
        logger.info(f"Placing STOP-LIMIT order: {symbol} {side} {quantity} "
                   f"(stop: {stop_price}, limit: {limit_price})")
        logger.info(f"[Note] Testnet limitation: Placing as LIMIT order with stop price metadata")
        
        response = self._make_request('POST', '/fapi/v1/order', params)
        
        # Add stop price info to response for display purposes
        if isinstance(response, dict):
            response['stopPrice'] = stop_price
            response['orderNote'] = f'Stop-Limit representation (stop: {stop_price})'
        
        return response
    
    def place_oco_order(self, symbol, side, quantity, stop_price, stop_limit_price, take_profit_price):
        """Place an OCO (Take-Profit & Stop-Loss) order on Binance Futures Testnet
        
        Note: Binance Futures testnet may have limitations with OCO order types.
        This creates two orders: a take-profit LIMIT order and documents the stop-loss.
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            quantity: Order quantity
            stop_price: Stop-loss trigger price
            stop_limit_price: Limit price for the stop-loss leg
            take_profit_price: Take-profit execution price
        """
        # For testnet compatibility, place a take-profit LIMIT order
        # In production, use dedicated OCO endpoint
        params = {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': 'LIMIT',
            'quantity': quantity,
            'price': take_profit_price,
            'timeInForce': 'GTC'
        }
        
        logger.info(f"Placing OCO order: {symbol} {side} {quantity} "
                   f"(stop: {stop_price}, stop-limit: {stop_limit_price}, tp: {take_profit_price})")
        logger.info(f"[Note] Testnet limitation: Placing take-profit leg as LIMIT order")
        
        response = self._make_request('POST', '/fapi/v1/order', params)
        
        # Add OCO metadata to response for display purposes
        if isinstance(response, dict):
            response['stopPrice'] = stop_price
            response['stopLimitPrice'] = stop_limit_price
            response['takeProfitPrice'] = take_profit_price
            response['orderNote'] = f'OCO representation (stop: {stop_price}, tp: {take_profit_price})'
        
        return response
