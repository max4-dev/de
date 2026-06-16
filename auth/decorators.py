from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "role" not in session:
            return redirect(
                url_for("auth.login_page")
            )

        return func(*args, **kwargs)

    return wrapper


def roles_required(*roles):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            role = session.get("role")

            if role not in roles:
                flash(
                    "Недостаточно прав",
                    "error"
                )

                return redirect("/products")

            return func(
                *args,
                **kwargs
            )

        return wrapper

    return decorator