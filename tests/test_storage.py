import json
import tempfile
import unittest
from pathlib import Path

from utils.exceptions import ValidationError
from utils.storage import JsonStorage


class JsonStorageTest(unittest.TestCase):
    def test_load_and_save_books_and_users(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            books_path = Path(temp_dir) / "books.json"
            users_path = Path(temp_dir) / "users.json"
            books_path.write_text(
                json.dumps([
                    {
                        "id": 1,
                        "title": "Clean Code",
                        "author": "Robert C. Martin",
                        "available": True,
                        "genres": ["programming"],
                    }
                ]),
                encoding="utf-8",
            )
            users_path.write_text(
                json.dumps([
                    {
                        "user_id": 1,
                        "name": "Alice Johnson",
                        "role": "student",
                        "borrowed_books": [],
                        "wishlist": [],
                        "history": [],
                    }
                ]),
                encoding="utf-8",
            )

            storage = JsonStorage(books_path, users_path)
            books = storage.load_books()
            users = storage.load_users()
            books[0].mark_unavailable()
            users[0].add_to_wishlist(1)

            storage.save_books(books)
            storage.save_users(users)

            saved_books = json.loads(books_path.read_text(encoding="utf-8"))
            saved_users = json.loads(users_path.read_text(encoding="utf-8"))
            self.assertFalse(saved_books[0]["available"])
            self.assertEqual(saved_users[0]["wishlist"], [1])

    def test_rejects_non_list_json(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            books_path = Path(temp_dir) / "books.json"
            users_path = Path(temp_dir) / "users.json"
            books_path.write_text("{}", encoding="utf-8")
            users_path.write_text("[]", encoding="utf-8")

            storage = JsonStorage(books_path, users_path)
            with self.assertRaises(ValidationError):
                storage.load_books()


if __name__ == "__main__":
    unittest.main()

