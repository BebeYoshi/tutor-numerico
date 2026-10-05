import pytest
from core.analisador_funcao import analisador_funcao
from core.analisador_bisseccao import AnalisadorBisseccao


def make_engine():
    f = analisador_funcao("x^3 - x - 2")
    return AnalisadorBisseccao(f, a=1.0, b=2.0, tolerance=0.001)


def test_invalid_interval():
    f = analisador_funcao("x^2 - 2")
    with pytest.raises(ValueError):
        AnalisadorBisseccao(f, a=2.0, b=3.0)  # f(2)>0, f(3)>0 → sem mudança de sinal


def test_expected_step():
    engine = make_engine()
    step = engine.get_expected_step(1.0, 2.0)
    assert abs(step["xm"] - 1.5) < 1e-9
    assert abs(step["fa"] - (-2)) < 1e-9
    assert abs(step["fxm"] - (-0.125)) < 1e-9
    # f(a)*f(xm) = (-2)*(-0.125) = 0.5 > 0 → mantém [xm, b]
    assert step["next_a"] == 1.5
    assert step["next_b"] == 2.0


def test_validate_correct_step():
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.5,
        student_fa=-2.0,
        student_fxm=-0.125,
    )
    assert result["is_correct"] is True
    assert len(result["errors"]) == 0


def test_validate_wrong_xm():
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.4,   # errado
        student_fa=-2.0,
        student_fxm=-0.625,
    )
    assert result["is_correct"] is False
    assert any(e["type"] == "XM_WRONG" for e in result["errors"])


def test_validate_wrong_fa():
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.5,
        student_fa=-99.0,  # errado
        student_fxm=-0.625,
    )
    assert result["is_correct"] is False
    assert any(e["type"] == "FA_WRONG" for e in result["errors"])


def test_history_accumulates():
    engine = make_engine()
    engine.validate_student_step(1.0, 2.0, 1.5, -2.0, -0.625)
    engine.validate_student_step(1.5, 2.0, 1.75, -0.625, 0.5)
    assert len(engine.history) == 2