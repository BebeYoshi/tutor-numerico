import streamlit as st
import pandas as pd
from app.servico import ServicoTutor
from ui.campos import campo_numerico, parse_numero


def _adicionar_linha():
    """Callback do botão Adicionar Linha. Roda ANTES do rerender."""
    servico = st.session_state.servico
    if not servico.sessao:
        return

    a = parse_numero(st.session_state.ws_a)
    b = parse_numero(st.session_state.ws_b)
    xm = parse_numero(st.session_state.ws_xm)
    fa = parse_numero(st.session_state.ws_fa)
    fxm = parse_numero(st.session_state.ws_fxm)
    fb = parse_numero(st.session_state.ws_fb)
    decisao = st.session_state.ws_decisao

    if None in (a, b, xm, fa, fxm, fb):
        st.error("Preencha todos os campos com números válidos.")
        return

    servico.validar_linha(a, b, xm, fa, fxm, fb, decisao)

    # Adiciona à tabela visual do Streamlit
    st.session_state.table_rows.append({
        "Iteração": len(st.session_state.table_rows) + 1,
        "a": a, "b": b, "x_m": xm,
        "f(a)": fa, "f(x_m)": fxm, "f(b)": fb,
        "Decisão": decisao,
    })

def render_workspace():
    st.title("📐 Método da Bissecção")

    if "table_rows" not in st.session_state:
        st.session_state.table_rows = []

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
                        st.session_state.servico.iniciar_problema(func_str, a0, b0, tolerancia)
                        st.session_state.table_rows = []
                        st.success("Problema configurado com sucesso!")
                    except ValueError as e:
                        st.error(str(e))

    # --- Tabela de Iterações ---
    if st.session_state.servico.sessao:
        st.subheader("📊 Tabela de Iterações")

        if st.session_state.table_rows:
            df = pd.DataFrame(st.session_state.table_rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info(
                "Nenhuma iteração registrada ainda. "
                "Use o formulário abaixo."
            )

        st.subheader("➕ Adicionar Iteração")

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
            st.session_state.servico = ServicoTutor()
            st.rerun()

    # --- PAINEL DE DEBUG TEMPORÁRIO ---
    with st.sidebar.expander("🛠️ Debug: Histórico da Sessão"):
        if st.session_state.servico.sessao:
            st.write("**Cálculos na memória:**")
            st.json(st.session_state.servico.sessao.historico_calculadora)
            
            st.write("**Passos da tabela:**")
            st.json(st.session_state.servico.sessao.passos)
            
            # --- NOVA SEÇÃO: SUGESTÕES DOS AGENTES ---
            st.markdown("---")
            st.markdown("**🤖 Sugestões dos Agentes (Brutas):**")
            st.caption("Sem filtro do Orquestrador. Isso é só para debug.")
            
            from agents.aritmetica import AgenteAritmetica
            from agents.funcao import AgenteFuncao
            from agents.bisseccao import AgenteBisseccao
            
            agentes = [AgenteAritmetica(), AgenteFuncao(), AgenteBisseccao()]
            
            for agente in agentes:
                respostas = agente.analisar(st.session_state.servico.sessao)
                
                if respostas:
                    st.markdown(f"**{agente.nome}** ({len(respostas)} alertas)")
                    
                    for resp in respostas:
                        emoji = {
                            "critical": "🔴",
                            "warning": "🟡",
                            "info": "🔵"
                        }.get(resp.severidade, "⚪")
                        
                        titulo = f"{emoji} Iter. {resp.iteracao_alvo}: {resp.mensagem[:50]}..."
                        
                        with st.expander(titulo):
                            st.markdown(f"**Severidade:** `{resp.severidade}`")
                            st.markdown(f"**Mensagem:** {resp.mensagem}")
                            if resp.sugestao:
                                st.markdown(f"**Sugestão:** {resp.sugestao}")
                else:
                    st.caption(f"✅ {agente.nome}: sem alertas.")
        else:
            st.info("Nenhuma sessão iniciada ainda.")