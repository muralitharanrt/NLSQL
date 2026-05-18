from flask import Flask, request, render_template
import sqlite3
import os
from pathlib import Path
from openai import OpenAI

app = Flask(__name__)


def load_dotenv(dotenv_path='.env'):
    path = Path(__file__).resolve().parent / dotenv_path
    if not path.exists():
        return
    with path.open('r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if '=' not in line:
                continue
            key, value = line.split('=', 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value

load_dotenv()


def get_openai_client():
    # Ensure dotenv is loaded every time (important for Flask reloader)
    load_dotenv()
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        return None
    return OpenAI(api_key=api_key)

def nl_to_sql(nl_query):
    # Load API key directly from .env file
    dotenv_path = Path(__file__).resolve().parent / '.env'
    api_key = None
    if dotenv_path.exists():
        with dotenv_path.open('r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line.startswith('OPENAI_API_KEY='):
                    api_key = line.split('=', 1)[1].strip().strip('"').strip("'")
                    break
    
    if not api_key:
        return {'error': 'OpenAI API key not configured. Please set OPENAI_API_KEY in .env file.'}
    
    try:
        client = OpenAI(api_key=api_key)
        prompt = f"""
You are an expert SQL query generator. Convert the following natural language query into a valid SQLite SQL query.

The database has a table called 'books' with the following schema:
- id: INTEGER PRIMARY KEY
- title: TEXT
- author: TEXT
- year: INTEGER
- genre: TEXT

Natural language query: {nl_query}

Return only the SQL query, nothing else. Make sure it's a valid SELECT query if appropriate.
"""
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}]
        )
        sql = response.choices[0].message.content.strip()
        return {'sql': sql}
    except Exception as e:
        return {'error': f'Error generating SQL: {str(e)}'}

def execute_query(query):
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute(query)
        if query.strip().upper().startswith('SELECT'):
            columns = [desc[0] for desc in cursor.description]
            results = cursor.fetchall()
            conn.close()
            return {'type': 'select', 'columns': columns, 'rows': results}
        else:
            conn.commit()
            conn.close()
            return {'type': 'other', 'message': f'Query executed successfully. Rows affected: {cursor.rowcount}'}
    except Exception as e:
        return {'type': 'error', 'message': str(e)}

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    generated_sql = None
    if request.method == 'POST':
        if 'nl_query' in request.form and request.form['nl_query'].strip():
            nl = request.form['nl_query']
            generated = nl_to_sql(nl)
            if not isinstance(generated, dict) or 'sql' not in generated:
                error_message = generated.get('error') if isinstance(generated, dict) else 'Unexpected error generating SQL.'
                result = {'type': 'error', 'message': error_message}
                generated_sql = None
            else:
                generated_sql = generated['sql']
                result = execute_query(generated_sql)
        elif 'query' in request.form and request.form['query'].strip():
            query = request.form['query']
            result = execute_query(query)
    return render_template('index.html', result=result, generated_sql=generated_sql)

if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)