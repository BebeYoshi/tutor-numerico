import json
from pathlib import Path
from app.servico import ServicoTutor
from core.analisador_funcao import analisador_funcao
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

def test_servico_registra_calculo():
    servico = ServicoTutor()
    # Inicia um problema (necessário para criar a sessão)
    servico.iniciar_problema("x^2 - 2", 1.0, 2.0, 0.001)
    
    # Registra um cálculo manual na calculadora
    servico.registrar_calculo("1.5 * 1.5", 2.25)
    
    # Verifica se foi para a memória da SessaoProblema
    assert len(servico.sessao.historico_calculadora) == 1
    assert servico.sessao.historico_calculadora[0]["expressao"] == "1.5 * 1.5"
    assert servico.sessao.historico_calculadora[0]["resultado"] == 2.25
    assert servico.sessao.historico_calculadora[0]["passo_atual"] == 1