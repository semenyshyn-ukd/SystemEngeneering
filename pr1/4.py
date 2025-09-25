import aiohttp
import asyncio
import time

urls = [f"https://picsum.photos/id/{i}/600/400" for i in range(1,60)]

async def fetch_content(url, session):
    async with session.get(url) as response:
        data = await response.read()
        write_image(data)


def write_image(data):
    filename = f"images/image_{int(time.time())}.jpg"
    with open(filename, "wb") as f:
        f.write(data)

async def main():
    async with aiohttp.ClientSession() as session:
        tasks = [asyncio.create_task(fetch_content(url, session)) for url in urls]

        start = time.time()
        await asyncio.gather(*tasks)
        end = time.time()

        return f"{end - start} seconds"

if __name__ == '__main__':
   print(asyncio.run(main()))