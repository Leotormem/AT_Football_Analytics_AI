
import unicodedata
from urllib.parse import urlparse

import requests
import streamlit as st


API_URL = (
    "https://www.thesportsdb.com/api/v1/json/123/"
    "searchteams.php"
)


# Diferentes nomes utilizados pelas bases esportivas.
ALIASES = {
    "bayer leverkusen": [
        "Bayer Leverkusen",
        "Bayer 04 Leverkusen",
    ],
    "augsburg": [
        "FC Augsburg",
        "Augsburg",
    ],
    "bayern munich": [
        "Bayern Munich",
        "Bayern München",
    ],
    "fc koln": [
        "FC Köln",
        "1. FC Köln",
    ],
    "borussia monchengladbach": [
        "Borussia Mönchengladbach",
    ],
    "rb leipzig": [
        "RB Leipzig",
    ],
}


def normalizar(texto: str) -> str:
    """Normaliza nomes para comparar equipes."""

    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(
        letra for letra in texto
        if not unicodedata.combining(letra)
    )
    return " ".join(texto.casefold().split())


def nomes_possiveis(equipe: str) -> list[str]:
    """Retorna nomes usados na busca do escudo."""

    nomes = [str(equipe)]

    for alias in ALIASES.get(normalizar(equipe), []):
        if alias not in nomes:
            nomes.append(alias)

    return nomes


def url_permitida(url: str) -> bool:
    """Aceita somente imagens HTTPS do provedor."""

    try:
        endereco = urlparse(url)

        return (
            endereco.scheme == "https"
            and endereco.hostname in {
                "r2.thesportsdb.com",
                "www.thesportsdb.com",
                "thesportsdb.com",
            }
        )
    except (TypeError, ValueError):
        return False


@st.cache_data(ttl=86400, show_spinner=False)
def buscar_escudo(equipe: str) -> str | None:
    """
    Procura o escudo do clube na TheSportsDB.

    O cache evita repetir consultas a cada
    interacao do usuario com o Streamlit.
    """

    candidatos = nomes_possiveis(equipe)
    nomes_aceitos = {
        normalizar(nome) for nome in candidatos
    }

    for nome_consulta in candidatos:
        try:
            resposta = requests.get(
                API_URL,
                params={"t": nome_consulta},
                timeout=7,
                headers={
                    "User-Agent": "FootballAnalyticsAI/1.0"
                },
            )

            resposta.raise_for_status()
            registros = resposta.json().get("teams") or []

            for registro in registros:
                nome_encontrado = normalizar(
                    registro.get("strTeam", "")
                )

                # Evita mostrar o escudo de outra equipe.
                if nome_encontrado not in nomes_aceitos:
                    continue

                esporte = registro.get("strSport", "")

                if esporte not in ("Soccer", "Football"):
                    continue

                imagem = (
                    registro.get("strBadge")
                    or registro.get("strTeamBadge")
                )

                if imagem and url_permitida(imagem):
                    return imagem

        except (
            requests.RequestException,
            ValueError,
            TypeError,
        ):
            continue

    return None
