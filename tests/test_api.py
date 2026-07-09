def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_candidate_can_fetch_brief(client):
    response = client.get(
        "/api/brief",
        headers={"Authorization": "Bearer token_alice"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["role"] == "Backend Developer"
    assert body["title"] == "Backend Developer Assessment"


def test_invalid_candidate_token_rejected(client):
    response = client.get(
        "/api/brief",
        headers={"Authorization": "Bearer wrong-token"},
    )
    assert response.status_code == 401


def test_candidate_submission_and_duplicate_block(client):
    payload = {
        "work_link": "https://github.com/example/repo",
        "file_ref": "submission.zip",
        "time_taken": 120,
        "notes": "My submission",
        "challenges": "Handled PostgreSQL setup",
    }

    first = client.post(
        "/api/submissions",
        json=payload,
        headers={"Authorization": "Bearer token_alice"},
    )
    assert first.status_code == 201
    first_body = first.json()
    assert first_body["status"] in {"pending", "under_review"}
    assert first_body["candidate"]["email"] == "alice@example.com"

    duplicate = client.post(
        "/api/submissions",
        json=payload,
        headers={"Authorization": "Bearer token_alice"},
    )
    assert duplicate.status_code == 409


def test_reviewer_permission_and_listing(client):
    hr_login = client.post(
        "/api/auth/login",
        json={"email": "hr@example.com", "password": "hrpass123"},
    )
    assert hr_login.status_code == 200
    hr_token = hr_login.json()["access_token"]

    lead_login = client.post(
        "/api/auth/login",
        json={"email": "lead@example.com", "password": "leadpass123"},
    )
    assert lead_login.status_code == 200
    lead_token = lead_login.json()["access_token"]

    forbidden = client.get(
        "/api/submissions",
        headers={"Authorization": f"Bearer {lead_token}"},
    )
    assert forbidden.status_code == 403

    allowed = client.get(
        "/api/submissions",
        headers={"Authorization": f"Bearer {hr_token}"},
    )
    assert allowed.status_code == 200
    assert isinstance(allowed.json(), list)


def test_audit_log_visible_to_hr(client):
    hr_login = client.post(
        "/api/auth/login",
        json={"email": "hr@example.com", "password": "hrpass123"},
    )
    hr_token = hr_login.json()["access_token"]

    audit = client.get(
        "/api/audit-logs",
        headers={"Authorization": f"Bearer {hr_token}"},
    )
    assert audit.status_code == 200
    assert isinstance(audit.json(), list)