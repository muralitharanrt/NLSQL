from pathlib import Path

from flask import Flask, request, render_template

from agents.graph import LangGraphAgent

app = Flask(__name__, template_folder='templates')

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / 'database.db'
agent = LangGraphAgent(db_path=str(DB_PATH))


@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    generated_sql = None
    workflow = None

    if request.method == 'POST':
        if 'nl_query' in request.form and request.form['nl_query'].strip():
            nl_query = request.form['nl_query'].strip()
            workflow_result = agent.process_nl_query(nl_query)
            workflow = {
                'steps': workflow_result.get('steps', []),
                'generated_sql': workflow_result.get('generated_sql'),
            }

            if 'error' in workflow_result:
                result = {'type': 'error', 'message': workflow_result['error']}
            else:
                generated_sql = workflow_result.get('generated_sql')
                result = workflow_result.get('execution')
        elif 'query' in request.form and request.form['query'].strip():
            query = request.form['query'].strip()
            result = agent.execute_sql(query)

    return render_template('index.html', result=result, generated_sql=generated_sql, workflow=workflow)


if __name__ == '__main__':
    app.run(debug=True, use_reloader=False, host='127.0.0.1', port=5000)
