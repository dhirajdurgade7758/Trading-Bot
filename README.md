# Trading Bot - Binance Futures Testnet

A Python CLI application for placing orders on Binance Futures Testnet (USDT-M Futures).

## Features

✅ Place **MARKET** and **LIMIT** orders  
✅ Support **BUY** and **SELL** sides  
✅ Input validation with clear error messages  
✅ Comprehensive logging to file  
✅ Clean, modular code structure  
✅ Environment variable-based configuration  

## Setup

### 1. Prerequisites

- Python 3.8+
- Binance Futures Testnet account with API credentials
- Testnet API Key and Secret Key

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Create a `.env` file in the project root with your Binance Testnet credentials:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_SECRET_KEY=your_secret_key_here
BINANCE_TESTNET_URL=https://testnet.binancefuture.com
```

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py              # Package initialization
│   ├── client.py                # Binance API client wrapper
│   ├── orders.py                # Order placement logic
│   ├── validators.py            # Input validation helpers
│   ├── logging_config.py        # Logging configuration
├── cli.py                       # CLI entry point
├── .env                         # Environment variables (NOT in git)
├── requirements.txt             # Python dependencies
├── README.md                    # This file
└── logs/                        # Log files directory
```

## Usage

### Place a MARKET Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT Order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000
```

### Command-line Arguments

| Argument | Required | Description | Example |
|----------|----------|-------------|---------|
| `--symbol` | Yes | Trading symbol (must end with USDT) | `BTCUSDT`, `ETHUSDT` |
| `--side` | Yes | Order side: BUY or SELL | `BUY`, `SELL` |
| `--type` | Yes | Order type: MARKET or LIMIT | `MARKET`, `LIMIT` |
| `--quantity` | Yes | Order quantity (must be > 0) | `0.01`, `1.5` |
| `--price` | No | Order price (required for LIMIT) | `50000` |

## Examples

### Example 1: Buy BTC with MARKET order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

Output:
```
============================================================
📋 ORDER SUMMARY
============================================================
Symbol:        BTCUSDT
Side:          BUY
Type:          MARKET
Quantity:      0.01
============================================================

============================================================
✅ ORDER RESPONSE
============================================================
Order ID:      1234567890
Status:        FILLED
Executed Qty:  0.01
Avg Price:     62000.50
Side:          BUY
Type:          MARKET
============================================================

✅ MARKET order placed successfully!
```

### Example 2: Sell ETH with LIMIT order
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 3000
```

## Logging

All API requests, responses, and errors are logged to:

```
logs/trading_YYYYMMDD_HHMMSS.log
```

Log includes:
- Timestamps
- Request parameters
- API responses
- Error messages
- Validation errors

Example log output:
```
2026-03-30 10:15:30 - trading_bot - INFO - Binance Client initialized with base URL: https://testnet.binancefuture.com
2026-03-30 10:15:30 - trading_bot - INFO - Placing MARKET order - Symbol: BTCUSDT, Side: BUY, Qty: 0.01
2026-03-30 10:15:31 - trading_bot - INFO - Sending POST request to /fapi/v1/order
2026-03-30 10:15:32 - trading_bot - INFO - Response received: {'orderId': 1234567890, 'status': 'FILLED', ...}
```

## Error Handling

The bot handles the following error scenarios:

- **Validation Errors**: Invalid symbol, side, quantity, or price format
- **API Errors**: Invalid credentials, symbol not found, insufficient balance
- **Network Errors**: Connection timeout, server unavailable
- **Missing Price**: Price not provided for LIMIT orders

Example error:
```
❌ Validation Error: Price is required for LIMIT orders
```

## Assumptions

1. The testnet account has sufficient balance for orders
2. Symbols must be valid USDT Futures pairs (e.g., BTCUSDT, ETHUSDT)
3. Quantities follow minimum requirements on the testnet
4. API credentials in `.env` are kept secure and never committed to git
5. Network connection is stable for API requests

## Code Quality

- **Modular Structure**: Separate concerns (client, orders, validation)
- **Error Handling**: Try-except blocks for all API calls and user input
- **Logging**: Detailed logging of all operations
- **Validation**: Input validation before API calls
- **Documentation**: Docstrings and comments throughout

## Troubleshooting

### API Key/Secret not found
Ensure `.env` file exists in the project root with correct credentials.

### Invalid symbol error
Make sure the symbol ends with `USDT` (e.g., `BTCUSDT`) and is a valid Binance Futures pair.

### Price required for LIMIT
When placing a LIMIT order, always include the `--price` argument.

### Connection timeout
Check your network connection and ensure Binance testnet is accessible.

## Bonus Features

This implementation can be extended with:
- Stop-Limit orders
- OCO (One-Cancels-Other) orders
- Enhanced CLI with interactive menus
- Balance checking
- Order history

## License

MIT License - Feel free to use and modify as needed.
