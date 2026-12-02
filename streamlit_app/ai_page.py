
import streamlit as st

from services.summary_service import gerar_resumo_partida
from services.narrative_service import gerar_narrativa_partida
from services.agent_service import perguntar_agente


ESTILOS = {
    "Formal": "formal",
    "Humorístico": "humoristico",
    "Técnico": "tecnico",
}


def mostrar_pagina_ia(match_id: int):
    """
    Exibe as funcionalidades de inteligencia artificial
    para a partida selecionada no Streamlit.
    """

    st.header("🤖 Inteligência Artificial")

    st.write(
        "Utilize a inteligência artificial para gerar "
        "resumos, criar narrações personalizadas e fazer "
        "perguntas sobre a partida selecionada."
    )

    # Evita mostrar respostas de uma partida anterior.
    if st.session_state.get("ia_match_id") != match_id:
        st.session_state["ia_match_id"] = match_id
        st.session_state["ia_resumo"] = None
        st.session_state["ia_narrativa"] = None
        st.session_state["ia_estilo"] = None
        st.session_state["ia_pergunta"] = None
        st.session_state["ia_resposta"] = None

    aba_resumo, aba_narrativa, aba_agente = st.tabs(
        [
            "📝 Resumo",
            "🎙️ Narração",
            "🤖 Agente ReAct",
        ]
    )

    # ==========================================
    # RESUMO INTELIGENTE
    # ==========================================

    with aba_resumo:

        st.subheader("Resumo inteligente da partida")

        st.write(
            "O sistema consulta os acontecimentos e "
            "estatísticas da partida e utiliza a Groq "
            "para produzir um resumo em português."
        )

        if st.button(
            "Gerar resumo",
            key="botao_gerar_resumo",
            type="primary",
        ):
            try:
                with st.spinner("Gerando resumo..."):
                    resumo = gerar_resumo_partida(
                        match_id
                    )

                st.session_state["ia_resumo"] = resumo

            except Exception:
                st.error(
                    "Não foi possível gerar o resumo. "
                    "Verifique a conexão com a StatsBomb "
                    "e com o modelo de linguagem."
                )

        if st.session_state.get("ia_resumo"):
            st.markdown("### Resultado")
            st.write(st.session_state["ia_resumo"])

            st.caption(
                "Resumo gerado por IA com base nos dados "
                "da StatsBomb. O texto pode conter "
                "imprecisões e deve ser conferido."
            )

    # ==========================================
    # NARRACAO PERSONALIZADA
    # ==========================================

    with aba_narrativa:

        st.subheader("Narração personalizada")

        st.write(
            "Escolha o estilo da narrativa e gere "
            "um texto utilizando os eventos da partida."
        )

        estilo_selecionado = st.selectbox(
            "Estilo de narração",
            options=list(ESTILOS.keys()),
            key="seletor_estilo_ia",
        )

        if st.button(
            "Gerar narração",
            key="botao_gerar_narrativa",
            type="primary",
        ):
            try:
                with st.spinner("Gerando narração..."):
                    narrativa = gerar_narrativa_partida(
                        match_id=match_id,
                        estilo=ESTILOS[estilo_selecionado],
                    )

                st.session_state["ia_narrativa"] = narrativa
                st.session_state["ia_estilo"] = (
                    estilo_selecionado
                )

            except Exception:
                st.error(
                    "Não foi possível gerar a narração. "
                    "Verifique a conexão com a IA."
                )

        if st.session_state.get("ia_narrativa"):
            st.markdown(
                "### Narração — "
                f"{st.session_state['ia_estilo']}"
            )

            st.write(
                st.session_state["ia_narrativa"]
            )

            st.caption(
                "Narrativa gerada por IA. Os eventos "
                "e números devem ser conferidos."
            )

    # ==========================================
    # AGENTE REACT
    # ==========================================

    with aba_agente:

        st.subheader("Assistente inteligente de futebol")

        st.write(
            "Faça perguntas sobre os eventos e jogadores "
            "da partida. O agente utiliza ferramentas "
            "para consultar os dados antes de responder."
        )

        st.caption(
            f"Partida selecionada: {match_id}"
        )

        st.markdown("**Exemplos de perguntas:**")

        st.write(
            "• Qual jogador teve mais finalizações "
            "no primeiro tempo?"
        )

        st.write(
            "• Quem realizou mais passes na partida?"
        )

        st.write(
            "• Compare Florian Wirtz e Granit Xhaka."
        )

        with st.form("formulario_agente_ia"):

            pergunta = st.text_area(
                "Sua pergunta",
                placeholder=(
                    "Ex.: Quem teve mais finalizações "
                    "no primeiro tempo?"
                ),
                height=100,
            )

            enviar = st.form_submit_button(
                "Perguntar ao agente",
                type="primary",
            )

        if enviar:

            if not pergunta.strip():
                st.warning(
                    "Digite uma pergunta antes de enviar."
                )

            else:
                try:
                    with st.spinner(
                        "O agente está analisando os dados..."
                    ):
                        resposta = perguntar_agente(
                            pergunta=pergunta,
                            match_id=match_id,
                        )

                    st.session_state["ia_pergunta"] = (
                        pergunta
                    )

                    st.session_state["ia_resposta"] = (
                        resposta
                    )

                except Exception:
                    st.error(
                        "Não foi possível consultar o agente. "
                        "Verifique a conexão com a IA."
                    )

        if st.session_state.get("ia_resposta"):

            st.divider()

            st.markdown("### Pergunta")

            st.write(
                st.session_state["ia_pergunta"]
            )

            st.markdown("### Resposta do agente")

            st.markdown(
                st.session_state["ia_resposta"]
            )

            st.caption(
                "Resposta gerada pelo agente LangChain "
                "com ferramentas de consulta à StatsBomb."
            )
