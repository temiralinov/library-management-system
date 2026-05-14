"""Book model."""

from models.item import LibraryItem
from utils.validators import validate_title


class Book(LibraryItem):
    """A concrete library item with author and genres."""

    def __init__(self, book_id, title, author, available=True, genres=None):
        super().__init__(book_id, title, available)
        self._author = validate_title(author)
        self._genres = tuple(genres or ())

    @property
    def book_id(self):
        return self.item_id

    @property
    def author(self):
        return self._author

    @property
    def genres(self):
        return self._genres

    def summary(self):
        genre_text = ", ".join(self.genres) if self.genres else "uncategorized"
        status = "available" if self.available else "borrowed"
        return f"{self.title} by {self.author} [{genre_text}] - {status}"

    def to_dict(self):
        data = super().to_dict()
        data["author"] = self.author
        data["genres"] = list(self.genres)
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            book_id=data["id"],
            title=data["title"],
            author=data["author"],
            available=data.get("available", True),
            genres=data.get("genres", []),
        )

