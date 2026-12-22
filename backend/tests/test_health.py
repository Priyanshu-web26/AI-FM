from app import create_app


def test_health_with_sqlite_database():
    client = create_app({"SQLITE_PATH": ":memory:"}).test_client()
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "database": "connected"}
