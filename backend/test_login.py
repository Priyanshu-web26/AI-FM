from getpass import getpass
from app import create_app

app = create_app()

email = input("Admin email: ").strip()
password = getpass("Admin password: ")

with app.test_client() as client:
    response = client.post("/api/login", json={
        "email": email,
        "password": password
    })

    print("Database:", app.config["SQLITE_PATH"])
    print("HTTP Status:", response.status_code)
    print("Response:", response.get_json())