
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


# ==========================================
# CONFIGURACAO
# ==========================================

st.set_page_config(
    page_title="Football Analytics AI",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================
# CONSULTAS COM CACHE
# ==========================================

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


# ==========================================
# FUNCOES AUXILIARES
# ==========================================

def criar_grafico_barras(dados, x, y, titulo, cor=None):
    """Exibe um grafico interativo de barras."""

    grafico = px.bar(
        dados,
        x=x,
        y=y,
        color=cor,
        barmode="group",
        text_auto=True,
        title=titulo,
    )

    grafico.update_layout(
        xaxis_title="",
        yaxis_title="Quantidade",
    )

    st.plotly_chart(
        grafico,
        use_container_width=True,
    )


def criar_opcoes_jogadores(dados):
    """Organiza os jogadores pelo ID."""

    return {
        int(jogador["player_id"]): (
            f"{jogador['player_name']} — {jogador['team']}"
        )
        for _, jogador in dados.iterrows()
    }


# ==========================================
# CARREGAR CAMPEONATOS
# ==========================================

try:
    competicoes = buscar_competicoes()

except (StatsBombError, ValueError) as erro:
    st.error(f"Erro ao carregar campeonatos: {erro}")
    st.stop()

except Exception as erro:
    st.error(f"Falha ao carregar campeonatos: {erro}")
    st.stop()


# ==========================================
# BARRA LATERAL
# ==========================================

with st.sidebar:

    st.title("⚽ Football Analytics AI")
    st.caption(
        "Plataforma inteligente de análise de futebol"
    )

    st.divider()
    st.subheader("Selecionar partida")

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

    try:
        temporadas = buscar_temporadas(
            int(competition_id)
        )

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
    st.subheader("Navegação")

    pagina = st.radio(
        "Selecione uma página:",
        [
            "Visão Geral",
            "Análise da Partida",
            "Jogadores",
            "Comparações",
            "Inteligência Artificial",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.caption("Dados: StatsBomb Open Data")
    st.caption("Projeto acadêmico — AT")


# ==========================================
# CABECALHO DA PARTIDA
# ==========================================

partida_selecionada = partidas[
    partidas["match_id"] == match_id
].iloc[0]

mandante = partida_selecionada["home_team"]
visitante = partida_selecionada["away_team"]

gols_mandante = int(partida_selecionada["home_score"])
gols_visitante = int(partida_selecionada["away_score"])

st.caption(
    f"{opcoes_competicoes[competition_id]} "
    f"• {opcoes_temporadas[season_id]}"
)

st.title(
    f"⚽ {mandante} {gols_mandante} x "
    f"{gols_visitante} {visitante}"
)

st.caption(
    f"Data: {partida_selecionada['match_date']} "
    f"| Partida ID: {match_id}"
)

st.divider()


# ==========================================
# VISAO GERAL
# ==========================================

if pagina == "Visão Geral":

    st.header("Visão Geral")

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

    st.subheader("Partidas da temporada")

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


# ==========================================
# ANALISE DA PARTIDA
# ==========================================

elif pagina == "Análise da Partida":

    st.header("📊 Análise da Partida")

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

    st.subheader("Indicadores da partida")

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

    st.divider()
    st.subheader("Estatísticas das equipes")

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

    st.divider()
    st.subheader("Comparação entre equipes")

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

    st.divider()
    st.subheader("Linha do tempo")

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


# ==========================================
# JOGADORES
# ==========================================

elif pagina == "Jogadores":

    st.header("👤 Perfis dos Jogadores")

    try:
        with st.spinner("Carregando jogadores..."):
            jogadores = buscar_jogadores(
                int(match_id)
            )

    except Exception as erro:
        st.error(f"Erro ao carregar jogadores: {erro}")
        st.stop()

    if jogadores.empty:
        st.warning("Nenhum jogador disponível.")
        st.stop()

    equipes = sorted(
        jogadores["team"].dropna().unique().tolist()
    )

    equipe_escolhida = st.selectbox(
        "Filtrar por equipe",
        options=["Todas as equipes"] + equipes,
    )

    jogadores_filtrados = jogadores.copy()

    if equipe_escolhida != "Todas as equipes":
        jogadores_filtrados = jogadores_filtrados[
            jogadores_filtrados["team"]
            == equipe_escolhida
        ]

    st.subheader("Jogadores relacionados")

    tabela_jogadores = jogadores_filtrados[
        [
            "player_name",
            "team",
            "minutes_played",
            "passes",
            "shots",
            "goals",
            "assists",
            "tackles",
        ]
    ].rename(
        columns={
            "player_name": "Jogador",
            "team": "Equipe",
            "minutes_played": "Minutos",
            "passes": "Passes",
            "shots": "Finalizações",
            "goals": "Gols",
            "assists": "Assistências",
            "tackles": "Desarmes tentados",
        }
    )

    st.dataframe(
        tabela_jogadores,
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.subheader("Perfil individual")

    opcoes_jogadores = criar_opcoes_jogadores(
        jogadores_filtrados
    )

    player_id = st.selectbox(
        "Selecione um jogador",
        options=list(opcoes_jogadores.keys()),
        format_func=lambda identificador: (
            opcoes_jogadores[identificador]
        ),
    )

    perfil = jogadores_filtrados[
        jogadores_filtrados["player_id"]
        == player_id
    ].iloc[0]

    st.markdown(f"### {perfil['player_name']}")
    st.caption(f"Equipe: {perfil['team']}")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Minutos jogados",
        f"{perfil['minutes_played']:.2f}",
    )
    col2.metric("Passes", int(perfil["passes"]))
    col3.metric("Finalizações", int(perfil["shots"]))
    col4.metric("Gols", int(perfil["goals"]))

    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Passes certos",
        int(perfil["passes_completed"]),
    )
    col6.metric(
        "Precisão dos passes",
        f"{perfil['pass_accuracy']:.2f}%",
    )
    col7.metric(
        "Assistências",
        int(perfil["assists"]),
    )
    col8.metric(
        "Desarmes tentados",
        int(perfil["tackles"]),
    )

    st.caption(
        f"Desarmes bem-sucedidos: "
        f"{int(perfil['tackles_won'])}"
    )

    st.divider()
    st.subheader("Indicadores do jogador")

    dados_grafico = pd.DataFrame({
        "Indicador": [
            "Passes",
            "Passes certos",
            "Finalizações",
            "Gols",
            "Assistências",
            "Desarmes tentados",
            "Desarmes bem-sucedidos",
        ],
        "Quantidade": [
            int(perfil["passes"]),
            int(perfil["passes_completed"]),
            int(perfil["shots"]),
            int(perfil["goals"]),
            int(perfil["assists"]),
            int(perfil["tackles"]),
            int(perfil["tackles_won"]),
        ],
    })

    criar_grafico_barras(
        dados=dados_grafico,
        x="Indicador",
        y="Quantidade",
        titulo=f"Desempenho de {perfil['player_name']}",
    )

    if float(perfil["minutes_played"]) == 0:
        st.info(
            "Este jogador foi relacionado para a partida, "
            "mas não possui tempo de participação registrado."
        )


# ==========================================
# COMPARACOES
# ==========================================

elif pagina == "Comparações":

    st.header("⚖️ Comparação de Jogadores")

    st.write(
        "Selecione dois jogadores da partida para "
        "comparar suas estatísticas."
    )

    try:
        with st.spinner("Carregando estatísticas..."):
            jogadores = buscar_jogadores(
                int(match_id)
            )

    except Exception as erro:
        st.error(f"Erro ao carregar jogadores: {erro}")
        st.stop()

    participantes = jogadores[
        jogadores["minutes_played"] > 0
    ].copy()

    if len(participantes) < 2:
        st.warning(
            "Não existem dois jogadores com participação "
            "registrada para comparar."
        )
        st.stop()

    opcoes = criar_opcoes_jogadores(participantes)
    ids = list(opcoes.keys())

    coluna1, coluna2 = st.columns(2)

    with coluna1:
        jogador_1 = st.selectbox(
            "Primeiro jogador",
            options=ids,
            format_func=lambda identificador: (
                opcoes[identificador]
            ),
            key="comparacao_jogador_1",
        )

    with coluna2:
        jogador_2 = st.selectbox(
            "Segundo jogador",
            options=ids,
            index=1,
            format_func=lambda identificador: (
                opcoes[identificador]
            ),
            key="comparacao_jogador_2",
        )

    if jogador_1 == jogador_2:
        st.warning(
            "Selecione dois jogadores diferentes."
        )
        st.stop()

    perfil_1 = participantes[
        participantes["player_id"] == jogador_1
    ].iloc[0]

    perfil_2 = participantes[
        participantes["player_id"] == jogador_2
    ].iloc[0]

    st.divider()
    st.subheader("Resumo dos jogadores")

    coluna1, coluna2 = st.columns(2)

    with coluna1:
        st.markdown(f"### {perfil_1['player_name']}")
        st.caption(perfil_1["team"])

        st.metric(
            "Minutos jogados",
            f"{perfil_1['minutes_played']:.2f}",
        )
        st.metric("Passes", int(perfil_1["passes"]))
        st.metric(
            "Finalizações",
            int(perfil_1["shots"]),
        )
        st.metric("Gols", int(perfil_1["goals"]))

    with coluna2:
        st.markdown(f"### {perfil_2['player_name']}")
        st.caption(perfil_2["team"])

        st.metric(
            "Minutos jogados",
            f"{perfil_2['minutes_played']:.2f}",
        )
        st.metric("Passes", int(perfil_2["passes"]))
        st.metric(
            "Finalizações",
            int(perfil_2["shots"]),
        )
        st.metric("Gols", int(perfil_2["goals"]))

    st.divider()
    st.subheader("Tabela comparativa")

    indicadores = {
        "Minutos jogados": "minutes_played",
        "Passes": "passes",
        "Passes certos": "passes_completed",
        "Precisão dos passes (%)": "pass_accuracy",
        "Finalizações": "shots",
        "Gols": "goals",
        "Assistências": "assists",
        "Desarmes tentados": "tackles",
        "Desarmes bem-sucedidos": "tackles_won",
    }

    registros_tabela = []

    for nome, coluna in indicadores.items():
        registros_tabela.append({
            "Estatística": nome,
            perfil_1["player_name"]: float(
                perfil_1[coluna]
            ),
            perfil_2["player_name"]: float(
                perfil_2[coluna]
            ),
        })

    tabela_comparacao = pd.DataFrame(registros_tabela)

    st.dataframe(
        tabela_comparacao,
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.subheader("Gráfico comparativo")

    estatisticas_grafico = {
        "Passes": "passes",
        "Passes certos": "passes_completed",
        "Finalizações": "shots",
        "Gols": "goals",
        "Assistências": "assists",
        "Desarmes tentados": "tackles",
        "Desarmes bem-sucedidos": "tackles_won",
    }

    indicadores_selecionados = st.multiselect(
        "Selecione os indicadores para o gráfico",
        options=list(estatisticas_grafico.keys()),
        default=[
            "Passes",
            "Finalizações",
            "Gols",
            "Assistências",
        ],
    )

    if indicadores_selecionados:

        registros_grafico = []

        for nome_indicador in indicadores_selecionados:
            coluna = estatisticas_grafico[
                nome_indicador
            ]

            for perfil in [perfil_1, perfil_2]:
                registros_grafico.append({
                    "Jogador": perfil["player_name"],
                    "Indicador": nome_indicador,
                    "Quantidade": float(perfil[coluna]),
                })

        dados_grafico = pd.DataFrame(
            registros_grafico
        )

        grafico = px.bar(
            dados_grafico,
            x="Indicador",
            y="Quantidade",
            color="Jogador",
            barmode="group",
            text_auto=True,
            title="Comparação de desempenho",
        )

        grafico.update_layout(
            xaxis_title="",
            yaxis_title="Quantidade",
        )

        st.plotly_chart(
            grafico,
            use_container_width=True,
        )

        st.caption(
            "As estatísticas representam os totais "
            "registrados na partida selecionada."
        )

    else:
        st.info(
            "Selecione pelo menos um indicador "
            "para visualizar o gráfico."
        )


# ==========================================
# INTELIGENCIA ARTIFICIAL
# ==========================================

elif pagina == "Inteligência Artificial":

    mostrar_pagina_ia(int(match_id))
