# Football Analytics AI

**AT — Desenvolvimento de Data-Driven Apps com Python**

**Aluno:** Leonardo Luiz Tormem

## 1. Sobre o projeto

O Football Analytics AI é uma plataforma de análise de partidas de futebol desenvolvida em Python. O objetivo é permitir que o usuário escolha um campeonato, uma temporada e uma partida para explorar estatísticas, consultar jogadores e gerar análises com inteligência artificial.

O projeto utiliza dados públicos da StatsBomb e possui duas versões: uma API desenvolvida com FastAPI e uma interface interativa desenvolvida com Streamlit.

A aplicação não fica restrita a uma partida. O usuário pode escolher entre os campeonatos, temporadas e jogos disponíveis na StatsBomb Open Data.

## 2. Tecnologias utilizadas

- Python
- StatsBombPy
- Pandas
- FastAPI e Pydantic
- Streamlit
- Plotly
- LangChain e LangGraph
- Groq (LLM)
- python-dotenv

## 3. Funcionalidades

**Seleção de partidas:** permite escolher um campeonato, uma temporada e uma partida disponível.

**Análise da partida:** apresenta placar, passes, finalizações, faltas, cartões e eventos principais, como gols e substituições.

**Perfil de jogador:** mostra nome, equipe, minutos jogados, passes, precisão dos passes, finalizações, gols, assistências e desarmes.

**Comparação de jogadores:** permite selecionar dois atletas da mesma partida e comparar seus indicadores por tabelas e gráficos.

**Resumo com IA:** utiliza dados da StatsBomb e um modelo de linguagem para gerar uma sumarização da partida.

**Narração personalizada:** oferece os estilos formal, humorístico e técnico.

**Agente ReAct:** utiliza ferramentas do LangChain para consultar eventos e comparar jogadores, respondendo a perguntas sobre uma partida.

## 4. Organização do projeto

```text
AT_Football_Analytics_AI/
│
├── api/
│   ├── main.py
│   ├── models.py
│   └── ai_routes.py
│
├── services/
│   ├── statsbomb_service.py
│   ├── match_service.py
│   ├── match_facts_service.py
│   ├── player_service.py
│   ├── player_stats_service.py
│   ├── comparison_service.py
│   ├── llm_service.py
│   ├── summary_service.py
│   ├── narrative_service.py
│   ├── agent_tools.py
│   └── agent_service.py
│
├── streamlit_app/
│   ├── app.py
│   └── ai_page.py
│
├── .env.example
├── .gitignore
└── requirements.txt
```

## 5. Como executar

### Requisitos

- Python 3.10 ou superior, com compatibilidade com as dependências utilizadas.
- Acesso à internet para consultar os dados da StatsBomb e utilizar a Groq.
- Chave de API da Groq para as funcionalidades de inteligência artificial.

### Instalação

Clone o repositório e entre na pasta do projeto.

Crie um ambiente virtual:

```powershell
python -m venv .venv
```

Ative o ambiente no Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

Crie o arquivo `.env` na pasta principal, utilizando o `.env.example` como referência:

```env
GROQ_API_KEY=sua_chave_da_groq
```

A chave pode ser obtida em https://console.groq.com/keys.

O arquivo `.env` contém informações privadas e não deve ser enviado ao GitHub.

### Executar a FastAPI

Na pasta principal do projeto:

```powershell
python -m uvicorn api.main:app --reload
```

Acesse a documentação automática:

http://127.0.0.1:8000/docs

### Executar o Streamlit

Abra outro terminal, ative o ambiente virtual e execute:

```powershell
python -m streamlit run streamlit_app/app.py
```

A interface estará disponível em:

http://localhost:8501

As duas versões podem ser executadas separadamente.

## 6. Principais endpoints

| Método | Endpoint | Funcionalidade |
|---|---|---|
| GET | `/competitions` | Lista os campeonatos |
| GET | `/competitions/{competition_id}/seasons` | Lista as temporadas |
| GET | `/competitions/{competition_id}/seasons/{season_id}/matches` | Lista as partidas |
| GET | `/matches/{match_id}/statistics` | Estatísticas das equipes |
| GET | `/matches/{match_id}/events` | Eventos principais |
| GET | `/player_profile` | Perfil de jogador |
| GET | `/match_summary` | Resumo com IA |
| GET | `/match_narrative` | Narração personalizada |
| POST | `/agent/question` | Pergunta ao agente ReAct |

As entradas e saídas são documentadas por modelos Pydantic, quando aplicável. O Swagger permite testar os endpoints diretamente pelo navegador.

## 7. Exemplos de utilização

Os testes iniciais utilizaram a partida Bayer Leverkusen 3 × 0 Bayern Munich, de 10/02/2024, com ID `3895232`.

### Exemplo 1 — Estatísticas da partida

Requisição:

```text
GET /matches/3895232/statistics
```

Alguns resultados:

| Indicador | Bayer Leverkusen | Bayern Munich |
|---|---:|---:|
| Passes | 453 | 713 |
| Passes certos | 372 | 615 |
| Finalizações | 14 | 9 |
| Gols em finalizações | 3 | 0 |
| Faltas | 14 | 14 |

### Exemplo 2 — Perfil de jogador

Requisição:

```text
GET /player_profile?match_id=3895232&player_id=3053
```

Resultado resumido para Leroy Sané:

- Equipe: Bayern Munich
- Minutos jogados: 97,67
- Passes: 57
- Passes certos: 46
- Precisão dos passes: 80,70%
- Finalizações: 1

### Exemplo 3 — Agente ReAct

Requisição:

```text
POST /agent/question
```

Entrada:

```json
{
  "match_id": 3895232,
  "question": "Qual jogador teve mais finalizacoes no primeiro tempo?"
}
```

Resultado observado: Amine Adli foi identificado com duas finalizações no primeiro tempo.

### Exemplo 4 — Outra partida

Também foi utilizada a partida Bayer Leverkusen 2 × 1 Augsburg, de 18/05/2024, ID `3895348`.

A aplicação conseguiu apresentar as estatísticas dessa partida, os perfis de jogadores, comparações e respostas do agente ReAct, demonstrando que o sistema funciona com diferentes jogos disponíveis.

## 8. Funcionamento do agente ReAct

O agente foi desenvolvido com LangChain e utiliza um modelo de linguagem integrado à Groq.

Ele possui ferramentas para:

1. Consultar eventos específicos de uma partida, com filtros por tipo e período.
2. Comparar estatísticas de dois jogadores da mesma partida.

O agente recebe a pergunta do usuário, identifica a ferramenta necessária, executa a consulta e utiliza o resultado para formular uma resposta.

Durante os testes, foi possível observar as chamadas de ferramentas e as respectivas respostas, demonstrando o funcionamento do raciocínio interativo.

## 9. Engenharia de prompt

Foram utilizadas instruções para orientar o modelo a responder em português, utilizar os dados fornecidos e evitar informações não comprovadas.

Nos resumos e nas narrações, os dados são previamente organizados pelo Python. O LLM auxilia na seleção de destaques e na escolha da apresentação, enquanto os valores estatísticos são preservados pelo código.

## 10. Limitações

A StatsBomb Open Data não disponibiliza todas as partidas de todos os campeonatos. A seleção da plataforma depende das competições e temporadas disponíveis na base pública.

As estatísticas são calculadas a partir dos eventos registrados. Algumas situações especiais, como gols contra, prorrogações e determinados registros de participação dos jogadores, exigem tratamento adicional.

As respostas geradas por modelos de linguagem podem apresentar imprecisões. Por isso, foram adotadas restrições de prompt e geração de textos com dados factuais calculados pelo Python.

A utilização da Groq depende de conexão com a internet, de uma chave válida e dos limites de uso do serviço.

## 11. Conclusão

O Football Analytics AI integra consulta de dados esportivos, processamento de estatísticas, desenvolvimento de APIs, visualizações interativas e inteligência artificial.

O projeto permite analisar diferentes partidas utilizando duas abordagens: FastAPI, para fornecer dados e funcionalidades por endpoints, e Streamlit, para apresentar uma interface visual de exploração.

A atividade permitiu aplicar os conhecimentos de Python, Pydantic, LangChain, agentes ReAct e desenvolvimento de aplicações data-driven em um projeto único.