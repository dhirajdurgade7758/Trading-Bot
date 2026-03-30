"""CLI entry point for trading bot"""

import argparse
import sys
from bot.orders import OrderManager
from bot.logging_config import logger


def print_order_summary(symbol, side, order_type, quantity, price=None):
    """Print order request summary"""
    print("\n" + "="*60)
    print("📋 ORDER SUMMARY")
    print("="*60)
    print(f"Symbol:        {symbol}")
    print(f"Side:          {side}")
    print(f"Type:          {order_type}")
    print(f"Quantity:      {quantity}")
    if price is not None:
        print(f"Price:         {price}")
    print("="*60 + "\n")


def print_order_response(response):
    """Print order response details"""
    print("\n" + "="*60)
    print("✅ ORDER RESPONSE")
    print("="*60)
    print(f"Order ID:      {response.get('orderId')}")
    print(f"Status:        {response.get('status')}")
    print(f"Executed Qty:  {response.get('executedQty')}")
    if response.get('avgPrice'):
        print(f"Avg Price:     {response.get('avgPrice')}")
    print(f"Side:          {response.get('side')}")
    print(f"Type:          {response.get('type')}")
    print("="*60 + "\n")


def main():
    """Main CLI handler"""
    
    parser = argparse.ArgumentParser(
        description='Trading Bot for Binance Futures Testnet',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Place MARKET order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
  
  # Place LIMIT order
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000
        '''
    )
    
    parser.add_argument(
        '--symbol',
        type=str,
        required=True,
        help='Trading symbol (e.g., BTCUSDT)'
    )
    
    parser.add_argument(
        '--side',
        type=str,
        required=True,
        choices=['BUY', 'SELL'],
        help='Order side: BUY or SELL'
    )
    
    parser.add_argument(
        '--type',
        dest='order_type',
        type=str,
        required=True,
        choices=['MARKET', 'LIMIT'],
        help='Order type: MARKET or LIMIT'
    )
    
    parser.add_argument(
        '--quantity',
        type=float,
        required=True,
        help='Order quantity'
    )
    
    parser.add_argument(
        '--price',
        type=float,
        default=None,
        help='Order price (required for LIMIT orders)'
    )
    
    args = parser.parse_args()
    
    try:
        # Print order summary
        print_order_summary(args.symbol, args.side, args.order_type, args.quantity, args.price)
        
        # Initialize order manager
        order_manager = OrderManager()
        
        # Place order based on type
        if args.order_type.upper() == 'MARKET':
            response = order_manager.place_market_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity
            )
        else:  # LIMIT
            response = order_manager.place_limit_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                price=args.price
            )
        
        # Print response
        print_order_response(response)
        
        # Success message
        print(f"✅ {args.order_type} order placed successfully!")
        logger.info(f"[SUCCESS] {args.order_type} order placed successfully for {args.symbol}")
        
        return 0
    
    except ValueError as e:
        print(f"\n❌ Validation Error: {str(e)}")
        logger.error(f"Validation error: {str(e)}")
        return 1
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        logger.error(f"Order placement failed: {str(e)}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
