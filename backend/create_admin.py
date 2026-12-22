from getpass import getpass

from werkzeug.security import generate_password_hash

from app import create_app

app = create_app()
store = app.extensions["sqlite"]
if not store:
    raise SystemExit("SQLite database could not be initialized")
email = input("Admin email: ").strip().lower()
password = getpass("Password (8+ characters): ").strip()
if "@" not in email or len(password) < 8:
    raise SystemExit("Invalid email or password")
users = store.database().users
if users.find_one({"email": email}):
    raise SystemExit("This email is already registered")
users.insert_one({"name": "Admin", "email": email, "role": "admin",
                  "password": generate_password_hash(password), "profile": {}})
print("Admin created")
