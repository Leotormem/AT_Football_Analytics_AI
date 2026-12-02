
from langchain.agents import create_agent
from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    ToolMessage,
)

from services.llm_service import obter_llm, LLMError
from services.agent_tools import (
    consultar_eventos_partida,
    comparar_jogadores_partida,
)


INSTRUCOES = """
Voce e o Football Analytics Agent, um assistente
especializado na analise de partidas de futebol.

Responda sempre em portugues do Brasil.

Utilize exclusivamente os dados obtidos pelas
ferramentas disponiveis.

FERRAMENTAS:
- consultar_eventos_partida: consulta eventos
  e estatisticas por tipo e periodo.
- comparar_jogadores_partida: compara estatisticas
  de dois jogadores da mesma partida.

REGRAS:
1. Use as ferramentas sempre que precisar de dados.
2. Nunca invente estatisticas, jogadores ou eventos.
3. Nao confunda passes com posse de bola.
4. Nao invente placares ou resultados.
5. Se uma consulta falhar, explique o problema.
6. Apresente resultados claros e objetivos.
7. Respeite o ID da partida informado pelo usuario.
8. Se precisar de mais de uma ferramenta, utilize-as
   na sequencia necessaria.
9. Nao afirme que uma equipe dominou o jogo
   apenas pela quantidade de passes.
"""


agente = create_agent(
    model=obter_llm(),
    tools=[
        consultar_eventos_partida,
        comparar_jogadores_partida,
    ],
    system_prompt=INSTRUCOES,
)


def perguntar_agente(
    pergunta: str,
    match_id: int,
    mostrar_acoes: bool = False,
) -> str:
    """
    Executa o agente com ferramentas LangChain.

    Registra as acoes e observacoes quando solicitado.
    """

    if not pergunta or not pergunta.strip():
        raise ValueError(
            "A pergunta nao pode estar vazia."
        )

    if not isinstance(match_id, int) or match_id <= 0:
        raise ValueError(
            "O ID da partida deve ser positivo."
        )

    try:
        entrada = (
            f"Partida selecionada: {match_id}.\n"
            f"Pergunta: {pergunta}\n"
            "Consulte as ferramentas quando necessario."
        )

        resultado = agente.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": entrada,
                    }
                ]
            },
            config={
                "recursion_limit": 15
            },
        )

        mensagens = resultado["messages"]

        if mostrar_acoes:
            print("\n===== ACOES DO AGENTE =====")

            for mensagem in mensagens:
                if isinstance(mensagem, AIMessage):
                    for chamada in mensagem.tool_calls:
                        print(
                            f"\nACAO: {chamada['name']}"
                        )
                        print(
                            f"ARGUMENTOS: {chamada['args']}"
                        )

                elif isinstance(mensagem, ToolMessage):
                    print(
                        f"\nOBSERVACAO: {mensagem.name}"
                    )
                    print(
                        str(mensagem.content)[:1000]
                    )

            print("\n===== FIM DAS ACOES =====")

        resposta = mensagens[-1].content

        if isinstance(resposta, str):
            if not resposta.strip():
                raise LLMError(
                    "O agente retornou uma resposta vazia."
                )
            return resposta.strip()

        return str(resposta)

    except (ValueError, LLMError):
        raise

    except Exception as erro:
        raise LLMError(
            f"Falha ao executar agente: {erro}"
        ) from erro
