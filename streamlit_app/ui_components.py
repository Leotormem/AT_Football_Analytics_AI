
import base64
from html import escape
from pathlib import Path

import streamlit as st

from streamlit_app.team_badges import buscar_escudo


PASTA_ATUAL = Path(__file__).resolve().parent
CAMINHO_LOGO = (
    PASTA_ATUAL / "assets" / "football_analytics_logo.png"
)


def carregar_logo():
    """Carrega a imagem original da marca."""

    if not CAMINHO_LOGO.exists():
        return ""

    imagem = base64.b64encode(
        CAMINHO_LOGO.read_bytes()
    ).decode("ascii")

    return f"data:image/png;base64,{imagem}"


def aplicar_estilo():
    """Aplica o tema profissional da plataforma."""

    logo_uri = carregar_logo()

    css = """
    <style>

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        letter-spacing: -0.5px;
    }

    /* SIDEBAR */

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg, #0C2135, #081526
        );
        border-right: 1px solid #28465C;
    }

    [data-testid="stSidebar"] hr {
        border-color: #28465C;
        margin: 18px 0;
    }

    .sidebar-brand {
        display: block;
        position: relative;
        height: 150px;
        width: 100%;
        overflow: hidden;
        margin: 0 auto;
    }

    .sidebar-brand-icon {
        position: absolute;
        inset: 5px 0;
        background-image: url("__LOGO_URI__");
        background-repeat: no-repeat;
        background-position: center;
        background-size: contain;

        /* Suaviza o fundo preto da imagem original */
        mix-blend-mode: screen;
    }

    .sidebar-brand > div:not(.sidebar-brand-icon) {
        display: none;
    }

    .sidebar-section {
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1.5px;
        color: #A0BED0;
        text-transform: uppercase;
        border-left: 3px solid #24D68A;
        padding-left: 11px;
        margin: 12px 0 16px;
    }

    [data-testid="stSidebar"]
    [data-testid="stWidgetLabel"] p {
        font-size: 12px;
        font-weight: 650;
        color: #BED0DD;
    }

    [data-testid="stSidebar"]
    [data-baseweb="select"] > div {
        background: #19304A;
        border: 1px solid #34516C;
        border-radius: 12px;
        min-height: 46px;
    }

    [data-testid="stSidebar"]
    [data-baseweb="select"] > div:hover {
        border-color: #24D68A;
    }

    /* NAVEGACAO */

    [data-testid="stSidebar"]
    div[data-testid="stButton"] {
        margin-bottom: 6px;
    }

    [data-testid="stSidebar"]
    div[data-testid="stButton"] button {
        width: 100%;
        min-height: 48px;
        justify-content: flex-start;
        padding: 10px 15px;
        font-weight: 650;
        font-size: 13px;
        border-radius: 11px;
    }

    [data-testid="stSidebar"]
    div[data-testid="stButton"]
    button[kind="secondary"] {
        background: #162D44;
        color: #DCE7EF;
        border: 1px solid #34516C;
    }

    [data-testid="stSidebar"]
    div[data-testid="stButton"]
    button[kind="secondary"]:hover {
        background: #203C53;
        border-color: #24D68A;
    }

    [data-testid="stSidebar"]
    div[data-testid="stButton"]
    button[kind="primary"] {
        background: linear-gradient(
            90deg, #17684F, #15443F
        );
        color: white;
        border: 1px solid #26EC9A;
        box-shadow: inset 4px 0 #39F5AA;
    }

    /* RODAPE */

    .sidebar-footer {
        display: flex;
        flex-direction: column;
        gap: 10px;
        color: #8FA8BC;
        font-size: 11px;
        padding-bottom: 18px;
    }

    .sidebar-status {
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .sidebar-status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #24D68A;
    }

    /* INDICADORES */

    div[data-testid="stMetric"] {
        background: linear-gradient(
            145deg, #172C42, #102035
        );
        border: 1px solid #304A65;
        border-radius: 17px;
        padding: 22px;
    }

    div[data-testid="stMetricValue"] {
        color: #24D68A;
        font-weight: 800;
    }

    div[data-testid="stMetricLabel"] {
        color: #B9C9DB;
    }

    div[data-testid="stDataFrame"] {
        overflow: hidden;
        border-radius: 14px;
    }

    /* PAINEL DO PLACAR */

    .football-hero {
        position: relative;
        overflow: hidden;
        padding: 24px 34px 30px;
        margin-bottom: 30px;
        border: 1px solid #39617B;
        border-radius: 22px;
        background:
            radial-gradient(
                ellipse at 50% 35%,
                rgba(6,125,104,.30),
                transparent 65%
            ),
            radial-gradient(
                ellipse at 10% 12%,
                rgba(207,239,255,.16),
                transparent 20%
            ),
            radial-gradient(
                ellipse at 90% 12%,
                rgba(207,239,255,.16),
                transparent 20%
            ),
            linear-gradient(
                180deg,
                #123047 0%,
                #092337 62%,
                #071827 100%
            );
        box-shadow: 0 14px 36px rgba(0,0,0,.2);
    }

    .football-hero::after {
        content: "";
        position: absolute;
        height: 85px;
        bottom: -34px;
        left: -5%;
        right: -5%;
        border-top: 2px solid rgba(47,228,147,.5);
        border-radius: 50% 50% 0 0;
        background: linear-gradient(
            180deg,
            rgba(14,109,66,.42),
            rgba(4,36,37,.08)
        );
        pointer-events: none;
    }

    .football-meta,
    .football-scoreboard,
    .football-footer {
        position: relative;
        z-index: 1;
    }

    .football-meta {
        text-align: center;
        color: #B1D7E5;
        font-size: 12px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 1.7px;
    }

    .football-scoreboard {
        display: grid;
        grid-template-columns:
            minmax(0, 1fr)
            auto
            minmax(0, 1fr);
        align-items: center;
        gap: 32px;
        margin: 27px 0 30px;
    }

    .football-team {
        display: flex;
        align-items: center;
        gap: 16px;
        min-width: 0;
        color: #FFFFFF;
        font-size: clamp(17px, 1.8vw, 27px);
        font-weight: 800;
        line-height: 1.2;
    }

    .football-team.home {
        justify-content: flex-end;
        text-align: right;
    }

    .football-team.away {
        justify-content: flex-start;
        text-align: left;
    }

    .football-team-name {
        overflow-wrap: anywhere;
    }

    .football-crest {
        height: 92px;
        width: 92px;
        min-width: 92px;
        object-fit: contain;
        filter: drop-shadow(
            0 5px 9px rgba(0,0,0,.45)
        );
    }

    .football-crest-fallback {
        display: flex;
        justify-content: center;
        align-items: center;
        width: 80px;
        height: 80px;
        min-width: 80px;
        border-radius: 17px;
        background: #1B4352;
        border: 1px solid #648AA1;
        font-size: 21px;
        font-weight: 800;
        color: #E8FFF6;
    }

    .football-score {
        display: flex;
        align-items: center;
        gap: 12px;
        color: #FFFFFF;
        font-size: clamp(42px, 5vw, 70px);
        font-weight: 900;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }

    .football-score .separator {
        color: #25E89A;
        font-size: 31px;
    }

    .football-footer {
        text-align: center;
        color: #B5CCDB;
        font-size: 13px;
        font-weight: 500;
    }

    /* TITULOS */

    .football-section {
        margin-top: 27px;
        margin-bottom: 18px;
        padding-left: 14px;
        border-left: 4px solid #24D68A;
        font-size: 23px;
        font-weight: 800;
        color: #FFFFFF;
    }

    @media (max-width: 850px) {
        .football-hero {
            padding: 22px 12px;
        }

        .football-scoreboard {
            gap: 10px;
        }

        .football-team {
            flex-direction: column;
            gap: 7px;
            justify-content: center !important;
            text-align: center !important;
            font-size: 15px;
        }

        .football-crest,
        .football-crest-fallback {
            width: 52px;
            height: 52px;
            min-width: 52px;
        }

        .football-score {
            font-size: 38px;
            gap: 5px;
        }

        .football-score .separator {
            font-size: 22px;
        }
    }

    </style>
    """

    st.markdown(
        css.replace(
            "__LOGO_URI__",
            logo_uri if logo_uri else "none"
        ),
        unsafe_allow_html=True,
    )


def html_escudo(equipe: str) -> str:
    """Busca o escudo do clube ou selecao."""

    imagem = buscar_escudo(equipe)

    if imagem:
        return (
            '<img class="football-crest" '
            f'src="{escape(imagem, quote=True)}" '
            f'alt="Escudo de {escape(equipe, quote=True)}">'
        )

    palavras = str(equipe).split()

    iniciais = "".join(
        palavra[0].upper()
        for palavra in palavras[:2]
        if palavra
    )

    return (
        '<div class="football-crest-fallback">'
        f'{escape(iniciais or "FC")}'
        '</div>'
    )


def mostrar_placar(
    campeonato: str,
    temporada: str,
    mandante: str,
    visitante: str,
    gols_mandante: int,
    gols_visitante: int,
    data: str,
    match_id: int,
):
    """Exibe as equipes, escudos e resultado."""

    escudo_mandante = html_escudo(mandante)
    escudo_visitante = html_escudo(visitante)

    # Sem recuo: evita transformar o HTML em codigo.
    html = "".join([
        '<div class="football-hero">',

        '<div class="football-meta">',
        escape(str(campeonato)),
        ' &bull; ',
        escape(str(temporada)),
        '</div>',

        '<div class="football-scoreboard">',

        '<div class="football-team home">',
        escudo_mandante,
        '<span class="football-team-name">',
        escape(str(mandante)),
        '</span>',
        '</div>',

        '<div class="football-score">',
        f'<span>{int(gols_mandante)}</span>',
        '<span class="separator">:</span>',
        f'<span>{int(gols_visitante)}</span>',
        '</div>',

        '<div class="football-team away">',
        '<span class="football-team-name">',
        escape(str(visitante)),
        '</span>',
        escudo_visitante,
        '</div>',

        '</div>',

        '<div class="football-footer">',
        escape(str(data)),
        ' &bull; ',
        f'Partida #{int(match_id)}',
        '</div>',

        '</div>',
    ])

    st.markdown(
        html,
        unsafe_allow_html=True,
    )


def titulo_secao(titulo: str):
    """Exibe um titulo com destaque."""

    st.markdown(
        '<div class="football-section">'
        + escape(str(titulo))
        + '</div>',
        unsafe_allow_html=True,
    )
