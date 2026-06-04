from datetime import datetime

from gate_api import ApiClient
from gate_api import Order
from gate_api import SpotApi

from coin_announcement_bot.auth.gateio_auth import load_gateio_creds
from coin_announcement_bot.logger import logger

client = load_gateio_creds("auth/auth.yml")
spot_api = SpotApi(ApiClient(client))

last_trade = None


class _EmptyTrade:
    """
    Returned when a pair has no trades yet (e.g. a brand-new listing).
    Callers only read ``.price``; a price of "0" makes their `price > 0`
    guards wait for real data instead of the thread crashing.
    """

    def __init__(self, base, quote):
        self.price = "0"
        self.id = 0
        self.currency_pair = f"{base}_{quote}"
        self.side = ""
        self.amount = "0"


def get_last_price(base, quote, return_price_only):
    """
    Args:
    'DOT', 'USDT'
    """
    global last_trade
    trades = spot_api.list_trades(currency_pair=f"{base}_{quote}", limit=1)
    if len(trades) != 1:
        # A freshly listed pair may have no trades yet. Don't crash the thread
        # (the old code asserted len == 1); report a zero price and let the
        # caller wait for the first real trade.
        logger.warning(f"No trade data yet for {base}_{quote} (got {len(trades)} trades). Returning price 0.")
        return "0" if return_price_only else _EmptyTrade(base, quote)
    trade = trades[0]

    create_time_ms = datetime.utcfromtimestamp(int(trade.create_time_ms.split(".")[0]) / 1000)
    create_time_formatted = create_time_ms.strftime("%d-%m-%y %H:%M:%S.%f")

    if last_trade and last_trade.id > trade.id:
        logger.debug("STALE TRADEBOOK RESULT FOUND. RE-TRYING.")
        return get_last_price(base=base, quote=quote, return_price_only=return_price_only)
    else:
        last_trade = trade

    if return_price_only:
        return trade.price

    logger.info(
        f"LATEST TRADE: {trade.currency_pair} | id={trade.id} | create_time={create_time_formatted} | "
        f"side={trade.side} | amount={trade.amount} | price={trade.price}"
    )
    return trade


def get_min_amount(base, quote):
    """
    Args:
    'DOT', 'USDT'
    """
    try:
        min_amount = spot_api.get_currency_pair(currency_pair=f"{base}_{quote}").min_quote_amount
    except Exception as e:
        logger.error(e)
    else:
        return min_amount


def place_order(base, quote, amount, side, last_price):
    """
    Args:
    'DOT', 'USDT', 50, 'buy', 400
    """
    try:
        order = Order(
            amount=str(float(amount) / float(last_price)),
            price=last_price,
            side=side,
            currency_pair=f"{base}_{quote}",
            time_in_force="ioc",
        )
        order = spot_api.create_order(order)
        t = order
        logger.info(
            f"PLACE ORDER: {t.side} | {t.id} | {t.account} | {t.type} | {t.currency_pair} | {t.status} | "
            f"amount={t.amount} | price={t.price} | left={t.left} | filled_total={t.filled_total} | "
            f"fill_price={t.fill_price} | fee={t.fee} {t.fee_currency}"
        )
    except Exception as e:
        logger.error(e)
        raise

    else:
        return order
