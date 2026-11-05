from typing import List
from agents.base import BaseAgent, AgentResponse
from core.models import SessaoProblema


class AgenteBisseccao(BaseAgent):
    @property
    def nome(self) -> str:
        return "Agente de Bissecção"

    def _escolha_correta(self, passo, sessao):
        """Recomputa a escolha correta a partir dos dados do passo."""
        a = passo["a"]
        b = passo["b"]
        xm_correto = (a + b) / 2
        fa_correto = sessao.funcao(a)
        fxm_correto = sessao.funcao(xm_correto)
        if fxm_correto != fxm_correto or fa_correto != fa_correto:
            return None
        if abs(fxm_correto) < sessao.tolerancia:
            return "Raiz encontrada"
        if fa_correto * fxm_correto < 0:
            return "[a, x_m]"
        return "[x_m, b]"

    def analisar(self, sessao: SessaoProblema) -> List[AgentResponse]:
        respostas = []

        for passo in sessao.passos:
            iteracao = passo["iteracao"]
            erros = passo.get("erros_detectados", [])

            for erro in erros:
                if erro["type"] == "XM_WRONG":
                    xm_correto = (passo["a"] + passo["b"]) / 2
                    respostas.append(AgentResponse(
                        agente=self.nome,
                        severidade="warning",
                        mensagem=(
                            f"Na iteração {iteracao}, o valor de `x_m` está incorreto. "
                            f"Para o intervalo `[{passo['a']}, {passo['b']}]`, o correto é "
                            f"`x_m = ({passo['a']} + {passo['b']}) / 2 = {xm_correto:.6f}`, "
                            f"mas você digitou `{passo['xm']}`."
                        ),
                        sugestao=(
                            "O ponto médio `x_m` é sempre a média aritmética dos extremos do "
                            "intervalo: `x_m = (a + b) / 2`. Verifique se somou e dividiu "
                            "corretamente."
                        ),
                        iteracao_alvo=iteracao
                    ))

                elif erro["type"] == "DECISAO_ERRADA":
                    escolha_correta = self._escolha_correta(passo, sessao)
                    if escolha_correta is None:
                        continue  # NaN: outro agente trata

                    escolha_aluno = passo["decisao"]
                    fa = passo["fa"]
                    fxm = passo["fxm"]

                    # Caso 1: parou cedo demais
                    if escolha_aluno == "Raiz encontrada" and escolha_correta != "Raiz encontrada":
                        respostas.append(AgentResponse(
                            agente=self.nome,
                            severidade="warning",
                            mensagem=(
                                f"Na iteração {iteracao}, você marcou 'Raiz encontrada', "
                                f"mas `|f(x_m)| = {abs(fxm):.6f}` ainda é maior que a "
                                f"tolerância (`{sessao.tolerancia}`)."
                            ),
                            sugestao=(
                                "Você só deve marcar 'Raiz encontrada' quando `|f(x_m)|` for "
                                "menor que a tolerância. Continue iterando até chegar lá!"
                            ),
                            iteracao_alvo=iteracao
                        ))

                    # Caso 2: não parou quando deveria
                    elif escolha_aluno != "Raiz encontrada" and escolha_correta == "Raiz encontrada":
                        respostas.append(AgentResponse(
                            agente=self.nome,
                            severidade="warning",
                            mensagem=(
                                f"Na iteração {iteracao}, você deveria ter marcado "
                                f"'Raiz encontrada'. `|f(x_m)| = {abs(fxm):.6f}` já está "
                                f"dentro da tolerância (`{sessao.tolerancia}`)."
                            ),
                            sugestao=(
                                "Quando `|f(x_m)|` é menor que a tolerância, o método "
                                "convergiu. Você pode marcar 'Raiz encontrada'."
                            ),
                            iteracao_alvo=iteracao
                        ))

                    # Caso 3: escolheu o lado errado
                    else:
                        fa_correto = sessao.funcao(passo["a"])
                        xm_correto = (passo["a"] + passo["b"]) / 2
                        fxm_correto = sessao.funcao(xm_correto)

                        if fa_correto * fxm_correto < 0:
                            explicacao = (
                                f"Note que `f(a) = {fa_correto:.6f}` e "
                                f"`f(x_m) = {fxm_correto:.6f}` têm sinais opostos. "
                                f"Pelo Teorema de Bolzano, a raiz está neste subintervalo. "
                                f"Portanto, a escolha correta era `[a, x_m]`."
                            )
                        else:
                            explicacao = (
                                f"Note que `f(a) = {fa_correto:.6f}` e "
                                f"`f(x_m) = {fxm_correto:.6f}` têm o mesmo sinal. "
                                f"Pelo Teorema de Bolzano, a raiz não pode estar neste "
                                f"subintervalo. Ela deve estar no outro lado, em `[x_m, b]`."
                            )

                        respostas.append(AgentResponse(
                            agente=self.nome,
                            severidade="critical",
                            mensagem=(
                                f"Na iteração {iteracao}, a escolha do novo intervalo está "
                                f"incorreta. Você marcou `{escolha_aluno}`, mas o correto era "
                                f"`{escolha_correta}`."
                            ),
                            sugestao=(
                                f"{explicacao} Lembre-se: a bissecção sempre mantém o "
                                f"subintervalo onde ocorre a mudança de sinal."
                            ),
                            iteracao_alvo=iteracao
                        ))

                elif erro["type"] == "INTERVALO_INCORRETO":
                    respostas.append(AgentResponse(
                        agente=self.nome,
                        severidade="warning",
                        mensagem=(
                            f"Na iteração {iteracao}, você usou o intervalo "
                            f"`[{passo['a']}, {passo['b']}]`, mas ele não corresponde ao "
                            f"resultado da sua decisão anterior. Você se esqueceu de "
                            f"atualizar os valores de `a` ou `b`?"
                        ),
                        sugestao=(
                            "Após escolher o novo intervalo, os valores de `a` e `b` para "
                            "a próxima linha da tabela mudam. O `a` vira o antigo `a` ou o "
                            "antigo `x_m`, e o `b` vira o antigo `x_m` ou o antigo `b`."
                        ),
                        iteracao_alvo=iteracao
                    ))

        return respostas