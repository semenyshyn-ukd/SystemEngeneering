import asyncio
import random
import time


async def worker(i):
    print(f"Start of work {i} process")
    start = time.time()
    await asyncio.sleep(random.uniform(1.00, 3.00))
    end = time.time()
    print(f"End of work {i} process")

    return f"Execution time: {round(end - start, 2)} seconds"

async def main():
    tasks = [asyncio.create_task(worker(i)) for i in range(5)]
    result = await asyncio.gather(*tasks)
    for i in result:
        print(i)

if __name__ == "__main__":
    asyncio.run(main())