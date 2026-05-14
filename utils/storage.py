"""JSON file storage for books and users."""

import json
from pathlib import Path

from models.book import Book
from models.user import user_from_dict
from utils.exceptions import ValidationError


class JsonStorage:
    """Read and write library data in JSON format."""

    def __init__(self, books_path, users_path):
        self.books_path = Path(books_path)
        self.users_path = Path(users_path)

    def load_books(self):
        records = self._read_json_list(self.books_path)
        return [Book.from_dict(record) for record in records]

    def load_users(self):
        records = self._read_json_list(self.users_path)
        return [user_from_dict(record) for record in records]

    def save_books(self, books):
        self._write_json_list(self.books_path, [book.to_dict() for book in books])

    def save_users(self, users):
        self._write_json_list(self.users_path, [user.to_dict() for user in users])

    def _read_json_list(self, path):
        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError as exc:
            raise ValidationError(f"file not found: {path}") from exc
        except json.JSONDecodeError as exc:
            raise ValidationError(f"invalid JSON in {path}") from exc

        if not isinstance(data, list):
            raise ValidationError(f"{path} must contain a JSON list")
        return data

    def _write_json_list(self, path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.write("\n")

