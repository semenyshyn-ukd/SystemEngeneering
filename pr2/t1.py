from typing import MutableMapping, Any, Callable, Awaitable

total_connections = 0

type Scope = MutableMapping[str, Any]
type Message = MutableMapping[str, Any]
type Receive = Callable[[], Awaitable[Message]]
type Send = Callable[[Message], Awaitable[None]]


async def handle_lifespan(scope, receive, send):
    while True:
        message = await receive()
        if message["type"] == "lifespan.startup":
            print("Server started")
            await send({"type": "lifespan.startup.complete"})
        if message["type"] == "lifespan.shutdown":
            print("Server shutdown")
            await send({"type": "lifespan.shutdown.complete"})
            break


async def hello_endpoint(scope, receive, send):
    await send({
        "type": "http.response.start",
        "status": 200,
        "headers": [[b"content-type", b"text/plain"]],
    })
    await send({
        "type": "http.response.body",
        "body": b"Hello, world!",
        "more_body": False,
    })


async def goodbye_endpoint(scope, receive, send):
    await send({
        "type": "http.response.start",
        "status": 200,
        "headers": [[b"content-type", b"text/plain"]],
    })
    await send({
        "type": "http.response.body",
        "body": b"Goodbye, world...",
        "more_body": False,
    })


async def handle_http(scope, receive, send):
    while True:
        message = await receive()
        print(f"Received message: {message}")

        if message["type"] == "http.request":
            if scope["path"] == "/hello" and scope["method"] == "GET":
                await hello_endpoint(scope, receive, send)
            elif scope["path"] == "/goodbye" and scope["method"] == "GET":
                await goodbye_endpoint(scope, receive, send)
            else:
                # 404 Not Found
                await send({
                    "type": "http.response.start",
                    "status": 404,
                    "headers": [[b"content-type", b"text/plain"]],
                })
                await send({
                    "type": "http.response.body",
                    "body": b"Not Found",
                    "more_body": False,
                })
            break

        if message["type"] == "http.disconnect":
            print("Server disconnected")
            break


async def app(scope: Scope, receive: Receive, send: Send) -> None:
    global total_connections
    total_connections += 1
    current_connection = total_connections
    print(f"Connection {current_connection}: Scope: {scope}")
    if scope["type"] == "lifespan":
        await handle_lifespan(scope, receive, send)
    elif scope["type"] == "http":
        await handle_http(scope, receive, send)
    print(f"Connection {current_connection}: Completed")


def main():
    import uvicorn

    uvicorn.run(
        app,
        port=5000,
        log_level="info",
        use_colors=False,
    )


if __name__ == "__main__":
    main()