from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from sqlalchemy import select
from werkzeug.security import check_password_hash

from database import SessionLocal
from database.models import User

auth_bp = Blueprint(
    "auth",
    __name__
)


@auth_bp.route("/")
def login_page():
    return render_template("login.html")


@auth_bp.route("/login", methods=["POST"])
def login():
    login = request.form.get(
        "login",
        ""
    ).strip()

    password = request.form.get(
        "password",
        ""
    )

    if not login:
        flash(
            "Введите логин",
            "error"
        )
        return redirect(
            url_for("auth.login_page")
        )

    if not password:
        flash(
            "Введите пароль",
            "error"
        )
        return redirect(
            url_for("auth.login_page")
        )

    db = SessionLocal()

    try:
        user = db.scalar(
            select(User)
            .where(User.login == login)
        )

        if not user:
            flash(
                "Неверный логин или пароль",
                "error"
            )
            return redirect(
                url_for("auth.login_page")
            )

        if not check_password_hash(
            user.password_hash,
            password
        ):
            flash(
                "Неверный логин или пароль",
                "error"
            )
            return redirect(
                url_for("auth.login_page")
            )

        session.clear()

        session["user_id"] = user.id
        session["full_name"] = user.full_name
        session["role"] = user.role.name

        return redirect("/products")

    finally:
        db.close()


@auth_bp.route("/guest")
def guest():
    session.clear()

    session["user_id"] = None
    session["full_name"] = "Гость"
    session["role"] = "guest"

    return redirect("/products")


@auth_bp.route("/logout")
def logout():
    session.clear()

    return redirect(
        url_for("auth.login_page")
    )

