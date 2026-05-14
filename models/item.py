"""Base library item model."""

from utils.validators import validate_positive_id, validate_title


class LibraryItem:
    """Base class for items that can be tracked by the library."""

    def __init__(self, item_id, title, available=True):
        self._item_id = validate_positive_id(item_id, "item_id")
        self._title = validate_title(title)
        self._available = bool(available)

    @property
    def item_id(self):
        return self._item_id

    @property
    def title(self):
        return self._title

    @property
    def available(self):
        return self._available

    def mark_available(self):
        self._available = True

    def mark_unavailable(self):
        self._available = False

    def summary(self):
        return f"{self.title}"

    def to_dict(self):
        return {
            "id": self.item_id,
            "title": self.title,
            "available": self.available,
        }

