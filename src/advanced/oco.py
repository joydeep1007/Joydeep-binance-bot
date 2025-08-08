#!/usr/bin/env python3
"""
OCO (One-Cancels-Other) Orders Module for Binance Futures Trading Bot

This module handles OCO order placement on Binance Testnet.
OCO orders combine take-profit and stop-loss orders simultaneously.

Usage: python src/advanced/oco.py BTCUSDT BUY 0.01 28000 27000 26000
Where:
- 28000 = take-profit price (limit order)
- 27000 = stop-loss trigger price
- 26000 = stop-limit execution price
"""

import argparse
import sys
import os
# Add the parent directory to the path to import utils
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from binance.exceptions import BinanceAPIException, BinanceOrderException
from utils import init_client, init_logger, validate_oco_order_input, log_order_success, log_api_error, log_validation_error


def place_oco_order(symbol, side, quantity, take_profit_price, stop_price, stop_limit_price):
    """
    Place OCO orders on Binance Testnet.
    
    Since Binance Futures doesn't have native OCO support, we simulate it by:
    1. Placing a take-profit limit order
    2. Placing a stop-loss order
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        quantity (float): Order quantity
        take_profit_price (float): Take profit price (limit order)
        stop_price (float): Stop loss trigger price
        stop_limit_price (float): Stop limit execution price
    
    Returns:
        tuple: (take_profit_order, stop_loss_order) or (None, None) if failed
    """
    logger = init_logger()
    
    try:
        # Validate input parameters
        is_valid, error_msg = validate_oco_order_input(symbol, side, quantity, take_profit_price, stop_price, stop_limit_price)
        if not is_valid:
            log_validation_error("OCO order placement", error_msg, 
                               {"symbol": symbol, "side": side, "quantity": quantity, 
                                "take_profit_price": take_profit_price, "stop_price": stop_price, 
                                "stop_limit_price": stop_limit_price})
            return None, None
        
        # Initialize Binance client (connected to testnet)
        client = init_client()
        
        logger.info(f"Attempting to place OCO orders for {symbol} {side} {quantity}")
        logger.info(f"Take Profit: {take_profit_price}, Stop: {stop_price}, Stop Limit: {stop_limit_price}")
        
        # Determine opposite side for take profit order
        # If we're buying, we'll sell for take profit (and vice versa)
        tp_side = 'SELL' if side == 'BUY' else 'BUY'
        sl_side = 'SELL' if side == 'BUY' else 'BUY'
        
        # Place take-profit limit order
        logger.info(f"Placing take-profit limit order: {tp_side} {quantity} @ {take_profit_price}")
        take_profit_order = client.futures_create_order(
            symbol=symbol,
            side=tp_side,
            type='LIMIT',
            timeInForce='GTC',
            quantity=quantity,
            price=take_profit_price,
            reduceOnly=True  # This ensures it only closes positions
        )
        
        # Log successful take-profit order using enhanced logging
        log_order_success("Take-Profit", take_profit_order)
        
        # Place stop-loss order
        logger.info(f"Placing stop-loss order: {sl_side} {quantity} @ trigger:{stop_price}, limit:{stop_limit_price}")
        stop_loss_order = client.futures_create_order(
            symbol=symbol,
            side=sl_side,
            type='STOP',
            timeInForce='GTC',
            quantity=quantity,
            stopPrice=stop_price,
            price=stop_limit_price,
            reduceOnly=True  # This ensures it only closes positions
        )
        
        # Log successful stop-loss order using enhanced logging
        log_order_success("Stop-Loss", stop_loss_order)
        
        # Log successful OCO placement
        logger.info(f"OCO Orders Successfully Placed - TP Order ID: {take_profit_order.get('orderId')}, SL Order ID: {stop_loss_order.get('orderId')}")
        
        return take_profit_order, stop_loss_order
        
    except ValueError as e:
        log_validation_error("OCO order placement", str(e), 
                           {"symbol": symbol, "side": side, "quantity": quantity})
        return None, None
        
    except BinanceAPIException as e:
        log_api_error(e, "OCO order placement")
        return None, None
        
    except BinanceOrderException as e:
        log_api_error(e, "OCO order placement")
        return None, None
        
    except Exception as e:
        log_api_error(e, "OCO order placement")
        return None, None


def cancel_oco_orders(symbol, tp_order_id, sl_order_id):
    """
    Cancel both OCO orders if one gets filled.
    
    Args:
        symbol (str): Trading symbol
        tp_order_id (int): Take profit order ID
        sl_order_id (int): Stop loss order ID
    
    Returns:
        bool: True if cancellation successful, False otherwise
    """
    logger = init_logger()
    
    try:
        client = init_client()
        
        # Try to cancel both orders
        tp_cancelled = False
        sl_cancelled = False
        
        try:
            client.futures_cancel_order(symbol=symbol, orderId=tp_order_id)
            tp_cancelled = True
            logger.info(f"Take-profit order {tp_order_id} cancelled")
        except Exception as e:
            logger.warning(f"Could not cancel take-profit order {tp_order_id}: {e}")
        
        try:
            client.futures_cancel_order(symbol=symbol, orderId=sl_order_id)
            sl_cancelled = True
            logger.info(f"Stop-loss order {sl_order_id} cancelled")
        except Exception as e:
            logger.warning(f"Could not cancel stop-loss order {sl_order_id}: {e}")
        
        return tp_cancelled or sl_cancelled
        
    except Exception as e:
        logger.error(f"Error cancelling OCO orders: {e}")
        return False


def main():
    """
    Main function to handle CLI execution.
    """
    parser = argparse.ArgumentParser(
        description="Place OCO (One-Cancels-Other) orders on Binance Testnet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/advanced/oco.py BTCUSDT BUY 0.01 28000 27000 26000
  python src/advanced/oco.py ETHUSDT SELL 0.1 2400 2600 2650

Parameter Order:
  1. symbol: Trading pair (e.g., BTCUSDT)
  2. side: BUY or SELL (initial position direction)
  3. quantity: Order size
  4. take_profit_price: Target profit price
  5. stop_price: Stop loss trigger price
  6. stop_limit_price: Stop loss execution price

Note: OCO orders are simulated using separate take-profit and stop-loss orders.
      Manual monitoring may be required to cancel the remaining order when one executes.
        """
    )
    
    parser.add_argument('symbol', help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', choices=['BUY', 'SELL'], help='Initial position side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('take_profit_price', type=float, help='Take profit price')
    parser.add_argument('stop_price', type=float, help='Stop loss trigger price')
    parser.add_argument('stop_limit_price', type=float, help='Stop loss execution price')
    
    args = parser.parse_args()
    
    # Place the OCO orders
    tp_order, sl_order = place_oco_order(
        args.symbol, 
        args.side, 
        args.quantity, 
        args.take_profit_price, 
        args.stop_price, 
        args.stop_limit_price
    )
    
    if tp_order and sl_order:
        print(f"✅ OCO orders placed successfully!")
        print(f"Take-Profit Order ID: {tp_order.get('orderId', 'N/A')}")
        print(f"Stop-Loss Order ID: {sl_order.get('orderId', 'N/A')}")
        print(f"Symbol: {args.symbol}")
        print(f"Quantity: {args.quantity}")
        print(f"Take-Profit Price: {args.take_profit_price}")
        print(f"Stop Price: {args.stop_price}")
        print(f"Stop Limit Price: {args.stop_limit_price}")
        print("\n⚠️  Note: Manual monitoring required to cancel remaining order when one executes.")
    else:
        print("❌ Failed to place OCO orders. Check bot.log for details.")
        sys.exit(1)


if __name__ == "__main__":
    main()