"""Teacher role. Demonstrates INHERITANCE from User and POLYMORPHISM
via its own show_menu()/get_max_books() implementations."""

from models.user import User

TEACHER_MAX_BOOKS = 5


class Teacher(User):
    def get_max_books(self) -> int:
        return TEACHER_MAX_BOOKS

    def get_role(self) -> str:
        return "Teacher"

    def show_menu(self) -> str:
        return (
            "\n----- TEACHER MENU -----\n"
            "1. Display All Books\n"
            "2. Borrow Book\n"
            "3. Return Book\n"
            "4. Display My Borrowed Books\n"
            "5. Display Available Books\n"
            "6. Logout\n"
        )
