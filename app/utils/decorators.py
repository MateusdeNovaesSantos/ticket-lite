from functools import wraps
from flask import abort
from flask_login import current_user

def tecnico_requerido(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_tecnico:
            abort(403)
        return f(*args, **kwargs)
    return decorated_function