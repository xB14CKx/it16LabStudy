# Simple Flask JSON CRUD (Study Guide)

This project is a **manual-friendly** example of:
- Register
- Login/Logout
- Hello page after login
- CRUD for personal details
- Data persistence using JSON files
- Basic security (password hashing + CSRF + session auth)

## 1) Project structure

```text
it16lab/
  app.py
  storage.py
  requirements.txt
  .env.example
  data/
    users.json
    details.json
  templates/
    base.html
    login.html
    register.html
    hello.html
    edit_detail.html
    error.html
  static/
    style.css
```

## 2) How to run

1. Activate your virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set your secret key:

```bash
export FLASK_SECRET_KEY="replace-with-a-strong-random-value"
```

4. Start app:

```bash
python app.py
```

5. Open browser:

```text
http://127.0.0.1:5000
```

## 3) How this works (easy mental model)

1. `storage.py` does all JSON file read/write logic.
2. `app.py` handles routes and validation.
3. Register creates a user with a **hashed** password.
4. Login checks the hash and stores user ID in session.
5. `/hello` shows form + your saved details only.
6. Every create/update/delete form sends a CSRF token.

## 4) Security features included

1. Passwords are hashed with Werkzeug.
2. Password policy for registration: minimum 12 characters with uppercase, lowercase, and special character.
3. Session-based auth with `login_required` decorator.
4. CSRF token check for every POST action.
5. Owner check so one user cannot edit/delete another user details.
6. Basic server-side length validation.

## 5) Rebuild manually (practice steps)

If you want to learn deeply, rebuild in this order:

1. Create `storage.py` with `list_users`, `create_user`, `list_details`, `create_detail`.
2. Add `register` route with hash storage.
3. Add `login` route with password hash verification.
4. Add `hello` page and create-detail form.
5. Add detail list rendering from JSON.
6. Add `edit` route.
7. Add `delete` route.
8. Add CSRF helper and require it for all POST routes.
9. Add owner checks for edit/delete.
10. Style with CSS after logic works.

## 6) Suggested improvements (next study tasks)

1. Move from JSON to SQLite.
2. Add rate limiting for login.
3. Add unit tests for auth and CRUD routes.
4. Use Flask-WTF for built-in CSRF/forms.
