"""
Abstract User base class.

Demonstrates ABSTRACTION: User defines the common shape every library
member must have (an id, a name, a borrowed-books collection, and the
guarantee that borrow()/return_book()/show_menu()/get_max_books() exist)
without deciding HOW borrowing limits or menus work. Each concrete role
(Student, Teacher, Librarian) is forced to supply its own behavior.

This abstraction exists because "how many books can I borrow" and
"what menu do I see" are genuinely different per role -- there is no
single sensible default, so leaving them abstract prevents a subclass
from being created without deliberately answering those questions.
"""

from abc import ABC, abstractmethod


class User(ABC):
    """Common base for every library member (Student, Teacher, Librarian)."""

    def __init__(self, user_id: str, name: str):
        self._user_id = user_id
        self._name = name
        # Ordered collection of book_ids currently borrowed by this user.
        self._borrowed_books = []

    # ------------------------------------------------------------------
    # Shared, concrete behavior
    # ------------------------------------------------------------------
    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def borrowed_books(self) -> list:
        """Return a copy so external code cannot mutate internal state."""
        return list(self._borrowed_books)

    def has_borrowed(self, book_id: str) -> bool:
        return book_id in self._borrowed_books

    def can_borrow_more(self) -> bool:
        return len(self._borrowed_books) < self.get_max_books()

    def register_borrow(self, book_id: str) -> None:
        """Record that this user now holds a copy of book_id."""
        self._borrowed_books.append(book_id)

    def register_return(self, book_id: str) -> None:
        """Remove book_id from this user's borrowed collection."""
        self._borrowed_books.remove(book_id)

    def borrow(self, library, book_id: str) -> None:
        """
        Convenience wrapper the spec requires on User itself.

        The actual borrowing rules (does the book exist, is a copy
        available, has this user hit their limit) are coordinated by the
        Library service, since that is the object that knows about both
        books and users. User simply delegates and keeps its own
        borrowed-books record in sync via register_borrow().
        """
        library.borrow_book(self, book_id)

    def return_book(self, library, book_id: str) -> None:
        """Convenience wrapper mirroring borrow(); see docstring above."""
        library.return_book(self, book_id)

    # ------------------------------------------------------------------
    # Abstract behavior -- every role MUST define these for itself
    # ------------------------------------------------------------------
    @abstractmethod
    def get_max_books(self) -> int:
        """Return the maximum number of books this role may borrow."""
        raise NotImplementedError

    @abstractmethod
    def show_menu(self) -> str:
        """Return the role-specific menu text to display to the user."""
        raise NotImplementedError

    @abstractmethod
    def get_role(self) -> str:
        """Return a human-readable role name, e.g. 'Student'."""
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"{self.get_role()}({self._user_id!r}, {self._name!r})"
