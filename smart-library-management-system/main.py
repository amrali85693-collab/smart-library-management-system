"""
Smart Library Management System
Entry point.

main.py stays thin on purpose: it wires up the Library service, seeds
some demo users, and drives the top-level menu loop. All business rules
live in services/library.py and the model classes.
"""

from models.student import Student
from models.teacher import Teacher
from models.librarian import Librarian
from services.library import (
    Library,
    LibraryError,
)
from utils.validators import (
    get_non_empty_string,
    get_positive_integer,
    get_valid_menu_choice,
)

CSV_PATH = "data/books.csv"


# ----------------------------------------------------------------------
# Bootstrap: seed a few demo users so the app is usable immediately.
# In a real system this would come from a login / registration flow.
# ----------------------------------------------------------------------
def seed_demo_users(library: Library) -> None:
    demo_users = [
        Student("S1", "Alice"),
        Student("S2", "Bilal"),
        Teacher("T1", "Dr. Youssef"),
        Librarian("L1", "Mona"),
    ]
    for user in demo_users:
        library.register_user(user)


# ----------------------------------------------------------------------
# Shared display helpers
# ----------------------------------------------------------------------
def print_books(books, empty_message="No books to display.") -> None:
    if not books:
        print(empty_message)
        return
    print("-" * 70)
    for book in books:
        print(book.display_info())
    print("-" * 70)


# ----------------------------------------------------------------------
# Librarian menu
# ----------------------------------------------------------------------
def run_librarian_menu(library: Library, librarian: Librarian) -> None:
    while True:
        print(librarian.show_menu())
        choice = get_valid_menu_choice(
            "Enter your choice: ", [str(i) for i in range(1, 8)]
        )

        if choice == "1":  # Add Book
            print("\n-- Add Book --")
            book_id = get_non_empty_string("Book ID: ")
            title = get_non_empty_string("Title: ")
            author = get_non_empty_string("Author: ")
            category = get_non_empty_string("Category: ")
            copies = get_positive_integer("Number of copies: ")
            try:
                library.add_book(book_id, title, author, category, copies)
                print(f"\u2713 Book added successfully.")
            except LibraryError as e:
                print(f"\u2717 {e}")

        elif choice == "2":  # Remove Book
            print("\n-- Remove Book --")
            book_id = get_non_empty_string("Book ID to remove: ")
            try:
                library.remove_book(book_id)
                print("\u2713 Book removed successfully.")
            except LibraryError as e:
                print(f"\u2717 {e}")

        elif choice == "3":  # Search Book
            print("\n-- Search Book --")
            keyword = get_non_empty_string(
                "Enter search keyword (ID / title / author / category): "
            )
            results = library.search_books(keyword)
            print_books(results, empty_message="No matching books found.")

        elif choice == "4":  # View All Books
            print("\n-- All Books --")
            print_books(library.get_all_books())

        elif choice == "5":  # Available Books
            print("\n-- Available Books --")
            print_books(library.get_available_books(), "No books currently available.")

        elif choice == "6":  # Borrowed Books
            print("\n-- Borrowed Books --")
            print_books(library.get_borrowed_books(), "No books are currently borrowed.")

        elif choice == "7":  # Logout
            print("Logging out of Librarian menu...")
            break


# ----------------------------------------------------------------------
# Student / Teacher menu (shared logic -- polymorphism handles the rest)
# ----------------------------------------------------------------------
def run_member_menu(library: Library, member) -> None:
    while True:
        print(member.show_menu())
        choice = get_valid_menu_choice(
            "Enter your choice: ", [str(i) for i in range(1, 7)]
        )

        if choice == "1":  # Display All Books
            print("\n-- All Books --")
            print_books(library.get_all_books())

        elif choice == "2":  # Borrow Book
            print("\n-- Borrow Book --")
            book_id = get_non_empty_string("Book ID to borrow: ")
            try:
                book = library.borrow_book(member, book_id)
                print(f"\u2713 '{book.title}' borrowed successfully.")
            except LibraryError as e:
                print(f"\u2717 {e}")

        elif choice == "3":  # Return Book
            print("\n-- Return Book --")
            book_id = get_non_empty_string("Book ID to return: ")
            try:
                book = library.return_book(member, book_id)
                print(f"\u2713 '{book.title}' returned successfully.")
            except LibraryError as e:
                print(f"\u2717 {e}")

        elif choice == "4":  # My Borrowed Books
            print("\n-- My Borrowed Books --")
            my_books = [library.books[bid] for bid in member.borrowed_books
                        if bid in library.books]
            print_books(my_books, "You have not borrowed any books.")

        elif choice == "5":  # Available Books
            print("\n-- Available Books --")
            print_books(library.get_available_books(), "No books currently available.")

        elif choice == "6":  # Logout
            print("Logging out...")
            break


# ----------------------------------------------------------------------
# Top-level application menu
# ----------------------------------------------------------------------
MAIN_MENU_TEXT = """
========================================
       SMART LIBRARY MANAGEMENT
========================================
1. Login as Student
2. Login as Teacher
3. Login as Librarian
4. Display All Books
5. Display Available Books
6. Display Borrowed Books
7. Exit
"""


def main() -> None:
    library = Library(CSV_PATH)
    library.load_from_csv()
    if not library.books:
        # No CSV data yet -- seed a small starter catalog so the app is
        # demonstrable immediately.
        library.add_book("B1", "Clean Code", "Robert C. Martin", "Software", 2)
        library.add_book("B2", "The Pragmatic Programmer", "Andrew Hunt", "Software", 1)
        library.add_book("B3", "1984", "George Orwell", "Fiction", 3)

    seed_demo_users(library)

    print("Welcome to the Smart Library Management System!")
    print("Demo logins -> Student: S1/S2 | Teacher: T1 | Librarian: L1")

    while True:
        print(MAIN_MENU_TEXT)
        choice = get_valid_menu_choice(
            "Enter your choice: ", [str(i) for i in range(1, 8)]
        )

        if choice == "1":
            user_id = get_non_empty_string("Enter Student ID: ")
            user = library.get_user(user_id)
            if isinstance(user, Student):
                run_member_menu(library, user)
            else:
                print("\u2717 Student not found.")

        elif choice == "2":
            user_id = get_non_empty_string("Enter Teacher ID: ")
            user = library.get_user(user_id)
            if isinstance(user, Teacher):
                run_member_menu(library, user)
            else:
                print("\u2717 Teacher not found.")

        elif choice == "3":
            user_id = get_non_empty_string("Enter Librarian ID: ")
            user = library.get_user(user_id)
            if isinstance(user, Librarian):
                run_librarian_menu(library, user)
            else:
                print("\u2717 Librarian not found.")

        elif choice == "4":
            print("\n-- All Books --")
            print_books(library.get_all_books())

        elif choice == "5":
            print("\n-- Available Books --")
            print_books(library.get_available_books(), "No books currently available.")

        elif choice == "6":
            print("\n-- Borrowed Books --")
            print_books(library.get_borrowed_books(), "No books are currently borrowed.")

        elif choice == "7":
            library.save_to_csv()
            print("Data saved. Goodbye!")
            break


if __name__ == "__main__":
    main()
