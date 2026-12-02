
from datetime import date

from pydantic import BaseModel, Field


class CompetitionResponse(BaseModel):
    competition_id: int = Field(
        description="Identificador da competicao na StatsBomb"
    )

    competition_name: str = Field(
        description="Nome da competicao"
    )


class SeasonResponse(BaseModel):
    season_id: int = Field(
        description="Identificador da temporada na StatsBomb"
    )

    season_name: str = Field(
        description="Nome da temporada"
    )


class MatchResponse(BaseModel):
    match_id: int = Field(
        description="Identificador da partida"
    )

    match_date: date = Field(
        description="Data da partida"
    )

    home_team: str = Field(
        description="Equipe mandante"
    )

    away_team: str = Field(
        description="Equipe visitante"
    )

    home_score: int = Field(ge=0)
    away_score: int = Field(ge=0)


class MatchStatisticsResponse(BaseModel):
    team: str = Field(
        description="Nome da equipe"
    )

    passes: int = Field(ge=0)
    passes_completed: int = Field(ge=0)
    shots: int = Field(ge=0)
    goals: int = Field(ge=0)
    fouls: int = Field(ge=0)
    yellow_cards: int = Field(ge=0)
    red_cards: int = Field(ge=0)


class PlayerProfileResponse(BaseModel):
    player_id: int = Field(
        description="Identificador do jogador"
    )

    player_name: str = Field(
        description="Nome do jogador"
    )

    team: str = Field(
        description="Equipe do jogador"
    )

    minutes_played: float = Field(ge=0)
    passes: int = Field(ge=0)
    passes_completed: int = Field(ge=0)

    pass_accuracy: float = Field(
        ge=0,
        le=100
    )

    shots: int = Field(ge=0)
    goals: int = Field(ge=0)
    assists: int = Field(ge=0)
    tackles: int = Field(ge=0)
    tackles_won: int = Field(ge=0)


class MatchEventResponse(BaseModel):
    minute: int = Field(
        ge=0,
        description="Minuto do acontecimento"
    )

    team: str = Field(
        description="Equipe envolvida"
    )

    player: str = Field(
        description="Jogador envolvido"
    )

    event_type: str = Field(
        description="Tipo do evento principal"
    )

    description: str = Field(
        description="Descricao do acontecimento"
    )
