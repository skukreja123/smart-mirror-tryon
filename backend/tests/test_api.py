from app.domain.errors import PersonNotVisible


def try_on(client, session_url, garment_id):
    return client.post(f"{session_url}/try-ons", json={"garment_id": garment_id})


def test_every_garment_has_an_image(client):
    garments = client.get("/api/garments").json()
    assert len(garments) == 10
    for garment in garments:
        assert client.get(garment["image_url"]).status_code == 200


def test_customer_sees_the_garment_they_picked(client, session_url):
    response = try_on(client, session_url, "tee-white")
    assert response.status_code == 200
    assert response.content == b"tee-white result"
    assert response.headers["cache-control"] == "no-store"


def test_same_garment_twice_is_paid_for_once(client, session_url, provider):
    try_on(client, session_url, "tee-white")
    try_on(client, session_url, "tee-white")
    assert provider.calls == 1


def test_limit_stops_new_items_but_keeps_old_ones(client, session_url, provider):
    try_on(client, session_url, "tee-white")
    try_on(client, session_url, "tee-stripe")

    blocked = try_on(client, session_url, "shirt-blue")
    assert blocked.status_code == 429
    assert blocked.json()["code"] == "try_on_limit_reached"
    assert provider.calls == 2
    assert try_on(client, session_url, "tee-white").status_code == 200


def test_ending_a_session_removes_the_photo(client, session_url):
    assert client.delete(session_url).status_code == 204
    response = try_on(client, session_url, "tee-white")
    assert response.status_code == 404
    assert response.json()["code"] == "session_not_found"


def test_provider_problem_reaches_the_customer_in_plain_words(client, session_url, provider):
    provider.error = PersonNotVisible()
    response = try_on(client, session_url, "tee-white")
    assert response.status_code == 422
    assert "outline" in response.json()["message"]


def test_unknown_garment(client, session_url):
    assert try_on(client, session_url, "nope").status_code == 404


def test_a_file_that_is_not_a_photo_is_refused(client):
    response = client.post("/api/sessions", files={"photo": b"not a photo"})
    assert response.status_code == 422
    assert response.json()["code"] == "invalid_photo"
