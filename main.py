from starlette import status
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse
import os, json

books = {}
next_book_id = 1
STORAGE_FILE = "books_data.json"

async def homepage(request):
    return PlainTextResponse("Hello, world!")

async def startup():
    global books, next_book_id
    if os.path.exists(STORAGE_FILE):
        with open(STORAGE_FILE, 'r') as f:
            data = json.load(f)
        books = {int(k): v for k, v in data.get("books", {}).items()}
        next_book_id = data.get("next_id", 1)
    else:
        initial_books = [
            {"title": "Хірург", "author": "Тесс Герітсон"},
            {"title": "Керрі", "author": "Стівен Кінг"}
        ]
        for item in initial_books:
            item["id"] = next_book_id
            books[next_book_id] = item
            next_book_id += 1

async def shutdown():
    data_to_save = {
        "books": books,
        "next_id": next_book_id
    }
    with open(STORAGE_FILE, 'w') as f:
        json.dump(data_to_save, f, indent=4)

async def create_book(request: Request):
    global next_book_id
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Неправильний JSON-формат або відсутнє тіло запиту."}, status_code = status.HTTP_400_BAD_REQUEST)
    title = data.get("title")
    author = data.get("author")
    if not title or not author:
        return JSONResponse({"error": "Поля 'title' та 'author' є обов'язковими."}, status_code=status.HTTP_400_BAD_REQUEST)
    book = {
        "id": next_book_id,
        "title": title,
        "author": author
    }
    books[next_book_id] = book
    next_book_id += 1
    return JSONResponse(book, status_code=status.HTTP_201_CREATED)

async def get_books(request: Request):
    list_of_books = list(books.values())
    return JSONResponse({
        "books": list_of_books,
        "total": len(list_of_books),
    })

async def detail_book(request: Request):
    book_id = request.path_params["book_id"]
    book_detail = books.get(book_id)
    if book_detail:
        return JSONResponse(book_detail, status_code=status.HTTP_200_OK)
    else:
        return JSONResponse({"detail": f"Книга з ID {book_id} не знайдена."}, status_code=status.HTTP_404_NOT_FOUND)

async def update_book(request: Request):
    book_id = request.path_params["book_id"]
    if book_id not in books:
        return JSONResponse({"detail": f"Книга з ID {book_id} не знайдена для оновлення."}, status_code=status.HTTP_404_NOT_FOUND)
    try:
        data = await request.json()
    except Exception:
        return JSONResponse({"error": "Неправильний JSON-формат."}, status_code=status.HTTP_400_BAD_REQUEST)
    current_book = books[book_id]
    if "title" in data:
        current_book["title"] = data["title"]
    if "author" in data:
        current_book["author"] = data["author"]
    return JSONResponse(current_book, status_code=status.HTTP_200_OK)

async def delete_book(request: Request):
    book_id = request.path_params["book_id"]
    if book_id in books:
        del books[book_id]
        return JSONResponse({
            "message": "Book deleted",
        }, status_code=status.HTTP_200_OK)
    else:
        return JSONResponse({"detail": f"Книга з ID {book_id} не знайдена для видалення."}, status_code=status.HTTP_404_NOT_FOUND)

routes = [
    Route("/", homepage),
    Route("/books", get_books, methods=["GET"]),
    Route("/books", create_book, methods=["POST"]),
    Route("/books/{book_id:int}", detail_book, methods=["GET"]),
    Route("/books/{book_id:int}", update_book, methods=["PUT"]),
    Route("/books/{book_id:int}", delete_book, methods=["DELETE"]),
]

app = Starlette(
    debug=True,
    routes=routes,
    on_startup=[startup],
    on_shutdown=[shutdown],
)