"""Custom exceptions used by the library services."""


class LibraryError(Exception):
    """Base error for expected library application failures."""


class ValidationError(LibraryError):
    """Raised when input data is malformed."""


class UnknownBookError(LibraryError):
    """Raised when a book id does not exist."""


class UnknownUserError(LibraryError):
    """Raised when a user id does not exist."""


class BookUnavailableError(LibraryError):
    """Raised when a requested book is already borrowed."""


class DuplicateBorrowError(LibraryError):
    """Raised when a user tries to borrow the same book twice."""


class BorrowLimitError(LibraryError):
    """Raised when a user has reached their borrowing limit."""

