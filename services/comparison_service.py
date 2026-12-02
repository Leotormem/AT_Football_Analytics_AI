
import pandas as pd

from services.player_stats_service import (
    gerar_estatisticas_jogadores,
)


def comparar_jogadores(
    match_id: int,
    player_id_1: int,
    player_id_2: int
) -> pd.DataFrame:
    """
    Compara as estatisticas de dois jogadores
    da mesma partida.
    """

    if player_id_1 == player_id_2:
        raise ValueError(
            "Selecione dois jogadores diferentes."
        )

    estatisticas = gerar_estatisticas_jogadores(match_id)

    jogadores = estatisticas[
        estatisticas["player_id"].isin(
            [player_id_1, player_id_2]
        )
    ].copy()

    if len(jogadores) != 2:
        raise ValueError(
            "Um ou ambos os jogadores nao foram encontrados."
        )

    ordem = {
        player_id_1: 0,
        player_id_2: 1
    }

    jogadores["ordem"] = (
        jogadores["player_id"].map(ordem)
    )

    jogadores = jogadores.sort_values("ordem")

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
        "tackles_won"
    ]

    return jogadores[colunas].reset_index(drop=True)


def ranking_jogadores(
    match_id: int,
    estatistica: str = "passes",
    limite: int = 10
) -> pd.DataFrame:
    """
    Retorna o ranking de jogadores por estatistica.
    """

    estatisticas_permitidas = [
        "passes",
        "passes_completed",
        "pass_accuracy",
        "shots",
        "goals",
        "assists",
        "tackles",
        "tackles_won"
    ]

    if estatistica not in estatisticas_permitidas:
        raise ValueError(
            "Estatistica nao permitida."
        )

    if not isinstance(limite, int) or isinstance(limite, bool) or limite < 1:
        raise ValueError(
            "O limite deve ser um inteiro positivo."
        )

    dados = gerar_estatisticas_jogadores(match_id)

    ranking = (
        dados[dados["minutes_played"] > 0]
        .sort_values(
            [estatistica, "player_name"],
            ascending=[False, True]
        )
        .head(limite)
        .reset_index(drop=True)
    )

    return ranking[
        ["player_name", "team", estatistica]
    ]
