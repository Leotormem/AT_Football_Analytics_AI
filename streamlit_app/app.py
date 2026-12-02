
import pandas as pd
import plotly.express as px
import streamlit as st

from services.statsbomb_service import (
    listar_competicoes,
    listar_temporadas,
    listar_partidas,
    StatsBombError,
)

from services.match_service import (
    obter_estatisticas_partida,
    obter_eventos_principais,
)

from services.player_stats_service import (
    gerar_estatisticas_jogadores,
)

from streamlit_app.ai_page import mostrar_pagina_ia
from streamlit_app.rankings_page import mostrar_pagina_rankings
from streamlit_app.players_page import mostrar_pagina_jogadores
from streamlit_app.comparison_page import mostrar_pagina_comparacoes
from streamlit_app.advanced_analysis import mostrar_analises_avancadas

from streamlit_app.ui_components import (
    aplicar_estilo,
    mostrar_placar,
    titulo_secao,
)


# ==================================================
# CONFIGURACAO GERAL
# ==================================================

st.set_page_config(
    page_title="Football Analytics AI",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

aplicar_estilo()


# ==================================================
# CONSULTAS COM CACHE
# ==================================================

@st.cache_data(ttl=3600, show_spinner=False)
def buscar_competicoes():
    return listar_competicoes()


@st.cache_data(ttl=3600, show_spinner=False)
def buscar_temporadas(competition_id):
    return listar_temporadas(competition_id)


@st.cache_data(ttl=3600, show_spinner=False)
def buscar_partidas(competition_id, season_id):
    return listar_partidas(competition_id, season_id)


@st.cache_data(ttl=3600, show_spinner=False)
def buscar_estatisticas(match_id):
    return obter_estatisticas_partida(match_id)


@st.cache_data(ttl=3600, show_spinner=False)
def buscar_eventos(match_id):
    return obter_eventos_principais(match_id)


@st.cache_data(ttl=3600, show_spinner=False)
def buscar_jogadores(match_id):
    return gerar_estatisticas_jogadores(match_id)


# ==================================================
# FUNCOES AUXILIARES
# ==================================================

def criar_grafico_barras(dados, x, y, titulo, cor=None):
    """Grafico interativo com o tema da plataforma."""

    grafico = px.bar(
        dados,
        x=x,
        y=y,
        color=cor,
        barmode="group",
        text_auto=True,
        title=titulo,
        color_discrete_sequence=[
            "#24D68A",
            "#53A9FF",
            "#F4BC58",
            "#B88AFF",
        ],
    )

    grafico.update_layout(
        xaxis_title="",
        yaxis_title="Quantidade",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DDE8F4"),
        title_font=dict(size=19),
        margin=dict(l=20, r=20, t=55, b=20),
        showlegend=False,
    )

    grafico.update_yaxes(
        gridcolor="rgba(160,185,210,0.12)"
    )

    st.plotly_chart(
        grafico,
        use_container_width=True,
        config={"displayModeBar": False},
    )


def mudar_pagina(nome):
    """Altera a pagina ativa no menu lateral."""

    st.session_state["pagina_atual"] = nome


# ==================================================
# CARREGAMENTO INICIAL
# ==================================================

try:
    competicoes = buscar_competicoes()

except (StatsBombError, ValueError) as erro:
    st.error(f"Erro ao carregar campeonatos: {erro}")
    st.stop()

except Exception as erro:
    st.error(f"Falha ao carregar campeonatos: {erro}")
    st.stop()

if competicoes.empty:
    st.warning("Nenhum campeonato disponível.")
    st.stop()


# ==================================================
# BARRA LATERAL
# ==================================================

with st.sidebar:

    # A logo continua sendo carregada
    # pelo arquivo ui_components.py.

    st.markdown(
        "".join([
            '<div class="sidebar-brand">',
            '<div class="sidebar-brand-icon"></div>',
            '</div>',
        ]),
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">'
        'EXPLORAR PARTIDA'
        '</div>',
        unsafe_allow_html=True,
    )

    # ----------------------------------------------
    # CAMPEONATO
    # ----------------------------------------------

    opcoes_competicoes = dict(
        zip(
            competicoes["competition_id"].astype(int),
            competicoes["competition_name"],
        )
    )

    competition_id = st.selectbox(
        "Campeonato",
        options=list(opcoes_competicoes.keys()),
        format_func=lambda identificador: (
            opcoes_competicoes[identificador]
        ),
    )

    # ----------------------------------------------
    # TEMPORADA E PARTIDAS
    # ----------------------------------------------

    try:
        temporadas = buscar_temporadas(
            int(competition_id)
        )

        if temporadas.empty:
            st.warning("Nenhuma temporada disponível.")
            st.stop()

        opcoes_temporadas = dict(
            zip(
                temporadas["season_id"].astype(int),
                temporadas["season_name"],
            )
        )

        season_id = st.selectbox(
            "Temporada",
            options=list(opcoes_temporadas.keys()),
            format_func=lambda identificador: (
                opcoes_temporadas[identificador]
            ),
        )

        partidas = buscar_partidas(
            int(competition_id),
            int(season_id),
        )

    except (StatsBombError, ValueError) as erro:
        st.error(f"Erro ao carregar partidas: {erro}")
        st.stop()

    except Exception as erro:
        st.error(f"Falha ao carregar partidas: {erro}")
        st.stop()

    if partidas.empty:
        st.warning("Nenhuma partida encontrada.")
        st.stop()

    # ----------------------------------------------
    # SELECAO DA PARTIDA
    # ----------------------------------------------

    opcoes_partidas = {}

    for _, partida in partidas.iterrows():

        identificador = int(partida["match_id"])

        descricao = (
            f"{partida['match_date']} | "
            f"{partida['home_team']} "
            f"{int(partida['home_score'])} x "
            f"{int(partida['away_score'])} "
            f"{partida['away_team']}"
        )

        opcoes_partidas[identificador] = descricao

    match_id = st.selectbox(
        "Partida",
        options=list(opcoes_partidas.keys()),
        format_func=lambda identificador: (
            opcoes_partidas[identificador]
        ),
    )

    st.session_state["match_id"] = int(match_id)

    st.divider()

    # ----------------------------------------------
    # MENU DE NAVEGACAO
    # ----------------------------------------------

    st.markdown(
        '<div class="sidebar-section">'
        'NAVEGAÇÃO'
        '</div>',
        unsafe_allow_html=True,
    )

    paginas = {
        "Visão Geral": "🏠",
        "Análise da Partida": "📊",
        "Jogadores": "👥",
        "Rankings": "🏆",
        "Comparações": "⚖️",
        "Inteligência Artificial": "🤖",
    }

    if "pagina_atual" not in st.session_state:
        st.session_state["pagina_atual"] = "Visão Geral"

    for nome, icone in paginas.items():

        selecionada = (
            st.session_state["pagina_atual"] == nome
        )

        st.button(
            f"{icone}   {nome}",
            key=f"menu_{nome}",
            use_container_width=True,
            type=(
                "primary"
                if selecionada
                else "secondary"
            ),
            on_click=mudar_pagina,
            args=(nome,),
        )

    pagina = st.session_state["pagina_atual"]

    st.divider()

    st.markdown(
        "".join([
            '<div class="sidebar-footer">',
            '<div class="sidebar-status">',
            '<span class="sidebar-status-dot"></span>',
            'Plataforma de análise esportiva',
            '</div>',
            '<div>Dados: StatsBomb Open Data</div>',
            '<div>Projeto acadêmico — AT</div>',
            '</div>',
        ]),
        unsafe_allow_html=True,
    )


# ==================================================
# PLACAR DA PARTIDA
# ==================================================

partida_selecionada = partidas[
    partidas["match_id"] == match_id
].iloc[0]

mandante = partida_selecionada["home_team"]
visitante = partida_selecionada["away_team"]

gols_mandante = int(
    partida_selecionada["home_score"]
)

gols_visitante = int(
    partida_selecionada["away_score"]
)

mostrar_placar(
    campeonato=opcoes_competicoes[competition_id],
    temporada=opcoes_temporadas[season_id],
    mandante=mandante,
    visitante=visitante,
    gols_mandante=gols_mandante,
    gols_visitante=gols_visitante,
    data=str(partida_selecionada["match_date"]),
    match_id=int(match_id),
)


# ==================================================
# VISAO GERAL
# ==================================================

if pagina == "Visão Geral":

    titulo_secao("Visão Geral")

    st.write(
        "Explore campeonatos, temporadas e partidas "
        "disponíveis na StatsBomb Open Data."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Campeonatos disponíveis",
        len(competicoes),
    )

    col2.metric(
        "Temporadas do campeonato",
        len(temporadas),
    )

    col3.metric(
        "Partidas disponíveis",
        len(partidas),
    )

    titulo_secao("Partidas da temporada")

    tabela = partidas[
        [
            "match_date",
            "home_team",
            "home_score",
            "away_score",
            "away_team",
        ]
    ].copy()

    tabela.columns = [
        "Data",
        "Mandante",
        "Gols mandante",
        "Gols visitante",
        "Visitante",
    ]

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
    )


# ==================================================
# ANALISE DA PARTIDA
# ==================================================

elif pagina == "Análise da Partida":

    titulo_secao("Análise da Partida")

    try:
        with st.spinner("Carregando dados da partida..."):

            estatisticas = buscar_estatisticas(
                int(match_id)
            )

            eventos = buscar_eventos(
                int(match_id)
            )

    except Exception as erro:
        st.error(f"Erro ao carregar análise: {erro}")
        st.stop()

    if estatisticas.empty:
        st.warning("Nenhuma estatística disponível.")
        st.stop()

    # ----------------------------------------------
    # INDICADORES GERAIS
    # ----------------------------------------------

    titulo_secao("Indicadores da partida")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Passes",
        int(estatisticas["passes"].sum()),
    )

    col2.metric(
        "Finalizações",
        int(estatisticas["shots"].sum()),
    )

    col3.metric(
        "Faltas",
        int(estatisticas["fouls"].sum()),
    )

    col4.metric(
        "Cartões",
        int(
            estatisticas["yellow_cards"].sum()
            + estatisticas["red_cards"].sum()
        ),
    )

    # ----------------------------------------------
    # ESTATISTICAS DAS EQUIPES
    # ----------------------------------------------

    titulo_secao("Estatísticas das equipes")

    tabela_estatisticas = estatisticas.rename(
        columns={
            "team": "Equipe",
            "passes": "Passes",
            "passes_completed": "Passes certos",
            "shots": "Finalizações",
            "goals": "Gols em finalizações",
            "fouls": "Faltas",
            "yellow_cards": "Amarelos",
            "red_cards": "Vermelhos",
        }
    )

    st.dataframe(
        tabela_estatisticas,
        use_container_width=True,
        hide_index=True,
    )

    # ----------------------------------------------
    # COMPARACAO TRADICIONAL
    # ----------------------------------------------

    titulo_secao("Comparação entre equipes")

    indicadores = {
        "Passes": "passes",
        "Passes certos": "passes_completed",
        "Finalizações": "shots",
        "Faltas": "fouls",
        "Cartões amarelos": "yellow_cards",
    }

    indicador_escolhido = st.selectbox(
        "Escolha uma estatística:",
        options=list(indicadores.keys()),
    )

    criar_grafico_barras(
        dados=estatisticas,
        x="team",
        y=indicadores[indicador_escolhido],
        titulo=f"{indicador_escolhido} por equipe",
        cor="team",
    )

    # ----------------------------------------------
    # ANALISES AVANCADAS
    # ----------------------------------------------

    st.divider()

    mostrar_analises_avancadas(
        match_id=int(match_id),
        estatisticas=estatisticas,
    )

    # ----------------------------------------------
    # LINHA DO TEMPO
    # ----------------------------------------------

    st.divider()

    titulo_secao("Linha do tempo da partida")

    if eventos.empty:

        st.info("Nenhum evento principal disponível.")

    else:

        filtro_evento = st.selectbox(
            "Filtrar acontecimentos:",
            options=[
                "Todos",
                "Gol",
                "Cartao",
                "Substituicao",
            ],
        )

        eventos_filtrados = eventos.copy()

        if filtro_evento != "Todos":
            eventos_filtrados = eventos_filtrados[
                eventos_filtrados["event_type"]
                == filtro_evento
            ]

        tabela_eventos = eventos_filtrados.rename(
            columns={
                "minute": "Minuto",
                "team": "Equipe",
                "player": "Jogador",
                "event_type": "Tipo",
                "description": "Descrição",
            }
        )

        st.dataframe(
            tabela_eventos,
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            f"{len(eventos_filtrados)} "
            "acontecimentos encontrados."
        )


# ==================================================
# CENTRAL DE JOGADORES
# ==================================================

elif pagina == "Jogadores":

    try:
        with st.spinner("Carregando jogadores..."):

            jogadores = buscar_jogadores(
                int(match_id)
            )

    except Exception as erro:
        st.error(f"Erro ao carregar jogadores: {erro}")
        st.stop()

    mostrar_pagina_jogadores(jogadores)


# ==================================================
# RANKINGS DE JOGADORES
# ==================================================

elif pagina == "Rankings":

    try:
        with st.spinner("Carregando rankings..."):

            jogadores = buscar_jogadores(
                int(match_id)
            )

    except Exception as erro:
        st.error(f"Erro ao carregar rankings: {erro}")
        st.stop()

    mostrar_pagina_rankings(jogadores)


# ==================================================
# ARENA DE COMPARACOES
# ==================================================

elif pagina == "Comparações":

    try:
        with st.spinner("Carregando comparações..."):

            jogadores = buscar_jogadores(
                int(match_id)
            )

    except Exception as erro:
        st.error(f"Erro ao carregar comparações: {erro}")
        st.stop()

    mostrar_pagina_comparacoes(jogadores)


# ==================================================
# INTELIGENCIA ARTIFICIAL
# ==================================================

elif pagina == "Inteligência Artificial":

    mostrar_pagina_ia(int(match_id))
