
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from streamlit_app.ui_components import titulo_secao


VERDE = "#24D68A"
AZUL = "#53A9FF"
AMARELO = "#F4BC58"
FUNDO = "#14283D"


# ==================================================
# TRATAMENTO DE DADOS
# ==================================================

def valor_numerico(valor):
    """Converte valores numericos sem gerar erros."""

    resultado = pd.to_numeric(
        pd.Series([valor]),
        errors="coerce",
    ).iloc[0]

    if pd.isna(resultado):
        return 0.0

    return float(resultado)


def preparar_jogadores(jogadores):
    """Prepara as estatisticas para a interface."""

    dados = jogadores.copy()

    if dados.empty:
        return dados

    colunas_numericas = [
        "player_id",
        "minutes_played",
        "passes",
        "passes_completed",
        "pass_accuracy",
        "shots",
        "goals",
        "assists",
        "tackles",
        "tackles_won",
    ]

    for coluna in colunas_numericas:
        if coluna not in dados.columns:
            dados[coluna] = 0

        dados[coluna] = pd.to_numeric(
            dados[coluna],
            errors="coerce",
        ).fillna(0)

    dados["player_name"] = dados[
        "player_name"
    ].fillna("Jogador desconhecido")

    dados["team"] = dados[
        "team"
    ].fillna("Equipe desconhecida")

    dados["pass_accuracy"] = (
        100
        * dados["passes_completed"]
        / dados["passes"].replace(0, float("nan"))
    ).fillna(0)

    dados["participou"] = (
        dados["minutes_played"] > 0
    )

    dados["participacoes_gol"] = (
        dados["goals"] + dados["assists"]
    )

    return dados


def calcular_por_90(valor, minutos):
    """Normaliza a estatistica para 90 minutos."""

    if minutos <= 0:
        return None

    return (valor / minutos) * 90


# ==================================================
# CABECALHO DO JOGADOR
# ==================================================

def mostrar_cabecalho(perfil):
    """Mostra um cartao com informacoes do atleta."""

    nome = escape(str(perfil["player_name"]))
    equipe = escape(str(perfil["team"]))

    minutos = valor_numerico(
        perfil["minutes_played"]
    )

    status = (
        "Participou da partida"
        if minutos > 0
        else "Sem minutos registrados"
    )

    html = "".join([
        '<div style="',
        'padding:28px 30px;',
        'border-radius:20px;',
        'border:1px solid #335571;',
        'background:linear-gradient(115deg,',
        '#173D42 0%,#152D42 48%,#101D31 100%);',
        'margin:14px 0 24px;">',

        '<div style="font-size:12px;',
        'letter-spacing:1.6px;',
        'color:#94CBB6;',
        'font-weight:750;">',
        'PERFIL DE DESEMPENHO',
        '</div>',

        '<div style="font-size:clamp(23px,3vw,38px);',
        'font-weight:850;',
        'color:white;',
        'margin-top:8px;',
        'line-height:1.2;">',
        nome,
        '</div>',

        '<div style="color:#B8CBD9;',
        'font-size:15px;',
        'margin-top:10px;">',
        equipe,
        ' &nbsp; • &nbsp; ',
        escape(status),
        '</div>',

        '</div>',
    ])

    st.markdown(
        html,
        unsafe_allow_html=True,
    )


# ==================================================
# INDICADORES INDIVIDUAIS
# ==================================================

def mostrar_indicadores(perfil):
    """Exibe os principais numeros da partida."""

    titulo_secao("Indicadores de desempenho")

    linha_1 = st.columns(4)

    indicadores_1 = [
        (
            "Minutos jogados",
            f"{perfil['minutes_played']:.2f}",
        ),
        ("Passes", int(perfil["passes"])),
        ("Passes certos", int(perfil["passes_completed"])),
        (
            "Precisão dos passes",
            f"{perfil['pass_accuracy']:.1f}%",
        ),
    ]

    for coluna, (nome, valor) in zip(
        linha_1,
        indicadores_1,
    ):
        coluna.metric(nome, valor)

    linha_2 = st.columns(4)

    indicadores_2 = [
        ("Finalizações", int(perfil["shots"])),
        ("Gols", int(perfil["goals"])),
        ("Assistências", int(perfil["assists"])),
        ("Desarmes tentados", int(perfil["tackles"])),
    ]

    for coluna, (nome, valor) in zip(
        linha_2,
        indicadores_2,
    ):
        coluna.metric(nome, valor)

    st.caption(
        "Desarmes bem-sucedidos: "
        f"{int(perfil['tackles_won'])} "
        "• Participações em gol: "
        f"{int(perfil['participacoes_gol'])}"
    )


# ==================================================
# GRAFICO DE DESEMPENHO
# ==================================================

def mostrar_grafico_desempenho(perfil):
    """Exibe as estatisticas em barras horizontais."""

    titulo_secao("Distribuição do desempenho")

    indicadores = {
        "Passes realizados": "passes",
        "Passes completados": "passes_completed",
        "Finalizações": "shots",
        "Gols": "goals",
        "Assistências": "assists",
        "Desarmes tentados": "tackles",
        "Desarmes ganhos": "tackles_won",
    }

    nomes = list(indicadores.keys())

    valores = [
        valor_numerico(perfil[coluna])
        for coluna in indicadores.values()
    ]

    cores = [
        VERDE,
        "#17A883",
        AZUL,
        AMARELO,
        "#B88AFF",
        "#FF8C86",
        "#F56C75",
    ]

    figura = go.Figure()

    figura.add_trace(
        go.Bar(
            x=valores[::-1],
            y=nomes[::-1],
            orientation="h",
            marker=dict(
                color=cores[::-1],
                line=dict(width=0),
            ),
            text=[
                f"{valor:g}"
                for valor in valores[::-1]
            ],
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Quantidade: %{x}"
                "<extra></extra>"
            ),
        )
    )

    figura.update_layout(
        height=440,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color="#DDE8F4",
            size=12,
        ),
        margin=dict(
            l=20,
            r=65,
            t=25,
            b=35,
        ),
        xaxis=dict(
            title="Quantidade",
            showgrid=True,
            gridcolor="rgba(150,185,210,.12)",
            rangemode="tozero",
        ),
        yaxis=dict(
            title="",
            showgrid=False,
            automargin=True,
        ),
        showlegend=False,
        bargap=0.36,
    )

    st.plotly_chart(
        figura,
        use_container_width=True,
        config={
            "displayModeBar": False,
        },
    )


# ==================================================
# INDICADORES POR 90 MINUTOS
# ==================================================

def mostrar_por_90(perfil):
    """Apresenta estatisticas normalizadas."""

    titulo_secao("Desempenho por 90 minutos")

    minutos = valor_numerico(
        perfil["minutes_played"]
    )

    if minutos <= 0:
        st.info(
            "Não é possível calcular indicadores por "
            "90 minutos para um jogador sem participação."
        )
        return

    indicadores = [
        ("Passes / 90", "passes"),
        ("Finalizações / 90", "shots"),
        ("Desarmes / 90", "tackles"),
        ("Gols + assistências / 90", "participacoes_gol"),
    ]

    colunas = st.columns(4)

    for coluna, (titulo, campo) in zip(
        colunas,
        indicadores,
    ):
        valor = calcular_por_90(
            valor_numerico(perfil[campo]),
            minutos,
        )

        coluna.metric(
            titulo,
            f"{valor:.2f}",
        )

    if minutos < 30:
        st.caption(
            "O jogador participou de menos de 30 minutos. "
            "Indicadores por 90 minutos podem ficar "
            "artificialmente elevados em amostras pequenas."
        )
    else:
        st.caption(
            "Indicadores por 90 minutos permitem comparar "
            "a frequência das ações, considerando "
            "o tempo de participação."
        )


# ==================================================
# COMPARACAO COM A EQUIPE
# ==================================================

def mostrar_comparacao_equipe(perfil, jogadores):
    """Compara o atleta com a media dos companheiros."""

    titulo_secao("Jogador x média da equipe")

    equipe = perfil["team"]

    companheiros = jogadores[
        (jogadores["team"] == equipe)
        & (jogadores["minutes_played"] >= 30)
    ].copy()

    if companheiros.empty:
        st.info(
            "Não há participantes suficientes "
            "para calcular a média da equipe."
        )
        return

    indicadores = {
        "Passes / 90": "passes",
        "Finalizações / 90": "shots",
        "Desarmes / 90": "tackles",
    }

    registros = []

    for nome, campo in indicadores.items():
        valor_jogador = calcular_por_90(
            valor_numerico(perfil[campo]),
            valor_numerico(perfil["minutes_played"]),
        )

        if valor_jogador is None:
            continue

        taxas_equipe = (
            companheiros[campo]
            / companheiros["minutes_played"]
            * 90
        )

        registros.append({
            "Indicador": nome,
            "Jogador": valor_jogador,
            "Média da equipe": taxas_equipe.mean(),
        })

    if not registros:
        st.info(
            "Comparação indisponível para este jogador."
        )
        return

    comparacao = pd.DataFrame(registros)

    figura = go.Figure()

    figura.add_trace(
        go.Bar(
            name=str(perfil["player_name"]),
            x=comparacao["Indicador"],
            y=comparacao["Jogador"],
            marker_color=VERDE,
            text=comparacao["Jogador"].round(2),
            textposition="outside",
        )
    )

    figura.add_trace(
        go.Bar(
            name="Média da equipe",
            x=comparacao["Indicador"],
            y=comparacao["Média da equipe"],
            marker_color=AZUL,
            text=comparacao["Média da equipe"].round(2),
            textposition="outside",
        )
    )

    figura.update_layout(
        barmode="group",
        height=375,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DDE8F4"),
        margin=dict(l=20, r=20, t=35, b=35),
        legend=dict(
            orientation="h",
            y=1.15,
        ),
        yaxis=dict(
            title="Ações por 90 minutos",
            rangemode="tozero",
            gridcolor="rgba(150,185,210,.12)",
        ),
        xaxis=dict(title=""),
    )

    st.plotly_chart(
        figura,
        use_container_width=True,
        config={
            "displayModeBar": False,
        },
    )

    st.caption(
        "Média calculada entre os jogadores da mesma "
        "equipe com pelo menos 30 minutos registrados. "
        "Os valores são taxas individuais por 90 minutos, "
        "não totais da equipe."
    )


# ==================================================
# TABELA DOS JOGADORES
# ==================================================

def mostrar_tabela(jogadores):
    """Exibe uma tabela organizada para exploracao."""

    titulo_secao("Elenco e estatísticas")

    colunas = [
        "player_name",
        "team",
        "minutes_played",
        "passes",
        "passes_completed",
        "pass_accuracy",
        "shots",
        "goals",
        "assists",
        "tackles",
    ]

    tabela = jogadores[colunas].copy()

    tabela = tabela.sort_values(
        by=["minutes_played", "player_name"],
        ascending=[False, True],
    )

    tabela.columns = [
        "Jogador",
        "Equipe",
        "Minutos",
        "Passes",
        "Passes certos",
        "Precisão (%)",
        "Finalizações",
        "Gols",
        "Assistências",
        "Desarmes",
    ]

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Minutos": st.column_config.NumberColumn(
                format="%.2f"
            ),
            "Precisão (%)": st.column_config.NumberColumn(
                format="%.1f%%"
            ),
        },
    )


# ==================================================
# PAGINA PRINCIPAL
# ==================================================

def mostrar_pagina_jogadores(jogadores):
    """Monta o painel completo de jogadores."""

    titulo_secao("👥 Central de Jogadores")

    st.write(
        "Explore os perfis individuais, indicadores "
        "de desempenho e estatísticas por 90 minutos "
        "dos atletas da partida selecionada."
    )

    if jogadores is None or jogadores.empty:
        st.info(
            "Nenhum jogador disponível nesta partida."
        )
        return

    dados = preparar_jogadores(jogadores)

    equipes = sorted(
        dados["team"].dropna().unique().tolist()
    )

    coluna_equipe, coluna_jogador = st.columns(
        [1, 2],
        gap="large",
    )

    with coluna_equipe:
        equipe_escolhida = st.selectbox(
            "Filtrar por equipe",
            ["Todas as equipes"] + equipes,
            key="perfil_filtro_equipe",
        )

    filtrados = dados.copy()

    if equipe_escolhida != "Todas as equipes":
        filtrados = filtrados[
            filtrados["team"] == equipe_escolhida
        ].copy()

    filtrados = filtrados.sort_values(
        by=["team", "player_name"]
    )

    identificadores = (
        filtrados["player_id"]
        .astype(int)
        .tolist()
    )

    nomes = {
        int(linha["player_id"]): (
            f"{linha['player_name']} — {linha['team']}"
        )
        for _, linha in filtrados.iterrows()
    }

    if not identificadores:
        st.info(
            "Nenhum jogador corresponde ao filtro."
        )
        return

    with coluna_jogador:
        jogador_id = st.selectbox(
            "Selecione um jogador",
            options=identificadores,
            format_func=lambda identificador: nomes[
                identificador
            ],
            key="perfil_jogador_selecionado",
        )

    perfil = filtrados[
        filtrados["player_id"] == jogador_id
    ].iloc[0]

    mostrar_cabecalho(perfil)

    mostrar_indicadores(perfil)

    mostrar_grafico_desempenho(perfil)

    mostrar_por_90(perfil)

    if valor_numerico(perfil["minutes_played"]) > 0:
        mostrar_comparacao_equipe(
            perfil,
            dados,
        )

    mostrar_tabela(filtrados)

    st.caption(
        "Fonte: StatsBomb Open Data. "
        "As estatísticas consideram os eventos "
        "registrados na partida selecionada."
    )
