import streamlit as st


def campo_numerico(
    label: str,
    key: str,
    default: float = 0.0,
    placeholder: str = "",
):
    """
    Campo de texto que aceita vírgula ou ponto como separador decimal.
    Retorna o valor como float, ou None se o texto não for parseável.
    """
    if key not in st.session_state:
        st.session_state[key] = _formatar(default)

    texto = st.text_input(label, key=key, placeholder=placeholder)

    return parse_numero(texto)


def parse_numero(valor) -> float | None:
    """Converte string com vírgula ou ponto em float. Retorna None se falhar."""
    try:
        return float(str(valor).replace(",", "."))
    except (ValueError, AttributeError, TypeError):
        return None


def _formatar(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)