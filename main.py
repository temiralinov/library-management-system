"""Command line interface for the library management system."""

import argparse
from pathlib import Path

from services.library_service import LibraryService
from services.report_service import ReportService
from utils.exceptions import LibraryError
from utils.storage import JsonStorage


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_BOOKS_PATH = BASE_DIR / "data" / "books.json"
DEFAULT_USERS_PATH = BASE_DIR / "data" / "users.json"


def build_parser():
    parser = argparse.ArgumentParser(description="Library Management System")
    parser.add_argument("--books", default=DEFAULT_BOOKS_PATH, help="path to books JSON")
    parser.add_argument("--users", default=DEFAULT_USERS_PATH, help="path to users JSON")

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("available", help="show available books")
    subparsers.add_parser("borrowed", help="show borrowed books")
    subparsers.add_parser("books", help="show all books")
    subparsers.add_parser("report", help="show library state report")
    subparsers.add_parser("users", help="show registered users")

    history_parser = subparsers.add_parser("history", help="show user history and wishlist")
    history_parser.add_argument("--user-id", type=int, required=True)

    borrow_parser = subparsers.add_parser("borrow", help="borrow a book")
    borrow_parser.add_argument("--user-id", type=int, required=True)
    borrow_parser.add_argument("--book-id", type=int, required=True)

    return_parser = subparsers.add_parser("return", help="return a book")
    return_parser.add_argument("--user-id", type=int, required=True)
    return_parser.add_argument("--book-id", type=int, required=True)

    add_wishlist_parser = subparsers.add_parser("wishlist-add", help="add a book to wishlist")
    add_wishlist_parser.add_argument("--user-id", type=int, required=True)
    add_wishlist_parser.add_argument("--book-id", type=int, required=True)

    remove_wishlist_parser = subparsers.add_parser("wishlist-remove", help="remove a book from wishlist")
    remove_wishlist_parser.add_argument("--user-id", type=int, required=True)
    remove_wishlist_parser.add_argument("--book-id", type=int, required=True)

    wishlist_parser = subparsers.add_parser("wishlist-available", help="show wishlist books available now")
    wishlist_parser.add_argument("--user-id", type=int, required=True)

    return parser


def load_library(args):
    storage = JsonStorage(args.books, args.users)
    return LibraryService.from_storage(storage), storage


def print_books(title, books):
    print(title)
    if not books:
        print("- none")
        return

    for book in books:
        print(f"- #{book.book_id}: {book.summary()}")


def run_command(args):
    library, storage = load_library(args)
    reports = ReportService(library)
    should_save = False

    if args.command == "available":
        print(reports.available_books_report())
    elif args.command == "borrowed":
        print(reports.borrowed_books_report())
    elif args.command == "books":
        print(reports.books_report())
    elif args.command == "report":
        print(reports.full_report())
    elif args.command == "users":
        print(reports.users_report())
    elif args.command == "history":
        print(reports.user_report(args.user_id))
    elif args.command == "borrow":
        book = library.borrow_book(args.user_id, args.book_id)
        should_save = True
        print(f"Borrowed: {book.title}")
    elif args.command == "return":
        book = library.return_book(args.user_id, args.book_id)
        should_save = True
        print(f"Returned: {book.title}")
        wishlist_books = library.wishlist_available_for_user(args.user_id)
        if wishlist_books:
            print_books("Wishlist books available now:", wishlist_books)
    elif args.command == "wishlist-add":
        library.add_to_wishlist(args.user_id, args.book_id)
        should_save = True
        print("Book added to wishlist")
    elif args.command == "wishlist-remove":
        library.remove_from_wishlist(args.user_id, args.book_id)
        should_save = True
        print("Book removed from wishlist")
    elif args.command == "wishlist-available":
        print_books("Wishlist books available now:", library.wishlist_available_for_user(args.user_id))

    if should_save:
        library.save(storage)

    return 0


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return run_command(args)
    except LibraryError as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
