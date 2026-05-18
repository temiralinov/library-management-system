import unittest

from models.book import Book
from models.user import StudentUser
from services.library_service import LibraryService
from services.report_service import ReportService


class ReportServiceTest(unittest.TestCase):
    def test_inventory_and_user_report_include_wishlist(self):
        books = [
            Book(1, "Clean Code", "Robert C. Martin", available=True),
            Book(2, "Python Crash Course", "Eric Matthes", available=False),
        ]
        users = [
            StudentUser(
                1,
                "Alice Johnson",
                borrowed_books=[2],
                wishlist=[1],
                history=[("borrow", 2, "2026-05-15T10:00:00")],
            )
        ]
        library = LibraryService(books, users)
        reports = ReportService(library)

        summary = reports.inventory_summary()
        user_report = reports.user_report(1)

        self.assertEqual(summary["available_books"], 1)
        self.assertIn("Python Crash Course", reports.books_report())
        self.assertIn("Borrowed books:\n- #2: Python Crash Course", reports.borrowed_books_report())
        self.assertIn("Borrowed books:\n- #2: Python Crash Course", reports.full_report())
        self.assertIn("Wishlist available now: Clean Code", user_report)
        self.assertIn("borrow book #2", user_report)
        self.assertIn("Alice Johnson", reports.users_report())


if __name__ == "__main__":
    unittest.main()
