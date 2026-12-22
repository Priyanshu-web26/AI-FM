
from getpass import getpass
from app import create_app
from werkzeug.security import check_password_hash

app = create_app()
store = app.extensions["sqlite"]

email = input("Admin email: ").strip().lower()
password = getpass("Admin password: ")

user = store.database().users.find_one({"email": email})

print("\nDatabase:", app.config["SQLITE_PATH"])
print("User found:", bool(user))

if user:
    print("Role:", user.get("role"))
    print("Password matches:", check_password_hash(
        user["password"], password
    ))
