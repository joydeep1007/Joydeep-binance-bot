import os
import logging
from dotenv import load_dotenv
from binance.client import Client


def load_api_credentials():
    """
    Load API credentials from .env file.
    
    Returns:
        tuple: (api_key, api_secret) if found, (None, None) otherwise
    """
    load_dotenv()
    
    api_key = os.getenv('BINANCE_TESTNET_API_KEY')
    api_secret = os.getenv('BINANCE_TESTNET_API_SECRET')

    if not api_key or not api_secret:
        raise ValueError("API credentials not found in .env file. Please set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET")

    return api_key, api_secret


def init_client():
    """
    Initialize and return a Binance futures client.
    
    Returns:
        Client: Configured Binance client for futures trading
    """
    api_key, api_secret = load_api_credentials()
    
    # Initialize client with testnet=True for Binance Testnet
    client = Client(api_key, api_secret, testnet=True)

    return client


def init_logger(log_file='bot.log', log_level=logging.INFO):
    """
    Setup enhanced logging configuration to write logs to a file.
    
    Args:
        log_file (str): Path to the log file (default: 'bot.log')
        log_level: Logging level (default: logging.INFO)
    
    Returns:
        logging.Logger: Configured logger instance
    """
    # Create logger
    logger = logging.getLogger('binance_bot')
    logger.setLevel(log_level)
    
    # Remove existing handlers to avoid duplicates
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create file handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(log_level)
    
    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    
    # Create enhanced formatter (simplified format as requested)
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Add formatter to handlers
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def log_order_success(order_type, order_data):
    """
    Log successful order placement with formatted details.
    
    Args:
        order_type (str): Type of order (e.g., 'Market', 'Limit', 'OCO')
        order_data (dict): Order response data from Binance API
    """
    logger = init_logger()
    
    # Extract key order information
    symbol = order_data.get('symbol', 'Unknown')
    side = order_data.get('side', 'Unknown')
    quantity = order_data.get('origQty', order_data.get('quantity', 'Unknown'))
    price = order_data.get('price', '0.00')
    order_id = order_data.get('orderId', 'Unknown')
    status = order_data.get('status', 'Unknown')
    
    # Format message based on order type
    if order_type.lower() == 'market':
        message = f"Market order placed: {{symbol: {symbol}, side: {side}, quantity: {quantity}, orderId: {order_id}, status: {status}}}"
    elif order_type.lower() == 'limit':
        message = f"Limit order placed: {{symbol: {symbol}, side: {side}, quantity: {quantity}, price: {price}, orderId: {order_id}, status: {status}}}"
    else:
        message = f"{order_type} order placed: {order_data}"
    
    logger.info(message)


def log_api_error(error, operation="API operation", include_stack_trace=True):
    """
    Log API errors with optional stack trace.
    
    Args:
        error (Exception): The exception that occurred
        operation (str): Description of the operation that failed
        include_stack_trace (bool): Whether to include full stack trace
    """
    logger = init_logger()
    
    # Format error message
    error_message = f"API Error during {operation}: {str(error)}"
    
    if hasattr(error, 'code') and hasattr(error, 'message'):
        # Binance API specific error
        error_message = f"Binance API Error during {operation}: {error.message} (Code: {error.code})"
    
    logger.error(error_message)
    
    # Add stack trace if requested
    if include_stack_trace:
        import traceback
        logger.error(f"Stack trace for {operation}:")
        for line in traceback.format_exc().splitlines():
            logger.error(f"  {line}")


def log_validation_error(operation, error_message, inputs=None):
    """
    Log input validation errors with details.
    
    Args:
        operation (str): The operation that failed validation
        error_message (str): The validation error message
        inputs (dict, optional): Input parameters that failed validation
    """
    logger = init_logger()
    
    log_msg = f"Validation error for {operation}: {error_message}"
    
    if inputs:
        input_summary = ", ".join([f"{k}={v}" for k, v in inputs.items()])
        log_msg += f" (Inputs: {input_summary})"
    
    logger.error(log_msg)
    
    return logger


def validate_order_input(symbol, side, quantity, price=None):
    """
    Validate order input parameters with Binance exchange validation.
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        quantity (float): Order quantity
        price (float, optional): Order price for limit orders
    
    Returns:
        tuple: (True/False, error_message)
               True if all validations pass, False with error message if any fail
    """
    try:
        # Validate symbol
        if not symbol or not isinstance(symbol, str):
            return False, "Symbol must be a non-empty string"
        
        # Check if symbol exists on Binance Futures
        try:
            client = init_client()
            exchange_info = client.futures_exchange_info()
            valid_symbols = [s['symbol'] for s in exchange_info['symbols']]
            
            if symbol not in valid_symbols:
                return False, f"Symbol '{symbol}' is not a valid Binance Futures trading pair"
        except Exception as e:
            # If we can't validate symbol due to API issues, log warning but continue
            logger = init_logger()
            logger.warning(f"Could not validate symbol against exchange info: {e}")
        
        # Validate side
        if side not in ['BUY', 'SELL']:
            return False, "Side must be either 'BUY' or 'SELL'"
        
        # Validate quantity
        try:
            quantity_float = float(quantity)
            if quantity_float <= 0:
                return False, "Quantity must be a positive number"
        except (ValueError, TypeError):
            return False, "Quantity must be a valid positive number"
        
        # Validate price if provided
        if price is not None:
            try:
                price_float = float(price)
                if price_float <= 0:
                    return False, "Price must be a positive number"
            except (ValueError, TypeError):
                return False, "Price must be a valid positive number"
        
        return True, "Validation successful"
        
    except Exception as e:
        return False, f"Validation error: {str(e)}"


def validate_limit_order_input(symbol, side, quantity, price):
    """
    Validate limit order input parameters.
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        quantity (float): Order quantity
        price (float): Order price
    
    Returns:
        tuple: (True/False, error_message)
    """
    # Use the enhanced validation function
    return validate_order_input(symbol, side, quantity, price)


def validate_oco_order_input(symbol, side, quantity, take_profit_price, stop_price, stop_limit_price):
    """
    Validate OCO order input parameters.
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        quantity (float): Order quantity
        take_profit_price (float): Take profit price (limit order)
        stop_price (float): Stop loss trigger price
        stop_limit_price (float): Stop limit execution price
    
    Returns:
        tuple: (True/False, error_message)
    """
    # First validate basic order inputs
    is_valid, error_msg = validate_order_input(symbol, side, quantity)
    if not is_valid:
        return False, error_msg
    
    # Validate all prices
    try:
        take_profit_price = float(take_profit_price)
        stop_price = float(stop_price)
        stop_limit_price = float(stop_limit_price)
        
        if take_profit_price <= 0:
            return False, "Take profit price must be a positive number"
        if stop_price <= 0:
            return False, "Stop price must be a positive number"
        if stop_limit_price <= 0:
            return False, "Stop limit price must be a positive number"
            
    except (ValueError, TypeError):
        return False, "All prices must be valid positive numbers"
    
    # Validate price relationships based on order side
    if side == 'BUY':
        # For BUY orders: take_profit > stop_price, stop_limit_price <= stop_price
        if take_profit_price <= stop_price:
            return False, "For BUY orders: take profit price must be higher than stop price"
        if stop_limit_price > stop_price:
            return False, "For BUY orders: stop limit price must be less than or equal to stop price"
    else:  # SELL
        # For SELL orders: take_profit < stop_price, stop_limit_price >= stop_price
        if take_profit_price >= stop_price:
            return False, "For SELL orders: take profit price must be lower than stop price"
        if stop_limit_price < stop_price:
            return False, "For SELL orders: stop limit price must be greater than or equal to stop price"
    
    return True, "OCO validation successful"


def validate_twap_input(symbol, side, total_quantity, chunks, interval_seconds):
    """
    Validate TWAP strategy input parameters.
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        total_quantity (float): Total quantity to be executed
        chunks (int): Number of chunks to split the order into
        interval_seconds (int): Time interval between chunks in seconds
    
    Returns:
        tuple: (True/False, error_message)
    """
    # First validate basic order inputs (without price)
    is_valid, error_msg = validate_order_input(symbol, side, total_quantity)
    if not is_valid:
        return False, error_msg
    
    # Validate chunks
    try:
        chunks = int(chunks)
        if chunks <= 0:
            return False, "Number of chunks must be a positive integer"
        if chunks > 100:
            return False, "Number of chunks cannot exceed 100 for safety"
    except (ValueError, TypeError):
        return False, "Number of chunks must be a valid integer"
    
    # Validate interval
    try:
        interval_seconds = int(interval_seconds)
        if interval_seconds <= 0:
            return False, "Interval must be a positive number of seconds"
        if interval_seconds > 3600:
            return False, "Interval cannot exceed 3600 seconds (1 hour) for safety"
    except (ValueError, TypeError):
        return False, "Interval must be a valid number of seconds"
    
    # Validate chunk size will be meaningful
    chunk_size = float(total_quantity) / chunks
    if chunk_size <= 0:
        return False, "Chunk size must be positive"
    
    return True, "TWAP validation successful"


def validate_stop_limit_input(symbol, side, quantity, stop_price, limit_price):
    """
    Validate stop-limit order input parameters.
    
    Args:
        symbol (str): Trading symbol (e.g., 'BTCUSDT')
        side (str): Order side ('BUY' or 'SELL')
        quantity (float): Order quantity
        stop_price (float): Stop price that triggers the order
        limit_price (float): Limit price for execution once triggered
    
    Returns:
        tuple: (True/False, error_message)
    """
    # First validate basic order inputs
    is_valid, error_msg = validate_order_input(symbol, side, quantity)
    if not is_valid:
        return False, error_msg
    
    # Validate stop price
    try:
        stop_price = float(stop_price)
        if stop_price <= 0:
            return False, "Stop price must be a positive number"
    except (ValueError, TypeError):
        return False, "Stop price must be a valid positive number"
    
    # Validate limit price
    try:
        limit_price = float(limit_price)
        if limit_price <= 0:
            return False, "Limit price must be a positive number"
    except (ValueError, TypeError):
        return False, "Limit price must be a valid positive number"
    
    # Validate price relationships based on order side
    if side == 'BUY':
        # For BUY stop-limit: stop_price >= current_price, limit_price >= stop_price
        if limit_price < stop_price:
            return False, "For BUY stop-limit orders: limit price should be greater than or equal to stop price"
    else:  # SELL
        # For SELL stop-limit: stop_price <= current_price, limit_price <= stop_price
        if limit_price > stop_price:
            return False, "For SELL stop-limit orders: limit price should be less than or equal to stop price"
    
    return True, "Stop-limit validation successful"