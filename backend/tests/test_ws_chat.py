from fastapi.testclient import TestClient

from src.main import app


def test_health():
    with TestClient(app) as client:
        body = client.get("/health").json()
        assert body["database"] == "ok"
        assert body["tables"] == 11


def test_http_chat_end_to_end():
    with TestClient(app) as client:
        body = client.post("/chat", json={"question": "sanatçıları göster"}).json()
        assert body["error"] is None
        assert body["columns"]
        assert body["summary"]


def test_ws_chat_event_sequence():
    with TestClient(app) as client:
        with client.websocket_connect("/ws/chat") as ws:
            ws.send_json({"question": "sanatçıları göster"})
            types = []
            while True:
                ev = ws.receive_json()
                types.append(ev["type"])
                if ev["type"] == "done":
                    break
        assert "sql_generated" in types
        assert "result" in types
        assert "summary" in types
