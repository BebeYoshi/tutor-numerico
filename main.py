import streamlit as st
from app.servico import ServicoTutor
from ui.login import render_login
from ui.workspace import render_workspace
from ui.calculadora import render_calculadora_sidebar

st.set_page_config(page_title="Tutor de Cálculo Numérico", layout="wide")

# --- CSS global ---
st.markdown("""
<style>
    /* Esconde steppers (+/-) dos number_input em várias versões do Streamlit */
    button[data-testid="stNumberInput-StepUp"],
    button[data-testid="stNumberInput-StepDown"],
    div[data-testid="stNumberInput"] button,
    [data-testid="stNumberInput"] button,
    .stNumberInput button {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        height: 0 !important;
        padding: 0 !important;
        margin: 0 !important;
    }

    /* Esconde spinners nativos do input[type=number] */
    input[type="number"]::-webkit-inner-spin-button,
    input[type="number"]::-webkit-outer-spin-button {
        -webkit-appearance: none !important;
        margin: 0 !important;
    }
    input[type="number"] {
        -moz-appearance: textfield !important;
    }

    /* Estilo do display da calculadora na sidebar */
    div[data-testid="stSidebar"] div[data-testid="stTextInput"] input {
        background-color: #1e1e1e;
        color: #00ff88;
        font-family: monospace;
        font-size: 20px;
        text-align: right;
        border: 1px solid #333;
        border-radius: 8px;
        padding: 10px;
    }
</style>
""", unsafe_allow_html=True)

# --- Estado inicial ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# --- Roteamento ---
if not st.session_state.logged_in:
    render_login()
else:
    if "servico" not in st.session_state:
        st.session_state.servico = ServicoTutor()

    st.sidebar.title(f"👤 {st.session_state.username}")

    render_calculadora_sidebar()

    st.sidebar.markdown("---")
    if st.sidebar.button("Sair", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

    render_workspace()