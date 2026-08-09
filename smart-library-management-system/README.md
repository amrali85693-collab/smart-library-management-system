# Smart Library Management System

A console-based library management system built in Python to demonstrate
core Object-Oriented Programming principles: **inheritance, abstraction,
encapsulation, and polymorphism**.

## Project Description

The system manages a book catalog and three kinds of library members —
Students, Teachers, and Librarians — each with role-specific permissions
and menus. It supports adding, searching, and displaying books; borrowing
and returning books with enforced per-role limits; and optional CSV
persistence so data survives between runs.

## Features

- Add, remove, and search for books
- Display all books / only available books / only currently-borrowed books
- Borrow and return books with full validation
- Role-based borrowing limits (Student: 3, Teacher: 5)
- Role-specific menus (Student, Teacher, Librarian)
- Continuous menu loop until the user exits
- Robust input validation — the program never crashes on bad input
- Optional CSV persistence (`data/books.csv`)

## Technologies

- Python 3.9+
- Standard library only: `abc`, `csv`, `os`

## OOP Concepts

**Inheritance**
`Student`, `Teacher`, and `Librarian` all inherit from the abstract
`User` base class (`models/user.py`), sharing `borrowed_books` tracking,
`has_borrowed()`, `can_borrow_more()`, and the `borrow()`/`return_book()`
convenience wrappers.

**Abstraction**
`User` is defined with `class User(ABC)` and declares
`get_max_books()`, `show_menu()`, and `get_role()` as `@abstractmethod`.
Python refuses to instantiate `User` directly (verified in testing) —
each subclass is forced to answer "how many books can this role borrow"
and "what does this role's menu look like," because there is no sensible
shared default for either question.

**Encapsulation**
`Book` (`models/book.py`) stores `available_copies` as a private
attribute (`_available_copies`) exposed only through a read-only
`@property`. The only way to change it is by calling `borrow_book()` or
`return_book()`, both of which enforce that copies can never go negative
or exceed the total the library owns. No code anywhere in the project
sets `available_copies` directly.

**Polymorphism**
`Student.show_menu()`, `Teacher.show_menu()`, and `Librarian.show_menu()`
each return different text. `main.py`'s `run_member_menu()` calls
`member.show_menu()` on whatever `User` reference it's holding — it
doesn't know or care whether `member` is a `Student` or `Teacher`; the
correct implementation runs automatically.

## Project Structure

```
smart-library-management-system/
├── main.py                  # entry point; controls the menu flow only
├── models/
│   ├── book.py               # Book — encapsulated catalog item
│   ├── user.py                # User(ABC) — abstract base class
│   ├── student.py              # Student(User) — max 3 books
│   ├── teacher.py              # Teacher(User) — max 5 books
│   └── librarian.py            # Librarian(User) — catalog management
├── services/
│   └── library.py             # Library — coordinates books & users
├── utils/
│   └── validators.py          # reusable input validation
├── data/
│   └── books.csv               # created/updated at runtime
├── screenshots/
├── README.md
├── requirements.txt
└── .gitignore
```

**Why this structure:** `Book` only manages its own state, `User` and its
subclasses only manage identity/role rules, and `Library` is the single
place that coordinates the two and guarantees they stay in sync. This
keeps `main.py` a thin controller instead of a monolith, which is easier
to test, explain in a viva, and extend.

**Data structures:** `Library.books` and `Library.users` are both plain
`dict`s keyed by ID (`book_id -> Book`, `user_id -> User`), giving O(1)
lookup for the two most common operations (find a book, find a user) —
the right tradeoff for an educational project where clarity matters more
than more advanced structures. Each `User` tracks its own borrowed books
as a `list` of book IDs, since order and duplicates aren't meaningful and
membership checks are cheap at this scale.

## Requirements

- Python 3.9 or later
- No third-party packages (see `requirements.txt`)

## Installation

```bash
git clone https://github.com/<your-username>/smart-library-management-system.git
cd smart-library-management-system
```

No `pip install` step is required.

## How to Run

```bash
python3 main.py
```

On first run (no `data/books.csv` yet) the system seeds a small starter
catalog and four demo users so you can explore immediately:

```
Demo logins -> Student: S1/S2 | Teacher: T1 | Librarian: L1
```

## How the System Works

1. The main menu lets you log in as a Student, Teacher, or Librarian
   (by ID), or view books without logging in.
2. Logging in shows a role-specific menu (via polymorphic `show_menu()`).
3. Every borrow/return goes through `Library.borrow_book()` /
   `Library.return_book()`, which validates the book exists, checks the
   user's limit, checks availability, and only then updates both the
   book's copy count and the user's borrowed-books list together — never
   a partial update.
4. Choosing "Exit" from the main menu saves the current catalog to
   `data/books.csv`.

## User Roles

| Role      | Max Books | Capabilities                                   |
|-----------|-----------|-------------------------------------------------|
| Student   | 3         | Browse, borrow, return, view own borrowed books |
| Teacher   | 5         | Browse, borrow, return, view own borrowed books |
| Librarian | —         | Add, remove, search, and view all/available/borrowed books |

## Borrowing Rules

- A book can only be borrowed if `available_copies > 0`.
- A Student cannot hold more than 3 books at once; a Teacher, 5.
- Returning a book you never borrowed is rejected.
- A book cannot be removed from the catalog while any copy is on loan.
- Every borrow/return either fully succeeds or makes no change at all —
  there is no partially-applied state.

## Exception Handling

The system defines specific exception types in `services/library.py`
(`DuplicateBookError`, `BookNotFoundError`, `BorrowLimitReachedError`,
`BookUnavailableError`, `NotBorrowedError`) so `main.py` can catch a
single common base (`LibraryError`) and print a clean message —
no Python traceback is ever shown to the user. Numeric and menu input is
validated in `utils/validators.py`, which loops until valid input is
given instead of crashing on `ValueError`.

## CSV Persistence

Books are saved to `data/books.csv` when you exit the program and are
reloaded automatically the next time you run it, preserving both the
catalog and the current available-copy counts. If the CSV is missing,
unreadable, or contains corrupted rows, the system skips the bad data
and continues rather than crashing.

## Testing

The following were verified during development (see the test transcripts
used while building this project):

- **Book:** add, duplicate ID rejected, borrow available/unavailable,
  return, copies never go negative.
- **Student:** borrow 1/2/3 books succeed; 4th is rejected with a clear
  message and the program keeps running.
- **Teacher:** borrow up to 5 succeed; 6th is rejected.
- **Return:** returning a borrowed book succeeds; returning a
  never-borrowed or invalid book is rejected safely.
- **Input:** letters instead of numbers, negative numbers, empty
  strings, out-of-range menu choices, and duplicate IDs are all handled
  without a crash.
- **System:** full run — start, add a book, borrow, return, display,
  exit, restart, and confirm the CSV data was restored correctly.

## Screenshots

_Add screenshots to the `screenshots/` folder showing: the main menu,
adding a book, displaying books, a successful borrow, a borrowing-limit
error, a return, invalid-input handling, and librarian operations._
