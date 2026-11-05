import streamlit as st
import sympy as sp
from core.logger_sessao import acao_log


def _calcular():
    """Avalia a expressão atual do display (aceita vírgula ou ponto)."""
    atual = st.session_state.calc_display_input or ""
    if not atual.strip() or atual == "Erro":
        return

    # Normaliza vírgula para ponto antes de avaliar
    expr = atual.replace(",", ".")

    try:
        # O SymPy avalia expressões matemáticas com segurança
        resultado_sympy = sp.sympify(expr)
        resultado = float(resultado_sympy.evalf())
        
        # Verifica se o resultado é um número válido (não infinito ou NaN)
        if resultado != resultado or resultado in (float('inf'), float('-inf')):
            raise ValueError("Resultado inválido")

        st.session_state.calc_display_input = str(resultado)
        acao_log("calculadora", "calcular", {
            "expressao": atual,
            "resultado": resultado,
        })
        if hasattr(st.session_state, "servico"):
            st.session_state.servico.registrar_calculo(atual, resultado)
    except Exception as e:
        st.session_state.calc_display_input = "Erro"
        acao_log("calculadora", "erro", {
            "expressao": atual,
            "erro": str(e),
        })
        if hasattr(st.session_state, "servico"):
            st.session_state.servico.registrar_calculo(atual, "Erro")


def _ao_commitar():
    """Callback do text_input — dispara cálculo no Enter ou blur."""
    _calcular()


def _processar_botao(botao: str):
    """Callback dos botões de entrada (números, operadores, =, C)."""
    atual = st.session_state.calc_display_input or ""
    if atual == "Erro":
        atual = ""

    if botao == "=":
        _calcular()
        return

    if botao == "C":
        st.session_state.calc_display_input = ""
        acao_log("calculadora", "limpar", {"display": ""})
        return

    st.session_state.calc_display_input = atual + botao
    acao_log("calculadora", "entrada", {
        "botao": botao,
        "display": st.session_state.calc_display_input,
    })


def render_calculadora_sidebar():
    st.sidebar.markdown("---")
    st.sidebar.subheader("🧮 Calculadora")

    if "calc_display_input" not in st.session_state:
        st.session_state.calc_display_input = ""

    st.sidebar.text_input(
        "Display",
        key="calc_display_input",
        label_visibility="collapsed",
        placeholder="Digite ou use os botões",
        on_change=_ao_commitar,
    )

    botoes = [
        ["7", "8", "9", "/"],
        ["4", "5", "6", "*"],
        ["1", "2", "3", "-"],
        ["0", ".", "=", "+"],
    ]

    for linha in botoes:
        cols = st.sidebar.columns(4)
        for i, botao in enumerate(linha):
            cols[i].button(
                botao,
                key=f"calc_{botao}",
                use_container_width=True,
                on_click=_processar_botao,
                args=(botao,),
            )

    st.sidebar.button(
        "Limpar (C)",
        use_container_width=True,
        key="calc_clear",
        on_click=_processar_botao,
        args=("C",),
    )

    st.sidebar.caption(
        "Digite a expressão e pressione **Enter**, ou clique em **=**. "
        "Aceita vírgula ou ponto como separador decimal."
    )