
from getpass import getpass
from werkzeug.security import generate_password_hash
from app import create_app

app = create_app()
store = app.extensions["sqlite"]
users = store.database().users

old_email = "puru@m"
new_email = input("Enter a valid admin email: ").strip().lower()
password = getpass("Enter new password (8+ characters): ").strip()

if "@" not in new_email or "." not in new_email.split("@")[-1]:
    raise SystemExit("Please enter a valid email.")

if len(password) < 8:
    raise SystemExit("Password must be at least 8 characters.")

if users.find_one({"email": new_email}):
    raise SystemExit("This email is already registered.")

result = users.update_one(
    {"email": old_email},
    {"$set": {
        "email": new_email,
        "password": generate_password_hash(password),
        "role": "admin",
        "name": "Admin"
    }}
)

if result.modified_count:
    print("Admin account updated successfully!")
else:
    print("Existing admin account not found.")

