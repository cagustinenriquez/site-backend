import pytest


@pytest.fixture
def add_app(client, auth_headers):
    def _add(name="Widget", summary="Does things", url="https://github.com/me/widget", **fields):
        response = client.post(
            "/apps",
            json={"name": name, "summary": summary, "url": url, **fields},
            headers=auth_headers,
        )
        assert response.status_code == 200, response.text
        return response.json()
    return _add


def names(response):
    assert response.status_code == 200, response.text
    return [a["name"] for a in response.json()["apps"]]


def test_list_is_public(client):
    response = client.get("/apps")
    assert response.status_code == 200
    assert response.json() == {"apps": [], "total": 0}


def test_create_saves_all_fields(client, add_app):
    created = add_app(
        icon="/apps/w.png", tags=["Python", "Linux"], download="https://x/releases",
        releases="me/widget", snap_store="widget", position=2,
    )
    assert created["id"] == "1"
    assert created["tags"] == ["Python", "Linux"]
    assert created["snap_store"] == "widget"
    assert created["position"] == 2
    assert created["created_at"] and created["updated_at"]
    assert client.get(f"/apps/{created['id']}").json() == created


def test_create_defaults_and_blank_optionals(add_app):
    created = add_app(icon="", download="", releases="", snap_store="")
    assert (created["icon"], created["download"], created["releases"], created["snap_store"]) == (
        None, None, None, None,
    )
    assert created["tags"] == []
    assert created["position"] == 0


@pytest.mark.parametrize("fields", [{"name": ""}, {"summary": ""}, {"url": ""}])
def test_create_validation(client, auth_headers, fields):
    body = {"name": "N", "summary": "S", "url": "U", **fields}
    assert client.post("/apps", json=body, headers=auth_headers).status_code == 422


def test_writes_require_auth(client, add_app):
    app_id = add_app()["id"]
    body = {"name": "N", "summary": "S", "url": "U"}
    assert client.post("/apps", json=body).status_code == 403
    assert client.put(f"/apps/{app_id}", json={"name": "X"}).status_code == 403
    assert client.delete(f"/apps/{app_id}").status_code == 403


def test_order_by_position_then_creation(client, add_app):
    add_app("B", position=1)
    add_app("A", position=0)
    add_app("C", position=1)
    assert names(client.get("/apps")) == ["A", "B", "C"]


def test_update_changes_only_sent_fields(client, auth_headers, add_app):
    created = add_app(icon="/apps/w.png", snap_store="widget")
    response = client.put(
        f"/apps/{created['id']}", json={"name": "Renamed", "snap_store": ""}, headers=auth_headers
    )
    assert response.status_code == 200, response.text
    updated = response.json()
    assert updated["name"] == "Renamed"
    assert updated["snap_store"] is None  # cleared
    assert updated["icon"] == "/apps/w.png"  # untouched
    assert updated["summary"] == created["summary"]


def test_update_ignores_null_required_fields(client, auth_headers, add_app):
    created = add_app()
    response = client.put(f"/apps/{created['id']}", json={"name": None}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == created["name"]


def test_delete(client, auth_headers, add_app):
    app_id = add_app()["id"]
    assert client.delete(f"/apps/{app_id}", headers=auth_headers).status_code == 200
    assert client.get(f"/apps/{app_id}").status_code == 404
    assert client.get("/apps").json()["total"] == 0


@pytest.mark.parametrize("path", ["/apps/999", "/apps/abc"])
def test_missing(client, auth_headers, path):
    assert client.get(path).json()["detail"] == "App not found"
    assert client.put(path, json={"name": "X"}, headers=auth_headers).status_code == 404
    assert client.delete(path, headers=auth_headers).status_code == 404
