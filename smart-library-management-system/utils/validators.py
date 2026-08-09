"""
Reusable input-validation helpers.

Centralizing these avoids duplicating try/except blocks throughout the
menu code and guarantees the program never crashes on bad user input.
"""


def get_non_empty_string(prompt: str) -> str:
    """Keep asking until the user enters a non-blank string."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def get_valid_integer(prompt: str) -> int:
    """Keep asking until the user enters a valid integer (any sign)."""
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("Invalid numeric input. Please enter a whole number.")


def get_positive_integer(prompt: str) -> int:
    """Keep asking until the user enters an integer > 0."""
    while True:
        value = get_valid_integer(prompt)
        if value > 0:
            return value
        print("Please enter a positive number greater than zero.")


def get_valid_menu_choice(prompt: str, valid_choices) -> str:
    """
    Keep asking until the user enters one of valid_choices.
    valid_choices is an iterable of strings, e.g. [str(i) for i in range(1, 8)]
    """
    valid_choices = set(valid_choices)
    while True:
        choice = input(prompt).strip()
        if choice in valid_choices:
            return choice
        print("Invalid choice. Please select a valid option.")
