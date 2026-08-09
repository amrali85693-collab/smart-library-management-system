"""Student role. Demonstrates INHERITANCE from User and POLYMORPHISM
via its own show_menu()/get_max_books() implementations."""

from models.user import User

STUDENT_MAX_BOOKS = 3


class Student(User):
    def get_max_books(self) -> int:
        return STUDENT_MAX_BOOKS

    def get_role(self) -> str:
        return "Student"

    def show_menu(self) -> str:
        return (
            "\n----- STUDENT MENU -----\n"
            "1. Display All Books\n"
            "2. Borrow Book\n"
            "3. Return Book\n"
            "4. Display My Borrowed Books\n"
            "5. Display Available Books\n"
            "6. Logout\n"
        )
