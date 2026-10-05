import json
from pathlib import Path
from core.logger_sessao import acao_log


def test_log_creates_file(tmp_path, monkeypatch):
    """Verifica se log_action escreve em um arquivo."""
    monkeypatch.setattr("core.logger_sessao.LOG_DIR", tmp_path)
    acao_log("test_agent", "test_action", {"foo": "bar"})

    files = list(tmp_path.glob("session_*.jsonl"))
    assert len(files) == 1

    with open(files[0], encoding="utf-8") as f:
        entry = json.loads(f.readline())
    assert entry["agent"] == "test_agent"
    assert entry["action"] == "test_action"
    assert entry["data"]["foo"] == "bar"


def test_log_appends(tmp_path, monkeypatch):
    """Verifica se múltiplas chamadas acumulam no mesmo arquivo."""
    monkeypatch.setattr("core.logger_sessao.LOG_DIR", tmp_path)
    acao_log("a", "1", {})
    acao_log("a", "2", {})
    acao_log("a", "3", {})

    files = list(tmp_path.glob("session_*.jsonl"))
    with open(files[0], encoding="utf-8") as f:
        lines = f.readlines()
    assert len(lines) == 3