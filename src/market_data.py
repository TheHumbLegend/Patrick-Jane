import asyncio
import json
import websockets

from decimal import Decimal

from src.orderbook import Orderbook


KRAKEN_WS_URL = "wss://ws.kraken.com/v2"


async def main():
    book = Orderbook()

    async with websockets.connect(KRAKEN_WS_URL) as websocket:

        # Subscribe to BTC/USD order book
        subscription = {
            "method": "subscribe",
            "params": {
                "channel": "book",
                "symbol": ["BTC/USD"],
                "depth": 10
            }
        }

        await websocket.send(json.dumps(subscription))

        while True:
            message = await websocket.recv()
            data = json.loads(message, parse_float=Decimal)

            if data.get("channel") == "book":

                message_type = data.get("type")
                orderbook_data = data["data"][0]

                bids = orderbook_data["bids"]
                asks = orderbook_data["asks"]

                if message_type == "snapshot":

                    book.load_snapshot(bids, asks)

                    print("\nInitial order book snapshot loaded!")

                elif message_type == "update":

                    book.update(bids, asks)

                # Compare our book against Kraken's checksum
                exchange_checksum = orderbook_data.get("checksum")
                local_checksum = book.calculate_checksum()

                if exchange_checksum is None:
                    print("No checksum in this message")
                elif local_checksum == exchange_checksum:
                    print(f"Checksum OK ({local_checksum})")
                else:
                    print(
                        f"CHECKSUM MISMATCH: local={local_checksum} "
                        f"kraken={exchange_checksum}"
                    )

                # Display current order book state
                print("\nBTC/USD ORDER BOOK")
                print("--------------------------")
                print(f"Best bid:  {book.best_bid}")
                print(f"Best ask:  {book.best_ask}")
                print(f"Midprice:  {book.calculate_midprice()}")
                print(f"Spread:    {book.calculate_spread()}")

            else:
                print("Other message:", data)


if __name__ == "__main__":
    asyncio.run(main())