from typing import Callable, List, Dict, Any


class AnalisadorBisseccao:
    """
    Motor que mantém o estado correto da bissecção para comparação.
    Não mostra a resposta ao aluno; apenas valida o que ele digita.
    """

    def __init__(self, f: Callable, a: float, b: float, tolerance: float = 1e-6):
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

    def validate_student_step(
        self,
        student_a: float,
        student_b: float,
        student_xm: float,
        student_fa: float,
        student_fxm: float,
    ) -> Dict[str, Any]:
        """Compara o que o aluno digitou com o esperado."""
        expected = self.get_expected_step(student_a, student_b)

        errors = []
        warnings = []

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

        if abs(student_fxm - expected["fxm"]) > 1e-6:
            errors.append({
                "type": "FXM_WRONG",
                "message": (
                    f"f(x_m) incorreto. Esperado: {expected['fxm']:.6f}, "
                    f"você digitou: {student_fxm}"
                ),
            })

        if expected["sign_fa_fxm"] < 0:
            warnings.append({
                "type": "SIGN_CHECK_HINT",
                "message": "f(a) e f(x_m) têm sinais opostos → o zero está em [a, x_m]",
            })

        self.history.append({
            "a": student_a,
            "b": student_b,
            "xm": student_xm,
            "correct": len(errors) == 0,
            "errors": errors,
        })

        return {
            "expected": expected,
            "errors": errors,
            "warnings": warnings,
            "is_correct": len(errors) == 0,
        }