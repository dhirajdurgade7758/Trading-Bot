# Trading Bot - Binance Futures Testnet

A Python CLI application for placing orders on Binance Futures Testnet (USDT-M Futures).

## Features

✅ Place **MARKET** and **LIMIT** orders  
✅ Support **BUY** and **SELL** sides  
✅ Support advanced orders: **STOP-LIMIT** and **OCO**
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
| `--type` | Yes | Order type: MARKET, LIMIT, STOP-LIMIT, or OCO | `MARKET`, `LIMIT`, `STOP-LIMIT`, `OCO` |
| `--quantity` | Yes | Order quantity (must be > 0) | `0.01`, `1.5` |
| `--price` | No | Order price (required for LIMIT) | `50000` |
| `--stop-price` | No | Stop trigger price (STOP-LIMIT & OCO) | `60000` |
| `--limit-price` | No | Limit price (STOP-LIMIT orders) | `61000` |
| `--stop-limit-price` | No | Stop-limit price (OCO orders) | `2950` |
| `--take-profit-price` | No | Take-profit price (OCO orders) | `2100` |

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

Output:
```
============================================================
[ORDER SUMMARY]
============================================================
Symbol:        ETHUSDT
Side:          SELL
Type:          LIMIT
Quantity:      0.5
Price:         3000.0
============================================================

============================================================
[ORDER RESPONSE]
============================================================
Order ID:      8626935607
Status:        NEW
Executed Qty:  0.000
Avg Price:     0.00
Side:          SELL
Type:          LIMIT
============================================================

✅ LIMIT order placed successfully!
```

### Example 3: BUY BTC with STOP-LIMIT order
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP-LIMIT --quantity 0.01 --stop-price 59000 --limit-price 60000
```

Explanation:
- **Stop Price**: Order is triggered when price reaches 59000
- **Limit Price**: Once triggered, order is placed at 60000 (actual execution)
- Useful for entry strategies when waiting for price pullbacks

Output:
```
============================================================
[ORDER SUMMARY]
============================================================
Symbol:        BTCUSDT
Side:          BUY
Type:          STOP-LIMIT
Quantity:      0.01
Stop Price:    59000.0
Limit Price:   60000.0
============================================================

============================================================
[ORDER RESPONSE]
============================================================
Order ID:      13011268301
Status:        NEW
Executed Qty:  0.0000
Avg Price:     0.00
Side:          BUY
Type:          LIMIT
============================================================

✅ STOP-LIMIT order placed successfully!
```

### Example 4: BUY ETH with OCO order (One-Cancels-Other)
```bash
python cli.py --symbol ETHUSDT --side BUY --type OCO --quantity 0.1 --stop-price 2000 --stop-limit-price 2050 --take-profit-price 2100
```

Explanation:
- **Stop Price**: Stop-loss is triggered at 2000 (protection against losses)
- **Stop-Limit Price**: Once stopped, limit order placed at 2050
- **Take-Profit Price**: Profit-taking order placed at 2100
- When either leg executes, the other is automatically cancelled
- Professional traders use OCO for risk management

Output:
```
============================================================
[ORDER SUMMARY]
============================================================
Symbol:        ETHUSDT
Side:          BUY
Type:          OCO
Quantity:      0.1
Stop Price:    2000.0
Stop-Limit:    2050.0
Take Profit:   2100.0
============================================================

============================================================
[ORDER RESPONSE]
============================================================
Order ID:      8626935824
Status:        NEW
Executed Qty:  0.000
Avg Price:     0.00
Side:          BUY
Type:          LIMIT
============================================================

✅ OCO order placed successfully!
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

## Bonus Features ✨

This implementation includes **Stop-Limit and OCO Order Support** (beyond core requirements):

### ✅ Stop-Limit Orders
- Set entry/exit with stop and limit prices
- Useful for predetermined entry/exit strategies
- Example: Buy when price dips to 60000, but not higher than 61000

### ✅ OCO (One-Cancels-Other) Orders
- Combine take-profit and stop-loss in one order
- Professional risk management tool
- Automatically cancels the losing leg when one executes
- Example: Buy ETH with stop-loss at 2000 and take-profit at 2100

### Implementation Details
- Comprehensive validators for advanced order parameters
- Clean CLI interface supporting all order types
- Detailed logging for all order operations
- Proper error handling and user feedback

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
