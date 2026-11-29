import pytest
from src.orderbook import Orderbook


# # 1. Initialisation
# def test_orderbook_initialisation():
#     book = Orderbook(65000, 65010)

#     assert book.bid == 65000
#     assert book.ask == 65010


# # 2. Midprice calculation
# def test_calculate_midprice():
#     book = Orderbook(65000, 65010)

#     assert book.calculate_midprice() == 65005


# # 3. Spread calculation
# def test_calculate_spread():
#     book = Orderbook(65000, 65010)

#     assert book.calculate_spread() == 10


# # 4. Initial price validation
# def test_reject_negative_bid():
#     with pytest.raises(ValueError):
#         Orderbook(-100, 65010)


# def test_reject_zero_bid():
#     with pytest.raises(ValueError):
#         Orderbook(0, 65010)


# def test_reject_non_numeric_bid():
#     with pytest.raises(TypeError):
#         Orderbook("hello", 65010)


# def test_reject_negative_ask():
#     with pytest.raises(ValueError):
#         Orderbook(65000, -100)


# def test_reject_non_numeric_ask():
#     with pytest.raises(TypeError):
#         Orderbook(65000, "hello")


# def test_reject_boolean_price():
#     with pytest.raises(TypeError):
#         Orderbook(True, 65010)


# # 5. Bid/ask relationship
# def test_reject_bid_above_ask():
#     with pytest.raises(ValueError):
#         Orderbook(65010, 65000)


# def test_allow_equal_bid_and_ask():
#     book = Orderbook(65000, 65000)

#     assert book.calculate_spread() == 0


# # 6. Setter validation
# def test_update_bid():
#     book = Orderbook(65000, 65010)

#     book.bid = 65005

#     assert book.bid == 65005


# def test_update_ask():
#     book = Orderbook(65000, 65010)

#     book.ask = 65015

#     assert book.ask == 65015


# def test_reject_invalid_bid_update():
#     book = Orderbook(65000, 65010)

#     with pytest.raises(ValueError):
#         book.bid = 70000


# def test_reject_invalid_ask_update():
#     book = Orderbook(65000, 65010)

#     with pytest.raises(ValueError):
#         book.ask = 64000

# # 7. Atomic price updates
# def test_update_prices():
#     book = Orderbook(65000, 65010)

#     book.update_prices(65020, 65030)

#     assert book.bid == 65020
#     assert book.ask == 65030


# def test_reject_invalid_price_relationship():
#     book = Orderbook(65000, 65010)

#     with pytest.raises(ValueError):
#         book.update_prices(65040, 65030)


#     assert book.bid == 65000
#     assert book.ask == 65010


# def test_reject_invalid_bid_in_price_update():
#     book = Orderbook(65000, 65010)

#     with pytest.raises(ValueError):
#         book.update_prices(-100, 65030)

#     assert book.bid == 65000
#     assert book.ask == 65010


# def test_reject_invalid_ask_in_price_update():
#     book = Orderbook(65000, 65010)

#     with pytest.raises(TypeError):
#         book.update_prices(65020, "hello")

#     assert book.bid == 65000
#     assert book.ask == 65010

def test_load_snapshot():
    book = Orderbook()

    bids = [
        {"price": 65000, "qty": 1.5},
        {"price": 64990, "qty": 2.0}
    ]

    asks = [
        {"price": 65010, "qty": 0.8},
        {"price": 65020, "qty": 1.2}
    ]

    book.load_snapshot(bids, asks)

    assert book.best_bid == 65000
    assert book.best_ask == 65010


def test_update_existing_level():
    book = Orderbook()
    book.load_snapshot(
        [{"price": 65000, "qty": 1.5}],
        [{"price": 65010, "qty": 0.8}]
    )

    book.update([{"price": 65000, "qty": 2.0}], [])

    assert book.bids[65000] == 2.0


def test_add_new_level():
    book = Orderbook()
    book.load_snapshot(
        [{"price": 65000, "qty": 1.5}],
        [{"price": 65010, "qty": 0.8}]
    )

    book.update([{"price": 64990, "qty": 3.0}], [])

    assert book.bids[64990] == 3.0


def test_remove_level():
    book = Orderbook()
    book.load_snapshot(
        [{"price": 65000, "qty": 1.5}],
        [{"price": 65010, "qty": 0.8}]
    )

    book.update([{"price": 65000, "qty": 0}], [])

    assert 65000 not in book.bids


def test_midprice_and_spread():
    book = Orderbook()
    book.load_snapshot(
        [{"price": 65000, "qty": 1.5}],
        [{"price": 65010, "qty": 0.8}]
    )

    assert book.calculate_midprice() == 65005
    assert book.calculate_spread() == 10


def test_invalid_update_preserves_book():
    book = Orderbook()
    book.load_snapshot(
        [{"price": 65000, "qty": 1.5}],
        [{"price": 65010, "qty": 0.8}]
    )

    with pytest.raises(ValueError):
        book.update([{"price": 65020, "qty": 1.0}], [])

    assert book.best_bid == 65000


def test_multiple_updates():
    book = Orderbook()

    book.load_snapshot(
        [
            {"price": 65000, "qty": 1.5},
            {"price": 64990, "qty": 2.0}
        ],
        [
            {"price": 65010, "qty": 0.8},
            {"price": 65020, "qty": 1.2}
        ]
    )

    book.update(
        [
            {"price": 65000, "qty": 2.0},
            {"price": 64980, "qty": 3.0}
        ],
        [
            {"price": 65010, "qty": 0},
            {"price": 65030, "qty": 1.5}
        ]
    )

    assert book.bids[65000] == 2.0
    assert book.bids[64980] == 3.0
    assert 65010 not in book.asks
    assert book.asks[65030] == 1.5


def test_update_preserves_unchanged_levels():
    book = Orderbook()

    book.load_snapshot(
        [
            {"price": 65000, "qty": 1.5},
            {"price": 64990, "qty": 2.0}
        ],
        [
            {"price": 65010, "qty": 0.8},
            {"price": 65020, "qty": 1.2}
        ]
    )

    book.update(
        [{"price": 65000, "qty": 3.0}],
        []
    )

    assert book.bids[64990] == 2.0
    assert book.asks[65010] == 0.8
    assert book.asks[65020] == 1.2
