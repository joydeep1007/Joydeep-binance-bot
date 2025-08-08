#!/usr/bin/env python3
"""
Stop-Limit Orders Module for Binance Futures Trading Bot

This module handles stop-limit order placement on Binance USDT-M Futures Testnet.
Stop-limit orders are triggered when the stop price is reached, then executed as a limit order.

Usage: python src/advanced/stop_limit.py BTCUSDT BUY 0.01 29500 29400
Where:
- 29500 = stop price (triggers the order)
- 29400 = limit price (execution price once triggered)
"""

import argparse
import sys
import os
# Add the parent directory to the path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binance.exceptions import BinanceAPIException, BinanceOrderException
from utils import (init_client, init_logger, validate_stop_limit_input, 
                   log_order_success, log_api_error, log_validation_error)


def place_stop_limit_order(symbol, side, quantity, stop_price, limit_price):
    """
    Place a stop-limit order on Binance USDT-M Futures Testnet.
    
    A stop-limit order is triggered when the stop price is reached, then executed as a limit order
    at the specified limit price. This provides more control over execution price compared to stop-market orders.
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        quantity (float): Order quantity
        stop_price (float): Stop price that triggers the order
        limit_price (float): Limit price for execution once triggered
    
    Returns:
        dict: Order response from Binance API or None if failed
    """
    logger = init_logger()
    
    try:
        # Validate input parameters
        is_valid, error_msg = validate_stop_limit_input(symbol, side, quantity, stop_price, limit_price)
        if not is_valid:
            log_validation_error("stop-limit order placement", error_msg, 
                               {"symbol": symbol, "side": side, "quantity": quantity, 
                                "stop_price": stop_price, "limit_price": limit_price})
            return None
        
        # Initialize Binance client (connected to testnet)
        client = init_client()
        
        logger.info(f"Attempting to place stop-limit order: {symbol} {side} {quantity}")
        logger.info(f"Stop price: {stop_price}, Limit price: {limit_price}")
        
        # Place stop-limit order using STOP order type
        # When stop price is hit, it becomes a limit order at limit_price
        order = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='STOP',  # Stop-limit order type
            timeInForce='GTC',  # Good Till Cancelled
            quantity=quantity,
            stopPrice=stop_price,  # Price that triggers the order
            price=limit_price      # Limit price once triggered
        )
        
        # Log successful order placement using enhanced logging
        log_order_success("Stop-Limit", order)
        
        return order
        
    except ValueError as e:
        log_validation_error("stop-limit order placement", str(e), 
                           {"symbol": symbol, "side": side, "quantity": quantity, 
                            "stop_price": stop_price, "limit_price": limit_price})
        return None
        
    except BinanceAPIException as e:
        log_api_error(e, "stop-limit order placement")
        return None
        
    except BinanceOrderException as e:
        log_api_error(e, "stop-limit order placement")
        return None
        
    except Exception as e:
        log_api_error(e, "stop-limit order placement")
        return None


def main():
    """
    Main function to handle CLI execution.
    """
    parser = argparse.ArgumentParser(
        description="Place stop-limit orders on Binance USDT-M Futures Testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/advanced/stop_limit.py BTCUSDT BUY 0.01 29500 29400
  python src/advanced/stop_limit.py ETHUSDT SELL 0.1 2400 2350

Parameter Explanation:
  1. symbol: Trading pair (e.g., BTCUSDT)
  2. side: BUY or SELL
  3. quantity: Order amount
  4. stop_price: Price that triggers the order
  5. limit_price: Execution price once triggered

Stop-Limit Order Logic:
  BUY Stop-Limit:
  - Triggers when market price rises to or above stop_price
  - Then places a limit buy order at limit_price
  - Used to enter long positions on breakouts
  
  SELL Stop-Limit:
  - Triggers when market price falls to or below stop_price
  - Then places a limit sell order at limit_price
  - Used for stop-loss protection or short entries

Price Relationships:
  BUY: limit_price >= stop_price (recommended for better fill probability)
  SELL: limit_price <= stop_price (recommended for better fill probability)

Safety Features:
  - Input validation for all parameters
  - Symbol validation against Binance exchange info
  - Price relationship validation
  - Comprehensive error handling and logging
  - Testnet environment for safe testing
        """
    )
    
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('stop_price', type=float, help='Stop price that triggers the order')
    parser.add_argument('limit_price', type=float, help='Limit price for execution once triggered')
    
    args = parser.parse_args()
    
    print(f"🎯 Stop-Limit Order Setup")
    print(f"Symbol: {args.symbol}")
    print(f"Side: {args.side}")
    print(f"Quantity: {args.quantity}")
    print(f"Stop Price: {args.stop_price}")
    print(f"Limit Price: {args.limit_price}")
    
    # Explain the order logic
    if args.side == 'BUY':
        print(f"📈 BUY Stop-Limit Logic:")
        print(f"   - Triggers when price rises to {args.stop_price}")
        print(f"   - Then places limit buy order at {args.limit_price}")
    else:
        print(f"📉 SELL Stop-Limit Logic:")
        print(f"   - Triggers when price falls to {args.stop_price}")
        print(f"   - Then places limit sell order at {args.limit_price}")
    
    print("=" * 50)
    
    # Place the stop-limit order
    result = place_stop_limit_order(
        args.symbol, 
        args.side, 
        args.quantity, 
        args.stop_price, 
        args.limit_price
    )
    
    if result:
        print(f"✅ Stop-limit order placed successfully!")
        print(f"Order ID: {result.get('orderId', 'N/A')}")
        print(f"Status: {result.get('status', 'N/A')}")
        print(f"Symbol: {result.get('symbol', 'N/A')}")
        print(f"Side: {result.get('side', 'N/A')}")
        print(f"Quantity: {result.get('origQty', 'N/A')}")
        print(f"Stop Price: {result.get('stopPrice', 'N/A')}")
        print(f"Limit Price: {result.get('price', 'N/A')}")
        print(f"Time in Force: {result.get('timeInForce', 'N/A')}")
        print(f"Order Type: {result.get('type', 'N/A')}")
        
        print(f"\n📝 Order Details:")
        print(f"   - Order will trigger when market reaches {args.stop_price}")
        print(f"   - Once triggered, will execute as limit order at {args.limit_price}")
        print(f"   - Check bot.log for detailed execution logs")
        
        # Warning about market conditions
        print(f"\n⚠️  Important Notes:")
        print(f"   - Order is now waiting for trigger condition")
        print(f"   - Monitor market price and order status")
        print(f"   - Order may not fill if limit price is too aggressive")
        
    else:
        print("❌ Failed to place stop-limit order. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()
