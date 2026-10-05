import streamlit as st


def render_login():
    st.title("🔐 Login Mockado")
    st.caption("Qualquer usuário/senha funciona. É só para simular a experiência.")

    with st.form("login_form"):
        username = st.text_input("Usuário", value="aluno_teste")
        password = st.text_input("Senha", type="password", value="123")
        submitted = st.form_submit_button("Entrar")

        if submitted:
            st.session_state.logged_in = True
            st.session_state.username = username or "Aluno"
            st.rerun()