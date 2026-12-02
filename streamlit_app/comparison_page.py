
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from streamlit_app.ui_components import titulo_secao


VERDE = "#24D68A"
AZUL = "#53A9FF"
AMARELO = "#F4BC58"

INDICADORES = {
    "Minutos jogados": ("minutes_played", "min"),
    "Passes realizados": ("passes", ""),
    "Passes certos": ("passes_completed", ""),
    "Precisão dos passes": ("pass_accuracy", "%"),
    "Finalizações": ("shots", ""),
    "Gols": ("goals", ""),
    "Assistências": ("assists", ""),
    "Desarmes tentados": ("tackles", ""),
    "Desarmes bem-sucedidos": ("tackles_won", ""),
}

POR_90 = {
    "Passes / 90": "passes",
    "Finalizações / 90": "shots",
    "Gols / 90": "goals",
    "Assistências / 90": "assists",
    "Desarmes / 90": "tackles",
}


# ==========================================
# PREPARACAO DOS DADOS
# ==========================================

def preparar_dados(jogadores):
    """Organiza os dados necessarios para comparar."""

    if jogadores is None or jogadores.empty:
        return pd.DataFrame()

    dados = jogadores.copy()

    colunas = [
        "player_id",
        "minutes_played",
        "passes",
        "passes_completed",
        "shots",
        "goals",
        "assists",
        "tackles",
        "tackles_won",
    ]

    for coluna in colunas:
        if coluna not in dados.columns:
            dados[coluna] = 0

        dados[coluna] = pd.to_numeric(
            dados[coluna],
            errors="coerce",
        ).fillna(0)

    for coluna in ["player_name", "team"]:
        if coluna not in dados.columns:
            dados[coluna] = "Não informado"

        dados[coluna] = dados[coluna].fillna(
            "Não informado"
        ).astype(str)

    dados["pass_accuracy"] = (
        100
        * dados["passes_completed"]
        / dados["passes"].replace(0, float("nan"))
    ).fillna(0)

    dados = dados[
        dados["minutes_played"] > 0
    ].copy()

    return dados.sort_values(
        ["team", "player_name"]
    )


def valor_por_90(valor, minutos):
    """Calcula a frequencia de acoes por 90 minutos."""

    if minutos <= 0:
        return 0.0

    return float(valor) / float(minutos) * 90


def formatar_valor(valor, unidade=""):
    """Formata uma estatistica para exibicao."""

    if unidade == "%":
        return f"{valor:.2f}%"

    if unidade == "min":
        return f"{valor:.2f} min"

    return f"{int(valor)}"


# ==========================================
# CABECALHO DO CONFRONTO
# ==========================================

def mostrar_confronto(perfil_1, perfil_2):
    """Exibe os dois atletas no painel de confronto."""

    nome_1 = escape(str(perfil_1["player_name"]))
    nome_2 = escape(str(perfil_2["player_name"]))

    equipe_1 = escape(str(perfil_1["team"]))
    equipe_2 = escape(str(perfil_2["team"]))

    html = "".join([
        '<div style="',
        'display:grid;',
        'grid-template-columns:1fr auto 1fr;',
        'align-items:center;',
        'gap:18px;',
        'padding:30px 24px;',
        'border-radius:20px;',
        'border:1px solid #335571;',
        'background:linear-gradient(115deg,',
        '#164338,#132B42,#183C57);',
        'margin:20px 0 25px;">',

        '<div style="text-align:center;">',
        '<div style="color:#24D68A;',
        'font-size:12px;font-weight:800;">',
        'JOGADOR 1',
        '</div>',
        '<div style="font-size:clamp(17px,2vw,27px);',
        'font-weight:850;color:white;',
        'margin:10px 0;">',
        nome_1,
        '</div>',
        '<div style="color:#B5CADB;">',
        equipe_1,
        '</div>',
        '</div>',

        '<div style="font-size:24px;',
        'font-weight:900;color:#AAC2D4;">',
        'VS',
        '</div>',

        '<div style="text-align:center;">',
        '<div style="color:#53A9FF;',
        'font-size:12px;font-weight:800;">',
        'JOGADOR 2',
        '</div>',
        '<div style="font-size:clamp(17px,2vw,27px);',
        'font-weight:850;color:white;',
        'margin:10px 0;">',
        nome_2,
        '</div>',
        '<div style="color:#B5CADB;">',
        equipe_2,
        '</div>',
        '</div>',

        '</div>',
    ])

    st.markdown(
        html,
        unsafe_allow_html=True,
    )


# ==========================================
# INDICADORES PRINCIPAIS
# ==========================================

def mostrar_resumo(perfil_1, perfil_2):
    """Apresenta estatisticas lado a lado."""

    titulo_secao("Desempenho dos jogadores")

    coluna_1, coluna_2 = st.columns(2, gap="large")

    principais = [
        ("Minutos", "minutes_played"),
        ("Passes", "passes"),
        ("Passes certos", "passes_completed"),
        ("Precisão", "pass_accuracy"),
        ("Finalizações", "shots"),
        ("Gols", "goals"),
        ("Assistências", "assists"),
        ("Desarmes", "tackles"),
    ]

    for coluna_visual, perfil in [
        (coluna_1, perfil_1),
        (coluna_2, perfil_2),
    ]:
        with coluna_visual:
            st.markdown(
                f"#### {perfil['player_name']}"
            )
            st.caption(perfil["team"])

            linhas = [
                principais[:4],
                principais[4:],
            ]

            for linha in linhas:
                metricas = st.columns(2)

                for indice, (titulo, campo) in enumerate(
                    linha
                ):
                    with metricas[indice % 2]:
                        valor = float(perfil[campo])

                        if campo == "minutes_played":
                            exibicao = f"{valor:.2f}"
                        elif campo == "pass_accuracy":
                            exibicao = f"{valor:.1f}%"
                        else:
                            exibicao = str(int(valor))

                        st.metric(titulo, exibicao)

                        if indice % 2 == 1 and indice < 3:
                            metricas = st.columns(2)


# ==========================================
# TABELA COM DESTAQUES
# ==========================================

def mostrar_tabela_comparativa(perfil_1, perfil_2):
    """Identifica quem teve maior valor por indicador."""

    titulo_secao("Comparação estatística")

    registros = []

    for titulo, (campo, unidade) in INDICADORES.items():
        valor_1 = float(perfil_1[campo])
        valor_2 = float(perfil_2[campo])

        if valor_1 > valor_2:
            destaque = str(perfil_1["player_name"])
        elif valor_2 > valor_1:
            destaque = str(perfil_2["player_name"])
        else:
            destaque = "Empate"

        registros.append({
            "Indicador": titulo,
            str(perfil_1["player_name"]): formatar_valor(
                valor_1, unidade
            ),
            str(perfil_2["player_name"]): formatar_valor(
                valor_2, unidade
            ),
            "Maior valor": destaque,
        })

    tabela = pd.DataFrame(registros)

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "A coluna 'Maior valor' indica apenas o número "
        "mais alto, não necessariamente melhor desempenho "
        "geral. Minutos e volume de ações são influenciados "
        "pelo tempo de participação."
    )


# ==========================================
# GRAFICO COMPARATIVO
# ==========================================

def mostrar_grafico_comparativo(perfil_1, perfil_2):
    """Mostra os indicadores selecionados pelo usuario."""

    titulo_secao("Comparação visual")

    indicadores = {
        titulo: campo
        for titulo, (campo, unidade)
        in INDICADORES.items()
        if campo != "minutes_played"
    }

    selecionados = st.multiselect(
        "Indicadores do gráfico",
        options=list(indicadores.keys()),
        default=[
            "Passes realizados",
            "Passes certos",
            "Finalizações",
            "Desarmes tentados",
        ],
        key="comparacao_indicadores",
    )

    if not selecionados:
        st.info("Selecione ao menos um indicador.")
        return

    nomes = selecionados

    valores_1 = [
        float(perfil_1[indicadores[nome]])
        for nome in nomes
    ]

    valores_2 = [
        float(perfil_2[indicadores[nome]])
        for nome in nomes
    ]

    figura = go.Figure()

    figura.add_trace(
        go.Bar(
            name=str(perfil_1["player_name"]),
            x=nomes,
            y=valores_1,
            marker_color=VERDE,
            text=[f"{valor:.1f}" for valor in valores_1],
            textposition="outside",
        )
    )

    figura.add_trace(
        go.Bar(
            name=str(perfil_2["player_name"]),
            x=nomes,
            y=valores_2,
            marker_color=AZUL,
            text=[f"{valor:.1f}" for valor in valores_2],
            textposition="outside",
        )
    )

    figura.update_layout(
        barmode="group",
        height=430,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DDE8F4"),
        margin=dict(l=20, r=20, t=55, b=55),
        legend=dict(
            orientation="h",
            y=1.15,
        ),
        xaxis=dict(title=""),
        yaxis=dict(
            title="Valor",
            rangemode="tozero",
            gridcolor="rgba(150,185,210,.12)",
        ),
    )

    st.plotly_chart(
        figura,
        use_container_width=True,
        config={"displayModeBar": False},
    )

    st.caption(
        "O gráfico apresenta valores absolutos. "
        "Indicadores percentuais devem ser interpretados "
        "separadamente das contagens."
    )


# ==========================================
# INDICADORES POR 90 MINUTOS
# ==========================================

def mostrar_comparacao_por_90(perfil_1, perfil_2):
    """Compara as taxas de acoes por 90 minutos."""

    titulo_secao("Comparação por 90 minutos")

    minutos_1 = float(perfil_1["minutes_played"])
    minutos_2 = float(perfil_2["minutes_played"])

    figura = go.Figure()

    for perfil, minutos, cor in [
        (perfil_1, minutos_1, VERDE),
        (perfil_2, minutos_2, AZUL),
    ]:
        valores = [
            valor_por_90(
                float(perfil[campo]),
                minutos,
            )
            for campo in POR_90.values()
        ]

        figura.add_trace(
            go.Bar(
                name=str(perfil["player_name"]),
                x=list(POR_90.keys()),
                y=valores,
                marker_color=cor,
                text=[
                    f"{valor:.2f}"
                    for valor in valores
                ],
                textposition="outside",
            )
        )

    figura.update_layout(
        barmode="group",
        height=410,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DDE8F4"),
        margin=dict(l=20, r=20, t=55, b=60),
        legend=dict(orientation="h", y=1.15),
        xaxis=dict(title=""),
        yaxis=dict(
            title="Ações por 90 minutos",
            rangemode="tozero",
            gridcolor="rgba(150,185,210,.12)",
        ),
    )

    st.plotly_chart(
        figura,
        use_container_width=True,
        config={"displayModeBar": False},
    )

    if min(minutos_1, minutos_2) < 30:
        st.info(
            "Pelo menos um dos jogadores atuou menos "
            "de 30 minutos. Taxas por 90 minutos podem "
            "ficar muito elevadas em amostras pequenas."
        )
    else:
        st.caption(
            "As estatísticas por 90 minutos ajudam "
            "a comparar atletas com tempos de jogo "
            "diferentes."
        )


# ==========================================
# RESUMO AUTOMATICO
# ==========================================

def mostrar_destaques(perfil_1, perfil_2):
    """Apresenta as diferencas mais relevantes."""

    titulo_secao("Destaques do confronto")

    indicadores = [
        ("passes", "passes"),
        ("shots", "finalizações"),
        ("goals", "gols"),
        ("assists", "assistências"),
        ("tackles", "desarmes tentados"),
    ]

    observacoes = []

    for campo, descricao in indicadores:
        valor_1 = float(perfil_1[campo])
        valor_2 = float(perfil_2[campo])

        if valor_1 == valor_2:
            continue

        lider = (
            perfil_1 if valor_1 > valor_2
            else perfil_2
        )

        quantidade = max(valor_1, valor_2)

        observacoes.append(
            f"**{lider['player_name']}** registrou "
            f"mais {descricao}, com "
            f"**{int(quantidade)}** na partida."
        )

    if not observacoes:
        st.info(
            "Os jogadores apresentaram números iguais "
            "nos indicadores comparados."
        )
        return

    for observacao in observacoes:
        with st.container(border=True):
            st.markdown(observacao)

    st.caption(
        "Destaques gerados por regras estatísticas, "
        "sem uso de IA generativa. "
        "A quantidade de ações não determina, sozinha, "
        "qual jogador teve a melhor atuação."
    )


# ==========================================
# PAGINA PRINCIPAL
# ==========================================

def mostrar_pagina_comparacoes(jogadores):
    """Exibe a pagina completa de comparacao."""

    titulo_secao("⚖️ Arena de Comparações")

    st.write(
        "Compare dois atletas da partida em tempo de jogo, "
        "estatísticas, eficiência e indicadores por "
        "90 minutos."
    )

    dados = preparar_dados(jogadores)

    if dados.empty or len(dados) < 2:
        st.info(
            "Não existem dois jogadores com participação "
            "registrada para comparar."
        )
        return

    opcoes = {
        int(linha["player_id"]): (
            f"{linha['player_name']} — {linha['team']}"
        )
        for _, linha in dados.iterrows()
    }

    ids = list(opcoes.keys())

    coluna_1, coluna_2 = st.columns(
        2, gap="large"
    )

    with coluna_1:
        jogador_1 = st.selectbox(
            "Primeiro jogador",
            options=ids,
            format_func=lambda identificador: (
                opcoes[identificador]
            ),
            key="arena_jogador_1",
        )

    with coluna_2:
        jogador_2 = st.selectbox(
            "Segundo jogador",
            options=ids,
            index=1,
            format_func=lambda identificador: (
                opcoes[identificador]
            ),
            key="arena_jogador_2",
        )

    if jogador_1 == jogador_2:
        st.warning(
            "Selecione dois jogadores diferentes."
        )
        return

    perfil_1 = dados[
        dados["player_id"] == jogador_1
    ].iloc[0]

    perfil_2 = dados[
        dados["player_id"] == jogador_2
    ].iloc[0]

    mostrar_confronto(perfil_1, perfil_2)

    mostrar_resumo(perfil_1, perfil_2)

    mostrar_tabela_comparativa(perfil_1, perfil_2)

    mostrar_grafico_comparativo(perfil_1, perfil_2)

    mostrar_comparacao_por_90(perfil_1, perfil_2)

    mostrar_destaques(perfil_1, perfil_2)

    st.caption(
        "Fonte: StatsBomb Open Data. "
        "Todos os indicadores correspondem "
        "à partida selecionada."
    )
