# This is auto generated code for launching the Flask app. It ensures the database is set up and the OpenAI API key is configured before starting the server.
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / 'database.db'

# Ensure the working directory is the project root so relative paths resolve consistently
os.chdir(BASE_DIR)

from app import app


def ensure_database():
    if not DB_FILE.exists():
        print('database.db not found. Creating sample SQLite database...')
        subprocess.run([sys.executable, str(BASE_DIR / 'create_db.py')], check=True)
        print('Sample database created...')
    else:
        print('database.db already exists...')


def validate_openai_key():
    # Load .env if it exists
    dotenv_path = BASE_DIR / '.env'
    if dotenv_path.exists():
        with dotenv_path.open('r', encoding='utf-8') as f:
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
                    print(f"Loaded {key} from .env")

    if not os.getenv('OPENAI_API_KEY'):
        print('WARNING: OPENAI_API_KEY is not set. Natural language SQL conversion will not work.')
        print('Set OPENAI_API_KEY and restart the launcher.')
    else:
        print('OpenAI API key is configured.')


if __name__ == '__main__':
    ensure_database()
    validate_openai_key()
    print('Starting Flask app on http://127.0.0.1:5000')
    webbrowser.open('http://127.0.0.1:5000')
    # Disable reloader to avoid environment issues
    app.run(debug=True, use_reloader=False, host='127.0.0.1', port=5000)
