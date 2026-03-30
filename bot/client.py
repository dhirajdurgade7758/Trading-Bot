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
