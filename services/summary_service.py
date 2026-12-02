
import json
import re

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from services.llm_service import obter_llm
from services.match_facts_service import obter_fatos_partida


def criar_resumo_factual(fatos: dict) -> str:
    """
    Monta o resumo utilizando exclusivamente
    informacoes calculadas pelo Python.
    """

    equipes = fatos["equipes"]

    partes = [
        (
            f"A partida entre {equipes[0]['nome']} "
            f"e {equipes[1]['nome']} registrou "
            f"{fatos['quantidades']['gols_em_finalizacoes']} "
            "gols em finalizacoes."
        )
    ]

    for gol in fatos["gols"]:
        partes.append(
            f"{gol['jogador']} marcou para "
            f"{gol['equipe']} aos "
            f"{gol['minuto']} minutos."
        )

    for equipe in equipes:
        partes.append(
            f"{equipe['nome']} realizou "
            f"{equipe['passes']} passes, "
            f"sendo {equipe['passes_certos']} certos, "
            f"e registrou "
            f"{equipe['finalizacoes']} finalizacoes."
        )

    for equipe in equipes:
        partes.append(
            f"{equipe['nome']} cometeu "
            f"{equipe['faltas']} faltas, "
            f"recebeu {equipe['cartoes_amarelos']} "
            "cartoes amarelos e "
            f"{equipe['cartoes_vermelhos']} "
            "cartoes vermelhos."
        )

    partes.append(
        "Ao longo da partida foram registradas "
        f"{fatos['quantidades']['substituicoes']} "
        "substituicoes."
    )

    return "\n\n".join([
        " ".join(partes[:1 + len(fatos["gols"])]),
        " ".join(
            partes[
                1 + len(fatos["gols"]):
                1 + len(fatos["gols"]) + len(equipes)
            ]
        ),
        " ".join(
            partes[
                1 + len(fatos["gols"]) + len(equipes):
            ]
        ),
    ])


def gerar_resumo_partida(match_id: int) -> str:
    """
    Utiliza o LLM para escolher destaques
    e o Python para preservar os fatos.
    """

    fatos = obter_fatos_partida(match_id)

    equipes = fatos["equipes"]

    destaques = [
        (
            f"{equipes[0]['nome']} realizou "
            f"{equipes[0]['passes']} passes."
        ),
        (
            f"{equipes[1]['nome']} realizou "
            f"{equipes[1]['passes']} passes."
        ),
        (
            f"{equipes[0]['nome']} registrou "
            f"{equipes[0]['finalizacoes']} finalizacoes."
        ),
        (
            f"{equipes[1]['nome']} registrou "
            f"{equipes[1]['finalizacoes']} finalizacoes."
        ),
        (
            "Foram registradas "
            f"{fatos['quantidades']['substituicoes']} "
            "substituicoes."
        ),
    ]

    # Texto seguro utilizado caso a IA falhe.
    resumo_factual = criar_resumo_factual(fatos)

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            Voce auxilia na selecao de destaques
            para uma analise de futebol.

            Recebera uma lista de frases verificadas.

            Escolha os indices dos tres destaques
            mais relevantes para um resumo esportivo.

            Responda somente um objeto JSON:
            {"indices": [0, 1, 2]}

            Utilize apenas indices existentes.
            Nao escreva explicacoes ou outros textos.
            """
        ),
        (
            "human",
            "Destaques disponiveis:\n{destaques}"
        ),
    ])

    try:
        cadeia = (
            prompt
            | obter_llm()
            | StrOutputParser()
        )

        resposta = cadeia.invoke({
            "destaques": json.dumps(
                [
                    {"indice": i, "texto": texto}
                    for i, texto in enumerate(destaques)
                ],
                ensure_ascii=False,
            )
        })

        # Aceita apenas a selecao de indices.
        selecionados = json.loads(resposta.strip())

        indices = selecionados["indices"]

        if (
            not isinstance(indices, list)
            or len(indices) != 3
            or any(
                type(indice) is not int
                or indice < 0
                or indice >= len(destaques)
                for indice in indices
            )
            or len(set(indices)) != 3
        ):
            return resumo_factual

        abertura = (
            f"Na partida entre {equipes[0]['nome']} "
            f"e {equipes[1]['nome']}, "
            "os principais acontecimentos foram:"
        )

        gols = " ".join(
            f"{gol['jogador']} marcou para "
            f"{gol['equipe']} aos "
            f"{gol['minuto']} minutos."
            for gol in fatos["gols"]
        )

        if not gols:
            gols = (
                "Nenhum gol em finalizacao foi "
                "registrado nos eventos."
            )

        destaque_texto = " ".join(
            destaques[indice]
            for indice in indices
        )

        return (
            f"{abertura}\n\n"
            f"{gols}\n\n"
            f"{destaque_texto}"
        )

    except Exception:
        # Se o LLM falhar, preserva o resumo factual.
        return resumo_factual
