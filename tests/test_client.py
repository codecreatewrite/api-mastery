import responses

from api_mastery.clients.base import HTTPClientError, RequestsClient

BASE = "https://example.com"


@responses.activate
def test_get_json_success():
    client = RequestsClient(BASE)
    responses.add(
        responses.GET,
        f"{BASE}/users",
        json={"users": [{"id": 1, "name": "Ada"}]},
        status=200,
        content_type="application/json",
    )
    data = client.get_json("/users")
    assert data["users"][0]["name"] == "Ada"


@responses.activate
def test_client_error_raises():
    client = RequestsClient(BASE)
    responses.add(
        responses.GET,
        f"{BASE}/users",
        json={"error": "bad request"},
        status=400,
        content_type="application/json",
    )
    try:
        client.get_json("/users")
        raise AssertionError("Expected HTTPClientError")
    except HTTPClientError:
        assert True
