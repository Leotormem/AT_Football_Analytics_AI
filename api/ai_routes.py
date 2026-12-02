
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from services.llm_service import LLMError
from services.statsbomb_service import StatsBombError
from services.summary_service import gerar_resumo_partida
from services.narrative_service import gerar_narrativa_partida
from services.agent_service import perguntar_agente


router = APIRouter(
    tags=["Inteligencia Artificial"]
)


class MatchSummaryResponse(BaseModel):
    match_id: int = Field(
        gt=0,
        description="Identificador da partida"
    )

    summary: str = Field(
        min_length=1,
        description="Resumo gerado pela IA"
    )


class MatchNarrativeResponse(BaseModel):
    match_id: int = Field(
        gt=0,
        description="Identificador da partida"
    )

    style: Literal[
        "formal",
        "humoristico",
        "tecnico"
    ]

    narrative: str = Field(
        min_length=1,
        description="Narracao personalizada"
    )


class AgentQuestionRequest(BaseModel):
    match_id: int = Field(
        gt=0,
        description="ID da partida na StatsBomb",
        examples=[3895232]
    )

    question: str = Field(
        min_length=5,
        max_length=500,
        description="Pergunta sobre a partida",
        examples=[
            "Qual jogador teve mais finalizacoes no primeiro tempo?"
        ]
    )


class AgentQuestionResponse(BaseModel):
    match_id: int = Field(
        gt=0,
        description="Identificador da partida"
    )

    question: str = Field(
        description="Pergunta realizada"
    )

    answer: str = Field(
        min_length=1,
        description="Resposta do agente ReAct"
    )


@router.get(
    "/match_summary",
    response_model=MatchSummaryResponse,
    summary="Gerar resumo inteligente de uma partida",
)
def consultar_resumo_partida(
    match_id: Annotated[
        int,
        Query(gt=0, examples=[3895232]),
    ],
):
    """Gera um resumo com dados reais da partida."""
    try:
        resumo = gerar_resumo_partida(match_id)

        return MatchSummaryResponse(
            match_id=match_id,
            summary=resumo,
        )

    except ValueError as erro:
        raise HTTPException(
            status_code=400,
            detail=str(erro),
        ) from erro

    except StatsBombError as erro:
        raise HTTPException(
            status_code=404,
            detail=str(erro),
        ) from erro

    except LLMError as erro:
        raise HTTPException(
            status_code=503,
            detail=str(erro),
        ) from erro


@router.get(
    "/match_narrative",
    response_model=MatchNarrativeResponse,
    summary="Gerar narracao personalizada",
)
def consultar_narrativa_partida(
    match_id: Annotated[
        int,
        Query(gt=0, examples=[3895232]),
    ],
    style: Annotated[
        Literal["formal", "humoristico", "tecnico"],
        Query(description="Estilo da narracao"),
    ] = "formal",
):
    """Gera uma narrativa no estilo selecionado."""
    try:
        narrativa = gerar_narrativa_partida(
            match_id=match_id,
            estilo=style,
        )

        return MatchNarrativeResponse(
            match_id=match_id,
            style=style,
            narrative=narrativa,
        )

    except ValueError as erro:
        raise HTTPException(
            status_code=400,
            detail=str(erro),
        ) from erro

    except StatsBombError as erro:
        raise HTTPException(
            status_code=404,
            detail=str(erro),
        ) from erro

    except LLMError as erro:
        raise HTTPException(
            status_code=503,
            detail=str(erro),
        ) from erro


@router.post(
    "/agent/question",
    response_model=AgentQuestionResponse,
    summary="Fazer uma pergunta ao agente ReAct",
)
def consultar_agente(
    dados: AgentQuestionRequest,
):
    """
    Executa o agente LangChain com ferramentas
    para consultar eventos e comparar jogadores.

    A pergunta considera a partida selecionada.
    """
    try:
        resposta = perguntar_agente(
            pergunta=dados.question,
            match_id=dados.match_id,
        )

        return AgentQuestionResponse(
            match_id=dados.match_id,
            question=dados.question,
            answer=resposta,
        )

    except ValueError as erro:
        raise HTTPException(
            status_code=400,
            detail=str(erro),
        ) from erro

    except StatsBombError as erro:
        raise HTTPException(
            status_code=404,
            detail=str(erro),
        ) from erro

    except LLMError as erro:
        raise HTTPException(
            status_code=503,
            detail=str(erro),
        ) from erro
