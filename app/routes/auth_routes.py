# # app/routes/auth_routes.py
# from flask import Blueprint, request, jsonify
# from app.models.repo import Repo
# from app.utils.auth import hash_password, verify_password, generate_jwt

# auth_bp = Blueprint("auth", __name__)
# repo = Repo()

# def _bad(msg, code=400):
#     return jsonify({"error": msg}), code

# @auth_bp.post("/api/auth/register")
# def register():
#     data = (request.get_json(silent=True) or {})
#     name = data.get("name")
#     phone = data.get("phone")
#     password = data.get("password")
#     email = data.get("email")

#     if not name or not phone or not password:
#         return _bad("name, phone, password are required")

#     if repo.find_user_by_phone(phone):
#         return _bad("phone already exists")

#     # store bcrypt hash (utf-8 string)
#     pw_hash = hash_password(password).decode("utf-8")
#     uid = repo.create_user({
#         "name": name,
#         "phone": phone,
#         "email": email,
#         "password_hash": pw_hash,
#     })

#     token = generate_jwt(identity=str(uid), claims={"phone": phone})
#     return jsonify({"token": token, "user": {"id": uid, "name": name, "phone": phone}}), 201

# @auth_bp.post("/api/auth/login")
# def login():
#     data = (request.get_json(silent=True) or {})
#     phone = data.get("phone")
#     password = data.get("password")
#     if not phone or not password:
#         return _bad("phone and password are required")

#     user = repo.find_user_by_phone(phone)
#     if not user:
#         return _bad("invalid credentials", 401)

#     # sqlite_repo returns a SQLAlchemy object; access fields safely
#     try:
#         stored_hash = getattr(user, "password_hash", None)
#         uid = getattr(user, "id", None)
#         name = getattr(user, "name", "")
#         phone_db = getattr(user, "phone", "")
#     except Exception:
#         # if using a dict (e.g., mongo implementation)
#         stored_hash = (user or {}).get("password_hash")
#         uid = (user or {}).get("id") or (user or {}).get("_id")
#         name = (user or {}).get("name", "")
#         phone_db = (user or {}).get("phone", "")

#     if not stored_hash:
#         return _bad("invalid credentials", 401)

#     # we stored hash as utf-8 string; verify_password expects bytes
#     if not verify_password(password, stored_hash.encode("utf-8")):
#         return _bad("invalid credentials", 401)

#     token = generate_jwt(identity=str(uid), claims={"phone": phone_db})
#     return jsonify({"token": token, "user": {"id": uid, "name": name, "phone": phone_db}}), 200

# @auth_bp.get("/api/auth/logout")
# def logout():
#     # stateless JWT: client just discards token
#     return jsonify({"ok": True})
# app/routes/auth_routes.py
from flask import Blueprint, request, jsonify
from app.models.repo import Repo
from app.utils.auth import hash_password, verify_password, generate_jwt

auth_bp = Blueprint("auth", __name__)
repo = Repo()

def _bad(msg, code=400):
    return jsonify({"error": msg}), code

@auth_bp.post("/api/auth/register")
def register():
    data = (request.get_json(silent=True) or {})
    name = data.get("name")
    age = data.get("age")
    phone = data.get("phone")
    emergency_contact = data.get("emergency_contact") 
    city=data.get("city")
    address = data.get("address")
    password = data.get("password")
    email = data.get("email")

    if not name or not phone or not password:
        return _bad("name, phone, password are required")

    if repo.find_user_by_phone(phone):
        return _bad("phone already exists")

    pw_hash = hash_password(password).decode("utf-8")
    uid = repo.create_user({
        "name": name,
        "age": age,
        "phone": phone,
        "address": address,
        "email": email,
        "emergency_contact": emergency_contact,
        "city":city,
        "password_hash": pw_hash,
    })

    token = generate_jwt(identity=str(uid), claims={"phone": phone})
    return jsonify({
        "token": token,
        "user": {
            "id": uid,
            "name": name,
            "age": age,
            "phone": phone,
            "address": address,
            "emergency_contact": emergency_contact,
            "city":city,
            "email": email,
        }
    }), 201

@auth_bp.post("/api/auth/login")
def login():
    data = (request.get_json(silent=True) or {})
    phone = data.get("phone")
    password = data.get("password")
    if not phone or not password:
        return _bad("phone and password are required")

    user = repo.find_user_by_phone(phone)
    if not user:
        return _bad("invalid credentials", 401)

    stored_hash = getattr(user, "password_hash", None)
    if not stored_hash or not verify_password(password, stored_hash.encode("utf-8")):
        return _bad("invalid credentials", 401)

    token = generate_jwt(identity=str(user.id), claims={"phone": user.phone})
    return jsonify({
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "age": user.age,
            "phone": user.phone,
            "address": user.address,
            "email": user.email,
        }
    }), 200

@auth_bp.get("/api/auth/logout")
def logout():
    return jsonify({"ok": True})
