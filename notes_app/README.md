# 📝 Notes Management System
### Built with Flask + MySQL + Bootstrap 5

---

## 📁 Project Structure

```
notes_app/
│
├── app.py                  ← Main Flask application
├── schema.sql              ← MySQL database setup
├── requirements.txt        ← Python dependencies
│
└── templates/
    ├── base.html           ← Base layout (navbar, footer)
    ├── login.html          ← Login page
    ├── register.html       ← Registration page
    ├── forgot.html         ← Forgot password page
    ├── viewall.html        ← All notes dashboard
    ├── addnote.html        ← Add new note form
    ├── viewnote.html       ← View single note
    └── updatenote.html     ← Edit note form
```

---

## ⚙️ Setup Instructions

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Set up MySQL database
Open MySQL Workbench or phpMyAdmin and run:
```sql
-- Paste contents of schema.sql
```
Or from the terminal:
```bash
mysql -u root -p < schema.sql
```

### Step 3 — Configure app.py
Edit the MySQL config block in `app.py`:
```python
app.config['MYSQL_HOST']     = 'localhost'
app.config['MYSQL_USER']     = 'root'       # your MySQL username
app.config['MYSQL_PASSWORD'] = ''           # your MySQL password
app.config['MYSQL_DB']       = 'notes_db'
```
Also change:
```python
app.secret_key = 'your_very_secret_key'   # change to something strong
```

### Step 4 — Run the app
```bash
python app.py
```
Open your browser and go to: **http://127.0.0.1:5000**

---

## 🔗 Routes Summary

| Route                     | Method    | Description            |
|---------------------------|-----------|------------------------|
| `/`                       | GET       | Redirects to login     |
| `/register`               | GET/POST  | User registration      |
| `/login`                  | GET/POST  | User login             |
| `/logout`                 | GET       | Logout & clear session |
| `/forgot`                 | GET/POST  | Reset password         |
| `/viewall`                | GET       | View all notes         |
| `/addnote`                | GET/POST  | Add new note           |
| `/viewnotes/<id>`         | GET       | View single note       |
| `/updatenote/<id>`        | GET/POST  | Edit a note            |
| `/deletenote/<id>`        | GET       | Delete a note          |

---

## 🔐 Security
- Passwords hashed using `werkzeug.security.generate_password_hash`
- Notes are user-scoped (users can only access their own notes)
- Flask sessions protect all note routes
- `ON DELETE CASCADE` auto-deletes notes when a user is removed
