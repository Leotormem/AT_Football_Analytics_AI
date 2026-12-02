
import json

from langchain_core.tools import tool

from services.statsbomb_service import carregar_eventos
from services.player_stats_service import (
    gerar_estatisticas_jogadores,
)


@tool
def consultar_eventos_partida(
    match_id: int,
    tipo_evento: str = "Shot",
    periodo: int = 0
) -> str:
    """
    Consulta eventos reais de uma partida na StatsBomb.

    Args:
        match_id: ID da partida.
        tipo_evento: Tipo do evento, como Pass,
            Shot, Duel ou Substitution.
        periodo: 0 para toda a partida,
            1 para primeiro tempo,
            2 para segundo tempo,
            3 ou 4 para prorrogacao.

    Retorna a quantidade de eventos e
    os jogadores envolvidos.
    """
    try:
        eventos = carregar_eventos(match_id)

        dados = eventos[
            eventos["type"].str.lower()
            == tipo_evento.strip().lower()
        ].copy()

        if periodo != 0:
            dados = dados[
                dados["period"] == periodo
            ]

        if dados.empty:
            return json.dumps({
                "match_id": match_id,
                "tipo_evento": tipo_evento,
                "periodo": periodo,
                "total": 0,
                "jogadores": [],
            }, ensure_ascii=False)

        jogadores = (
            dados["player"]
            .dropna()
            .value_counts()
            .head(20)
        )

        resultado = {
            "match_id": match_id,
            "tipo_evento": tipo_evento,
            "periodo": periodo,
            "total": len(dados),
            "jogadores": [
                {
                    "nome": nome,
                    "quantidade": int(quantidade)
                }
                for nome, quantidade in jogadores.items()
            ],
        }

        return json.dumps(
            resultado,
            ensure_ascii=False
        )

    except Exception as erro:
        return (
            f"Erro ao consultar eventos: "
            f"{type(erro).__name__}: {erro}"
        )


@tool
def comparar_jogadores_partida(
    match_id: int,
    jogador_1: str,
    jogador_2: str
) -> str:
    """
    Compara dois jogadores da mesma partida.

    Args:
        match_id: ID da partida.
        jogador_1: Nome do primeiro jogador.
        jogador_2: Nome do segundo jogador.

    Retorna passes, finalizacoes, gols,
    assistencias, desarmes e minutos jogados.
    """
    try:
        dados = gerar_estatisticas_jogadores(
            match_id
        )

        nomes = [
            jogador_1.strip().casefold(),
            jogador_2.strip().casefold(),
        ]

        if nomes[0] == nomes[1]:
            return "Escolha dois jogadores diferentes."

        comparacao = dados[
            dados["player_name"]
            .str.casefold()
            .isin(nomes)
        ]

        if len(comparacao) != 2:
            return (
                "Nao foi possivel identificar "
                "os dois jogadores pelos nomes informados."
            )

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
            "tackles_won",
        ]

        resultado = comparacao[colunas].to_dict(
            orient="records"
        )

        return json.dumps(
            resultado,
            ensure_ascii=False
        )

    except Exception as erro:
        return (
            f"Erro ao comparar jogadores: "
            f"{type(erro).__name__}: {erro}"
        )
