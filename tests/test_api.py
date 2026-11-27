from datetime import date

VALID = {"transaction_id": "TX-001", "transaction_date": "2026-01-15", "region": "North", "category": "Books", "quantity": 2, "unit_price": 12.5}


def test_health_is_public(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_dataset_submission_accepts_valid_and_rejects_invalid(client, auth_headers):
    invalid = {**VALID, "transaction_id": "", "quantity": 0}
    response = client.post("/api/v1/datasets/", headers=auth_headers,
                           json={"source_name": "test.csv", "records": [VALID, invalid]})
    assert response.status_code == 201, response.text
    result = response.json()
    assert (result["total_rows"], result["accepted_rows"], result["rejected_rows"]) == (2, 1, 1)
    rejected = client.get(f"/api/v1/datasets/{result['id']}/rejected", headers=auth_headers)
    assert rejected.status_code == 200
    assert "quantity must be a positive integer" in rejected.json()[0]["errors"]


def test_duplicate_ids_are_rejected_across_batches(client, auth_headers):
    for _ in range(2):
        response = client.post("/api/v1/datasets/", headers=auth_headers, json={"records": [VALID]})
        assert response.status_code == 201
    batches = client.get("/api/v1/datasets/", headers=auth_headers).json()
    assert batches[0]["accepted_rows"] == 0
    assert batches[0]["rejected_rows"] == 1


def test_transaction_crud_and_filtering(client, auth_headers):
    created = client.post("/api/v1/transactions/", headers=auth_headers, json=VALID)
    assert created.status_code == 201, created.text
    assert created.json()["revenue"] == 25.0
    listing = client.get("/api/v1/transactions/?region=North&limit=5", headers=auth_headers)
    assert listing.status_code == 200
    assert listing.json()["total"] == 1
    item_id = created.json()["id"]
    assert client.get(f"/api/v1/transactions/{item_id}", headers=auth_headers).status_code == 200
    assert client.delete(f"/api/v1/transactions/{item_id}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/v1/transactions/{item_id}", headers=auth_headers).status_code == 404


def test_analytics_summary(client, auth_headers):
    client.post("/api/v1/datasets/", headers=auth_headers, json={"records": [VALID]})
    summary = client.get("/api/v1/analytics/summary", headers=auth_headers)
    assert summary.status_code == 200
    assert summary.json()["transaction_count"] == 1
    assert summary.json()["total_revenue"] == 25.0
    assert summary.json()["by_region"][0]["region"] == "North"


def test_csv_upload(client, auth_headers):
    csv_data = "transaction_id,transaction_date,region,category,quantity,unit_price\nTX-CSV,2026-02-01,West,Food,3,4.5\n"
    response = client.post("/api/v1/datasets/csv", headers={**auth_headers, "Content-Type": "text/csv"}, content=csv_data)
    assert response.status_code == 201, response.text
    assert response.json()["accepted_rows"] == 1


def test_csv_bad_numeric_value_is_rejected_as_a_row_not_entire_batch(client, auth_headers):
    csv_data = "transaction_id,transaction_date,region,category,quantity,unit_price\nTX-BAD,2026-02-01,West,Food,not-a-number,4.5\n"
    response = client.post("/api/v1/datasets/csv", headers={**auth_headers, "Content-Type": "text/csv"}, content=csv_data)
    assert response.status_code == 201, response.text
    assert response.json()["accepted_rows"] == 0
    assert response.json()["rejected_rows"] == 1
