import zlib
from decimal import Decimal


class Orderbook:
    def __init__(self, depth=10):
        self.__depth = depth
        self.__bids = {}
        self.__asks = {}

    @staticmethod
    def _validate_price(price):
        if isinstance(price, bool) or not isinstance(price, (int, float, Decimal)):
            raise TypeError("Price must be a number.")

        if price <= 0:
            raise ValueError("Price must be greater than zero.")

    @staticmethod
    def _validate_quantity(quantity):
        if isinstance(quantity, bool) or not isinstance(quantity, (int, float, Decimal)):
            raise TypeError("Quantity must be a number.")

        if quantity < 0:
            raise ValueError("Quantity cannot be negative.")

    def _truncate(self, side, reverse):
        # Keep only the best `depth` levels: highest bids / lowest asks.
        best = sorted(side.items(), reverse=reverse)[: self.__depth]
        return dict(best)

    def load_snapshot(self, bids, asks):
        new_bids = {}
        new_asks = {}

        for level in bids:
            price = level["price"]
            quantity = level["qty"]

            self._validate_price(price)
            self._validate_quantity(quantity)

            if quantity > 0:
                new_bids[price] = quantity

        for level in asks:
            price = level["price"]
            quantity = level["qty"]

            self._validate_price(price)
            self._validate_quantity(quantity)

            if quantity > 0:
                new_asks[price] = quantity

        new_bids = self._truncate(new_bids, reverse=True)
        new_asks = self._truncate(new_asks, reverse=False)

        if new_bids and new_asks:
            if max(new_bids) > min(new_asks):
                raise ValueError("Invalid order book: bid exceeds ask.")

        self.__bids = new_bids
        self.__asks = new_asks

    def update(self, bids, asks):
        new_bids = self.__bids.copy()
        new_asks = self.__asks.copy()

        for level in bids:
            price = level["price"]
            quantity = level["qty"]

            self._validate_price(price)
            self._validate_quantity(quantity)

            if quantity == 0:
                new_bids.pop(price, None)
            else:
                new_bids[price] = quantity

        for level in asks:
            price = level["price"]
            quantity = level["qty"]

            self._validate_price(price)
            self._validate_quantity(quantity)

            if quantity == 0:
                new_asks.pop(price, None)
            else:
                new_asks[price] = quantity

        new_bids = self._truncate(new_bids, reverse=True)
        new_asks = self._truncate(new_asks, reverse=False)

        if new_bids and new_asks:
            if max(new_bids) > min(new_asks):
                raise ValueError("Invalid order book: bid exceeds ask.")

        self.__bids = new_bids
        self.__asks = new_asks

    @property
    def bids(self):
        return dict(sorted(self.__bids.items(), reverse=True))

    @property
    def asks(self):
        return dict(sorted(self.__asks.items()))

    @property
    def best_bid(self):
        return max(self.__bids) if self.__bids else None

    @property
    def best_ask(self):
        return min(self.__asks) if self.__asks else None

    def calculate_midprice(self):
        if self.best_bid is None or self.best_ask is None:
            return None

        return (self.best_bid + self.best_ask) / 2

    def calculate_spread(self):
        if self.best_bid is None or self.best_ask is None:
            return None

        return self.best_ask - self.best_bid

    @staticmethod
    def _format_level(price, quantity):
        # Checksum needs the exact decimal text, so only Decimal is safe here.
        # (ints/floats would lose or invent trailing zeros)
        if not isinstance(price, Decimal) or not isinstance(quantity, Decimal):
            raise TypeError("Checksum requires Decimal prices and quantities.")

        # format(..., "f") avoids scientific notation like 5E-7
        price_text = format(price, "f").replace(".", "").lstrip("0")
        qty_text = format(quantity, "f").replace(".", "").lstrip("0")
        return price_text + qty_text

    def calculate_checksum(self):
        # Kraken's checksum always covers the top 10 levels per side,
        # regardless of the subscribed depth.
        top_asks = sorted(self.__asks.items())[:10]                 # low -> high
        top_bids = sorted(self.__bids.items(), reverse=True)[:10]   # high -> low

        asks_string = "".join(self._format_level(p, q) for p, q in top_asks)
        bids_string = "".join(self._format_level(p, q) for p, q in top_bids)

        return zlib.crc32((asks_string + bids_string).encode("ascii"))