from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
import MySQLdb.cursors
import re

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a strong secret key

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'          # Change to your MySQL username
app.config['MYSQL_PASSWORD'] = 'Subhashklvs@123'          # Change to your MySQL password
app.config['MYSQL_DB'] = 'notes_db'

mysql = MySQL(app)


# ─────────────────────────────────────────────
# HOME
# ─────────────────────────────────────────────
@app.route('/')
def home():
    if 'loggedin' in session:
        return redirect(url_for('viewall'))
    return redirect(url_for('login'))


# ─────────────────────────────────────────────
# REGISTER
# ─────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email    = request.form['email'].strip()
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        existing = cursor.fetchone()

        if existing:
            flash('Email already registered. Please login.', 'danger')
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            flash('Invalid email address.', 'danger')
        elif not username or not password:
            flash('Please fill all fields.', 'danger')
        else:
            hashed_pw = generate_password_hash(password)
            cursor.execute(
                'INSERT INTO users (username, email, password) VALUES (%s, %s, %s)',
                (username, email, hashed_pw)
            )
            mysql.connection.commit()
            flash('Account created successfully! Please login.', 'success')
            return redirect(url_for('login'))

    return render_template('register.html')


# ─────────────────────────────────────────────
# LOGIN
# ─────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email'].strip()
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            session['loggedin']  = True
            session['id']        = user['id']
            session['username']  = user['username']
            flash(f"Welcome back, {user['username']}!", 'success')
            return redirect(url_for('viewall'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('login.html')


# ─────────────────────────────────────────────
# FORGOT PASSWORD
# ─────────────────────────────────────────────
@app.route('/forgot', methods=['GET', 'POST'])
def forgot():
    if request.method == 'POST':
        email        = request.form['email'].strip()
        new_password = request.form['new_password']
        confirm      = request.form['confirm_password']

        if new_password != confirm:
            flash('Passwords do not match.', 'danger')
        else:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
            user = cursor.fetchone()

            if user:
                hashed_pw = generate_password_hash(new_password)
                cursor.execute(
                    'UPDATE users SET password = %s WHERE email = %s',
                    (hashed_pw, email)
                )
                mysql.connection.commit()
                flash('Password updated successfully! Please login.', 'success')
                return redirect(url_for('login'))
            else:
                flash('No account found with that email.', 'danger')

    return render_template('forgot.html')


# ─────────────────────────────────────────────
# LOGOUT
# ─────────────────────────────────────────────
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


# ─────────────────────────────────────────────
# VIEW ALL NOTES
# ─────────────────────────────────────────────
# ─────────────────────────────────────────────
# VIEW ALL NOTES + SEARCH
# ─────────────────────────────────────────────
@app.route('/viewall')
def viewall():

    if 'loggedin' not in session:
        return redirect(url_for('login'))

    search = request.args.get('search')

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    # SEARCH NOTES
    if search:

        cursor.execute(
            '''
            SELECT * FROM notes
            WHERE user_id = %s
            AND (
                title LIKE %s
                OR content LIKE %s
            )
            ''',
            (
                session['id'],
                '%' + search + '%',
                '%' + search + '%'
            )
        )

    # SHOW ALL NOTES
    else:

        cursor.execute(
            'SELECT * FROM notes WHERE user_id = %s',
            (session['id'],)
        )

    notes = cursor.fetchall()

    return render_template(
        'viewall.html',
        notes=notes
    )

# ─────────────────────────────────────────────
# ADD NOTE
# ─────────────────────────────────────────────
@app.route('/addnote', methods=['GET', 'POST'])
def addnote():
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        title   = request.form['title'].strip()
        content = request.form['content'].strip()

        if not title or not content:
            flash('Title and content are required.', 'danger')
        else:
            cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
            cursor.execute(
                'INSERT INTO notes (title, content, user_id) VALUES (%s, %s, %s)',
                (title, content, session['id'])
            )
            mysql.connection.commit()
            flash('Note added successfully!', 'success')
            return redirect(url_for('viewall'))

    return render_template('addnote.html')


# ─────────────────────────────────────────────
# VIEW SINGLE NOTE
# ─────────────────────────────────────────────
@app.route('/viewnotes/<int:note_id>')
def viewnotes(note_id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute(
        'SELECT * FROM notes WHERE id = %s AND user_id = %s',
        (note_id, session['id'])
    )
    note = cursor.fetchone()

    if not note:
        flash('Note not found.', 'danger')
        return redirect(url_for('viewall'))

    return render_template('viewnote.html', note=note)


# ─────────────────────────────────────────────
# UPDATE NOTE
# ─────────────────────────────────────────────
@app.route('/updatenote/<int:note_id>', methods=['GET', 'POST'])
def updatenote(note_id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    if request.method == 'POST':
        title   = request.form['title'].strip()
        content = request.form['content'].strip()

        if not title or not content:
            flash('Title and content are required.', 'danger')
        else:
            cursor.execute(
                'UPDATE notes SET title = %s, content = %s WHERE id = %s AND user_id = %s',
                (title, content, note_id, session['id'])
            )
            mysql.connection.commit()
            flash('Note updated successfully!', 'success')
            return redirect(url_for('viewall'))

    cursor.execute(
        'SELECT * FROM notes WHERE id = %s AND user_id = %s',
        (note_id, session['id'])
    )
    note = cursor.fetchone()

    if not note:
        flash('Note not found.', 'danger')
        return redirect(url_for('viewall'))

    return render_template('updatenote.html', note=note)


# ─────────────────────────────────────────────
# DELETE NOTE
# ─────────────────────────────────────────────
@app.route('/deletenote/<int:note_id>')
def deletenote(note_id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))

    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute(
        'DELETE FROM notes WHERE id = %s AND user_id = %s',
        (note_id, session['id'])
    )
    mysql.connection.commit()
    flash('Note deleted successfully.', 'success')
    return redirect(url_for('viewall'))


if __name__ == '__main__':
    app.run(debug=True)
    lasnv;okaenev
