import os
import sqlite3
import subprocess
import sys

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_wtf.csrf import CSRFProtect

from forms import ItemForm

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-change-me')
app.config['DATABASE'] = os.environ.get('DATABASE', 'database.db')
csrf = CSRFProtect(app)


def get_db_connection():
    conn = sqlite3.connect(app.config['DATABASE'])
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT
        )
    ''')
    existing = {row['name'] for row in conn.execute('PRAGMA table_info(items)').fetchall()}
    if 'category' not in existing:
        conn.execute('ALTER TABLE items ADD COLUMN category TEXT')
    # SQLite's ALTER TABLE ADD COLUMN rejects non-constant defaults like
    # CURRENT_TIMESTAMP, so add the column bare and backfill existing rows.
    if 'created_at' not in existing:
        conn.execute("ALTER TABLE items ADD COLUMN created_at TIMESTAMP")
        conn.execute("UPDATE items SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")
    if 'updated_at' not in existing:
        conn.execute("ALTER TABLE items ADD COLUMN updated_at TIMESTAMP")
        conn.execute("UPDATE items SET updated_at = CURRENT_TIMESTAMP WHERE updated_at IS NULL")
    conn.commit()
    conn.close()


init_db()


@app.route('/')
def index():
    q = request.args.get('q', '', type=str).strip()
    category = request.args.get('category', '', type=str).strip()

    sql = 'SELECT * FROM items WHERE 1=1'
    params = []
    if q:
        sql += ' AND (name LIKE ? OR description LIKE ?)'
        like = f'%{q}%'
        params.extend([like, like])
    if category:
        sql += ' AND category = ?'
        params.append(category)
    sql += ' ORDER BY id'

    conn = get_db_connection()
    items = conn.execute(sql, params).fetchall()
    categories = [row['category'] for row in conn.execute(
        "SELECT DISTINCT category FROM items WHERE category IS NOT NULL AND category != '' ORDER BY category"
    ).fetchall()]
    conn.close()
    return render_template('index.html', items=items, categories=categories,
                           q=q, selected_category=category)


@app.route('/add', methods=('GET', 'POST'))
def add():
    form = ItemForm()
    if form.validate_on_submit():
        conn = get_db_connection()
        conn.execute(
            'INSERT INTO items (name, description, category, created_at, updated_at) '
            'VALUES (?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)',
            (form.name.data, form.description.data, form.category.data or None),
        )
        conn.commit()
        conn.close()
        flash('Item added successfully.', 'success')
        return redirect(url_for('index'))

    return render_template('add.html', form=form)


@app.route('/edit/<int:id>', methods=('GET', 'POST'))
def edit(id):
    conn = get_db_connection()
    item = conn.execute('SELECT * FROM items WHERE id = ?', (id,)).fetchone()
    if item is None:
        conn.close()
        flash('Item not found.', 'error')
        return redirect(url_for('index'))

    form = ItemForm(data={
        'name': item['name'],
        'description': item['description'],
        'category': item['category'],
    })
    if form.validate_on_submit():
        conn.execute(
            'UPDATE items SET name = ?, description = ?, category = ?, '
            'updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (form.name.data, form.description.data, form.category.data or None, id),
        )
        conn.commit()
        conn.close()
        flash('Item updated successfully.', 'success')
        return redirect(url_for('index'))

    conn.close()
    return render_template('edit.html', form=form, item=item)


@app.route('/delete/<int:id>', methods=('POST',))
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM items WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Item deleted.', 'success')
    return redirect(url_for('index'))


@app.route('/tests', methods=('GET', 'POST'))
def tests():
    result = None
    if request.method == 'POST':
        proc = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', '--tb=short', '--color=no'],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.abspath(__file__)),
            timeout=60,
        )
        result = {
            'returncode': proc.returncode,
            'passed': proc.returncode == 0,
            'output': (proc.stdout or '') + (('\n' + proc.stderr) if proc.stderr else ''),
        }
    return render_template('tests.html', result=result)


if __name__ == '__main__':
    app.run(debug=True)
