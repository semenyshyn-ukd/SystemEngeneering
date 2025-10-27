from starlette.testclient import TestClient
from starlette import status
from main import app
import json, os

INITIAL_BOOKS = [
    {
        "id": 1,
        "title": "Хірург",
        "author": "Тесс Герітсон"
    },
    {
        "id": 2,
        "title": "Керрі",
        "author": "Стівен Кінг"
    }
]

class TestBookEndpoints:

    def test_list_books(self):
        with TestClient(app) as client:
            response = client.get("/books")
            assert response.status_code == status.HTTP_200_OK
            response_data = response.json()
            assert "books" in response_data
            assert "total" in response_data
            assert response_data["total"] == 2
            assert response_data["books"] == INITIAL_BOOKS

    def test_create_book(self):
        with TestClient(app) as client:
            new_book_data = {"title": "Втеча з Шоушенку", "author": "Стівен Кінг"}
            response = client.post("/books", json=new_book_data)
            assert response.status_code == status.HTTP_201_CREATED
            created_book = response.json()
            assert created_book["id"] == 3
            assert created_book["title"] == new_book_data["title"]
            list_response = client.get("/books")
            assert list_response.json()["total"] == 3
            assert created_book in list_response.json()["books"]

    def test_get_book_detail_success(self):
        with TestClient(app) as client:
            response = client.get("/books/1")
            assert response.status_code == status.HTTP_200_OK
            assert response.json()["title"] == "Хірург"

    def test_get_book_detail_404(self):
        with TestClient(app) as client:
            response = client.get("/books/999")
            assert response.status_code == status.HTTP_404_NOT_FOUND
            assert "detail" in response.json()

    def test_update_book_success(self):
        with TestClient(app) as client:
            update_data = {"title": "Хірург (ОНОВЛЕНО)", "author": "Тесс Герітсон"}
            response = client.put("/books/1", json=update_data)
            assert response.status_code == status.HTTP_200_OK
            updated_book = response.json()
            assert updated_book["title"] == "Хірург (ОНОВЛЕНО)"
            check_response = client.get("/books/1")
            assert check_response.json()["title"] == "Хірург (ОНОВЛЕНО)"

    def test_delete_book_success(self):
        with TestClient(app) as client:
            initial_total = client.get("/books").json()["total"]
            response = client.delete("/books/1")
            assert response.status_code == status.HTTP_200_OK
            assert response.json()["message"] == "Book deleted"
            final_total = client.get("/books").json()["total"]
            assert final_total == initial_total - 1
            check_response = client.get("/books/1")
            assert check_response.status_code == status.HTTP_404_NOT_FOUND

    def test_data_is_persisted_to_json_file(self):
        with TestClient(app) as client:
            client.post("/books", json={"title": "Data to be saved", "author": "Tester"})
        assert os.path.exists("books_data.json")
        with open("books_data.json", 'r') as f:
            persisted_data = json.load(f)
        assert len(persisted_data["books"]) >= 3
        assert persisted_data["next_id"] > 3