"""User models with borrowing and wishlist state."""

from utils.exceptions import BorrowLimitError, DuplicateBorrowError, ValidationError
from utils.validators import validate_name, validate_positive_id


class User:
    """Base user with encapsulated borrowed books, history, and wishlist."""

    role = "member"
    borrow_limit = 2

    def __init__(self, user_id, name, borrowed_books=None, history=None, wishlist=None):
        self._user_id = validate_positive_id(user_id, "user_id")
        self._name = validate_name(name)
        self._borrowed_books = {validate_positive_id(book_id, "book_id") for book_id in borrowed_books or []}
        self._wishlist = {validate_positive_id(book_id, "book_id") for book_id in wishlist or []}
        self._history = [tuple(record) for record in history or []]

    @property
    def user_id(self):
        return self._user_id

    @property
    def name(self):
        return self._name

    @property
    def borrowed_books(self):
        return sorted(self._borrowed_books)

    @property
    def wishlist(self):
        return sorted(self._wishlist)

    @property
    def history(self):
        return tuple(self._history)

    def can_borrow_more(self):
        return len(self._borrowed_books) < self.borrow_limit

    def borrow_book(self, book_id, timestamp):
        book_id = validate_positive_id(book_id, "book_id")
        if book_id in self._borrowed_books:
            raise DuplicateBorrowError("user already borrowed this book")
        if not self.can_borrow_more():
            raise BorrowLimitError(f"{self.name} reached the {self.role} borrow limit")

        self._borrowed_books.add(book_id)
        self._history.append(("borrow", book_id, timestamp))

    def return_book(self, book_id, timestamp):
        book_id = validate_positive_id(book_id, "book_id")
        if book_id not in self._borrowed_books:
            raise ValidationError("user has not borrowed this book")

        self._borrowed_books.remove(book_id)
        self._history.append(("return", book_id, timestamp))

    def add_to_wishlist(self, book_id):
        self._wishlist.add(validate_positive_id(book_id, "book_id"))

    def remove_from_wishlist(self, book_id):
        self._wishlist.discard(validate_positive_id(book_id, "book_id"))

    def has_in_wishlist(self, book_id):
        return validate_positive_id(book_id, "book_id") in self._wishlist

    def has_borrowed(self, book_id):
        return validate_positive_id(book_id, "book_id") in self._borrowed_books

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "name": self.name,
            "role": self.role,
            "borrowed_books": self.borrowed_books,
            "wishlist": self.wishlist,
            "history": [list(record) for record in self.history],
        }


class StudentUser(User):
    role = "student"
    borrow_limit = 3


class FacultyUser(User):
    role = "faculty"
    borrow_limit = 5


def user_from_dict(data):
    role = data.get("role", "student")
    user_class_by_role = {
        "student": StudentUser,
        "faculty": FacultyUser,
    }

    try:
        user_class = user_class_by_role[role]
    except KeyError as exc:
        raise ValidationError(f"unknown user role: {role}") from exc

    return user_class(
        user_id=data["user_id"],
        name=data["name"],
        borrowed_books=data.get("borrowed_books", []),
        wishlist=data.get("wishlist", []),
        history=data.get("history", []),
    )
