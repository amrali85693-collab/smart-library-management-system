"""Librarian role. Demonstrates INHERITANCE from User and POLYMORPHISM
via its own show_menu() implementation.

A Librarian manages the catalog (add/remove/search/view) rather than
borrowing books, so get_max_books() returns 0 -- Librarian intentionally
does not participate in the borrowing workflow.
"""

from models.user import User


class Librarian(User):
    def get_max_books(self) -> int:
        return 0

    def get_role(self) -> str:
        return "Librarian"

    def show_menu(self) -> str:
        return (
            "\n----- LIBRARIAN MENU -----\n"
            "1. Add Book\n"
            "2. Remove Book\n"
            "3. Search Book\n"
            "4. View All Books\n"
            "5. Display Available Books\n"
            "6. Display Borrowed Books\n"
            "7. Logout\n"
        )
