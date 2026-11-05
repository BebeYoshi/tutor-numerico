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
        student_fb=4.0,
        student_fxm=-0.125,
    )
    assert result["is_correct"] is True
    assert len(result["errors"]) == 0

def test_validate_correct_decision():
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.5,
        student_fa=-2.0,
        student_fb=4.0,
        student_fxm=-0.125,
        student_decision="[x_m, b]",   # correto
    )
    assert result["is_correct"] is True
    assert not any(e["type"] == "DECISAO_ERRADA" for e in result["errors"])


def test_validate_wrong_decision_with_correct_calculations():
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.5,
        student_fa=-2.0,
        student_fb=4.0,
        student_fxm=-0.125,
        student_decision="[a, x_m]",
    )
    assert result["is_correct"] is False
    assert any(e["type"] == "DECISAO_ERRADA" for e in result["errors"])
    calc_error_types = {"XM_WRONG", "FA_WRONG", "FXM_WRONG"}
    assert not any(e["type"] in calc_error_types for e in result["errors"])


def test_validate_correct_decision_with_wrong_calculations():
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.4,            # errado
        student_fa=-2.0,           # correto
        student_fb=4.0,            # correto
        student_fxm=-0.999,        # errado
        student_decision="[x_m, b]",   # decisão certa
    )
    assert result["is_correct"] is False
    assert any(e["type"] == "XM_WRONG" for e in result["errors"])
    assert not any(e["type"] == "DECISAO_ERRADA" for e in result["errors"])

def test_validate_wrong_xm():
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.4,   # errado
        student_fa=-2.0,
        student_fb=4.0,
        student_fxm=-0.656,
    )
    assert result["is_correct"] is False
    tipos = {e["type"] for e in result["errors"]}
    assert tipos == {"XM_WRONG"}


def test_validate_wrong_fa():
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.5,
        student_fa=-99.0,  # errado
        student_fb=4.0,
        student_fxm=-0.125,
    )
    assert result["is_correct"] is False
    assert any(e["type"] == "FA_WRONG" for e in result["errors"])

def test_validate_intervalo_incorreto():
    """Aluno tenta pular uma etapa ou erra o intervalo digitado."""
    engine = make_engine()  # Começa com [1.0, 2.0]
    
    # Primeira etapa (correta): decide manter [x_m, b] -> [1.5, 2.0]
    engine.validate_student_step(1.0, 2.0, 1.5, -2.0, 4.0, -0.125, student_decision="[x_m, b]")
    
    # Segunda etapa: o correto seria [1.5, 2.0], mas o aluno digitou [1.0, 2.0] de novo
    result = engine.validate_student_step(1.0, 2.0, 1.5, -2.0, 4.0, -0.125, student_decision="[x_m, b]")
    
    assert result["is_correct"] is False
    assert any(e["type"] == "INTERVALO_INCORRETO" for e in result["errors"])


def test_caminho_do_aluno_nao_gera_loop():
    """
    Aluno erra o intervalo na etapa 2, mas nas etapas seguintes faz tudo certo
    a partir do intervalo errado dele. O motor não deve puni-lo para sempre.
    """
    engine = make_engine()  # Começa com [1.0, 2.0]
    
    # Etapa 1 (correta): decide manter [x_m, b] -> [1.5, 2.0]
    engine.validate_student_step(1.0, 2.0, 1.5, -2.0, 4.0, -0.125, student_decision="[x_m, b]")
    
    # Etapa 2 (errada): Aluno digita [1.0, 2.0] de novo (erro de sequência).
    # Ele decide [a, x_m] -> o novo intervalo dele passa a ser [1.0, 1.5]
    engine.validate_student_step(1.0, 2.0, 1.5, -2.0, 4.0, -0.125, student_decision="[a, x_m]")
    
    # Etapa 3: Aluno agora usa [1.0, 1.5] e faz tudo certo.
    # O motor deve aceitar (Caminho do Aluno), sem acusar INTERVALO_INCORRETO de novo.
    # f(1.25) = 1.25^3 - 1.25 - 2 = -1.296875
    result = engine.validate_student_step(
        1.0, 1.5, 1.25, -2.0, -0.125, -1.296875, student_decision="[x_m, b]"
    )
    
    assert result["is_correct"] is True
    assert not any(e["type"] == "INTERVALO_INCORRETO" for e in result["errors"])

def test_history_accumulates():
    engine = make_engine()
    engine.validate_student_step(1.0, 2.0, 1.5, -2.0, 4.0, -0.125)
    engine.validate_student_step(1.5, 2.0, 1.75, -0.625, 4.0, 1.609375)
    assert len(engine.history) == 2

def test_validate_wrong_fb():
    """Aluno calcula f(b) errado — deve disparar FB_WRONG."""
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.5,
        student_fa=-2.0,
        student_fb=99.0,   # errado — o certo é f(2.0) = 4.0
        student_fxm=-0.125,
    )
    tipos = {e["type"] for e in result["errors"]}
    assert tipos == {"FB_WRONG"}


def test_validate_fb_correto_nao_dispara_erro():
    """f(b) correto não deve gerar FB_WRONG."""
    engine = make_engine()
    result = engine.validate_student_step(
        student_a=1.0,
        student_b=2.0,
        student_xm=1.5,
        student_fa=-2.0,
        student_fb=4.0,   # correto
        student_fxm=-0.125,
    )
    assert result["is_correct"] is True
    assert not any(e["type"] == "FB_WRONG" for e in result["errors"])