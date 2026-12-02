
from functools import lru_cache

import pandas as pd
from statsbombpy import sb


class StatsBombError(Exception):
    """Erro ao consultar os dados da StatsBomb."""
    pass


@lru_cache(maxsize=1)
def _carregar_competicoes():
    """
    Consulta as competicoes disponiveis na StatsBomb.
    O resultado fica em cache.
    """
    try:
        dados = sb.competitions()

        if dados.empty:
            raise StatsBombError(
                "Nenhuma competicao foi encontrada."
            )

        return dados

    except StatsBombError:
        raise

    except Exception as erro:
        raise StatsBombError(
            f"Falha ao consultar competicoes: {erro}"
        ) from erro


def listar_competicoes() -> pd.DataFrame:
    """Retorna os campeonatos sem duplicacoes."""

    dados = _carregar_competicoes()

    competicoes = (
        dados[["competition_id", "competition_name"]]
        .drop_duplicates()
        .sort_values("competition_name")
        .reset_index(drop=True)
    )

    return competicoes.copy()


def listar_temporadas(competition_id: int) -> pd.DataFrame:
    """Retorna as temporadas de um campeonato."""

    if isinstance(competition_id, bool) or not isinstance(
        competition_id, int
    ):
        raise ValueError(
            "O ID do campeonato deve ser um numero inteiro."
        )

    dados = _carregar_competicoes()

    temporadas = dados[
        dados["competition_id"] == competition_id
    ][["season_id", "season_name"]]

    if temporadas.empty:
        raise StatsBombError(
            "Nenhuma temporada encontrada para esse campeonato."
        )

    return (
        temporadas
        .drop_duplicates()
        .reset_index(drop=True)
        .copy()
    )


@lru_cache(maxsize=64)
def _carregar_partidas(
    competition_id: int,
    season_id: int
) -> pd.DataFrame:
    """
    Consulta as partidas de uma competicao e temporada.
    """
    try:
        partidas = sb.matches(
            competition_id=competition_id,
            season_id=season_id
        )

        if partidas.empty:
            raise StatsBombError(
                "Nenhuma partida encontrada."
            )

        return partidas

    except StatsBombError:
        raise

    except Exception as erro:
        raise StatsBombError(
            f"Falha ao consultar partidas: {erro}"
        ) from erro


def listar_partidas(
    competition_id: int,
    season_id: int
) -> pd.DataFrame:
    """
    Retorna as partidas de uma temporada com
    identificador, data, equipes e placar.
    """
    for nome, valor in [
        ("competition_id", competition_id),
        ("season_id", season_id)
    ]:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError(
                f"{nome} deve ser um numero inteiro."
            )

    temporadas = listar_temporadas(competition_id)

    if season_id not in temporadas["season_id"].values:
        raise StatsBombError(
            "A temporada nao pertence ao campeonato selecionado."
        )

    dados = _carregar_partidas(
        competition_id,
        season_id
    )

    colunas = [
        "match_id",
        "match_date",
        "home_team",
        "away_team",
        "home_score",
        "away_score"
    ]

    partidas = (
        dados[colunas]
        .sort_values("match_date", ascending=False)
        .reset_index(drop=True)
    )

    return partidas.copy()


@lru_cache(maxsize=16)
def _carregar_eventos(match_id: int) -> pd.DataFrame:
    """
    Consulta os eventos de uma partida na StatsBomb.
    Mantem os dados em cache para evitar novas consultas.
    """
    try:
        eventos = sb.events(match_id=match_id)

        if eventos.empty:
            raise StatsBombError(
                "Nenhum evento encontrado para essa partida."
            )

        return eventos

    except StatsBombError:
        raise

    except Exception as erro:
        raise StatsBombError(
            f"Falha ao consultar eventos: {erro}"
        ) from erro


def carregar_eventos(match_id: int) -> pd.DataFrame:
    """
    Retorna os eventos completos de uma partida.
    """
    if isinstance(match_id, bool) or not isinstance(match_id, int):
        raise ValueError(
            "O ID da partida deve ser um numero inteiro."
        )

    if match_id <= 0:
        raise ValueError(
            "O ID da partida deve ser positivo."
        )

    eventos = _carregar_eventos(match_id)

    return eventos.copy()


@lru_cache(maxsize=16)
def _carregar_escalacoes(match_id: int) -> dict:
    """
    Consulta as escalacoes de uma partida.
    Mantem os dados em cache.
    """
    try:
        escalacoes = sb.lineups(match_id=match_id)

        if not escalacoes:
            raise StatsBombError(
                "Nenhuma escalacao encontrada para essa partida."
            )

        return escalacoes

    except StatsBombError:
        raise

    except Exception as erro:
        raise StatsBombError(
            f"Falha ao consultar escalacoes: {erro}"
        ) from erro


def carregar_escalacoes(match_id: int) -> dict:
    """
    Retorna as escalacoes das equipes de uma partida.

    Cada equipe possui um DataFrame com os jogadores,
    suas posicoes e demais informacoes disponiveis.
    """
    if isinstance(match_id, bool) or not isinstance(match_id, int):
        raise ValueError(
            "O ID da partida deve ser um numero inteiro."
        )

    if match_id <= 0:
        raise ValueError(
            "O ID da partida deve ser positivo."
        )

    escalacoes = _carregar_escalacoes(match_id)

    return {
        equipe: jogadores.copy(deep=True)
        for equipe, jogadores in escalacoes.items()
    }
