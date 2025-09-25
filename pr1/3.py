import asyncio, random


semaphore = asyncio.Semaphore(2)

async def worker(i):
    async with semaphore:
        print(f"Start of work {i} process")
        await asyncio.sleep(random.uniform(0.1, 1))

async def main():
    tasks = [asyncio.create_task(worker(i)) for i in range(10)]
    await asyncio.gather(*tasks)

if __name__ == '__main__':
    asyncio.run(main())