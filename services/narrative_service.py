
import json

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from services.llm_service import obter_llm
from services.match_facts_service import obter_fatos_partida


ESTILOS = ["formal", "humoristico", "tecnico"]


ABERTURAS = {
    "formal": [
        "Confira os principais acontecimentos da partida.",
        "A partida apresentou os seguintes registros.",
        "Veja o resumo dos acontecimentos do confronto.",
    ],
    "humoristico": [
        "A bola rolou e os numeros entraram em campo!",
        "Teve futebol, gols e estatisticas para contar!",
        "A resenha comeca pelos acontecimentos registrados!",
    ],
    "tecnico": [
        "A analise dos eventos apresenta os seguintes indicadores.",
        "Os dados da partida permitem comparar o desempenho das equipes.",
        "O levantamento estatistico destaca os registros do confronto.",
    ],
}


def selecionar_abertura(estilo: str) -> str:
    """
    Utiliza o LLM para escolher uma abertura
    entre opcoes previamente definidas.

    O modelo nao gera fatos novos.
    """

    opcoes = ABERTURAS[estilo]

    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            Voce auxilia na escolha do estilo de
            uma narrativa esportiva.

            Escolha uma das aberturas fornecidas.

            Responda somente um JSON valido:
            {"indice": 0}

            O indice deve ser 0, 1 ou 2.

            Nao escreva explicacoes ou textos adicionais.
            """
        ),
        (
            "human",
            """
            Estilo solicitado: {estilo}

            Aberturas disponiveis:
            {opcoes}
            """
        ),
    ])

    try:
        cadeia = (
            prompt
            | obter_llm()
            | StrOutputParser()
        )

        resposta = cadeia.invoke({
            "estilo": estilo,
            "opcoes": json.dumps(
                opcoes,
                ensure_ascii=False,
            ),
        })

        dados = json.loads(resposta.strip())
        indice = dados.get("indice")

        if type(indice) is int and 0 <= indice < len(opcoes):
            return opcoes[indice]

    except Exception:
        pass

    return opcoes[0]


def gerar_narrativa_partida(
    match_id: int,
    estilo: str = "formal"
) -> str:
    """
    Gera uma narrativa personalizada utilizando
    exclusivamente fatos verificados da StatsBomb.

    A Groq escolhe a abertura e o Python
    constroi os paragrafos factuais.
    """

    if estilo not in ESTILOS:
        raise ValueError(
            "Estilo invalido. Escolha formal, "
            "humoristico ou tecnico."
        )

    fatos = obter_fatos_partida(match_id)
    equipes = fatos["equipes"]

    abertura = selecionar_abertura(estilo)

    nomes_equipes = (
        f"{equipes[0]['nome']} e {equipes[1]['nome']}"
    )

    gols = fatos["gols"]

    if gols:
        descricao_gols = " ".join(
            f"{gol['jogador']} marcou para "
            f"{gol['equipe']} aos "
            f"{gol['minuto']} minutos."
            for gol in gols
        )
    else:
        descricao_gols = (
            "Nao foram registrados gols em finalizacoes."
        )

    if estilo == "formal":

        paragrafo_1 = (
            f"{abertura} No confronto entre "
            f"{nomes_equipes}, foram registrados "
            f"{len(gols)} gols em finalizacoes. "
            f"{descricao_gols}"
        )

        paragrafo_2 = " ".join(
            f"{equipe['nome']} realizou "
            f"{equipe['passes']} passes, "
            f"sendo {equipe['passes_certos']} certos, "
            f"e teve {equipe['finalizacoes']} finalizacoes."
            for equipe in equipes
        )

        paragrafo_3 = (
            "Nos registros disciplinares, "
            + " ".join(
                f"{equipe['nome']} cometeu "
                f"{equipe['faltas']} faltas, "
                f"recebeu {equipe['cartoes_amarelos']} "
                "cartoes amarelos e "
                f"{equipe['cartoes_vermelhos']} vermelhos."
                for equipe in equipes
            )
            + " Tambem foram registradas "
            f"{fatos['quantidades']['substituicoes']} "
            "substituicoes."
        )

    elif estilo == "humoristico":

        paragrafo_1 = (
            f"{abertura} No encontro entre "
            f"{nomes_equipes}, o registro de gols "
            "ficou assim: "
            f"{descricao_gols}"
        )

        paragrafo_2 = (
            "E a bola circulou bastante! "
            + " ".join(
                f"{equipe['nome']} realizou "
                f"{equipe['passes']} passes, "
                f"acertou {equipe['passes_certos']} "
                f"e finalizou {equipe['finalizacoes']} vezes."
                for equipe in equipes
            )
        )

        paragrafo_3 = (
            "Na conta das faltas e cartoes, "
            + " ".join(
                f"{equipe['nome']} registrou "
                f"{equipe['faltas']} faltas, "
                f"{equipe['cartoes_amarelos']} amarelos "
                f"e {equipe['cartoes_vermelhos']} vermelhos."
                for equipe in equipes
            )
            + " E o banco tambem participou da historia: "
            f"{fatos['quantidades']['substituicoes']} "
            "substituicoes foram registradas."
        )

    else:

        paragrafo_1 = (
            f"{abertura} O confronto entre "
            f"{nomes_equipes} apresentou "
            f"{len(gols)} gols em finalizacoes. "
            f"{descricao_gols}"
        )

        paragrafo_2 = " ".join(
            f"{equipe['nome']}: "
            f"{equipe['passes']} passes tentados, "
            f"{equipe['passes_certos']} passes certos, "
            f"{equipe['finalizacoes']} finalizacoes, "
            f"{equipe['gols_em_finalizacoes']} gols "
            "em finalizacoes."
            for equipe in equipes
        )

        paragrafo_3 = (
            "Indicadores disciplinares: "
            + " ".join(
                f"{equipe['nome']} registrou "
                f"{equipe['faltas']} faltas, "
                f"{equipe['cartoes_amarelos']} amarelos "
                f"e {equipe['cartoes_vermelhos']} vermelhos."
                for equipe in equipes
            )
            + " O total de substituicoes registradas "
            f"foi {fatos['quantidades']['substituicoes']}."
        )

    return "\n\n".join([
        paragrafo_1,
        paragrafo_2,
        paragrafo_3,
    ])
