from app.servico import ServicoTutor
from agents.funcao import AgenteFuncao


def test_agente_funcao_detecta_erro_aritmetico_simples():
    """Aluno erra a conta de f(xm) por pura aritmética."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=0.0, fb=4.0, decisao="[x_m, b]")

    agente = AgenteFuncao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert respostas[0].severidade == "warning"
    assert "`f(x_m)` está incorreto" in respostas[0].mensagem
    assert "-0.125000" in respostas[0].mensagem
    assert "Confira se não esqueceu nenhum termo" in respostas[0].sugestao


def test_agente_funcao_detecta_erro_em_fa():
    """Aluno erra o cálculo de f(a)."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # f(1.0) = -2.0, aluno digitou 0.0
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=0.0, fxm=-0.125, fb=4.0, decisao="[x_m, b]")

    agente = AgenteFuncao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert respostas[0].severidade == "warning"
    assert "`f(a)` está incorreto" in respostas[0].mensagem
    assert "-2.000000" in respostas[0].mensagem


def test_agente_funcao_detecta_confusao_fa_por_fxm():
    """Aluno coloca f(a) na coluna de f(x_m)."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # f(a) = f(1.0) = -2.0, digitado na coluna de f(xm)
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=-2.0, fb=4.0, decisao="[x_m, b]")

    agente = AgenteFuncao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert "é o valor de `f(a)`" in respostas[0].mensagem
    assert "confundir os pontos" in respostas[0].sugestao


def test_agente_funcao_detecta_confusao_fb_por_fxm():
    """Aluno coloca f(b) na coluna de f(x_m)."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # f(b) = f(2.0) = 4.0, digitado na coluna de f(xm)
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=4.0, fb=4.0, decisao="[x_m, b]")

    agente = AgenteFuncao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert "é o valor de `f(b)`" in respostas[0].mensagem


def test_agente_funcao_detecta_multiplos_erros():
    """Aluno erra f(a) e f(x_m) na mesma linha."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # f(a) errado (0.0 em vez de -2.0) e f(xm) errado (99.0 em vez de -0.125)
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=0.0, fxm=99.0, fb=4.0, decisao="[x_m, b]")

    agente = AgenteFuncao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 2
    msg_total = " ".join(r.mensagem for r in respostas)
    assert "`f(a)` está incorreto" in msg_total
    assert "`f(x_m)` está incorreto" in msg_total


def test_agente_funcao_sem_erros_nao_gera_resposta():
    """Linha totalmente correta não deve gerar nenhuma resposta do agente."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=-0.125, fb=4.0, decisao="[x_m, b]")

    agente = AgenteFuncao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 0

def test_agente_funcao_detecta_erro_em_fb():
    """Aluno erra o cálculo de f(b)."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # f(2.0) = 4.0, aluno digitou 99.0
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=-0.125, fb=99.0, decisao="[x_m, b]")

    agente = AgenteFuncao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert "`f(b)` está incorreto" in respostas[0].mensagem
    assert "4.000000" in respostas[0].mensagem


def test_agente_funcao_detecta_confusao_fa_por_fb():
    """Aluno coloca f(a) na coluna de f(b)."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # f(b) deveria ser 4.0, aluno digitou -2.0 (que é f(1.0) = f(a))
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=-0.125, fb=-2.0, decisao="[x_m, b]")

    agente = AgenteFuncao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert "é o valor de `f(a)`" in respostas[0].mensagem
    assert "extremo superior" in respostas[0].sugestao