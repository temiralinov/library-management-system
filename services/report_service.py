"""Report generation for the library state."""


class ReportService:
    """Build simple text reports from LibraryService data."""

    def __init__(self, library_service):
        self.library = library_service

    def inventory_summary(self):
        books = self.library.books
        available = list(filter(lambda book: book.available, books))
        borrowed = [book for book in books if not book.available]
        return {
            "total_books": len(books),
            "available_books": len(available),
            "borrowed_books": len(borrowed),
            "registered_users": len(self.library.users),
        }

    def available_books_report(self):
        books = sorted(self.library.list_available_books(), key=lambda book: book.title.lower())
        if not books:
            return "Available books: none"
        lines = ["Available books:"]
        lines.extend(f"- #{book.book_id}: {book.summary()}" for book in books)
        return "\n".join(lines)

    def borrowed_books_report(self):
        books = sorted(self.library.list_borrowed_books(), key=lambda book: book.title.lower())
        if not books:
            return "Borrowed books: none"
        lines = ["Borrowed books:"]
        lines.extend(f"- #{book.book_id}: {book.summary()}" for book in books)
        return "\n".join(lines)

    def books_report(self):
        books = sorted(self.library.books, key=lambda book: book.title.lower())
        if not books:
            return "Books: none"
        lines = ["Books:"]
        lines.extend(f"- #{book.book_id}: {book.summary()}" for book in books)
        return "\n".join(lines)

    def users_report(self):
        users = sorted(self.library.users, key=lambda user: user.name.lower())
        if not users:
            return "Users: none"
        lines = ["Users:"]
        lines.extend(
            f"- #{user.user_id}: {user.name} ({user.role}), borrowed: {len(user.borrowed_books)}"
            for user in users
        )
        return "\n".join(lines)

    def user_report(self, user_id):
        user = self.library.get_user(user_id)
        borrowed = self.library.borrowed_books_for_user(user_id)
        wishlist_available = self.library.wishlist_available_for_user(user_id)
        history_lines = [f"{action} book #{book_id} at {timestamp}" for action, book_id, timestamp in user.history]

        lines = [
            f"User: {user.name} ({user.role})",
            f"Borrowed books: {', '.join(book.title for book in borrowed) or 'none'}",
            f"Wishlist: {', '.join(str(book_id) for book_id in user.wishlist) or 'empty'}",
            f"Wishlist available now: {', '.join(book.title for book in wishlist_available) or 'none'}",
            "History:",
        ]
        if history_lines:
            lines.extend(f"- {line}" for line in history_lines)
        else:
            lines.append("- empty")
        return "\n".join(lines)

    def full_report(self):
        summary = self.inventory_summary()
        lines = [
            "Library report",
            f"Total books: {summary['total_books']}",
            f"Available books: {summary['available_books']}",
            f"Borrowed books: {summary['borrowed_books']}",
            f"Registered users: {summary['registered_users']}",
            "",
            self.books_report(),
            "",
            self.borrowed_books_report(),
            "",
            self.users_report(),
        ]
        return "\n".join(lines)
