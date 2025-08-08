#!/usr/bin/env python3
"""
Limit Orders Module for Binance Futures Trading Bot

This module handles limit order placement on Binance Testnet.
Usage: python src/limit_orders.py BTCUSDT BUY 0.01 29000
"""

import argparse
import sys
from binance.exceptions import BinanceAPIException, BinanceOrderException
from utils import init_client, init_logger, validate_limit_order_input, log_order_success, log_api_error, log_validation_error


def place_limit_order(symbol, side, quantity, price):
    """
    Place a limit order on Binance Testnet.
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        quantity (float): Order quantity
        price (float): Order price
    
    Returns:
        dict: Order response from Binance API or None if failed
    """
    logger = init_logger()
    
    try:
        # Validate input parameters
        is_valid, error_msg = validate_limit_order_input(symbol, side, quantity, price)
        if not is_valid:
            log_validation_error("limit order placement", error_msg, 
                               {"symbol": symbol, "side": side, "quantity": quantity, "price": price})
            return None
        
        # Initialize Binance client (connected to testnet)
        client = init_client()
        
        logger.info(f"Attempting to place limit order: {symbol} {side} {quantity} @ {price}")
        
        # Place limit order
        order = client.futures_create_order(
            symbol=symbol,
            side=side,
            type='LIMIT',
            timeInForce='GTC',  # Good Till Cancelled
            quantity=quantity,
            price=price
        )
        
        # Log successful order placement using enhanced logging
        log_order_success("Limit", order)
        
        return order
        
    except ValueError as e:
        log_validation_error("limit order placement", str(e), 
                           {"symbol": symbol, "side": side, "quantity": quantity, "price": price})
        return None
        
    except BinanceAPIException as e:
        log_api_error(e, "limit order placement")
        return None
        
    except BinanceOrderException as e:
        log_api_error(e, "limit order placement")
        return None
        
    except Exception as e:
        log_api_error(e, "limit order placement")
        return None
        logger.error(f"Binance Order Error: {e.message} (Code: {e.code})")
        return None
        
    except Exception as e:
        logger.error(f"Unexpected Error: {str(e)}")
        return None


def main():
    """
    Main function to handle CLI execution.
    """
    parser = argparse.ArgumentParser(
        description="Place limit orders on Binance Testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/limit_orders.py BTCUSDT BUY 0.01 29000
  python src/limit_orders.py ETHUSDT SELL 0.1 2500
  python src/limit_orders.py ADAUSDT BUY 100 0.35
        """
    )
    
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('price', type=float, help='Order price')
    
    args = parser.parse_args()
    
    # Place the limit order
    result = place_limit_order(args.symbol, args.side, args.quantity, args.price)
    
    if result:
        print(f"✅ Limit order placed successfully!")
        print(f"Order ID: {result.get('orderId', 'N/A')}")
        print(f"Status: {result.get('status', 'N/A')}")
        print(f"Symbol: {result.get('symbol', 'N/A')}")
        print(f"Side: {result.get('side', 'N/A')}")
        print(f"Quantity: {result.get('origQty', 'N/A')}")
        print(f"Price: {result.get('price', 'N/A')}")
        print(f"Time in Force: {result.get('timeInForce', 'N/A')}")
    else:
        print("❌ Failed to place limit order. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()