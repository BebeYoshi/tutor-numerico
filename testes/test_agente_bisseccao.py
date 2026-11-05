from app.servico import ServicoTutor
from agents.bisseccao import AgenteBisseccao


def test_agente_bisseccao_detecta_decisao_errada():
    """Aluno escolhe o lado errado, mas os cálculos estão certos."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # f(1.0) = -2.0, f(1.5) = -0.125. Mesmo sinal. A raiz está em [1.5, 2.0].
    # Mas o aluno escolhe [a, x_m] (errado).
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=-0.125, fb=4.0, decisao="[a, x_m]")

    agente = AgenteBisseccao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert respostas[0].severidade == "critical"
    assert "escolha do novo intervalo está incorreta" in respostas[0].mensagem
    assert "têm o mesmo sinal" in respostas[0].sugestao
    assert "Teorema de Bolzano" in respostas[0].sugestao


def test_agente_bisseccao_detecta_intervalo_nao_atualizado():
    """Aluno esquece de mudar o 'a' e o 'b' para a segunda iteração."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # Iteração 1 correta. Decide [x_m, b] -> próximo intervalo deve ser [1.5, 2.0]
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=-0.125, fb=4.0, decisao="[x_m, b]")

    # Iteração 2: Aluno esquece de atualizar e usa [1.0, 2.0] de novo.
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=-0.125, fb=4.0, decisao="[x_m, b]")

    agente = AgenteBisseccao()
    respostas = agente.analisar(servico.sessao)

    # A iteração 1 está correta, então só a iteração 2 deve gerar resposta
    assert len(respostas) == 1
    assert respostas[0].iteracao_alvo == 2
    assert respostas[0].severidade == "warning"
    assert "esqueceu de atualizar" in respostas[0].mensagem


def test_agente_bisseccao_sem_erros_nao_gera_resposta():
    """Se a tabela estiver toda correta, o agente fica quieto."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # Iteração 1 correta
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=-0.125, fb=4.0, decisao="[x_m, b]")
    # Iteração 2 correta
    servico.validar_linha(a=1.5, b=2.0, xm=1.75, fa=-0.125, fxm=1.609375, fb=4.0, decisao="[a, x_m]")

    agente = AgenteBisseccao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 0

def test_agente_bisseccao_detecta_xm_errado():
    """Aluno erra o cálculo do ponto médio."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # xm deveria ser 1.5, mas o aluno digitou 1.4
    servico.validar_linha(a=1.0, b=2.0, xm=1.4, fa=-2.0, fxm=-0.656, fb=4.0, decisao="[x_m, b]")

    agente = AgenteBisseccao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert "x_m` está incorreto" in respostas[0].mensagem
    assert "1.500000" in respostas[0].mensagem
    assert "média aritmética" in respostas[0].sugestao


def test_agente_bisseccao_detecta_parada_prematura():
    """Aluno marca 'Raiz encontrada' antes da hora."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # f(1.5) = -0.125, muito longe de 0. Aluno não deveria parar.
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=-0.125, fb=4.0, decisao="Raiz encontrada")

    agente = AgenteBisseccao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert "marcou 'Raiz encontrada'" in respostas[0].mensagem
    assert "maior que a tolerância" in respostas[0].mensagem


def test_agente_bisseccao_detecta_nao_parada():
    """Aluno continua iterando quando já deveria ter parado."""
    servico = ServicoTutor()
    # f(x) = x - 1 tem raiz exata em x = 1.0
    servico.iniciar_problema("x - 1", 0.0, 2.0, 0.001)

    # xm = 1.0, f(1.0) = 0. Deveria marcar "Raiz encontrada", mas escolhe [x_m, b].
    servico.validar_linha(a=0.0, b=2.0, xm=1.0, fa=-1.0, fxm=0.0, fb=1.0, decisao="[x_m, b]")

    agente = AgenteBisseccao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert "deveria ter marcado" in respostas[0].mensagem
    assert "já está dentro da tolerância" in respostas[0].mensagem

def test_agente_bisseccao_dispara_decisao_errada_mesmo_com_erro_de_calculo():
    """
    Quando há erro de cálculo E decisão errada na mesma linha, o agente
    de bissecção ainda dispara sua mensagem — é o orquestrador (futuro)
    que agrupa e prioriza.
    
    Aqui ele deve detectar que, mesmo com o fxm errado, a escolha correta
    é [x_m, b] (o motor já calculou isso a partir de (a,b) reais).
    """
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)

    # Aluno digitou fxm=0.5 (errado) e escolheu [a, x_m] (o que faria
    # sentido com fxm=0.5). O motor calcula o fxm correto = -0.125 e
    # vê que a escolha correta era [x_m, b].
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=0.5, fb=4.0, decisao="[a, x_m]")

    agente = AgenteBisseccao()
    respostas = agente.analisar(servico.sessao)

    assert len(respostas) == 1
    assert "escolha do novo intervalo está incorreta" in respostas[0].mensagem
    assert "correto era `[x_m, b]`" in respostas[0].mensagem