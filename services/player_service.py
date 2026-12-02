
import pandas as pd

from services.statsbomb_service import (
    carregar_eventos,
    carregar_escalacoes,
)


# Minuto inicial de referencia de cada periodo.
# O quinto periodo corresponde aos penaltis e nao
# entra no calculo de minutos em campo.
INICIOS_PERIODOS = {
    1: 0,
    2: 45,
    3: 90,
    4: 105,
}


def converter_tempo(tempo):
    """
    Converte MM:SS ou HH:MM:SS em segundos.
    Aceita tambem valores com milissegundos.
    """
    partes = str(tempo).split(":")

    if len(partes) == 2:
        minutos, segundos = partes
        return int(minutos) * 60 + float(segundos)

    if len(partes) == 3:
        horas, minutos, segundos = partes
        return (
            int(horas) * 3600
            + int(minutos) * 60
            + float(segundos)
        )

    raise ValueError(f"Formato de tempo invalido: {tempo}")


def obter_duracao_periodos(eventos: pd.DataFrame):
    """
    Calcula a duracao registrada de cada periodo,
    utilizando os eventos Half End.
    """
    finais = eventos[eventos["type"] == "Half End"]

    duracoes = {}

    for periodo in INICIOS_PERIODOS:
        dados = finais[finais["period"] == periodo]

        if dados.empty:
            continue

        duracoes[periodo] = max(
            converter_tempo(tempo)
            for tempo in dados["timestamp"].dropna()
        )

    return duracoes


def calcular_minutos_jogados(match_id: int) -> pd.DataFrame:
    """
    Calcula os minutos jogados por atleta.

    Considera:
    - Titulares;
    - Substituicoes;
    - Mudancas de posicao;
    - Acrescimos;
    - Prorrogacao, quando existente;
    - Jogadores que nao entraram em campo.

    O intervalo nao e contabilizado.
    """
    eventos = carregar_eventos(match_id)
    escalacoes = carregar_escalacoes(match_id)

    duracoes = obter_duracao_periodos(eventos)

    if not duracoes:
        raise ValueError(
            "Nao foi possivel identificar o fim dos periodos."
        )

    ultimo_periodo = max(duracoes)
    resultado = []

    for equipe, jogadores in escalacoes.items():
        for _, jogador in jogadores.iterrows():

            intervalos_por_periodo = {
                periodo: []
                for periodo in duracoes
            }

            posicoes = jogador["positions"]

            if not isinstance(posicoes, list):
                posicoes = []

            for posicao in posicoes:
                periodo_inicio = int(
                    posicao.get("from_period", 1)
                )

                periodo_fim = posicao.get("to_period")

                if periodo_fim is None:
                    periodo_fim = ultimo_periodo

                periodo_fim = int(periodo_fim)

                inicio_global = converter_tempo(
                    posicao.get("from", "00:00")
                )

                fim_texto = posicao.get("to")
                fim_global = (
                    converter_tempo(fim_texto)
                    if fim_texto is not None
                    else None
                )

                for periodo, duracao in duracoes.items():

                    if not (
                        periodo_inicio <= periodo <= periodo_fim
                    ):
                        continue

                    deslocamento = (
                        INICIOS_PERIODOS[periodo] * 60
                    )

                    if periodo == periodo_inicio:
                        inicio = inicio_global - deslocamento
                    else:
                        inicio = 0

                    if (
                        periodo == periodo_fim
                        and fim_global is not None
                    ):
                        fim = fim_global - deslocamento
                    else:
                        fim = duracao

                    inicio = max(0, min(inicio, duracao))
                    fim = max(0, min(fim, duracao))

                    if fim > inicio:
                        intervalos_por_periodo[periodo].append(
                            (inicio, fim)
                        )

            # Une intervalos sobrepostos para evitar
            # contar duas vezes mudancas de posicao.
            segundos_jogados = 0.0

            for intervalos in intervalos_por_periodo.values():
                if not intervalos:
                    continue

                intervalos.sort()

                inicio_atual, fim_atual = intervalos[0]

                for inicio, fim in intervalos[1:]:
                    if inicio <= fim_atual:
                        fim_atual = max(fim_atual, fim)
                    else:
                        segundos_jogados += (
                            fim_atual - inicio_atual
                        )
                        inicio_atual, fim_atual = inicio, fim

                segundos_jogados += (
                    fim_atual - inicio_atual
                )

            resultado.append({
                "player_id": int(jogador["player_id"]),
                "player_name": jogador["player_name"],
                "team": equipe,
                "minutes_played": round(
                    segundos_jogados / 60, 2
                ),
            })

    return pd.DataFrame(resultado).sort_values(
        ["team", "player_name"]
    ).reset_index(drop=True)
