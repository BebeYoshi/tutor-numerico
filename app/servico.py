from core.models import SessaoProblema
from core.analisador_funcao import analisador_funcao
from core.analisador_bisseccao import AnalisadorBisseccao
from core.logger_sessao import acao_log

class ServicoTutor:
    def __init__(self):
        self.engine = None
        self.sessao = None

    def registrar_calculo(self, expressao: str, resultado: float | str):
        """Salva o cálculo feito na calculadora para que o Agente de Aritmética possa analisar."""
        if self.sessao:
            self.sessao.historico_calculadora.append({
                "expressao": expressao,
                "resultado": resultado,
                "passo_atual": len(self.sessao.passos) + 1
            })

    def iniciar_problema(self, funcao_str: str, a: float, b: float, tol: float):
        """Inicia uma nova sessão e prepara o motor de bissecção."""
        f = analisador_funcao(funcao_str)
        self.engine = AnalisadorBisseccao(f, a, b, tol)
        self.sessao = SessaoProblema(
            funcao_str=funcao_str,
            funcao=f,
            a_inicial=a,
            b_inicial=b,
            tolerancia=tol
        )
        acao_log("workspace", "iniciar", {
            "funcao": funcao_str, "a0": a, "b0": b, "tolerancia": tol
        })

    def validar_linha(self, a: float, b: float, xm: float, 
                      fa: float, fxm: float, fb: float, decisao: str) -> dict:
        """Valida a linha e, se correta ou não, adiciona ao histórico da sessão."""
        if not self.engine or not self.sessao:
            raise ValueError("Nenhum problema configurado.")

        validacao = self.engine.validate_student_step(
            student_a=a, student_b=b, student_xm=xm,
            student_fa=fa, student_fb=fb, student_fxm=fxm,
            student_decision=decisao
        )

        # Monta o passo e salva na sessão (para os agentes lerem depois)
        passo = {
            "iteracao": len(self.sessao.passos) + 1,
            "a": a, "b": b, "xm": xm,
            "fa": fa, "fxm": fxm, "fb": fb,
            "decisao": decisao,
            "erros_detectados": validacao["errors"],
            "correto": validacao["is_correct"]
        }
        self.sessao.adicionar_passo(passo)

        acao_log("workspace", "adicionar_linha", passo)

        return validacao