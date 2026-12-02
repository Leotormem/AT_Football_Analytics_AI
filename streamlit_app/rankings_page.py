
import pandas as pd
import plotly.express as px
import streamlit as st

from streamlit_app.ui_components import titulo_secao


RANKINGS = {
    "⚽ Gols": "goals",
    "🎯 Assistências": "assists",
    "🔄 Passes": "passes",
    "🥅 Finalizações": "shots",
    "🛡️ Desarmes tentados": "tackles",
    "✅ Desarmes bem-sucedidos": "tackles_won",
}

CORES = {
    "⚽ Gols": "#24D68A",
    "🎯 Assistências": "#53A9FF",
    "🔄 Passes": "#B88AFF",
    "🥅 Finalizações": "#F4BC58",
    "🛡️ Desarmes tentados": "#FF8C86",
    "✅ Desarmes bem-sucedidos": "#2AD4C9",
}


def preparar_ranking(
    jogadores: pd.DataFrame,
    coluna: str,
    limite: int = 5,
) -> pd.DataFrame:
    """Organiza os melhores atletas do indicador."""

    dados = jogadores.copy()

    if dados.empty or coluna not in dados.columns:
        return pd.DataFrame()

    dados[coluna] = pd.to_numeric(
        dados[coluna],
        errors="coerce",
    ).fillna(0)

    dados["minutes_played"] = pd.to_numeric(
        dados["minutes_played"],
        errors="coerce",
    ).fillna(0)

    dados = dados[dados["minutes_played"] > 0]

    dados = dados.sort_values(
        by=[coluna, "minutes_played", "player_name"],
        ascending=[False, False, True],
    )

    dados = dados.head(limite).copy()

    dados["posicao_ranking"] = range(1, len(dados) + 1)

    dados["identificacao"] = (
        dados["player_name"].astype(str)
        + " · "
        + dados["team"].astype(str)
    )

    return dados


def mostrar_grafico_ranking(
    ranking: pd.DataFrame,
    coluna: str,
    cor: str,
    titulo: str,
):
    """Desenha um ranking horizontal moderno."""

    grafico = px.bar(
        ranking,
        x=coluna,
        y="identificacao",
        orientation="h",
        text=coluna,
        color_discrete_sequence=[cor],
        custom_data=["team", "minutes_played"],
    )

    grafico.update_traces(
        textposition="outside",
        textfont=dict(size=14, color="#F3F7FC"),
        marker=dict(
            line=dict(width=0),
            opacity=0.95,
        ),
        hovertemplate=(
            "<b>%{y}</b>"
            "<br>Quantidade: %{x}"
            "<br>Minutos: %{customdata[1]:.2f}"
            "<extra></extra>"
        ),
    )

    grafico.update_layout(
        title=dict(text=titulo, font=dict(size=19)),
        height=max(350, len(ranking) * 62 + 100),
        margin=dict(l=10, r=55, t=55, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DDE8F4"),
        showlegend=False,
        bargap=0.38,
        xaxis=dict(
            title="Quantidade",
            showgrid=True,
            gridcolor="rgba(160,185,210,0.12)",
            rangemode="tozero",
        ),
        yaxis=dict(
            title="",
            showgrid=False,
            categoryorder="array",
            categoryarray=list(
                reversed(ranking["identificacao"].tolist())
            ),
            tickfont=dict(size=12),
        ),
    )

    st.plotly_chart(
        grafico,
        use_container_width=True,
        config={"displayModeBar": False},
    )


def mostrar_pagina_rankings(jogadores: pd.DataFrame):
    """Página de destaques individuais da partida."""

    titulo_secao("🏆 Rankings de Jogadores")

    st.write(
        "Descubra os atletas que mais se destacaram "
        "na partida selecionada."
    )

    if jogadores.empty:
        st.info("Nenhum jogador disponível nesta partida.")
        return

    participantes = jogadores.copy()

    participantes["minutes_played"] = pd.to_numeric(
        participantes["minutes_played"],
        errors="coerce",
    ).fillna(0)

    participantes = participantes[
        participantes["minutes_played"] > 0
    ].copy()

    if participantes.empty:
        st.info(
            "Não existem jogadores com participação "
            "registrada nesta partida."
        )
        return

    # ======================================
    # DESTAQUES DA PARTIDA
    # ======================================

    titulo_secao("Destaques individuais")

    destaques = [
        ("⚽ Artilharia", "goals"),
        ("🎯 Assistências", "assists"),
        ("🔄 Mais passes", "passes"),
        ("🥅 Mais finalizações", "shots"),
    ]

    colunas = st.columns(4)

    for coluna_visual, (titulo, indicador) in zip(
        colunas, destaques
    ):
        ranking = preparar_ranking(
            participantes,
            indicador,
            limite=1,
        )

        with coluna_visual:
            if ranking.empty:
                st.metric(titulo, "—")
                continue

            lider = ranking.iloc[0]
            quantidade = int(lider[indicador])

            if quantidade == 0:
                st.metric(titulo, "0")
                st.caption("Nenhum registro")
            else:
                st.metric(titulo, quantidade)
                st.caption(
                    f"{lider['player_name']} "
                    f"· {lider['team']}"
                )

    # ======================================
    # FILTROS
    # ======================================

    titulo_secao("Ranking detalhado")

    coluna_1, coluna_2, coluna_3 = st.columns(
        [2, 2, 1]
    )

    with coluna_1:
        indicador_nome = st.selectbox(
            "Estatística",
            options=list(RANKINGS.keys()),
            key="ranking_indicador",
        )

    with coluna_2:
        equipes = sorted(
            participantes["team"].dropna().unique().tolist()
        )

        equipe = st.selectbox(
            "Equipe",
            options=["Todas as equipes"] + equipes,
            key="ranking_equipe",
        )

    with coluna_3:
        quantidade = st.selectbox(
            "Top jogadores",
            options=[3, 5, 10, 20],
            index=1,
            key="ranking_quantidade",
        )

    filtrados = participantes.copy()

    if equipe != "Todas as equipes":
        filtrados = filtrados[
            filtrados["team"] == equipe
        ]

    indicador = RANKINGS[indicador_nome]
    cor = CORES[indicador_nome]

    ranking = preparar_ranking(
        filtrados,
        indicador,
        limite=quantidade,
    )

    if ranking.empty:
        st.info("Nenhum jogador encontrado.")
        return

    if ranking[indicador].max() == 0:
        st.info(
            "Nenhum jogador registrou essa estatística "
            "na seleção atual."
        )
        return

    # Não classifica jogadores com zero como líderes.
    ranking = ranking[ranking[indicador] > 0].copy()

    coluna_lista, coluna_grafico = st.columns(
        [1, 1.7],
        gap="large",
    )

    with coluna_lista:
        st.markdown("#### Classificação")

        for _, jogador in ranking.iterrows():
            posicao = int(jogador["posicao_ranking"])

            medalha = {
                1: "🥇",
                2: "🥈",
                3: "🥉",
            }.get(posicao, f"{posicao}º")

            with st.container(border=True):
                esquerda, direita = st.columns(
                    [3, 1],
                    vertical_alignment="center",
                )

                with esquerda:
                    st.markdown(
                        f"**{medalha} {jogador['player_name']}**"
                    )
                    st.caption(jogador["team"])

                with direita:
                    st.metric(
                        "Total",
                        int(jogador[indicador]),
                    )

    with coluna_grafico:
        mostrar_grafico_ranking(
            ranking,
            indicador,
            cor,
            indicador_nome,
        )

    # ======================================
    # TABELA COMPLETA
    # ======================================

    titulo_secao("Estatísticas dos destaques")

    tabela = ranking[
        [
            "posicao_ranking",
            "player_name",
            "team",
            "minutes_played",
            indicador,
        ]
    ].copy()

    tabela.columns = [
        "Posição",
        "Jogador",
        "Equipe",
        "Minutos",
        "Quantidade",
    ]

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Fonte: StatsBomb Open Data. "
        "Os rankings utilizam os eventos da partida "
        "e consideram jogadores com participação registrada. "
        "Desarmes tentados e bem-sucedidos são "
        "indicadores diferentes."
    )
