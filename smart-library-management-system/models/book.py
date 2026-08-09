"""
Book model.

Demonstrates ENCAPSULATION: the number of available copies can never be
changed directly from outside the class. It can only change through the
controlled methods borrow_book() and return_book(), which enforce the
business rule that available_copies must never become negative.
"""


class Book:
    """Represents a single book title held by the library."""

    def __init__(self, book_id: str, title: str, author: str,
                 category: str, total_copies: int):
        self._book_id = book_id
        self._title = title
        self._author = author
        self._category = category

        # Private attributes: only accessible through properties/methods.
        self._total_copies = total_copies
        self._available_copies = total_copies

    # ------------------------------------------------------------------
    # Read-only properties (controlled access to internal state)
    # ------------------------------------------------------------------
    @property
    def book_id(self) -> str:
        return self._book_id

    @property
    def title(self) -> str:
        return self._title

    @property
    def author(self) -> str:
        return self._author

    @property
    def category(self) -> str:
        return self._category

    @property
    def total_copies(self) -> int:
        return self._total_copies

    @property
    def available_copies(self) -> int:
        return self._available_copies

    @property
    def borrowed_copies(self) -> int:
        return self._total_copies - self._available_copies

    def is_available(self) -> bool:
        """A book can be borrowed only if at least one copy is free."""
        return self._available_copies > 0

    # ------------------------------------------------------------------
    # Controlled state-changing methods
    # ------------------------------------------------------------------
    def borrow_book(self) -> None:
        """
        Decrease available copies by one.

        Raises:
            ValueError: if there is no available copy to borrow.
        """
        if self._available_copies <= 0:
            raise ValueError(f"'{self._title}' is currently unavailable.")
        self._available_copies -= 1

    def return_book(self) -> None:
        """
        Increase available copies by one.

        Raises:
            ValueError: if returning would exceed the total number of
                copies the library owns (protects against double-return
                or data corruption).
        """
        if self._available_copies >= self._total_copies:
            raise ValueError(
                f"Cannot return '{self._title}': all copies are already "
                f"accounted for."
            )
        self._available_copies += 1

    # ------------------------------------------------------------------
    # Display
    # ------------------------------------------------------------------
    def display_info(self) -> str:
        return (
            f"[{self._book_id}] {self._title} by {self._author} "
            f"| Category: {self._category} "
            f"| Available: {self._available_copies}/{self._total_copies}"
        )

    def to_dict(self) -> dict:
        """Used for CSV persistence."""
        return {
            "book_id": self._book_id,
            "title": self._title,
            "author": self._author,
            "category": self._category,
            "total_copies": self._total_copies,
            "available_copies": self._available_copies,
        }

    def __repr__(self) -> str:
        return f"Book({self._book_id!r}, {self._title!r})"
