import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import main as cli


class CliTest(unittest.TestCase):
    def test_borrow_command_saves_json_changes(self):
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

            output = StringIO()
            with redirect_stdout(output):
                exit_code = cli.main([
                    "--books",
                    str(books_path),
                    "--users",
                    str(users_path),
                    "borrow",
                    "--user-id",
                    "1",
                    "--book-id",
                    "1",
                ])

            saved_books = json.loads(books_path.read_text(encoding="utf-8"))
            saved_users = json.loads(users_path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 0)
            self.assertIn("Borrowed: Clean Code", output.getvalue())
            self.assertFalse(saved_books[0]["available"])
            self.assertEqual(saved_users[0]["borrowed_books"], [1])

    def test_unavailable_book_returns_clean_error(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            books_path = Path(temp_dir) / "books.json"
            users_path = Path(temp_dir) / "users.json"
            books_path.write_text(
                json.dumps([
                    {
                        "id": 1,
                        "title": "Clean Code",
                        "author": "Robert C. Martin",
                        "available": False,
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

            output = StringIO()
            with redirect_stdout(output):
                exit_code = cli.main([
                    "--books",
                    str(books_path),
                    "--users",
                    str(users_path),
                    "borrow",
                    "--user-id",
                    "1",
                    "--book-id",
                    "1",
                ])

            self.assertEqual(exit_code, 1)
            self.assertIn("Error: book is not available", output.getvalue())


if __name__ == "__main__":
    unittest.main()
