from src.orderbook import Orderbook

book = Orderbook(65000, 65010)


print(book.bid)
print(book.ask)

print(book.calculate_midprice())
print(book.calculate_spread())