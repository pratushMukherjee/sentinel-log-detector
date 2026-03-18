"""Tests for log entry endpoints."""


def test_create_log_entry(client, auth_header):
    resp = client.post(
        "/logs",
        json={
            "source": "api-gateway",
            "level": "INFO",
            "message": "Health check passed",
        },
        headers=auth_header,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["source"] == "api-gateway"
    assert data["level"] == "INFO"
    assert data["is_anomaly"] is False


def test_get_logs_with_pagination(client, auth_header, seeded_db):
    resp = client.get("/logs", params={"page": 1, "page_size": 10})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 30
    assert len(data["items"]) == 10
    assert data["page"] == 1


def test_get_log_by_id(client, auth_header, seeded_db):
    # Fetch the first page and pick the first entry
    list_resp = client.get("/logs", params={"page": 1, "page_size": 1})
    log_id = list_resp.json()["items"][0]["id"]

    resp = client.get(f"/logs/{log_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == log_id


def test_batch_create_logs(client, auth_header):
    entries = [
        {"source": "db-monitor", "level": "WARN", "message": f"Batch entry {i}"}
        for i in range(5)
    ]
    resp = client.post(
        "/logs/batch",
        json={"entries": entries},
        headers=auth_header,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert len(data) == 5
