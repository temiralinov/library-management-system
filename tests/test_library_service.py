import unittest

from models.book import Book
from models.user import FacultyUser, StudentUser
from services.library_service import LibraryService
from utils.exceptions import BookUnavailableError, DuplicateBorrowError, UnknownBookError


FIXED_TIME = "2026-05-15T10:00:00"


def fixed_clock():
    return FIXED_TIME


class LibraryServiceTest(unittest.TestCase):
    def setUp(self):
        self.books = [
            Book(1, "Clean Code", "Robert C. Martin", available=True, genres=["programming"]),
            Book(2, "Python Crash Course", "Eric Matthes", available=False, genres=["python"]),
            Book(3, "Refactoring", "Martin Fowler", available=True, genres=["design"]),
        ]
        self.users = [
            StudentUser(1, "Alice Johnson", borrowed_books=[2], wishlist=[1]),
            FacultyUser(2, "Mark Lee"),
        ]
        self.library = LibraryService(self.books, self.users, clock=fixed_clock)

    def test_list_available_books(self):
        titles = [book.title for book in self.library.list_available_books()]
        self.assertEqual(titles, ["Clean Code", "Refactoring"])

    def test_list_borrowed_books(self):
        titles = [book.title for book in self.library.list_borrowed_books()]
        self.assertEqual(titles, ["Python Crash Course"])

    def test_borrow_available_book_updates_book_and_history(self):
        book = self.library.borrow_book(2, 1)

        self.assertEqual(book.title, "Clean Code")
        self.assertFalse(book.available)
        self.assertIn(1, self.library.get_user(2).borrowed_books)
        self.assertIn(("borrow", 1, FIXED_TIME), self.library.user_history(2))

    def test_cannot_borrow_unavailable_book(self):
        with self.assertRaises(BookUnavailableError):
            self.library.borrow_book(2, 2)

    def test_cannot_borrow_same_book_twice(self):
        with self.assertRaises(DuplicateBorrowError):
            self.library.borrow_book(1, 2)

    def test_duplicate_check_accepts_string_ids(self):
        with self.assertRaises(DuplicateBorrowError):
            self.library.borrow_book("1", "2")

    def test_return_book_makes_it_available_for_wishlist(self):
        self.library.add_to_wishlist(2, 2)
        returned = self.library.return_book(1, 2)

        self.assertTrue(returned.available)
        available_wishlist = self.library.wishlist_available_for_user(2)
        self.assertEqual([book.book_id for book in available_wishlist], [2])

    def test_remove_from_wishlist(self):
        self.library.add_to_wishlist(2, 3)
        self.library.remove_from_wishlist(2, 3)

        self.assertNotIn(3, self.library.get_user(2).wishlist)

    def test_unknown_book_raises_error(self):
        with self.assertRaises(UnknownBookError):
            self.library.add_to_wishlist(1, 99)

    def test_empty_available_list(self):
        for book in self.library.books:
            book.mark_unavailable()

        self.assertEqual(self.library.list_available_books(), [])


if __name__ == "__main__":
    unittest.main()
