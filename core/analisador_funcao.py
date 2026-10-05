import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    convert_xor,
    implicit_multiplication_application,
)

TRANSFORMS = standard_transformations + (
    convert_xor,
    implicit_multiplication_application,
)

SAFE_FUNCS = {
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "exp": sp.exp,
    "log": sp.log,
    "sqrt": sp.sqrt,
    "abs": sp.Abs,
}


def analisador_funcao(expr_str: str):
    """
    Recebe uma string de função (ex: 'x^2 - 2') e retorna uma função Python
    avaliável (Callable[[float], float]).
    """
    if not expr_str or not expr_str.strip():
        raise ValueError("A função não pode estar vazia.")

    expr_str = expr_str.strip()
    expr_str = expr_str.replace("^", "**")
    expr_str = expr_str.replace("³", "**3")
    expr_str = expr_str.replace("²", "**2")

    x = sp.Symbol("x")

    try:
        expr = parse_expr(
            expr_str,
            local_dict={"x": x, **SAFE_FUNCS},
            transformations=TRANSFORMS,
        )
        return sp.lambdify(x, expr, modules=["math"])
    except Exception as e:
        raise ValueError(f"Não foi possível interpretar a função: {e}")