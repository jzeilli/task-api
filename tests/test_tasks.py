URL = "/api/v1/tasks"


def make_task(client, **fields):
    """Helper: create a task and return its JSON."""
    return client.post(URL, json={"title": "Study", **fields}).json()


def test_create_task(client):
    response = client.post(URL, json={"title": "Study", "priority": "high"})
    assert response.status_code == 201
    assert response.json()["title"] == "Study"
    assert response.json()["status"] == "pending"
    assert response.headers["location"] == f"{URL}/{response.json()['id']}"


def test_create_without_title_returns_400(client):
    response = client.post(URL, json={"priority": "low"})
    assert response.status_code == 400
    assert "title" in response.json()["error"]["fields"]


def test_create_with_blank_title_or_unknown_field_returns_400(client):
    assert client.post(URL, json={"title": "   "}).status_code == 400
    assert client.post(URL, json={"title": "A", "colour": "red"}).status_code == 400


def test_read_one_and_list(client):
    task = make_task(client)
    assert client.get(f"{URL}/{task['id']}").json() == task
    assert client.get(URL).json() == [task]


def test_filter_by_status_and_priority(client):
    make_task(client, status="done", priority="low")
    wanted = make_task(client, status="done", priority="high")
    make_task(client, status="pending", priority="high")
    assert client.get(URL, params={"status": "done", "priority": "high"}).json() == [wanted]


def test_update_task(client):
    task = make_task(client, description="old")
    response = client.put(f"{URL}/{task['id']}", json={"title": "Review", "status": "done"})
    assert response.status_code == 200
    assert response.json()["title"] == "Review"
    assert response.json()["status"] == "done"
    assert response.json()["description"] == ""  # PUT replaces the whole task


def test_delete_task(client):
    task = make_task(client)
    assert client.delete(f"{URL}/{task['id']}").status_code == 204
    assert client.get(f"{URL}/{task['id']}").status_code == 404


def test_missing_task_returns_404(client):
    for response in (client.get(f"{URL}/99"),
                     client.put(f"{URL}/99", json={"title": "X"}),
                     client.delete(f"{URL}/99")):
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "not_found"
