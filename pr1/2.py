import asyncio
import random
import time


async def worker():
    print('worker start')
    start = time.time()
    await asyncio.sleep(random.uniform(1.00, 3.00))
    end = time.time()
    print('worker end')

    return f"Execution time: {round(end - start, 2)} seconds"

async def main():
    tasks = [asyncio.create_task(worker()) for _ in range(5)]
    try:
        result = await asyncio.wait_for(asyncio.gather(*tasks), timeout=2.0)
    except asyncio.TimeoutError:
        print('Timeout')

if __name__ == '__main__':
    asyncio.run(main())