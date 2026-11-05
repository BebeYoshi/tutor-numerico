from typing import List
from agents.base import BaseAgent, AgentResponse
from core.models import SessaoProblema


class AgenteFuncao(BaseAgent):
    @property
    def nome(self) -> str:
        return "Agente de Função"

    def analisar(self, sessao: SessaoProblema) -> List[AgentResponse]:
        respostas = []
        
        for passo in sessao.passos:
            iteracao = passo["iteracao"]
            erros = passo.get("erros_detectados", [])
            
            for erro in erros:
                if erro["type"] == "FA_WRONG":
                    val_real = sessao.funcao(passo["a"])
                    respostas.append(AgentResponse(
                        agente=self.nome,
                        severidade="warning",
                        mensagem=(
                            f"Na iteração {iteracao}, o valor de `f(a)` está incorreto. "
                            f"Para `a = {passo['a']}`, o correto é `{val_real:.6f}`, "
                            f"mas você digitou `{passo['fa']}`."
                        ),
                        sugestao=(
                            "Revise a substituição do valor de `a` na sua função. "
                            "Lembre-se de respeitar a ordem das operações (potenciação antes de soma/subtração) "
                            "e os sinais negativos."
                        ),
                        iteracao_alvo=iteracao
                    ))
                
                elif erro["type"] == "FXM_WRONG":
                    val_real = sessao.funcao(passo["xm"])
                    msg = (
                        f"Na iteração {iteracao}, o valor de `f(x_m)` está incorreto. "
                        f"Para `x_m = {passo['xm']}`, o correto é `{val_real:.6f}`, "
                        f"mas você digitou `{passo['fxm']}`."
                    )
                    dica = (
                        "Verifique como você está substituindo o `x_m` na função. "
                        "Confira se não esqueceu nenhum termo ou errou algum expoente."
                    )
                    
                    # Tenta identificar se o aluno confundiu os pontos (a, b ou xm)
                    fa = sessao.funcao(passo["a"])
                    fb = sessao.funcao(passo["b"])
                    
                    if abs(passo["fxm"] - fa) < 1e-6:
                        msg += f" Notei que `{passo['fxm']}` é o valor de `f(a)`."
                        dica = "Cuidado para não confundir os pontos! O `x_m` é o ponto médio, não o extremo `a`."
                    elif abs(passo["fxm"] - fb) < 1e-6:
                        msg += f" Notei que `{passo['fxm']}` é o valor de `f(b)`."
                        dica = "Cuidado para não confundir os pontos! O `x_m` é o ponto médio, não o extremo `b`."
                    elif abs(passo["fxm"] - passo["fa"]) < 1e-6:
                        msg += " Notei que você repetiu o valor de `f(a)` aqui."
                        dica = "Você calculou o valor no ponto `a` de novo. Lembre-se de calcular no novo ponto `x_m`."

                    respostas.append(AgentResponse(
                        agente=self.nome,
                        severidade="warning",
                        mensagem=msg,
                        sugestao=dica,
                        iteracao_alvo=iteracao
                    ))

                elif erro["type"] == "FB_WRONG":
                    val_real = sessao.funcao(passo["b"])
                    msg = (
                        f"Na iteração {iteracao}, o valor de `f(b)` está incorreto. "
                        f"Para `b = {passo['b']}`, o correto é `{val_real:.6f}`, "
                        f"mas você digitou `{passo['fb']}`."
                    )
                    dica = (
                        "Verifique como você está substituindo o `b` na função. "
                        "Confira a ordem das operações e os sinais negativos."
                    )

                    # Tenta identificar confusão com outros pontos
                    fa = sessao.funcao(passo["a"])
                    fxm = sessao.funcao(passo["xm"])

                    if abs(passo["fb"] - fa) < 1e-6:
                        msg += f" Notei que `{passo['fb']}` é o valor de `f(a)`."
                        dica = (
                            "Cuidado para não confundir os pontos! O `b` é o "
                            "extremo superior do intervalo, não o `a`."
                        )
                    elif abs(passo["fb"] - fxm) < 1e-6:
                        msg += f" Notei que `{passo['fb']}` é o valor de `f(x_m)`."
                        dica = (
                            "Cuidado para não confundir os pontos! O `b` é o "
                            "extremo superior, não o ponto médio `x_m`."
                        )

                    respostas.append(AgentResponse(
                        agente=self.nome,
                        severidade="warning",
                        mensagem=msg,
                        sugestao=dica,
                        iteracao_alvo=iteracao
                    ))
                    
        return respostas