
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query

from api.models import (
    CompetitionResponse,
    SeasonResponse,
    MatchResponse,
    MatchStatisticsResponse,
    PlayerProfileResponse,
    MatchEventResponse,
)

from api.ai_routes import router as ai_router

from services.statsbomb_service import (
    StatsBombError,
    listar_competicoes,
    listar_temporadas,
    listar_partidas,
)

from services.match_service import (
    obter_estatisticas_partida,
    obter_eventos_principais,
)

from services.player_stats_service import (
    obter_perfil_jogador,
)


app = FastAPI(
    title="Football Analytics AI",
    description=(
        "API para analise de partidas de futebol "
        "utilizando dados da StatsBomb e inteligencia artificial."
    ),
    version="1.0.0",
)

app.include_router(ai_router)


@app.get("/", tags=["Sistema"])
def pagina_inicial():
    """Retorna informacoes basicas da API."""
    return {
        "projeto": "Football Analytics AI",
        "status": "online",
        "descricao": (
            "Plataforma de analise de futebol "
            "com FastAPI, LangChain e Streamlit."
        ),
    }


@app.get("/health", tags=["Sistema"])
def verificar_saude():
    """Verifica se a API esta funcionando."""
    return {
        "status": "ok",
        "mensagem": "API funcionando corretamente.",
    }


@app.get(
    "/competitions",
    response_model=list[CompetitionResponse],
    tags=["Campeonatos"],
    summary="Listar campeonatos disponiveis",
)
def obter_competicoes():
    """Retorna os campeonatos da StatsBomb."""
    try:
        dados = listar_competicoes()
        return dados.to_dict(orient="records")

    except StatsBombError as erro:
        raise HTTPException(
            status_code=503,
            detail=str(erro),
        ) from erro


@app.get(
    "/competitions/{competition_id}/seasons",
    response_model=list[SeasonResponse],
    tags=["Campeonatos"],
    summary="Listar temporadas de um campeonato",
)
def obter_temporadas(
    competition_id: Annotated[
        int,
        Path(gt=0, examples=[9]),
    ],
):
    """Retorna as temporadas de um campeonato."""
    try:
        dados = listar_temporadas(competition_id)
        return dados.to_dict(orient="records")

    except StatsBombError as erro:
        raise HTTPException(
            status_code=404,
            detail=str(erro),
        ) from erro


@app.get(
    "/competitions/{competition_id}/seasons/{season_id}/matches",
    response_model=list[MatchResponse],
    tags=["Partidas"],
    summary="Listar partidas de uma temporada",
)
def obter_partidas(
    competition_id: Annotated[
        int,
        Path(gt=0, examples=[9]),
    ],
    season_id: Annotated[
        int,
        Path(gt=0, examples=[281]),
    ],
):
    """Retorna as partidas de uma temporada."""
    try:
        dados = listar_partidas(
            competition_id,
            season_id,
        )
        return dados.to_dict(orient="records")

    except StatsBombError as erro:
        raise HTTPException(
            status_code=404,
            detail=str(erro),
        ) from erro


@app.get(
    "/matches/{match_id}/statistics",
    response_model=list[MatchStatisticsResponse],
    tags=["Analise de partidas"],
    summary="Consultar estatisticas de uma partida",
)
def consultar_estatisticas_partida(
    match_id: Annotated[
        int,
        Path(gt=0, examples=[3895232]),
    ],
):
    """Retorna as estatisticas das duas equipes."""
    try:
        dados = obter_estatisticas_partida(match_id)
        return dados.to_dict(orient="records")

    except (StatsBombError, ValueError) as erro:
        raise HTTPException(
            status_code=404,
            detail=str(erro),
        ) from erro


@app.get(
    "/player_profile",
    response_model=PlayerProfileResponse,
    tags=["Jogadores"],
    summary="Consultar perfil detalhado de um jogador",
)
def consultar_perfil_jogador(
    match_id: Annotated[
        int,
        Query(gt=0, examples=[3895232]),
    ],
    player_id: Annotated[
        int,
        Query(gt=0, examples=[3053]),
    ],
):
    """Retorna o perfil estatistico de um jogador."""
    try:
        return obter_perfil_jogador(
            match_id=match_id,
            player_id=player_id,
        )

    except ValueError as erro:
        raise HTTPException(
            status_code=404,
            detail=str(erro),
        ) from erro

    except StatsBombError as erro:
        raise HTTPException(
            status_code=503,
            detail=str(erro),
        ) from erro


@app.get(
    "/matches/{match_id}/events",
    response_model=list[MatchEventResponse],
    tags=["Analise de partidas"],
    summary="Consultar eventos principais da partida",
)
def consultar_eventos_principais(
    match_id: Annotated[
        int,
        Path(gt=0, examples=[3895232]),
    ],
):
    """Retorna gols, cartoes e substituicoes."""
    try:
        dados = obter_eventos_principais(match_id)
        return dados.to_dict(orient="records")

    except (StatsBombError, ValueError) as erro:
        raise HTTPException(
            status_code=404,
            detail=str(erro),
        ) from erro
