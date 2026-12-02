
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from services.statsbomb_service import carregar_eventos
from streamlit_app.ui_components import titulo_secao


CORES = ["#24D68A", "#53A9FF"]


# ==========================================
# CONSULTA DE EVENTOS
# ==========================================

@st.cache_data(ttl=3600, show_spinner=False)
def buscar_eventos_completos(match_id: int):
    """Consulta os eventos completos da StatsBomb."""

    return carregar_eventos(int(match_id))


# ==========================================
# ORGANIZACAO DOS DADOS
# ==========================================

def numero(valor):
    """Converte valores numericos com seguranca."""

    resultado = pd.to_numeric(
        pd.Series([valor]),
        errors="coerce",
    ).iloc[0]

    if pd.isna(resultado):
        return 0.0

    return float(resultado)


def preparar_indicadores(estatisticas):
    """Calcula os indicadores avancados das equipes."""

    dados = estatisticas.copy()

    colunas = [
        "passes",
        "passes_completed",
        "shots",
        "goals",
        "fouls",
        "yellow_cards",
        "red_cards",
    ]

    for coluna in colunas:
        if coluna not in dados.columns:
            dados[coluna] = 0

        dados[coluna] = pd.to_numeric(
            dados[coluna],
            errors="coerce",
        ).fillna(0)

    dados["precisao_passes"] = (
        100
        * dados["passes_completed"]
        / dados["passes"].replace(0, float("nan"))
    ).fillna(0)

    dados["eficiencia_ofensiva"] = (
        100
        * dados["goals"]
        / dados["shots"].replace(0, float("nan"))
    ).fillna(0)

    dados["passes_errados"] = (
        dados["passes"] - dados["passes_completed"]
    ).clip(lower=0)

    dados["finalizacoes_sem_gol"] = (
        dados["shots"] - dados["goals"]
    ).clip(lower=0)

    return dados


def preparar_finalizacoes(eventos):
    """Organiza os chutes e o xG dos eventos."""

    colunas = [
        "team",
        "player",
        "minute",
        "location",
        "shot_outcome",
        "shot_statsbomb_xg",
    ]

    if eventos is None or eventos.empty:
        return pd.DataFrame(columns=colunas)

    if "type" not in eventos.columns:
        return pd.DataFrame(columns=colunas)

    chutes = eventos[
        eventos["type"] == "Shot"
    ].copy()

    for coluna in colunas:
        if coluna not in chutes.columns:
            chutes[coluna] = None

    chutes["xg"] = pd.to_numeric(
        chutes["shot_statsbomb_xg"],
        errors="coerce",
    )

    chutes["gol"] = (
        chutes["shot_outcome"] == "Goal"
    )

    def coordenadas(localizacao):
        if (
            isinstance(localizacao, (list, tuple))
            and len(localizacao) >= 2
        ):
            try:
                return (
                    float(localizacao[0]),
                    float(localizacao[1]),
                )
            except (TypeError, ValueError):
                pass

        return (None, None)

    posicoes = chutes["location"].apply(coordenadas)

    chutes["x"] = posicoes.apply(lambda ponto: ponto[0])
    chutes["y"] = posicoes.apply(lambda ponto: ponto[1])

    return chutes


# ==========================================
# ESTILO DOS GRAFICOS
# ==========================================

def ajustar_grafico(figura, altura=370):
    """Padroniza os graficos da plataforma."""

    figura.update_layout(
        height=altura,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DDE8F4"),
        margin=dict(l=20, r=20, t=55, b=35),
        legend_title_text="",
        title_font=dict(size=17),
    )

    figura.update_yaxes(
        gridcolor="rgba(160,185,210,0.12)"
    )

    return figura


# ==========================================
# COMPARACAO DE EQUIPES
# ==========================================

def mostrar_comparacao_avancada(dados):
    """Apresenta precisao e eficiencia dos times."""

    titulo_secao("Indicadores de desempenho")

    coluna_1, coluna_2 = st.columns(2, gap="large")

    with coluna_1:
        figura = px.bar(
            dados,
            x="team",
            y="precisao_passes",
            color="team",
            text="precisao_passes",
            title="Precisão dos passes (%)",
            color_discrete_sequence=CORES,
        )

        figura.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
        )

        figura.update_yaxes(
            range=[0, 110],
            title="Precisão (%)",
        )

        figura.update_xaxes(title="")

        st.plotly_chart(
            ajustar_grafico(figura),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    with coluna_2:
        figura = px.bar(
            dados,
            x="team",
            y="eficiencia_ofensiva",
            color="team",
            text="eficiencia_ofensiva",
            title="Conversão de finalizações em gols (%)",
            color_discrete_sequence=CORES,
        )

        figura.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
        )

        figura.update_yaxes(
            title="Conversão (%)",
            rangemode="tozero",
        )

        figura.update_xaxes(title="")

        st.plotly_chart(
            ajustar_grafico(figura),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    tabela = dados[
        [
            "team",
            "passes",
            "passes_completed",
            "precisao_passes",
            "shots",
            "goals",
            "eficiencia_ofensiva",
        ]
    ].copy()

    tabela.columns = [
        "Equipe",
        "Passes",
        "Passes certos",
        "Precisão (%)",
        "Finalizações",
        "Gols em finalizações",
        "Conversão (%)",
    ]

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Precisão (%)": st.column_config.NumberColumn(
                format="%.2f%%"
            ),
            "Conversão (%)": st.column_config.NumberColumn(
                format="%.2f%%"
            ),
        },
    )


# ==========================================
# XG - GOLS ESPERADOS
# ==========================================

def mostrar_xg(chutes, equipes):
    """Exibe gols esperados quando o dado existir."""

    titulo_secao("Gols esperados (xG)")

    if chutes.empty or chutes["xg"].notna().sum() == 0:
        st.info(
            "O xG não está disponível para esta partida."
        )
        return

    xg_por_equipe = (
        chutes.groupby("team")["xg"]
        .sum(min_count=1)
    )

    gols_por_equipe = (
        chutes[chutes["gol"]]
        .groupby("team")
        .size()
    )

    registros = []

    for equipe in equipes:
        valor_xg = xg_por_equipe.get(equipe, float("nan"))
        gols = int(gols_por_equipe.get(equipe, 0))

        registros.append({
            "Equipe": equipe,
            "xG": valor_xg,
            "Gols": gols,
        })

    tabela = pd.DataFrame(registros)

    colunas = st.columns(len(equipes))

    for coluna, equipe in zip(colunas, registros):
        with coluna:
            if pd.isna(equipe["xG"]):
                st.metric(
                    f"xG · {equipe['Equipe']}",
                    "Indisponível",
                )
            else:
                st.metric(
                    f"xG · {equipe['Equipe']}",
                    f"{equipe['xG']:.2f}",
                )

    grafico_dados = tabela.melt(
        id_vars="Equipe",
        value_vars=["xG", "Gols"],
        var_name="Indicador",
        value_name="Valor",
    ).dropna(subset=["Valor"])

    figura = px.bar(
        grafico_dados,
        x="Equipe",
        y="Valor",
        color="Indicador",
        barmode="group",
        text_auto=".2f",
        title="Gols marcados x gols esperados",
        color_discrete_sequence=CORES,
    )

    figura.update_xaxes(title="")
    figura.update_yaxes(title="Quantidade")

    st.plotly_chart(
        ajustar_grafico(figura),
        use_container_width=True,
        config={"displayModeBar": False},
    )

    st.caption(
        "xG é a soma da probabilidade estimada de gol "
        "de cada finalização registrada pela StatsBomb. "
        "Não representa um placar previsto."
    )


# ==========================================
# MAPA DE FINALIZACOES
# ==========================================

def mostrar_mapa_finalizacoes(chutes):
    """Mostra de onde partiram as finalizacoes."""

    titulo_secao("Mapa de finalizações")

    if chutes.empty:
        st.info("Nenhuma finalização registrada.")
        return

    dados = chutes.dropna(subset=["x", "y"]).copy()

    if dados.empty:
        st.info(
            "As coordenadas das finalizações "
            "não estão disponíveis."
        )
        return

    figura = go.Figure()

    # Campo com dimensoes StatsBomb: 120 x 80.
    figura.add_shape(
        type="rect",
        x0=0,
        y0=0,
        x1=120,
        y1=80,
        line=dict(color="#8AD4B3", width=2),
        fillcolor="#103A32",
        layer="below",
    )

    figura.add_shape(
        type="line",
        x0=60,
        y0=0,
        x1=60,
        y1=80,
        line=dict(color="#80BDAA", width=1),
        layer="below",
    )

    figura.add_shape(
        type="rect",
        x0=102,
        y0=18,
        x1=120,
        y1=62,
        line=dict(color="#80BDAA", width=1),
        layer="below",
    )

    figura.add_shape(
        type="rect",
        x0=114,
        y0=30,
        x1=120,
        y1=50,
        line=dict(color="#80BDAA", width=1),
        layer="below",
    )

    equipes = list(dados["team"].dropna().unique())

    for indice, equipe in enumerate(equipes):
        chutes_equipe = dados[
            dados["team"] == equipe
        ].copy()

        cores_marcadores = [
            "#FFD166" if gol else CORES[indice % len(CORES)]
            for gol in chutes_equipe["gol"]
        ]

        tamanhos = (
            chutes_equipe["xg"]
            .fillna(0.08)
            .clip(lower=0.03)
            .apply(lambda x: min(32, 11 + x * 35))
        )

        nomes = (
            chutes_equipe["player"].fillna("Jogador")
            .astype(str)
            + " · "
            + chutes_equipe["minute"].fillna(0)
            .astype(int).astype(str)
            + "'"
        )

        figura.add_trace(
            go.Scatter(
                x=chutes_equipe["x"],
                y=chutes_equipe["y"],
                mode="markers",
                name=equipe,
                text=nomes,
                customdata=chutes_equipe[
                    ["shot_outcome", "xg"]
                ].fillna("Indisponível").to_numpy(),
                marker=dict(
                    size=tamanhos,
                    color=cores_marcadores,
                    opacity=0.85,
                    line=dict(
                        color="#FFFFFF",
                        width=1,
                    ),
                ),
                hovertemplate=(
                    "<b>%{text}</b>"
                    "<br>Resultado: %{customdata[0]}"
                    "<br>xG: %{customdata[1]}"
                    "<extra></extra>"
                ),
            )
        )

    figura.update_layout(
        title="Local das finalizações",
        height=490,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#DDE8F4"),
        xaxis=dict(
            range=[-2, 122],
            visible=False,
            scaleanchor="y",
        ),
        yaxis=dict(
            range=[82, -2],
            visible=False,
        ),
        margin=dict(l=10, r=10, t=55, b=10),
        legend=dict(orientation="h"),
    )

    st.plotly_chart(
        figura,
        use_container_width=True,
        config={"displayModeBar": False},
    )

    st.caption(
        "Cada círculo representa uma finalização. "
        "Os círculos amarelos indicam gols. "
        "Quando há xG, seu valor influencia o tamanho "
        "do círculo. As coordenadas seguem o padrão "
        "de ataque da StatsBomb."
    )


# ==========================================
# INSIGHTS AUTOMATICOS
# ==========================================

def mostrar_insights(dados, chutes):
    """Gera observacoes utilizando apenas estatisticas."""

    titulo_secao("Insights da partida")

    if len(dados) < 2:
        st.info(
            "Dados insuficientes para comparar as equipes."
        )
        return

    equipe_1 = dados.iloc[0]
    equipe_2 = dados.iloc[1]

    observacoes = []

    # Passes
    if equipe_1["passes"] != equipe_2["passes"]:
        lider_passes = max(
            [equipe_1, equipe_2],
            key=lambda linha: linha["passes"],
        )

        observacoes.append(
            f"**Volume de passes:** "
            f"{lider_passes['team']} registrou "
            f"{int(lider_passes['passes'])} passes, "
            "o maior total da partida."
        )

    # Precisao
    if (
        equipe_1["precisao_passes"]
        != equipe_2["precisao_passes"]
    ):
        lider_precisao = max(
            [equipe_1, equipe_2],
            key=lambda linha: linha["precisao_passes"],
        )

        observacoes.append(
            f"**Precisão:** "
            f"{lider_precisao['team']} apresentou "
            f"{lider_precisao['precisao_passes']:.1f}% "
            "de acerto nos passes."
        )

    # Finalizacoes
    if equipe_1["shots"] != equipe_2["shots"]:
        lider_chutes = max(
            [equipe_1, equipe_2],
            key=lambda linha: linha["shots"],
        )

        observacoes.append(
            f"**Ataque:** "
            f"{lider_chutes['team']} realizou "
            f"{int(lider_chutes['shots'])} finalizações, "
            "o maior número entre as equipes."
        )

    # Eficiencia
    if (
        equipe_1["eficiencia_ofensiva"]
        != equipe_2["eficiencia_ofensiva"]
    ):
        lider_eficiencia = max(
            [equipe_1, equipe_2],
            key=lambda linha: linha["eficiencia_ofensiva"],
        )

        observacoes.append(
            f"**Eficiência ofensiva:** "
            f"{lider_eficiencia['team']} converteu "
            f"{lider_eficiencia['eficiencia_ofensiva']:.1f}% "
            "das finalizações registradas em gols."
        )

    if not chutes.empty and chutes["xg"].notna().any():
        xg_total = chutes["xg"].sum()

        observacoes.append(
            f"**xG total:** as finalizações das duas equipes "
            f"somaram {xg_total:.2f} gols esperados."
        )

    if not observacoes:
        st.info(
            "Os indicadores selecionados ficaram equilibrados."
        )
        return

    for observacao in observacoes:
        with st.container(border=True):
            st.markdown(observacao)

    st.caption(
        "Insights calculados automaticamente a partir dos "
        "dados da StatsBomb, sem geração de fatos por IA."
    )


# ==========================================
# PAGINA PRINCIPAL
# ==========================================

def mostrar_analises_avancadas(
    match_id: int,
    estatisticas: pd.DataFrame,
):
    """Exibe o painel completo de analise avancada."""

    titulo_secao("Análises avançadas")

    st.write(
        "Explore a qualidade dos passes, a eficiência "
        "ofensiva, os gols esperados e as zonas de "
        "finalização da partida."
    )

    if estatisticas is None or estatisticas.empty:
        st.info(
            "Não existem estatísticas disponíveis."
        )
        return

    dados = preparar_indicadores(estatisticas)

    mostrar_comparacao_avancada(dados)

    try:
        eventos = buscar_eventos_completos(match_id)
        chutes = preparar_finalizacoes(eventos)

    except Exception:
        st.warning(
            "Não foi possível carregar os dados detalhados "
            "das finalizações. Os demais indicadores "
            "continuam disponíveis."
        )
        chutes = pd.DataFrame(
            columns=[
                "team",
                "xg",
                "gol",
                "x",
                "y",
            ]
        )

    equipes = dados["team"].tolist()

    mostrar_xg(chutes, equipes)

    mostrar_mapa_finalizacoes(chutes)

    mostrar_insights(dados, chutes)
