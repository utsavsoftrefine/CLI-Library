import os
import json
import sys

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

books = {}
authors = set()
book_id = 10005
borrow_books = []


DATA_FILE = "library_data.json"


def save_data():
    """Save library data to JSON file in a JSON-friendly format."""
    data_to_save = {
        "books": books,
        "authors": list(authors),
        "book_id": book_id,
        "borrow_books": [list(item) for item in borrow_books]
    }
    with open(DATA_FILE, "w") as f:
        json.dump(data_to_save, f, indent=4)
    print_success("📁 Data saved successfully.")


def load_data():
    global books, authors, book_id, borrow_books
    if not os.path.exists(DATA_FILE):
        print_warning("No saved data found. Starting fresh.")
        return

    try:
        with open(DATA_FILE, "r") as f:
            data_loaded = json.load(f)
    except json.JSONDecodeError:
        print_error("Error reading data file. Starting with empty database.")
        return

    # Convert keys to int
    books = {int(k): v for k, v in data_loaded.get("books", {}).items()}
    authors = set(data_loaded.get("authors", []))
    book_id = data_loaded.get("book_id", 10000)
    borrow_books = [(int(item[0]), item[1])
                    for item in data_loaded.get("borrow_books", [])]
    print_success("📁 Data loaded successfully.")


def print_header(title):
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)


def print_success(message):
    print(f"{GREEN}{message}{RESET}")


def print_error(message):
    print(f"{RED}{message}{RESET}")


def print_warning(message):
    print(f"{YELLOW}{message}{RESET}")


def print_table(data, headers):
    row_format = "{:<8} {:<20} {:<50} {:<8}"
    print(CYAN + row_format.format(*headers) + RESET)
    print("-" * 100)
    for row in data:
        print(row_format.format(*row))
    print()


def confirm_action(prompt):
    return input(f"{YELLOW}{prompt} (y/n): {RESET}").lower() == "y"


def add_book():
    global book_id
    print_header("➕ Add Book")

    author_name = input("Enter author name: ").lower().strip()
    book_name = input("Enter book name: ").lower().strip()

    try:
        book_quantity = int(input("Enter book quantity: "))
        if book_quantity < 0:
            print_error("Quantity cannot be negative.")
            return
    except ValueError:
        print_error("Invalid quantity. Must be a number.")
        return

    for book in books.values():
        if book["book_name"] == book_name:
            print_error(f"This book already exists in the database with author name {book["author_name"]}")
            return

    books[book_id] = {
        "author_name": author_name,
        "book_name": book_name,
        "book_quantity": book_quantity
    }
    authors.add(author_name)
    print_success(f"Book added with ID {book_id}.")
    book_id += 1
    save_data()


def view_books():
    print_header("📚 View Books")
    print("Sort by: 0 = None, 1 = Author, 2 = Book , 3 = Quatity")
    try:
        sort_choice = int(input("Enter your choice: "))
    except ValueError:
        print_error("Invalid input. Showing unsorted list.")
        sort_choice = 0

    book_items = list(books.items())
    print(book_items)
    if sort_choice == 1:
        book_items.sort(key=lambda x: x[1]["author_name"]) #
    elif sort_choice == 2:
        book_items.sort(key=lambda x: x[1]["book_name"])
    elif sort_choice == 3:
        book_items.sort(key=lambda x: x[1]["book_quantity"])

    if not book_items:
        print_warning("No books available.")
        return

    table_data = [
        (id, b["author_name"].title(),
         b["book_name"].title(), b["book_quantity"])
        for id, b in book_items
    ]
    print_table(table_data, ["ID", "Author", "Book", "Qty"])


def borrow_book():
    print_header("📖 Borrow Book")
    book_name = input("Enter book name: ").lower().strip()

    for id, book in books.items():
        if book["book_name"] == book_name:
            if book["book_quantity"] > 0:
                if confirm_action(f"Borrow '{book_name.title()}' by {book['author_name'].title()}?"):
                    book["book_quantity"] -= 1
                    borrow_books.append((id, dict(book)))
                    save_data()
                    print_success("Book borrowed successfully!")
                return
            else:
                print_error("This book is out of stock.")
                return
        
    print_error("No book found with that name.")


def return_book():
    print_header("↩ Return Book")
    book_name = input("Enter book name: ").lower().strip()

    for entry in borrow_books:
        id, borrowed_book = entry
        if borrowed_book["book_name"] == book_name:
            if confirm_action(f"Return '{book_name.title()}'?"):
                books[id]["book_quantity"] += 1
                borrow_books.remove(entry)
                save_data()
                print_success("Book returned successfully!")
            return
    print_error("You did not borrow this book.")


def search_book():
    print_header("🔍 Search Books")
    query = input("Enter search term (title or author): ").lower().strip()

    results = [
        (id, b["author_name"].title(),
         b["book_name"].title(), b["book_quantity"])
        for id, b in books.items()
        if query in b["book_name"] or query in b["author_name"]
    ]

    if results:
        print_table(results, ["ID", "Author", "Book", "Qty"])
    else:
        print_error("No books match your search.")


def view_authors():
    print_header("👩‍💻 Authors")
    if not authors:
        print_warning("No authors in database.")
        return
    for author in sorted(authors):
        print(f"- {author.title()}")


def view_borrowed_queue():
    print_header("📦 Borrowed Books")
    if not borrow_books:
        print_warning("No books have been borrowed.")
        return

    table_data = [
        (id, b["author_name"].title(),
         b["book_name"].title(), b["book_quantity"])
        for id, b in borrow_books
    ]
    print_table(table_data, ["ID", "Author", "Book", "Qty"])

# === Main Menu ===


print_header("📚 Welcome to SoftRefine Library")
load_data()


while True:
    print("""
1. Add Book
2. View Books
3. Borrow Book
4. Return Book
5. Search Books
6. View Authors
7. View Borrow Queue
8. Exit
""")
    try:
        choice = int(input("Enter your choice: "))
    except ValueError:
        print_error("Invalid input. Enter a number between 1 and 8.")
        continue

    if choice == 1:
        add_book()
    elif choice == 2:
        view_books()
    elif choice == 3:
        borrow_book()
    elif choice == 4:
        return_book()
    elif choice == 5:
        search_book()
    elif choice == 6:
        view_authors()
    elif choice == 7:
        view_borrowed_queue()
    elif choice == 8:
        print_success("Thank you for using SoftRefine Library. Goodbye!")
        save_data()
        sys.exit()
    else:
        print_error("Invalid choice. Enter between 1 and 8.")
