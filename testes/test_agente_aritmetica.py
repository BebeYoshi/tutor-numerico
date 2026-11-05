from app.servico import ServicoTutor
from agents.aritmetica import AgenteAritmetica


def test_agente_aritmetica_detecta_erro_de_expressao():
    """Aluno monta a expressão errada na calculadora e usa o resultado na tabela."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)
    
    # Aluno tenta calcular f(1.5), mas digita errado (sinal trocado no 2)
    servico.registrar_calculo("1.5^3 - 1.5 + 2", 3.875)
    
    # Aluno coloca 3.875 na tabela (achando que é o f(1.5))
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=3.875, fb=4.0, decisao="[a, x_m]")
    
    agente = AgenteAritmetica()
    respostas = agente.analisar(servico.sessao)
    
    assert len(respostas) > 0
    assert respostas[0].severidade == "warning"
    assert "1.5^3 - 1.5 + 2" in respostas[0].mensagem
    assert "3.875" in respostas[0].mensagem


def test_agente_aritmetica_detecta_erro_de_transcricao():
    """Aluno calcula certo na calculadora, mas copia errado para a tabela."""
    servico = ServicoTutor()
    servico.iniciar_problema("x^3 - x - 2", 1.0, 2.0, 0.001)
    
    # Aluno calcula CORRETAMENTE o f(1.5) na calculadora
    servico.registrar_calculo("1.5^3 - 1.5 - 2", -0.125)
    
    # Mas na tabela, ele esquece o sinal negativo e coloca 0.125
    servico.validar_linha(a=1.0, b=2.0, xm=1.5, fa=-2.0, fxm=0.125, fb=4.0, decisao="[x_m, b]")
    
    agente = AgenteAritmetica()
    respostas = agente.analisar(servico.sessao)
    
    assert len(respostas) > 0
    assert respostas[0].severidade == "critical"
    assert "erro de cópia" in respostas[0].sugestao