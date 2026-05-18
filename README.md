# Library Management System

Library Management System is a small command line Python project for managing
books, users, borrowing, returns, availability, reading history, and wishlists.
It reads initial data from JSON files, applies business rules, and saves changes
back to JSON.

## Team Members

- [Temiralinov Yeskendir](https://github.com/temiralinov)
- [Kairov Zhangir](https://github.com/pups1ch1kbbg-wq)
- [Tanyrbergenova Madina](https://github.com/madinasejsengazykyzy-debug)

## How to Run

Run commands from the project root:

```bash
python3 main.py report
python3 main.py books
python3 main.py available
python3 main.py borrowed
python3 main.py users
python3 main.py history --user-id 1
python3 main.py borrow --user-id 2 --book-id 1
python3 main.py return --user-id 1 --book-id 2
python3 main.py wishlist-add --user-id 2 --book-id 3
python3 main.py wishlist-remove --user-id 2 --book-id 3
python3 main.py wishlist-available --user-id 2
```

Run tests:

```bash
python3 -m unittest discover
```

## Project Structure

```text
data/
  books.json
  users.json
models/
  item.py
  book.py
  user.py
services/
  library_service.py
  report_service.py
utils/
  audit.py
  exceptions.py
  storage.py
  validators.py
tests/
  test_cli.py
  test_library_service.py
  test_reports.py
  test_storage.py
main.py
```

## Main Features

- Load books and users from JSON.
- Show the full book catalog with availability status.
- Show available books.
- Show borrowed books.
- Borrow and return books.
- Reject unavailable books.
- Reject borrowing the same book twice.
- Track user borrowing and return history.
- Save updated books and users back to JSON.
- Generate inventory, user, and wishlist reports.

## Extra Feature: Wishlist

Each user has a wishlist of book ids. A user can add or remove a book from the
wishlist. The command `wishlist-available` shows wishlist books that are
currently available. After a return, the CLI also shows newly available wishlist
books for the user who returned the book.

## Data Structure Choices

- `list`: JSON files naturally store books, users, and history as lists. Reports
  also return ordered lists for predictable output.
- `dict`: `LibraryService` stores books and users in dictionaries by id. This
  gives fast lookup for borrow, return, and wishlist operations instead of
  repeatedly scanning every record.
- `tuple`: book genres and history records are exposed as tuples when they
  should not be accidentally changed outside the model.
- `set`: borrowed book ids and wishlist ids are stored internally as sets for
  quick duplicate checks and membership tests.

## OOP and Key Decisions

- `LibraryItem` is a base class. `Book` inherits from it and overrides
  `summary()`, showing inheritance and polymorphism.
- `User` is a base class. `StudentUser` and `FacultyUser` inherit from it and
  use different borrowing limits.
- Encapsulation is used through private fields such as `_borrowed_books`,
  `_wishlist`, and `_history`, with safe property access.
- Expected failures use custom exceptions, so the CLI can show clean error
  messages.
- Available books are produced with a generator in `iter_available_books()` to
  avoid building temporary lists when iteration is enough.
- Regular expressions validate user names, and a decorator records successful
  service actions.

## Efficiency Notes

Book and user lookups are `O(1)` on average because they use dictionaries keyed
by id. Wishlist and duplicate borrow checks also use sets, which avoids linear
searches through lists for common validation paths.
