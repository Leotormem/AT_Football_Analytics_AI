
import pandas as pd

from services.statsbomb_service import (
    carregar_eventos,
    carregar_escalacoes,
)
from services.player_service import calcular_minutos_jogados


def gerar_estatisticas_jogadores(match_id: int) -> pd.DataFrame:
    """
    Gera estatisticas dos jogadores de uma partida.

    Inclui passes, finalizacoes, gols, assistencias,
    desarmes e minutos jogados.
    """

    eventos = carregar_eventos(match_id)
    escalacoes = carregar_escalacoes(match_id)
    minutos = calcular_minutos_jogados(match_id)

    registros = []

    for equipe, jogadores in escalacoes.items():

        for _, jogador in jogadores.iterrows():

            player_id = int(jogador["player_id"])
            nome = jogador["player_name"]

            dados = eventos[
                eventos["player_id"] == player_id
            ]

            # Passes
            passes = dados[dados["type"] == "Pass"]
            total_passes = len(passes)

            passes_certos = int(
                passes["pass_outcome"].isna().sum()
            )

            precisao = (
                round(
                    passes_certos / total_passes * 100,
                    2
                )
                if total_passes > 0
                else 0.0
            )

            # Finalizacoes e gols
            finalizacoes = dados[
                dados["type"] == "Shot"
            ]

            total_finalizacoes = len(finalizacoes)

            gols = int(
                (
                    finalizacoes["shot_outcome"] == "Goal"
                ).sum()
            )

            # Assistencias
            assistencias = int(
                passes["pass_goal_assist"]
                .fillna(False)
                .eq(True)
                .sum()
            )

            # Desarmes: duelos do tipo Tackle
            duelos = dados[dados["type"] == "Duel"]

            desarmes = duelos[
                duelos["duel_type"] == "Tackle"
            ]

            total_desarmes = len(desarmes)

            resultados_sucesso = [
                "Won",
                "Success",
                "Success In Play",
                "Success Out",
                "Success To Team"
            ]

            desarmes_certos = int(
                desarmes["duel_outcome"]
                .isin(resultados_sucesso)
                .sum()
            )

            # Minutos jogados
            registro_minutos = minutos[
                minutos["player_id"] == player_id
            ]

            minutos_jogados = (
                float(
                    registro_minutos.iloc[0][
                        "minutes_played"
                    ]
                )
                if not registro_minutos.empty
                else 0.0
            )

            registros.append({
                "player_id": player_id,
                "player_name": nome,
                "team": equipe,
                "minutes_played": minutos_jogados,
                "passes": total_passes,
                "passes_completed": passes_certos,
                "pass_accuracy": precisao,
                "shots": total_finalizacoes,
                "goals": gols,
                "assists": assistencias,
                "tackles": total_desarmes,
                "tackles_won": desarmes_certos,
            })

    resultado = pd.DataFrame(registros)

    return resultado.sort_values(
        ["team", "player_name"]
    ).reset_index(drop=True)


def obter_perfil_jogador(
    match_id: int,
    player_id: int
) -> dict:
    """
    Retorna o perfil de um jogador especifico.
    """

    estatisticas = gerar_estatisticas_jogadores(match_id)

    jogador = estatisticas[
        estatisticas["player_id"] == player_id
    ]

    if jogador.empty:
        raise ValueError(
            "Jogador nao encontrado na partida."
        )

    return jogador.iloc[0].to_dict()
