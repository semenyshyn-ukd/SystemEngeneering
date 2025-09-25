import asyncio
import random
import time


async def worker(i):
    print(f"Start of {i} work process")
    start = time.time()
    await asyncio.sleep(random.uniform(1.00, 3.00))
    end = time.time()
    print(f"End of {i} work process")
    print(f"Execution time: {round(end - start, 2)} seconds")

async def main():
    await worker(5)

if __name__ == '__main__':
    for i in range(5):
        asyncio.run(main())

