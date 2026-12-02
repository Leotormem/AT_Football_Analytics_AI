
import pandas as pd

from services.statsbomb_service import carregar_eventos


def obter_eventos_principais(match_id: int) -> pd.DataFrame:
    """
    Retorna gols, cartoes e substituicoes de uma partida.
    """
    eventos = carregar_eventos(match_id)
    registros = []

    for _, evento in eventos.iterrows():
        tipo = evento.get("type")
        minuto = int(evento.get("minute", 0))
        equipe = evento.get("team", "")
        jogador = evento.get("player", "")

        if pd.isna(jogador):
            jogador = ""

        if tipo == "Shot" and evento.get("shot_outcome") == "Goal":
            registros.append({
                "minute": minuto,
                "team": equipe,
                "player": jogador,
                "event_type": "Gol",
                "description": f"Gol de {jogador}",
            })

        elif tipo == "Substitution":
            substituto = evento.get(
                "substitution_replacement", ""
            )

            registros.append({
                "minute": minuto,
                "team": equipe,
                "player": jogador,
                "event_type": "Substituicao",
                "description": (
                    f"Sai {jogador}, entra {substituto}"
                ),
            })

        elif tipo in ["Foul Committed", "Bad Behaviour"]:
            coluna_cartao = (
                "foul_committed_card"
                if tipo == "Foul Committed"
                else "bad_behaviour_card"
            )

            cartao = evento.get(coluna_cartao)

            if isinstance(cartao, str) and cartao:
                registros.append({
                    "minute": minuto,
                    "team": equipe,
                    "player": jogador,
                    "event_type": "Cartao",
                    "description": f"{cartao} para {jogador}",
                })

    colunas = [
        "minute",
        "team",
        "player",
        "event_type",
        "description",
    ]

    return (
        pd.DataFrame(registros, columns=colunas)
        .sort_values("minute")
        .reset_index(drop=True)
    )


def obter_estatisticas_partida(match_id: int) -> pd.DataFrame:
    """
    Calcula estatisticas das equipes com base
    nos eventos da partida selecionada.
    """
    eventos = carregar_eventos(match_id)
    registros = []

    for equipe in eventos["team"].dropna().unique():
        dados = eventos[eventos["team"] == equipe]

        passes = dados[dados["type"] == "Pass"]
        finalizacoes = dados[dados["type"] == "Shot"]
        faltas = dados[dados["type"] == "Foul Committed"]

        eventos_principais = obter_eventos_principais(match_id)
        eventos_equipe = eventos_principais[
            eventos_principais["team"] == equipe
        ]

        registros.append({
            "team": equipe,
            "passes": len(passes),
            "passes_completed": int(
                passes["pass_outcome"].isna().sum()
            ),
            "shots": len(finalizacoes),
            "goals": int(
                finalizacoes["shot_outcome"].eq("Goal").sum()
            ),
            "fouls": len(faltas),
            "yellow_cards": int(
                eventos_equipe["description"]
                .str.contains("Yellow Card", na=False)
                .sum()
            ),
            "red_cards": int(
                eventos_equipe["description"]
                .str.contains("Red Card", na=False)
                .sum()
            ),
        })

    return pd.DataFrame(registros)
