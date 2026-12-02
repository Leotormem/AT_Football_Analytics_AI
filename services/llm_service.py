
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq


load_dotenv()


class LLMError(Exception):
    """Erro relacionado ao modelo de linguagem."""
    pass


def obter_llm():
    """
    Configura o modelo de linguagem utilizado
    nas analises esportivas.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key or api_key == "SUA_CHAVE_AQUI":
        raise LLMError(
            "Chave GROQ_API_KEY nao configurada no arquivo .env."
        )

    try:
        llm = ChatGroq(
            model="openai/gpt-oss-20b",
            temperature=0.2,
            reasoning_effort="low",
            max_tokens=4096,
            max_retries=2,
            timeout=60,
            api_key=api_key,
        )

        return llm

    except Exception as erro:
        raise LLMError(
            f"Erro ao configurar o modelo: {erro}"
        ) from erro


def testar_llm() -> str:
    """
    Verifica se o modelo consegue gerar uma resposta.
    """

    try:
        llm = obter_llm()

        resposta = llm.invoke(
            "Responda em portugues, em uma frase curta: "
            "qual e a finalidade de analisar "
            "estatisticas de uma partida de futebol?"
        )

        conteudo = resposta.content

        if not isinstance(conteudo, str) or not conteudo.strip():
            raise LLMError(
                "O modelo retornou uma resposta vazia."
            )

        return conteudo.strip()

    except LLMError:
        raise

    except Exception as erro:
        raise LLMError(
            f"Falha ao consultar a inteligencia artificial: {erro}"
        ) from erro
