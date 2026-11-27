"""Ask's content log rotates like the MCP call log: past TEMPO_ASK_LOG_MAX_BYTES the file becomes `.1`."""
import json

from app import config
from app.routers import ask


def test_chat_log_rotates_past_the_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ASK_LOG_DIR", tmp_path)
    monkeypatch.setattr(config, "ASK_LOG_MAX_BYTES", 300)
    for i in range(6):
        ask._write_chat_log({"question": f"q{i}", "answer": "x" * 80})
    live, old = tmp_path / "ask-chats.jsonl", tmp_path / "ask-chats.jsonl.1"
    assert live.exists() and old.exists()
    assert live.stat().st_size <= 300 and old.stat().st_size <= 300
    lines = [json.loads(l) for f in (old, live) for l in f.read_text("utf-8").splitlines()]
    # nothing lost across the last rotation, newest line last, no third file
    assert lines[-1]["question"] == "q5"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["ask-chats.jsonl", "ask-chats.jsonl.1"]


def test_chat_log_redacts_the_request_key(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ASK_LOG_DIR", tmp_path)
    ask._write_chat_log({"question": "q", "note": "sk-ant-secret-123"}, secrets=("sk-ant-secret-123",))
    assert "sk-ant-secret-123" not in (tmp_path / "ask-chats.jsonl").read_text("utf-8")
