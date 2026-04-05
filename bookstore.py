import sqlite3
from tabulate import tabulate
import hashlib

# Database connection
conn = sqlite3.connect('bookstore.db')
cursor = conn.cursor()

# Function to hash passwords
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Function to register a new user
def register_user(username, password):
    password_hash = hash_password(password)
    try:
        cursor.execute('''
        INSERT INTO users (username, password_hash)
        VALUES (?, ?)
        ''', (username, password_hash))
        conn.commit()
        print("User registered successfully!")
    except sqlite3.IntegrityError:
        print("Username already exists!")

# Function to authenticate a user
def authenticate_user(username, password):
    cursor.execute('''
    SELECT password_hash FROM users WHERE username = ?
    ''', (username,))
    user = cursor.fetchone()
    if user and user[0] == hash_password(password):
        return True
    else:
        return False

# Function to add a new book
def add_book(title, author, isbn, price, quantity, category_id):
    try:
        # Convert price to float
        price = float(price)
    except ValueError:
        print(f"Invalid price: {price}. Price must be a number.")
        return

    try:
        # Convert quantity to integer
        quantity = int(quantity)
    except ValueError:
        print(f"Invalid quantity: {quantity}. Quantity must be an integer.")
        return

    # Check if the ISBN already exists
    cursor.execute('SELECT id FROM books WHERE isbn = ?', (isbn,))
    existing_book = cursor.fetchone()
    if existing_book:
        print(f"Book with ISBN {isbn} already exists. Skipping...")
        return

    # Insert the new book
    cursor.execute('''
    INSERT INTO books (title, author, isbn, price, quantity, category_id)
    VALUES (?, ?, ?, ?, ?, ?)
    ''', (title, author, isbn, price, quantity, category_id))
    conn.commit()
    print("Book added successfully!")

# Function to add multiple books from a list
def add_books_from_list(books):
    for book in books:
        add_book(book["title"], book["author"], book["isbn"], book["price"], book["quantity"], book["category_id"])
    print(f"{len(books)} books added successfully!")

# Function to view all books
def view_books():
    cursor.execute('''
    SELECT books.id, books.title, books.author, books.isbn, books.price, books.quantity, categories.name
    FROM books
    LEFT JOIN categories ON books.category_id = categories.id
    ''')
    books = cursor.fetchall()
    print(tabulate(books, headers=["ID", "Title", "Author", "ISBN", "Price", "Quantity", "Category"], tablefmt="pretty"))

# Function to update a book
def update_book(book_id, title=None, author=None, isbn=None, price=None, quantity=None, category_id=None):
    if title:
        cursor.execute('UPDATE books SET title = ? WHERE id = ?', (title, book_id))
    if author:
        cursor.execute('UPDATE books SET author = ? WHERE id = ?', (author, book_id))
    if isbn:
        cursor.execute('UPDATE books SET isbn = ? WHERE id = ?', (isbn, book_id))
    if price:
        try:
            price = float(price)
            cursor.execute('UPDATE books SET price = ? WHERE id = ?', (price, book_id))
        except ValueError:
            print(f"Invalid price: {price}. Price must be a number.")
            return
    if quantity:
        try:
            quantity = int(quantity)
            cursor.execute('UPDATE books SET quantity = ? WHERE id = ?', (quantity, book_id))
        except ValueError:
            print(f"Invalid quantity: {quantity}. Quantity must be an integer.")
            return
    if category_id:
        try:
            category_id = int(category_id)
            cursor.execute('UPDATE books SET category_id = ? WHERE id = ?', (category_id, book_id))
        except ValueError:
            print(f"Invalid category ID: {category_id}. Category ID must be an integer.")
            return
    conn.commit()
    print("Book updated successfully!")

# Function to delete a book
def delete_book(book_id):
    cursor.execute('DELETE FROM books WHERE id = ?', (book_id,))
    conn.commit()
    print("Book deleted successfully!")

# Function to process a sale
def process_sale(book_id, quantity_sold):
    cursor.execute('SELECT price, quantity FROM books WHERE id = ?', (book_id,))
    book_data = cursor.fetchone()
    if book_data:
        price, current_quantity = book_data
        if current_quantity >= quantity_sold:
            total_price = price * quantity_sold
            cursor.execute('UPDATE books SET quantity = quantity - ? WHERE id = ?', (quantity_sold, book_id))
            cursor.execute('INSERT INTO sales (book_id, quantity_sold, total_price) VALUES (?, ?, ?)', (book_id, quantity_sold, total_price))
            conn.commit()
            print("Sale processed successfully!")
        else:
            print("Insufficient stock!")
    else:
        print("Book not found!")

# Function to view sales report
def view_sales():
    cursor.execute('''
    SELECT sales.id, books.title, sales.quantity_sold, sales.total_price, sales.sale_date
    FROM sales
    JOIN books ON sales.book_id = books.id
    ''')
    sales = cursor.fetchall()
    print(tabulate(sales, headers=["Sale ID", "Title", "Quantity Sold", "Total Price", "Sale Date"], tablefmt="pretty"))

# Function to add a new category
def add_category(name):
    try:
        cursor.execute('''
        INSERT INTO categories (name)
        VALUES (?)
        ''', (name,))
        conn.commit()
        print("Category added successfully!")
    except sqlite3.IntegrityError:
        print(f"Category '{name}' already exists!")

# Function to view all categories
def view_categories():
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    print(tabulate(categories, headers=["ID", "Name"], tablefmt="pretty"))

# Function to delete a category
def delete_category(category_id):
    cursor.execute('DELETE FROM categories WHERE id = ?', (category_id,))
    conn.commit()
    print("Category deleted successfully!")

# Management menu (after login)
def show_management_menu():
    while True:
        print("\n--- Management Menu ---")
        print("1. Add Book")
        print("2. View Books")
        print("3. Update Book")
        print("4. Delete Book")
        print("5. Process Sale")
        print("6. View Sales Report")
        print("7. Add Category")
        print("8. View Categories")
        print("9. Delete Category")
        print("10. Logout")
        choice = input("Enter your choice: ")

        if choice == '1':
            title = input("Enter book title: ")
            author = input("Enter book author: ")
            isbn = input("Enter book ISBN: ")
            price = input("Enter book price: ")
            quantity = input("Enter book quantity: ")
            category_id = input("Enter category ID: ")
            add_book(title, author, isbn, price, quantity, category_id)
        elif choice == '2':
            view_books()
        elif choice == '3':
            book_id = int(input("Enter book ID to update: "))
            title = input("Enter new title (leave blank to skip): ")
            author = input("Enter new author (leave blank to skip): ")
            isbn = input("Enter new ISBN (leave blank to skip): ")
            price = input("Enter new price (leave blank to skip): ")
            quantity = input("Enter new quantity (leave blank to skip): ")
            category_id = input("Enter new category ID (leave blank to skip): ")
            update_book(book_id, title or None, author or None, isbn or None, price or None, quantity or None, category_id or None)
        elif choice == '4':
            book_id = int(input("Enter book ID to delete: "))
            delete_book(book_id)
        elif choice == '5':
            book_id = int(input("Enter book ID to sell: "))
            quantity_sold = int(input("Enter quantity sold: "))
            process_sale(book_id, quantity_sold)
        elif choice == '6':
            view_sales()
        elif choice == '7':
            name = input("Enter category name: ")
            add_category(name)
        elif choice == '8':
            view_categories()
        elif choice == '9':
            category_id = int(input("Enter category ID to delete: "))
            delete_category(category_id)
        elif choice == '10':
            print("Logging out...")
            break
        else:
            print("Invalid choice. Please try again.")

# Main menu with login
def main_menu():
    while True:
        print("\n--- Bookstore Management System ---")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        choice = input("Enter your choice: ")

        if choice == '1':
            username = input("Enter username: ")
            password = input("Enter password: ")
            if authenticate_user(username, password):
                print("Login successful!")
                show_management_menu()
            else:
                print("Invalid username or password!")
        elif choice == '2':
            username = input("Enter a new username: ")
            password = input("Enter a new password: ")
            register_user(username, password)
        elif choice == '3':
            exit()
        else:
            print("Invalid choice. Please try again.")

# List of books to add programmatically
books = [
    {"title": "Python for Beginners", "author": "John Doe", "isbn": "978-3-16-148410-0", "price": 29.99, "quantity": 10, "category_id": 1},
    {"title": "Advanced Python", "author": "Jane Smith", "isbn": "978-1-23-456789-0", "price": 49.99, "quantity": 5, "category_id": 1},
    {"title": "Data Science with Python", "author": "Alice Johnson", "isbn": "978-0-98-765432-1", "price": 39.99, "quantity": 8, "category_id": 2}
]

# Add books to the database
add_books_from_list(books)

if __name__ == "__main__":
    main_menu()