from typing import List
from agents.base import BaseAgent, AgentResponse
from core.models import SessaoProblema


class AgenteAritmetica(BaseAgent):
    @property
    def nome(self) -> str:
        return "Agente de Aritmética"

    def analisar(self, sessao: SessaoProblema) -> List[AgentResponse]:
        respostas = []
        
        for passo in sessao.passos:
            iteracao = passo["iteracao"]
            
            # Pega os cálculos que o aluno fez na calculadora durante esta iteração
            calcs = [c for c in sessao.historico_calculadora if c.get("passo_atual") == iteracao]
            
            # Valores esperados baseados nos inputs do PRÓPRIO aluno
            # (para não misturar com o Agente de Bissecção, que checa a sequência)
            a, b, xm = passo["a"], passo["b"], passo["xm"]
            
            campos = {
                "x_m": {"valor": passo["xm"], "real": (a + b) / 2},
                "f(a)": {"valor": passo["fa"], "real": sessao.funcao(a)},
                "f(x_m)": {"valor": passo["fxm"], "real": sessao.funcao(xm)},
                "f(b)": {"valor": passo["fb"], "real": sessao.funcao(b)},
            }
            
            for nome_campo, dados in campos.items():
                val_tabela = dados["valor"]
                val_real = dados["real"]
                
                # Se o campo na tabela está errado (tolerância de 1e-6)
                if abs(val_tabela - val_real) > 1e-6:
                    # 1. O aluno usou a calculadora e o resultado bate com o valor errado?
                    calc_errado = next((
                        c for c in calcs 
                        if isinstance(c["resultado"], float) and abs(c["resultado"] - val_tabela) < 1e-6
                    ), None)
                    
                    # 2. O aluno calculou o valor certo na calculadora, mas copiou errado?
                    calc_certo = next((
                        c for c in calcs 
                        if isinstance(c["resultado"], float) and abs(c["resultado"] - val_real) < 1e-6
                    ), None)
                    
                    if calc_errado:
                        respostas.append(AgentResponse(
                            agente=self.nome,
                            severidade="warning",
                            mensagem=(
                                f"Na iteração {iteracao}, no campo `{nome_campo}`, você calculou "
                                f"`{calc_errado['expressao']}` na calculadora e obteve `{val_tabela}`. "
                                f"Porém, o valor correto é `{val_real:.6f}`."
                            ),
                            sugestao=(
                                "Verifique se você digitou a expressão corretamente na calculadora. "
                                "Pode haver um erro de sinal, soma ou multiplicação."
                            ),
                            iteracao_alvo=iteracao
                        ))
                    elif calc_certo:
                        respostas.append(AgentResponse(
                            agente=self.nome,
                            severidade="critical",
                            mensagem=(
                                f"Na iteração {iteracao}, no campo `{nome_campo}`, sua calculadora "
                                f"mostra que você obteve o valor correto `{val_real:.6f}`, "
                                f"mas na tabela você digitou `{val_tabela}`."
                            ),
                            sugestao=(
                                "Parece que houve um erro de cópia da calculadora para a tabela. "
                                "Verifique o sinal ou os dígitos."
                            ),
                            iteracao_alvo=iteracao
                        ))
                    # Se não encontrar o cálculo, não faz nada. Deixa pro Agente de Função.

        return respostas