import sqlite3

# Create a sample SQLite database
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Create a table
cursor.execute('''
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    year INTEGER,
    genre TEXT
)
''')

# Insert sample data
books = [
    (1, 'To Kill a Mockingbird', 'Harper Lee', 1960, 'Fiction'),
    (2, '1984', 'George Orwell', 1949, 'Dystopian'),
    (3, 'The Great Gatsby', 'F. Scott Fitzgerald', 1925, 'Fiction'),
    (4, 'Pride and Prejudice', 'Jane Austen', 1813, 'Romance'),
    (5, 'The Catcher in the Rye', 'J.D. Salinger', 1951, 'Fiction'),
    (6, 'Harry Potter and the Philosopher\'s Stone', 'J.K. Rowling', 1997, 'Fantasy'),
    (7, 'The Lord of the Rings', 'J.R.R. Tolkien', 1954, 'Fantasy'),
    (8, 'The Hobbit', 'J.R.R. Tolkien', 1937, 'Fantasy'),
    (9, 'Brave New World', 'Aldous Huxley', 1932, 'Dystopian'),
    (10, 'The Alchemist', 'Paulo Coelho', 1988, 'Fiction')
]

cursor.executemany('INSERT OR IGNORE INTO books VALUES (?, ?, ?, ?, ?)', books)

conn.commit()
conn.close()

print("Sample database created successfully!")