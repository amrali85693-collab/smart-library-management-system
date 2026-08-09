"""
Library service.

Central coordinator between Book objects and User objects. Keeping this
logic out of main.py and out of the model classes means:
  - Book only knows how to manage its own copies.
  - User only knows its own borrowed-book record and role rules.
  - Library is the one place that enforces the full borrowing workflow
    and guarantees Book.available_copies and User.borrowed_books never
    drift out of sync (see steps in borrow_book/return_book).
"""

import csv
import os

from models.book import Book


class LibraryError(Exception):
    """Base class for library business-rule violations."""


class BookNotFoundError(LibraryError):
    pass


class DuplicateBookError(LibraryError):
    pass


class BorrowLimitReachedError(LibraryError):
    pass


class BookUnavailableError(LibraryError):
    pass


class NotBorrowedError(LibraryError):
    pass


class Library:
    def __init__(self, csv_path: str = "data/books.csv"):
        # Book ID -> Book object : O(1) lookup by primary key.
        self.books: dict[str, Book] = {}
        # User ID -> User object : O(1) lookup by primary key.
        self.users: dict[str, object] = {}
        self._csv_path = csv_path

    # ------------------------------------------------------------------
    # Book catalog management (Librarian-facing)
    # ------------------------------------------------------------------
    def add_book(self, book_id: str, title: str, author: str,
                 category: str, total_copies: int) -> Book:
        if book_id in self.books:
            raise DuplicateBookError(f"A book with ID '{book_id}' already exists.")
        if total_copies <= 0:
            raise ValueError("Number of copies must be a positive integer.")

        book = Book(book_id, title, author, category, total_copies)
        self.books[book_id] = book
        return book

    def remove_book(self, book_id: str) -> None:
        book = self.books.get(book_id)
        if book is None:
            raise BookNotFoundError(f"Book '{book_id}' not found.")
        if book.borrowed_copies > 0:
            raise LibraryError(
                f"Cannot remove '{book.title}': "
                f"{book.borrowed_copies} copy(ies) still on loan."
            )
        del self.books[book_id]

    def search_books(self, keyword: str) -> list:
        """Case-insensitive search across id, title, author, category."""
        keyword = keyword.strip().lower()
        results = []
        for book in self.books.values():
            haystack = " ".join([
                book.book_id, book.title, book.author, book.category
            ]).lower()
            if keyword in haystack:
                results.append(book)
        return results

    def get_all_books(self) -> list:
        return list(self.books.values())

    def get_available_books(self) -> list:
        return [b for b in self.books.values() if b.is_available()]

    def get_borrowed_books(self) -> list:
        return [b for b in self.books.values() if b.borrowed_copies > 0]

    # ------------------------------------------------------------------
    # User registry
    # ------------------------------------------------------------------
    def register_user(self, user) -> None:
        self.users[user.user_id] = user

    def get_user(self, user_id: str):
        return self.users.get(user_id)

    # ------------------------------------------------------------------
    # Borrowing workflow
    # ------------------------------------------------------------------
    def borrow_book(self, user, book_id: str) -> Book:
        """
        Full borrow workflow. Raises a LibraryError subclass on any
        failure and guarantees no partial state changes: nothing is
        mutated until every check has passed.
        """
        book = self.books.get(book_id)
        if book is None:
            raise BookNotFoundError(f"Book '{book_id}' not found.")

        if not user.can_borrow_more():
            raise BorrowLimitReachedError(
                f"{user.get_role()} '{user.name}' has reached the "
                f"borrowing limit of {user.get_max_books()} book(s)."
            )

        if not book.is_available():
            raise BookUnavailableError(f"'{book.title}' is currently unavailable.")

        # All checks passed -- now perform the coupled state change.
        book.borrow_book()
        user.register_borrow(book_id)
        return book

    def return_book(self, user, book_id: str) -> Book:
        """
        Full return workflow. Raises a LibraryError subclass on any
        failure and guarantees no partial state changes.
        """
        book = self.books.get(book_id)
        if book is None:
            raise BookNotFoundError(f"Book '{book_id}' not found.")

        if not user.has_borrowed(book_id):
            raise NotBorrowedError(
                f"{user.name} did not borrow '{book.title}'."
            )

        book.return_book()
        user.register_return(book_id)
        return book

    # ------------------------------------------------------------------
    # CSV persistence (bonus feature)
    # ------------------------------------------------------------------
    def load_from_csv(self) -> None:
        """Load books from CSV on startup. Safe no-op if file is missing."""
        if not os.path.exists(self._csv_path):
            return

        try:
            with open(self._csv_path, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        book_id = row["book_id"].strip()
                        title = row["title"].strip()
                        author = row["author"].strip()
                        category = row["category"].strip()
                        total_copies = int(row["total_copies"])
                        available_copies = int(
                            row.get("available_copies", total_copies)
                        )

                        book = Book(book_id, title, author, category, total_copies)
                        # Restore exact available-copy count from file.
                        book._available_copies = available_copies
                        self.books[book_id] = book
                    except (KeyError, ValueError):
                        # Skip a corrupted row instead of crashing startup.
                        continue
        except (OSError, csv.Error):
            # Corrupted or unreadable file -- start with an empty catalog
            # rather than crashing the whole application.
            pass

    def save_to_csv(self) -> None:
        """Persist the current book catalog to CSV."""
        os.makedirs(os.path.dirname(self._csv_path) or ".", exist_ok=True)
        try:
            with open(self._csv_path, "w", newline="", encoding="utf-8") as f:
                fieldnames = [
                    "book_id", "title", "author", "category",
                    "total_copies", "available_copies",
                ]
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for book in self.books.values():
                    writer.writerow(book.to_dict())
        except OSError as e:
            print(f"Warning: could not save data to CSV ({e}).")
