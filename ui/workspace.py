import streamlit as st
import pandas as pd
from core.analisador_funcao import analisador_funcao
from core.analisador_bisseccao import AnalisadorBisseccao
from core.logger_sessao import acao_log
from ui.campos import campo_numerico, parse_numero


def _adicionar_linha():
    """Callback do botão Adicionar Linha. Roda ANTES do rerender."""
    engine = st.session_state.bisection_engine
    if engine is None:
        return

    a = parse_numero(st.session_state.ws_a)
    b = parse_numero(st.session_state.ws_b)
    xm = parse_numero(st.session_state.ws_xm)
    fa = parse_numero(st.session_state.ws_fa)
    fxm = parse_numero(st.session_state.ws_fxm)
    fb = parse_numero(st.session_state.ws_fb)
    decisao = st.session_state.ws_decisao

    if None in (a, b, xm, fa, fxm, fb):
        st.session_state.ultima_validacao = {
            "errors": [{
                "message": (
                    "Preencha todos os campos com números válidos "
                    "(use vírgula ou ponto como separador decimal)."
                )
            }],
            "is_correct": False,
        }
        return

    validacao = engine.validate_student_step(a, b, xm, fa, fxm)

    acao_log("workspace", "adicionar_linha", {
        "a": a,
        "b": b,
        "xm": xm,
        "fa": fa,
        "fxm": fxm,
        "fb": fb,
        "decisao": decisao,
        "erros": validacao["errors"],
        "correto": validacao["is_correct"],
    })

    st.session_state.table_rows.append({
        "Iteração": len(st.session_state.table_rows) + 1,
        "a": a,
        "b": b,
        "x_m": xm,
        "f(a)": fa,
        "f(x_m)": fxm,
        "f(b)": fb,
        "Decisão": decisao,
    })

    st.session_state.ultima_validacao = validacao

    if validacao["is_correct"]:
        st.session_state.ws_a = "0"
        st.session_state.ws_b = "0"
        st.session_state.ws_xm = "0"
        st.session_state.ws_fa = "0"
        st.session_state.ws_fxm = "0"
        st.session_state.ws_fb = "0"


def render_workspace():
    st.title("📐 Método da Bissecção")

    if "bisection_engine" not in st.session_state:
        st.session_state.bisection_engine = None
    if "table_rows" not in st.session_state:
        st.session_state.table_rows = []
    if "ultima_validacao" not in st.session_state:
        st.session_state.ultima_validacao = None

    # --- Configuração do Problema ---
    with st.expander("⚙️ Configurar Problema", expanded=True):
        col1, col2 = st.columns(2)

        with col1:
            func_str = st.text_input(
                "Função f(x)",
                value="x^3 - x - 2",
                key="func_input",
            )
            a0 = campo_numerico(
                "Intervalo inicial a₀", "a0_input", default=1.0
            )
            b0 = campo_numerico(
                "Intervalo inicial b₀", "b0_input", default=2.0
            )

        with col2:
            tolerancia = campo_numerico(
                "Tolerância", "tol_input", default=0.001
            )
            if st.button("Iniciar / Reiniciar", use_container_width=True):
                if a0 is None or b0 is None or tolerancia is None:
                    st.error(
                        "Preencha a₀, b₀ e tolerância com números válidos "
                        "(use vírgula ou ponto)."
                    )
                else:
                    try:
                        f = analisador_funcao(func_str)
                        engine = AnalisadorBisseccao(f, a0, b0, tolerancia)
                        st.session_state.bisection_engine = engine
                        st.session_state.table_rows = []
                        st.session_state.ultima_validacao = None
                        st.success("Problema configurado com sucesso!")
                        acao_log("workspace", "iniciar", {
                            "funcao": func_str,
                            "a0": a0,
                            "b0": b0,
                            "tolerancia": tolerancia,
                        })
                    except ValueError as e:
                        st.error(str(e))

    # --- Tabela de Iterações ---
    if st.session_state.bisection_engine:
        st.subheader("📊 Tabela de Iterações")

        if st.session_state.table_rows:
            df = pd.DataFrame(st.session_state.table_rows)
            st.dataframe(df, use_container_width=True)
        else:
            st.info(
                "Nenhuma iteração registrada ainda. "
                "Use o formulário abaixo."
            )

        st.subheader("➕ Adicionar Iteração")

        if st.session_state.ultima_validacao is not None:
            val = st.session_state.ultima_validacao
            if val["errors"]:
                for err in val["errors"]:
                    st.warning(f"⚠️ {err['message']}")
            else:
                st.success("✅ Valores consistentes com o esperado!")

        col1, col2, col3 = st.columns(3)

        with col1:
            campo_numerico("a", "ws_a")
            campo_numerico("b", "ws_b")

        with col2:
            campo_numerico("x_m", "ws_xm")
            campo_numerico("f(a)", "ws_fa")

        with col3:
            campo_numerico("f(x_m)", "ws_fxm")
            campo_numerico("f(b)", "ws_fb")

        st.selectbox(
            "Decisão (novo intervalo)",
            ["[a, x_m]", "[x_m, b]", "Raiz encontrada"],
            key="ws_decisao",
        )

        st.button(
            "Adicionar Linha",
            use_container_width=True,
            on_click=_adicionar_linha,
        )

        if st.button("Limpar Tabela"):
            st.session_state.table_rows = []
            st.session_state.ultima_validacao = None
            acao_log("workspace", "limpar_tabela", {})
            st.rerun()