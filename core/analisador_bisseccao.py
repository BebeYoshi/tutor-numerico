from typing import Callable, List, Dict, Any


class AnalisadorBisseccao:
    """
    Motor que mantém o estado correto da bissecção para comparação.
    Não mostra a resposta ao aluno; apenas valida o que ele digita.
    """

    def __init__(self, f: Callable, a: float, b: float, tolerance: float = 1e-6):
        self.current_a = a
        self.current_b = b
        self.f = f
        self.tolerance = tolerance
        self.initial_a = a
        self.initial_b = b
        self.history: List[Dict[str, Any]] = []

        fa, fb = self._safe_eval(a), self._safe_eval(b)

        if fa != fa or fb != fb:
            raise ValueError("Não foi possível avaliar f(a) ou f(b).")

        if fa * fb >= 0:
            raise ValueError(
                f"f(a) e f(b) devem ter sinais opostos. "
                f"f({a}) = {fa:.6f}, f({b}) = {fb:.6f}"
            )

    def _safe_eval(self, x: float) -> float:
        try:
            return float(self.f(x))
        except Exception:
            return float("nan")

    def get_expected_step(self, a: float, b: float) -> Dict[str, Any]:
        """Retorna o passo esperado para um dado [a, b]."""
        xm = (a + b) / 2
        fa = self._safe_eval(a)
        fxm = self._safe_eval(xm)
        fb = self._safe_eval(b)

        if fa * fxm < 0:
            next_a, next_b = a, xm
        elif fa * fxm > 0:
            next_a, next_b = xm, b
        else:
            next_a, next_b = xm, xm

        return {
            "a": a,
            "b": b,
            "xm": xm,
            "fa": fa,
            "fxm": fxm,
            "fb": fb,
            "sign_fa_fxm": fa * fxm,
            "next_a": next_a,
            "next_b": next_b,
            "error": abs(next_b - next_a),
            "is_root": abs(fxm) < self.tolerance,
        }

    def _expected_choice(self, expected: Dict[str, Any]) -> str:
        """Dado o passo esperado, qual decisão o aluno deveria tomar?"""
        if expected["is_root"]:
            return "Raiz encontrada"
        if expected["next_a"] == expected["a"]:
            return "[a, x_m]"
        return "[x_m, b]"

    def validate_student_step(
        self,
        student_a: float,
        student_b: float,
        student_xm: float,
        student_fa: float,
        student_fb: float,
        student_fxm: float,
        student_decision: str = None,
    ) -> Dict[str, Any]:
        """Compara o que o aluno digitou com o esperado."""
        expected = self.get_expected_step(student_a, student_b)

        errors = []
        warnings = []

        if abs(student_a - self.current_a) > 1e-9 or abs(student_b - self.current_b) > 1e-9:
            errors.append({
                "type": "INTERVALO_INCORRETO",
                "message": (
                    f"Intervalo fora de sequência. Para esta iteração, "
                    f"você deveria usar [{self.current_a}, {self.current_b}], "
                    f"mas digitou [{student_a}, {student_b}]."
                ),
            })

        if abs(student_xm - expected["xm"]) > 1e-9:
            errors.append({
                "type": "XM_WRONG",
                "message": (
                    f"x_m incorreto. Esperado: {expected['xm']:.6f}, "
                    f"você digitou: {student_xm}"
                ),
            })

        if abs(student_fa - expected["fa"]) > 1e-6:
            errors.append({
                "type": "FA_WRONG",
                "message": (
                    f"f(a) incorreto. Esperado: {expected['fa']:.6f}, "
                    f"você digitou: {student_fa}"
                ),
            })

        # Compara f(x_m) contra f(student_xm) — valida a ARITMÉTICA
        # do aluno no ponto que ele mesmo digitou, não no ponto correto.
        # Separa "errou x_m" (conceito) de "errou f(x_m)" (aritmética).
        fxm_no_ponto_do_aluno = self._safe_eval(student_xm)

        if fxm_no_ponto_do_aluno != fxm_no_ponto_do_aluno:  # NaN
            errors.append({
                "type": "FXM_WRONG",
                "message": (
                    f"Não foi possível avaliar f({student_xm}) — "
                    f"o valor pode estar fora do domínio da função."
                ),
            })
        elif abs(student_fxm - fxm_no_ponto_do_aluno) > 1e-6:
            errors.append({
                "type": "FXM_WRONG",
                "message": (
                    f"f(x_m) incorreto. f({student_xm}) = "
                    f"{fxm_no_ponto_do_aluno:.6f}, "
                    f"você digitou: {student_fxm}"
                ),
            })

                # Compara f(b) contra f(student_b) — consistente com a lógica de FXM
        fb_no_ponto_do_aluno = self._safe_eval(student_b)

        if fb_no_ponto_do_aluno != fb_no_ponto_do_aluno:  # NaN
            errors.append({
                "type": "FB_WRONG",
                "message": (
                    f"Não foi possível avaliar f({student_b}) — "
                    f"o valor pode estar fora do domínio da função."
                ),
            })
        elif abs(student_fb - fb_no_ponto_do_aluno) > 1e-6:
            errors.append({
                "type": "FB_WRONG",
                "message": (
                    f"f(b) incorreto. f({student_b}) = "
                    f"{fb_no_ponto_do_aluno:.6f}, "
                    f"você digitou: {student_fb}"
                ),
            })

        if expected["sign_fa_fxm"] < 0:
            warnings.append({
                "type": "SIGN_CHECK_HINT",
                "message": "f(a) e f(x_m) têm sinais opostos → o zero está em [a, x_m]",
            })

        if student_decision is not None:
            correct_choice = self._expected_choice(expected)
            if student_decision != correct_choice:
                errors.append({
                    "type": "DECISAO_ERRADA",
                    "message": (
                        f"Intervalo escolhido incorreto. Você marcou "
                        f"'{student_decision}', mas o correto é "
                        f"'{correct_choice}'."
                    ),
                })

        self.history.append({
            "a": student_a,
            "b": student_b,
            "xm": student_xm,
            "decision": student_decision,
            "correct": len(errors) == 0,
            "errors": errors,
        })

        # No final de validate_student_step, antes do return:
        if student_decision == "[a, x_m]":
            self.current_a = student_a
            self.current_b = student_xm
        elif student_decision == "[x_m, b]":
            self.current_a = student_xm
            self.current_b = student_b
        # Se for "Raiz encontrada", mantém como está (fim da tabela)

        return {
            "expected": expected,
            "errors": errors,
            "warnings": warnings,
            "is_correct": len(errors) == 0,
        }