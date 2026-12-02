
from services.match_service import (
    obter_estatisticas_partida,
    obter_eventos_principais,
)


def obter_fatos_partida(match_id: int) -> dict:
    """
    Organiza informacoes verificadas da partida.

    Os fatos sao calculados em Python usando os
    eventos da StatsBomb, sem utilizar LLM.
    """

    estatisticas = obter_estatisticas_partida(match_id)
    eventos = obter_eventos_principais(match_id)

    if estatisticas.empty:
        raise ValueError(
            "Nao existem estatisticas para essa partida."
        )

    equipes = []

    for _, equipe in estatisticas.iterrows():
        equipes.append({
            "nome": str(equipe["team"]),
            "passes": int(equipe["passes"]),
            "passes_certos": int(equipe["passes_completed"]),
            "finalizacoes": int(equipe["shots"]),
            "gols_em_finalizacoes": int(equipe["goals"]),
            "faltas": int(equipe["fouls"]),
            "cartoes_amarelos": int(equipe["yellow_cards"]),
            "cartoes_vermelhos": int(equipe["red_cards"]),
        })

    gols = []
    cartoes = []
    substituicoes = []

    for _, evento in eventos.iterrows():
        registro = {
            "minuto": int(evento["minute"]),
            "equipe": str(evento["team"]),
            "jogador": str(evento["player"]),
            "descricao": str(evento["description"]),
        }

        if evento["event_type"] == "Gol":
            gols.append(registro)

        elif evento["event_type"] == "Cartao":
            cartoes.append(registro)

        elif evento["event_type"] == "Substituicao":
            substituicoes.append(registro)

    return {
        "match_id": match_id,
        "equipes": equipes,
        "gols": gols,
        "cartoes": cartoes,
        "substituicoes": substituicoes,
        "quantidades": {
            "gols_em_finalizacoes": len(gols),
            "cartoes": len(cartoes),
            "substituicoes": len(substituicoes),
        },
        "observacoes": [
            "Passes nao representam posse de bola.",
            "Gols em finalizacoes nao substituem o placar oficial.",
            "Nao inferir dominio territorial ou estrategias.",
            "Nao inventar acontecimentos nao registrados.",
        ],
    }

