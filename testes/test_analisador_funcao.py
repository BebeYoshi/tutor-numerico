import pytest
from core.analisador_funcao import analisador_funcao


def test_simple_polynomial():
    f = analisador_funcao("x^2 - 2")
    assert abs(f(0) - (-2)) < 1e-9
    assert abs(f(2) - 2) < 1e-9


def test_xor_notation():
    f = analisador_funcao("x**3 - x - 2")
    assert abs(f(2) - 4) < 1e-9


def test_unicode_exponent():
    f = analisador_funcao("x² - 2")
    assert abs(f(3) - 7) < 1e-9


def test_trig_function():
    import math
    f = analisador_funcao("sin(x)")
    assert abs(f(math.pi / 2) - 1) < 1e-9


def test_invalid_function():
    with pytest.raises(ValueError):
        analisador_funcao("")
    with pytest.raises(ValueError):
        analisador_funcao("x + * 2")