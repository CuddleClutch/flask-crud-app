import os
import sqlite3

from flask import Flask, flash, redirect, render_template, url_for
from flask_wtf.csrf import CSRFProtect

from forms import ItemForm

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-change-me')
csrf = CSRFProtect(app)


def get_db_connection():
    conn = sqlite3.connect('database.db')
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
    conn.commit()
    conn.close()


init_db()


@app.route('/')
def index():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM items').fetchall()
    conn.close()
    return render_template('index.html', items=items)


@app.route('/add', methods=('GET', 'POST'))
def add():
    form = ItemForm()
    if form.validate_on_submit():
        conn = get_db_connection()
        conn.execute('INSERT INTO items (name, description) VALUES (?, ?)',
                     (form.name.data, form.description.data))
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

    form = ItemForm(data={'name': item['name'], 'description': item['description']})
    if form.validate_on_submit():
        conn.execute('UPDATE items SET name = ?, description = ? WHERE id = ?',
                     (form.name.data, form.description.data, id))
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


if __name__ == '__main__':
    app.run(debug=True)
