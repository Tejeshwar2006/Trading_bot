# validators.py
# before I send anything to Binance I want to catch stupid mistakes early
# like if someone types "buy" instead of "BUY", or forgets the price on a limit order
# better to fail here with a nice message than get a cryptic API error

ALLOWED_SIDES = ["BUY", "SELL"]
ALLOWED_ORDER_TYPES = ["MARKET", "LIMIT"]


def check_symbol(coin):
    """coin should look like BTCUSDT or ETHUSDT - at least 3 characters"""
    coin = coin.upper().strip()  # handle lowercase and accidental spaces
    if len(coin) < 3:
        raise ValueError(f"'{coin}' doesn't look like a real trading pair. Try something like BTCUSDT.")
    return coin


def check_side(side):
    """only BUY or SELL are valid - nothing else"""
    side = side.upper().strip()
    if side not in ALLOWED_SIDES:
        raise ValueError(f"Side has to be BUY or SELL, but you put: '{side}'")
    return side


def check_order_type(order_type):
    """only MARKET or LIMIT for now"""
    order_type = order_type.upper().strip()
    if order_type not in ALLOWED_ORDER_TYPES:
        raise ValueError(f"Order type has to be MARKET or LIMIT, but you put: '{order_type}'")
    return order_type


def check_quantity(amount):
    """quantity needs to be a number and it has to be positive"""
    try:
        amount = float(amount)
    except ValueError:
        raise ValueError(f"Quantity should be a number like 0.01, but you put: '{amount}'")

    if amount <= 0:
        raise ValueError(f"Quantity has to be more than 0, you entered: {amount}")

    return amount


def check_price(price):
    """price also has to be a real positive number"""
    try:
        price = float(price)
    except ValueError:
        raise ValueError(f"Price should be a number like 30000, but you put: '{price}'")

    if price <= 0:
        raise ValueError(f"Price has to be more than 0, you entered: {price}")

    return price


def validate_all_inputs(coin, side, order_type, amount, price=None):
    """
    runs all the checks at once
    returns the cleaned-up versions of everything if they all pass
    raises an error and stops immediately if anything is wrong
    """
    clean_coin = check_symbol(coin)
    clean_side = check_side(side)
    clean_type = check_order_type(order_type)
    clean_amount = check_quantity(amount)

    clean_price = None
    if clean_type == "LIMIT":
        if price is None:
            raise ValueError("LIMIT orders need a price. Add --price to your command.")
        clean_price = check_price(price)

    return clean_coin, clean_side, clean_type, clean_amount, clean_price
