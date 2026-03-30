"""CLI entry point for trading bot"""

import argparse
import sys
from bot.orders import OrderManager
from bot.logging_config import logger


def print_order_summary(order_type, **kwargs):
    """Print order request summary"""
    print("\n" + "="*60)
    print("[ORDER SUMMARY]")
    print("="*60)
    print(f"Symbol:        {kwargs.get('symbol')}")
    print(f"Side:          {kwargs.get('side')}")
    print(f"Type:          {order_type}")
    print(f"Quantity:      {kwargs.get('quantity')}")
    
    if kwargs.get('price'):
        print(f"Price:         {kwargs.get('price')}")
    
    if order_type == 'STOP-LIMIT':
        print(f"Stop Price:    {kwargs.get('stop_price')}")
        print(f"Limit Price:   {kwargs.get('limit_price')}")
    
    if order_type == 'OCO':
        print(f"Stop Price:    {kwargs.get('stop_price')}")
        print(f"Stop-Limit:    {kwargs.get('stop_limit_price')}")
        print(f"Take Profit:   {kwargs.get('take_profit_price')}")
    
    print("="*60 + "\n")


def print_order_response(response):
    """Print order response details"""
    print("\n" + "="*60)
    print("[ORDER RESPONSE]")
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
        description='Trading Bot for Binance Futures Testnet (MARKET, LIMIT, STOP-LIMIT, OCO)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Place MARKET order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
  
  # Place LIMIT order
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 50000
  
  # Place STOP-LIMIT order
  python cli.py --symbol BTCUSDT --side BUY --type STOP-LIMIT --quantity 0.01 --stop-price 60000 --limit-price 61000
  
  # Place OCO order (stop-loss + take-profit)
  python cli.py --symbol ETHUSDT --side BUY --type OCO --quantity 0.5 --stop-price 2900 --stop-limit-price 2900 --take-profit-price 3200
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
        choices=['MARKET', 'LIMIT', 'STOP-LIMIT', 'OCO'],
        help='Order type: MARKET, LIMIT, STOP-LIMIT, or OCO'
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
    
    parser.add_argument(
        '--stop-price',
        type=float,
        default=None,
        help='Stop trigger price (for STOP-LIMIT and OCO orders)'
    )
    
    parser.add_argument(
        '--limit-price',
        type=float,
        default=None,
        help='Limit price once triggered (for STOP-LIMIT orders)'
    )
    
    parser.add_argument(
        '--stop-limit-price',
        type=float,
        default=None,
        help='Stop-limit price for OCO stop-loss leg'
    )
    
    parser.add_argument(
        '--take-profit-price',
        type=float,
        default=None,
        help='Take-profit price (for OCO orders)'
    )
    
    args = parser.parse_args()
    
    try:
        # Print order summary
        summary_kwargs = {
            'symbol': args.symbol,
            'side': args.side,
            'quantity': args.quantity
        }
        
        if args.price:
            summary_kwargs['price'] = args.price
        if args.stop_price:
            summary_kwargs['stop_price'] = args.stop_price
        if args.limit_price:
            summary_kwargs['limit_price'] = args.limit_price
        if args.stop_limit_price:
            summary_kwargs['stop_limit_price'] = args.stop_limit_price
        if args.take_profit_price:
            summary_kwargs['take_profit_price'] = args.take_profit_price
        
        print_order_summary(args.order_type, **summary_kwargs)
        
        # Initialize order manager
        order_manager = OrderManager()
        
        # Place order based on type
        if args.order_type == 'MARKET':
            response = order_manager.place_market_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity
            )
        elif args.order_type == 'LIMIT':
            response = order_manager.place_limit_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                price=args.price
            )
        elif args.order_type == 'STOP-LIMIT':
            response = order_manager.place_stop_limit_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                stop_price=args.stop_price,
                limit_price=args.limit_price
            )
        elif args.order_type == 'OCO':
            response = order_manager.place_oco_order(
                symbol=args.symbol,
                side=args.side,
                quantity=args.quantity,
                stop_price=args.stop_price,
                stop_limit_price=args.stop_limit_price,
                take_profit_price=args.take_profit_price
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
