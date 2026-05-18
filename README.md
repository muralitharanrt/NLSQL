# SQL Query Web App with NL to SQL

A simple web application built with Flask that allows you to execute SQL queries on a sample SQLite database and view the results in a formatted table. Now includes natural language to SQL conversion using OpenAI's GPT model.

## Features

- Execute SQL queries directly (SELECT, INSERT, UPDATE, DELETE, etc.)
- Convert natural language queries to SQL using AI
- Display SELECT query results in a formatted HTML table
- Show execution status for other query types
- Sample database with a 'books' table

## Setup

1. Ensure you have Python installed.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Set up OpenAI API key:
   - Get an API key from [OpenAI](https://platform.openai.com/api-keys)
   - Either set the environment variable in your shell:
     `OPENAI_API_KEY=your_api_key_here`
   - Or create a `.env` file in the project root with:
     `OPENAI_API_KEY=your_api_key_here`
4. Run the database creation script:
   ```
   python create_db.py
   ```
4. Run the application using the launcher:
   ```
   python launcher.py
   ```
6. Open your browser and go to `http://localhost:5000`

## Sample Queries

### Direct SQL
- `SELECT * FROM books;`
- `SELECT title, author FROM books WHERE year > 1950;`
- `INSERT INTO books (title, author, year, genre) VALUES ('New Book', 'Author Name', 2023, 'Fiction');`
- `UPDATE books SET year = 2024 WHERE id = 1;`
- `DELETE FROM books WHERE id = 10;`

### Natural Language
- "Show me all books"
- "What fantasy books do we have?"
- "List books published after 1950"
- "Who wrote 1984?"
- "How many books are there in each genre?"

## Database Schema

The 'books' table has the following columns:
- id (INTEGER PRIMARY KEY)
- title (TEXT)
- author (TEXT)
- year (INTEGER)
- genre (TEXT)

## Security Note

This application executes raw SQL queries directly. In a production environment, proper input validation and sanitization should be implemented to prevent SQL injection attacks. The AI-generated SQL should also be validated before execution.