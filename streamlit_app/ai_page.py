
import streamlit as st

from services.summary_service import gerar_resumo_partida
from services.narrative_service import gerar_narrativa_partida
from services.agent_service import perguntar_agente


# ==================================================
# CONFIGURACOES
# ==================================================

ESTILOS_NARRACAO = {
    "Formal": "formal",
    "Humorístico": "humoristico",
    "Técnico": "tecnico",
}

EXEMPLOS_PERGUNTAS = [
    "Qual jogador teve mais finalizações no primeiro tempo?",
    "Quem realizou mais passes na partida?",
    "Qual equipe teve mais finalizações?",
    "Compare os jogadores com mais passes.",
]


# ==================================================
# ESTILO VISUAL DA CENTRAL
# ==================================================

def aplicar_estilo_ia():
    """Personaliza os componentes da central de IA."""

    css = """
    <style>

    .ia-hero {
        padding: 28px 30px;
        margin-bottom: 24px;
        border-radius: 20px;
        border: 1px solid #335571;
        background:
            radial-gradient(
                circle at 90% 15%,
                rgba(36,214,138,.12),
                transparent 40%
            ),
            linear-gradient(
                115deg,
                #173D42,
                #152C42 55%,
                #101D31
            );
    }

    .ia-hero-label {
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.7px;
        color: #62E7B3;
        margin-bottom: 12px;
    }

    .ia-hero-title {
        font-size: clamp(24px, 3vw, 35px);
        font-weight: 850;
        color: white;
        line-height: 1.2;
        margin-bottom: 12px;
    }

    .ia-hero-description {
        color: #B5CCDB;
        font-size: 14px;
        line-height: 1.6;
    }

    .ia-feature {
        padding: 20px 22px;
        min-height: 135px;
        border: 1px solid #2F4B64;
        border-radius: 16px;
        background: linear-gradient(
            145deg,
            #172D43,
            #101F32
        );
        margin-bottom: 18px;
    }

    .ia-feature-title {
        color: white;
        font-size: 17px;
        font-weight: 750;
        margin-bottom: 10px;
    }

    .ia-feature-description {
        color: #AFC4D6;
        font-size: 13px;
        line-height: 1.5;
    }

    .ia-section {
        border-left: 4px solid #24D68A;
        padding-left: 15px;
        margin: 24px 0 18px;
        color: white;
        font-size: 23px;
        font-weight: 800;
    }

    .ia-hint {
        padding: 14px 18px;
        border-radius: 12px;
        border: 1px solid #2E5160;
        background: #102A35;
        color: #B9D7D1;
        font-size: 13px;
        margin: 12px 0 20px;
    }

    /* Abas da Inteligencia Artificial */

    div[data-testid="stTabs"] button[role="tab"] {
        font-weight: 700;
        font-size: 14px;
        padding: 12px 20px;
    }

    div[data-testid="stTabs"]
    button[role="tab"][aria-selected="true"] {
        color: #24D68A;
    }

    /* Caixa de chat */

    [data-testid="stChatMessage"] {
        border: 1px solid #29445D;
        border-radius: 15px;
        background: #102238;
        margin-bottom: 12px;
    }

    /* Textos longos */

    .ia-result-info {
        color: #99B0C7;
        font-size: 12px;
        padding-top: 8px;
    }

    </style>
    """

    st.markdown(
        css,
        unsafe_allow_html=True,
    )


# ==================================================
# CONTROLE DE ESTADO
# ==================================================

def inicializar_estado():
    """Guarda resultados durante a sessao Streamlit."""

    if "ia_resumos" not in st.session_state:
        st.session_state["ia_resumos"] = {}

    if "ia_narracoes" not in st.session_state:
        st.session_state["ia_narracoes"] = {}

    if "ia_historicos" not in st.session_state:
        st.session_state["ia_historicos"] = {}


def obter_historico(match_id):
    """Retorna o historico da partida selecionada."""

    chave = str(match_id)

    if chave not in st.session_state["ia_historicos"]:
        st.session_state["ia_historicos"][chave] = []

    return st.session_state["ia_historicos"][chave]


def guardar_interacao(match_id, pergunta, resposta):
    """Armazena perguntas e respostas do agente."""

    historico = obter_historico(match_id)

    historico.append({
        "pergunta": pergunta,
        "resposta": resposta,
    })

    # Evita acumular historico ilimitado na interface.
    if len(historico) > 20:
        del historico[:-20]


# ==================================================
# CABECALHO
# ==================================================

def mostrar_cabecalho():
    """Exibe a apresentacao da central de IA."""

    html = "".join([
        '<div class="ia-hero">',

        '<div class="ia-hero-label">',
        'FOOTBALL INTELLIGENCE SYSTEM',
        '</div>',

        '<div class="ia-hero-title">',
        '🤖 Central de Inteligência Artificial',
        '</div>',

        '<div class="ia-hero-description">',
        'Transforme dados reais de futebol em análises, ',
        'narrações e respostas inteligentes. ',
        'Explore as estatísticas da partida utilizando ',
        'modelos de linguagem e ferramentas de consulta ',
        'à StatsBomb Open Data.',
        '</div>',

        '</div>',
    ])

    st.markdown(
        html,
        unsafe_allow_html=True,
    )


def mostrar_recursos():
    """Apresenta os tres recursos da plataforma."""

    recursos = [
        (
            "📋 Resumo Inteligente",
            "Transforma estatísticas e acontecimentos "
            "da partida em um texto explicativo.",
        ),
        (
            "🎙️ Narração Personalizada",
            "Gera uma narrativa esportiva em diferentes "
            "estilos, utilizando os eventos reais.",
        ),
        (
            "🧠 Agente ReAct",
            "Consulta ferramentas para responder perguntas "
            "sobre os jogadores e a partida.",
        ),
    ]

    colunas = st.columns(3, gap="medium")

    for coluna, (titulo, descricao) in zip(
        colunas,
        recursos,
    ):
        with coluna:
            html = "".join([
                '<div class="ia-feature">',
                '<div class="ia-feature-title">',
                titulo,
                '</div>',
                '<div class="ia-feature-description">',
                descricao,
                '</div>',
                '</div>',
            ])

            st.markdown(
                html,
                unsafe_allow_html=True,
            )


# ==================================================
# RESUMO INTELIGENTE
# ==================================================

def mostrar_resumo(match_id):
    """Interface para gerar resumo da partida."""

    st.markdown(
        '<div class="ia-section">Resumo inteligente</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "Gere uma análise textual da partida com base "
        "nas estatísticas e nos acontecimentos registrados."
    )

    st.markdown(
        '<div class="ia-hint">'
        '📊 Fonte: StatsBomb Open Data '
        '• Processamento: modelo de linguagem Groq'
        '</div>',
        unsafe_allow_html=True,
    )

    chave = str(match_id)

    if st.button(
        "✨ Gerar resumo da partida",
        type="primary",
        use_container_width=True,
        key=f"ia_gerar_resumo_{match_id}",
    ):
        try:
            with st.spinner(
                "Analisando as estatísticas da partida..."
            ):
                resumo = gerar_resumo_partida(
                    int(match_id)
                )

            if not resumo or not str(resumo).strip():
                st.warning(
                    "Não foi possível gerar um resumo "
                    "para esta partida."
                )
            else:
                st.session_state["ia_resumos"][chave] = (
                    str(resumo)
                )

        except Exception as erro:
            st.error(
                "Não foi possível gerar o resumo. "
                f"Detalhes: {erro}"
            )

    resumo_salvo = st.session_state["ia_resumos"].get(
        chave
    )

    if resumo_salvo:
        st.markdown("#### 📄 Análise gerada")

        with st.container(border=True):
            st.markdown(resumo_salvo)

        st.download_button(
            "📥 Baixar resumo em TXT",
            data=resumo_salvo,
            file_name=f"resumo_partida_{match_id}.txt",
            mime="text/plain",
            use_container_width=True,
            key=f"ia_download_resumo_{match_id}",
        )

        st.caption(
            "Texto gerado por IA com base nos dados "
            "da StatsBomb. As interpretações devem "
            "ser conferidas antes de sua utilização."
        )


# ==================================================
# NARRACAO PERSONALIZADA
# ==================================================

def mostrar_narracao(match_id):
    """Interface para gerar narracoes esportivas."""

    st.markdown(
        '<div class="ia-section">Narração personalizada</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "Escolha o estilo da narrativa e transforme "
        "os acontecimentos da partida em uma história."
    )

    estilo_nome = st.selectbox(
        "Estilo de narração",
        options=list(ESTILOS_NARRACAO.keys()),
        key="ia_estilo_narracao",
    )

    estilo = ESTILOS_NARRACAO[estilo_nome]

    descricoes = {
        "formal": (
            "📰 Linguagem profissional e objetiva, "
            "semelhante a uma reportagem esportiva."
        ),
        "humoristico": (
            "😄 Narração descontraída, com humor "
            "e criatividade, sem alterar os fatos."
        ),
        "tecnico": (
            "📈 Narrativa centrada nas estatísticas "
            "e nos indicadores de desempenho."
        ),
    }

    st.info(descricoes[estilo])

    chave = f"{match_id}_{estilo}"

    if st.button(
        "🎙️ Gerar narração",
        type="primary",
        use_container_width=True,
        key=f"ia_gerar_narracao_{match_id}",
    ):
        try:
            with st.spinner(
                "Criando a narração da partida..."
            ):
                narrativa = gerar_narrativa_partida(
                    int(match_id),
                    estilo,
                )

            if not narrativa or not str(narrativa).strip():
                st.warning(
                    "O modelo não retornou uma narração."
                )
            else:
                st.session_state["ia_narracoes"][chave] = (
                    str(narrativa)
                )

        except Exception as erro:
            st.error(
                "Não foi possível gerar a narração. "
                f"Detalhes: {erro}"
            )

    narrativa_salva = st.session_state[
        "ia_narracoes"
    ].get(chave)

    if narrativa_salva:
        st.markdown(
            f"#### 🎙️ Narração — {estilo_nome}"
        )

        with st.container(border=True):
            st.markdown(narrativa_salva)

        st.download_button(
            "📥 Baixar narração em TXT",
            data=narrativa_salva,
            file_name=(
                f"narracao_{estilo}_{match_id}.txt"
            ),
            mime="text/plain",
            use_container_width=True,
            key=f"ia_download_narracao_{chave}",
        )

        st.caption(
            "A narração é gerada por IA. "
            "Os acontecimentos e números apresentados "
            "devem ser conferidos com os dados originais."
        )


# ==================================================
# AGENTE REACT
# ==================================================

def mostrar_agente(match_id):
    """Interface de perguntas com agente LangChain."""

    st.markdown(
        '<div class="ia-section">Assistente ReAct</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "Faça perguntas em linguagem natural sobre a "
        "partida selecionada. O agente pode consultar "
        "ferramentas de estatísticas, jogadores e eventos."
    )

    st.markdown(
        '<div class="ia-hint">'
        '🧠 LangChain + Groq + Ferramentas StatsBomb '
        '• Respostas baseadas nos eventos disponíveis'
        '</div>',
        unsafe_allow_html=True,
    )

    # ----------------------------------------------
    # EXEMPLOS
    # ----------------------------------------------

    with st.expander(
        "💡 Exemplos de perguntas",
        expanded=False,
    ):
        for exemplo in EXEMPLOS_PERGUNTAS:
            st.markdown(f"- {exemplo}")

    # ----------------------------------------------
    # FORMULARIO
    # ----------------------------------------------

    with st.form(
        key=f"ia_form_agente_{match_id}",
        clear_on_submit=True,
    ):

        pergunta = st.text_area(
            "Sua pergunta",
            placeholder=(
                "Ex.: Quem realizou mais passes "
                "nesta partida?"
            ),
            height=110,
        )

        enviar = st.form_submit_button(
            "🚀 Perguntar ao agente",
            type="primary",
            use_container_width=True,
        )

    if enviar:
        pergunta = pergunta.strip()

        if not pergunta:
            st.warning(
                "Escreva uma pergunta para o agente."
            )

        else:
            try:
                with st.spinner(
                    "O agente está consultando os dados..."
                ):
                    resposta = perguntar_agente(
                        pergunta,
                        int(match_id),
                        mostrar_acoes=False,
                    )

                if not resposta or not str(resposta).strip():
                    st.warning(
                        "O agente não retornou uma resposta."
                    )

                else:
                    guardar_interacao(
                        match_id,
                        pergunta,
                        str(resposta),
                    )

            except Exception as erro:
                st.error(
                    "Não foi possível consultar o agente. "
                    f"Detalhes: {erro}"
                )

    # ----------------------------------------------
    # HISTORICO
    # ----------------------------------------------

    historico = obter_historico(match_id)

    st.divider()

    coluna_titulo, coluna_limpar = st.columns(
        [3, 1],
        vertical_alignment="center",
    )

    with coluna_titulo:
        st.markdown("#### 💬 Histórico de perguntas")

    with coluna_limpar:
        if st.button(
            "🗑️ Limpar histórico",
            use_container_width=True,
            key=f"ia_limpar_historico_{match_id}",
        ):
            st.session_state["ia_historicos"][
                str(match_id)
            ] = []
            st.rerun()

    if not historico:
        st.info(
            "Nenhuma pergunta realizada nesta sessão. "
            "Envie uma pergunta para começar."
        )

    else:
        for interacao in reversed(historico):

            with st.chat_message("user"):
                st.markdown(interacao["pergunta"])

            with st.chat_message("assistant"):
                st.markdown(interacao["resposta"])

    st.caption(
        "O histórico apresentado fica disponível "
        "enquanto a sessão do Streamlit estiver ativa. "
        "Ele não representa memória persistente "
        "nem é enviado automaticamente ao agente."
    )


# ==================================================
# PAGINA PRINCIPAL
# ==================================================

def mostrar_pagina_ia(match_id: int):
    """Exibe a Central de Inteligencia Artificial."""

    aplicar_estilo_ia()

    inicializar_estado()

    mostrar_cabecalho()

    mostrar_recursos()

    aba_resumo, aba_narracao, aba_agente = st.tabs(
        [
            "📋 Resumo Inteligente",
            "🎙️ Narração",
            "🧠 Agente ReAct",
        ]
    )

    with aba_resumo:
        mostrar_resumo(match_id)

    with aba_narracao:
        mostrar_narracao(match_id)

    with aba_agente:
        mostrar_agente(match_id)
