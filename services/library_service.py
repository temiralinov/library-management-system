"""Core library business rules."""

from datetime import datetime

from utils.audit import audit_action
from utils.exceptions import BookUnavailableError, DuplicateBorrowError, UnknownBookError, UnknownUserError
from utils.validators import validate_positive_id


class LibraryService:
    """Manage books, users, borrowing, returns, history, and wishlist."""

    def __init__(self, books, users, clock=None):
        self._books_by_id = {book.book_id: book for book in books}
        self._users_by_id = {user.user_id: user for user in users}
        self._clock = clock or (lambda: datetime.now().isoformat(timespec="seconds"))
        self._event_log = []

    @classmethod
    def from_storage(cls, storage, clock=None):
        return cls(storage.load_books(), storage.load_users(), clock=clock)

    @property
    def books(self):
        return list(self._books_by_id.values())

    @property
    def users(self):
        return list(self._users_by_id.values())

    @property
    def event_log(self):
        return tuple(self._event_log)

    def save(self, storage):
        storage.save_books(self.books)
        storage.save_users(self.users)

    def get_book(self, book_id):
        book_id = validate_positive_id(book_id, "book_id")
        try:
            return self._books_by_id[book_id]
        except KeyError as exc:
            raise UnknownBookError(f"unknown book id: {book_id}") from exc

    def get_user(self, user_id):
        user_id = validate_positive_id(user_id, "user_id")
        try:
            return self._users_by_id[user_id]
        except KeyError as exc:
            raise UnknownUserError(f"unknown user id: {user_id}") from exc

    def iter_available_books(self):
        """Yield available books without building a temporary list first."""
        for book in self._books_by_id.values():
            if book.available:
                yield book

    def list_available_books(self):
        return list(self.iter_available_books())

    def list_borrowed_books(self):
        return [book for book in self._books_by_id.values() if not book.available]

    def borrowed_books_for_user(self, user_id):
        user = self.get_user(user_id)
        return [self.get_book(book_id) for book_id in user.borrowed_books]

    @audit_action("borrow_book")
    def borrow_book(self, user_id, book_id):
        user = self.get_user(user_id)
        book = self.get_book(book_id)

        if user.has_borrowed(book_id):
            raise DuplicateBorrowError("user already borrowed this book")
        if not book.available:
            raise BookUnavailableError(f"book is not available: {book.title}")

        user.borrow_book(book_id, self._clock())
        book.mark_unavailable()
        return book

    @audit_action("return_book")
    def return_book(self, user_id, book_id):
        user = self.get_user(user_id)
        book = self.get_book(book_id)

        user.return_book(book_id, self._clock())
        book.mark_available()
        return book

    @audit_action("add_wishlist")
    def add_to_wishlist(self, user_id, book_id):
        user = self.get_user(user_id)
        self.get_book(book_id)
        user.add_to_wishlist(book_id)
        return user.wishlist

    @audit_action("remove_wishlist")
    def remove_from_wishlist(self, user_id, book_id):
        user = self.get_user(user_id)
        self.get_book(book_id)
        user.remove_from_wishlist(book_id)
        return user.wishlist

    def wishlist_available_for_user(self, user_id):
        user = self.get_user(user_id)
        return [
            self.get_book(book_id)
            for book_id in user.wishlist
            if self.get_book(book_id).available
        ]

    def user_history(self, user_id):
        return self.get_user(user_id).history
