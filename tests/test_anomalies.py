"""Tests for anomaly detection endpoints."""


def test_detect_anomalies(client, auth_header, seeded_db):
    resp = client.post(
        "/anomalies/detect",
        json={"limit": 30},
        headers=auth_header,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "total_scanned" in data
    assert data["total_scanned"] == 30
    assert "anomalies_found" in data
    assert isinstance(data["anomaly_ids"], list)
    assert isinstance(data["scores"], list)


def test_get_anomaly_stats(client, seeded_db):
    resp = client.get("/anomalies/stats")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_anomalies" in data
    assert "total_logs" in data
    assert "anomaly_rate" in data
    assert isinstance(data["by_source"], dict)
    assert isinstance(data["by_level"], dict)
