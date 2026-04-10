import os
import re
import secrets
from functools import wraps

from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from storage import (
    create_detail,
    create_user,
    delete_detail,
    find_detail,
    find_user_by_username,
    get_user_details,
    update_detail,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")

SPECIAL_CHAR_PATTERN = re.compile(r"[^A-Za-z0-9]")


def login_required(route_func):
    @wraps(route_func)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please login first.", "warning")
            return redirect(url_for("login"))
        return route_func(*args, **kwargs)

    return wrapped


def get_csrf_token():
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def require_csrf():
    token_from_form = request.form.get("csrf_token", "")
    token_from_session = session.get("csrf_token", "")

    if not token_from_session or not secrets.compare_digest(token_from_form, token_from_session):
        abort(400, "Invalid CSRF token")


def validate_password_strength(password):
    if len(password) < 12:
        return False, "Password must be at least 12 characters."
    if not any(char.islower() for char in password):
        return False, "Password must include at least one lowercase letter."
    if not any(char.isupper() for char in password):
        return False, "Password must include at least one uppercase letter."
    if not SPECIAL_CHAR_PATTERN.search(password):
        return False, "Password must include at least one special character."
    return True, ""


@app.context_processor
def inject_template_values():
    return {
        "current_user": {
            "id": session.get("user_id"),
            "username": session.get("username"),
        },
        "csrf_token": get_csrf_token(),
    }


@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("hello"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        require_csrf()

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(username) < 3:
            flash("Username must be at least 3 characters.", "error")
            return render_template("register.html")

        is_valid_password, password_error = validate_password_strength(password)
        if not is_valid_password:
            flash(password_error, "error")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        if find_user_by_username(username):
            flash("Username already exists.", "error")
            return render_template("register.html")

        password_hash = generate_password_hash(password)
        create_user(username, password_hash)
        flash("Account created. You can now login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        require_csrf()

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = find_user_by_username(username)
        if not user or not check_password_hash(user.get("password_hash", ""), password):
            flash("Invalid username or password.", "error")
            return render_template("login.html")

        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash("Welcome back!", "success")
        return redirect(url_for("hello"))

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    require_csrf()
    session.clear()
    flash("You are logged out.", "success")
    return redirect(url_for("login"))


@app.route("/hello", methods=["GET", "POST"])
@login_required
def hello():
    if request.method == "POST":
        require_csrf()

        title = request.form.get("title", "").strip()
        message = request.form.get("message", "").strip()

        if not title:
            flash("Title is required.", "error")
        elif len(title) > 100:
            flash("Title cannot exceed 100 characters.", "error")
        elif len(message) > 1000:
            flash("Message cannot exceed 1000 characters.", "error")
        else:
            create_detail(session["user_id"], title, message)
            flash("Detail saved.", "success")
            return redirect(url_for("hello"))

    details = get_user_details(session["user_id"])
    details.sort(key=lambda d: d.get("updated_at", ""), reverse=True)
    return render_template("hello.html", details=details)


@app.route("/details/<detail_id>/edit", methods=["GET", "POST"])
@login_required
def edit_detail(detail_id):
    detail = find_detail(detail_id)
    if not detail or detail.get("owner_id") != session.get("user_id"):
        abort(404)

    if request.method == "POST":
        require_csrf()

        title = request.form.get("title", "").strip()
        message = request.form.get("message", "").strip()

        if not title:
            flash("Title is required.", "error")
            return render_template("edit_detail.html", detail=detail)

        if len(title) > 100 or len(message) > 1000:
            flash("Input is too long.", "error")
            return render_template("edit_detail.html", detail=detail)

        updated = update_detail(detail_id, session["user_id"], title, message)
        if updated:
            flash("Detail updated.", "success")
        else:
            flash("Could not update detail.", "error")
        return redirect(url_for("hello"))

    return render_template("edit_detail.html", detail=detail)


@app.route("/details/<detail_id>/delete", methods=["POST"])
@login_required
def remove_detail(detail_id):
    require_csrf()
    deleted = delete_detail(detail_id, session["user_id"])
    if deleted:
        flash("Detail deleted.", "success")
    else:
        flash("Could not delete detail.", "error")
    return redirect(url_for("hello"))


@app.errorhandler(400)
def bad_request(err):
    return render_template("error.html", message=str(err)), 400


@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", message="Page not found"), 404


if __name__ == "__main__":
    app.run(debug=True)
