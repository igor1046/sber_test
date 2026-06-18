def assert_success_response(response, expected_status=200):
    assert response.status_code == expected_status, response.text

    body = response.json()
    assert body["success"] is True
    assert body["status"] == expected_status


def assert_note_matches_payload(note, payload):
    assert note["title"] == payload["title"]
    assert note["description"] == payload["description"]
    assert note["category"] == payload["category"]
    if "completed" in payload:
        assert note["completed"] is payload["completed"]
