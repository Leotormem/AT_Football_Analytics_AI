# ⚽ Football Analytics AI

**AT — Desenvolvimento de Data-Driven Apps com Python**  
**Aluno:** Leonardo Luiz Tormem  
**Repositório:** https://github.com/Leotormem/AT_Football_Analytics_AI

## 1. Sobre o projeto

O **Football Analytics AI** é uma plataforma de análise de partidas de futebol desenvolvida em Python. O objetivo é transformar eventos esportivos da **StatsBomb Open Data** em estatísticas, visualizações interativas e interpretações em linguagem natural.

A solução reúne uma **API REST com FastAPI** e um **dashboard com Streamlit**. O usuário seleciona um campeonato, uma temporada e uma partida para explorar os resultados, comparar equipes e jogadores, consultar rankings e utilizar recursos de inteligência artificial.

O projeto foi desenvolvido como trabalho acadêmico da disciplina **Desenvolvimento de Data-Driven Apps com Python**, com foco na integração entre coleta e processamento de dados, APIs, visualização e modelos de linguagem.

## 2. Objetivos

- Consultar campeonatos, temporadas, partidas e eventos da StatsBomb Open Data.
- Calcular indicadores de desempenho de equipes e jogadores.
- Apresentar os dados em uma interface intuitiva e interativa.
- Comparar atletas com métricas absolutas e normalizadas por 90 minutos.
- Explorar finalizações e gols esperados (*expected goals*, xG), quando disponíveis.
- Gerar resumos, narrações e respostas sobre as partidas com apoio de inteligência artificial.

## 3. Funcionalidades

### Visão Geral

Seleção de campeonato, temporada e partida, placar com escudos das equipes, indicadores gerais e listagem de jogos disponíveis.

### Análise da Partida

Indicadores de passes, finalizações, faltas e cartões; comparação entre equipes; linha do tempo de gols, cartões e substituições; precisão de passes; eficiência ofensiva; xG e mapa de finalizações quando os dados estão disponíveis; e insights calculados a partir das estatísticas.

### Central de Jogadores

Relação de atletas da partida, filtro por equipe, perfil individual, passes e precisão, finalizações, gols, assistências, desarmes e indicadores por 90 minutos. Inclui comparação com a média dos atletas da mesma equipe que atingem o tempo mínimo considerado no cálculo.

### Rankings

Classificações por gols, assistências, passes, finalizações e desarmes, com filtros por equipe, seleção do número de jogadores e gráficos interativos.

### Arena de Comparações

Comparação de dois jogadores da mesma partida por estatísticas absolutas, precisão de passes, indicadores por 90 minutos e destaques automáticos. Os resultados mostram diferenças numéricas, sem afirmar que um único indicador determina o melhor jogador.

### Central de Inteligência Artificial

Três recursos integrados:

1. **Resumo inteligente:** transforma estatísticas e acontecimentos em um texto explicativo.
2. **Narração personalizada:** apresenta os eventos em estilos formal, humorístico ou técnico.
3. **Agente ReAct:** responde a perguntas sobre a partida, selecionando ferramentas de consulta aos dados quando necessário.

A interface mantém os resultados gerados durante a sessão do Streamlit e oferece opção de baixar resumos e narrações em TXT. O histórico visível de perguntas do agente não equivale a uma memória persistente do modelo.

## 4. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem principal |
| StatsBomb Open Data / statsbombpy | Fonte de dados esportivos |
| Pandas | Tratamento, agregação e cálculo de indicadores |
| FastAPI | API REST e validação de dados |
| Uvicorn | Execução da API |
| Streamlit | Interface web interativa |
| Plotly | Gráficos e visualizações |
| LangChain / LangGraph | Estrutura do agente e integração de ferramentas |
| Groq | Execução do modelo de linguagem |
| python-dotenv | Leitura de configurações de ambiente |
| TheSportsDB | Consulta de escudos, quando disponíveis |

## 5. Estrutura do projeto

```text
AT_Football_Analytics_AI/
├── api/
│   ├── main.py
│   ├── models.py
│   └── ai_routes.py
├── services/
│   ├── statsbomb_service.py
│   ├── match_service.py
│   ├── match_facts_service.py
│   ├── player_service.py
│   ├── player_stats_service.py
│   ├── comparison_service.py
│   ├── summary_service.py
│   ├── narrative_service.py
│   ├── llm_service.py
│   ├── agent_tools.py
│   └── agent_service.py
├── streamlit_app/
│   ├── app.py
│   ├── ui_components.py
│   ├── team_badges.py
│   ├── rankings_page.py
│   ├── advanced_analysis.py
│   ├── players_page.py
│   ├── comparison_page.py
│   ├── ai_page.py
│   └── assets/
│       └── football_analytics_logo.png
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

A pasta `api` concentra as rotas HTTP; `services` reúne a lógica de consulta, cálculos e IA; e `streamlit_app` organiza as páginas e componentes visuais.

## 6. Como executar

### Pré-requisitos

- Python instalado no computador.
- Conexão com a internet para consulta aos dados abertos e uso do modelo de linguagem.
- Chave de API Groq para os recursos de IA.

### Instalação

Clone o repositório e entre na pasta do projeto:

```powershell
git clone https://github.com/Leotormem/AT_Football_Analytics_AI.git
cd AT_Football_Analytics_AI
```

Crie e ative o ambiente virtual no Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

Crie um arquivo `.env` na raiz do projeto, tomando como referência o `.env.example`, e configure sua chave pessoal:

```env
GROQ_API_KEY=sua_chave_aqui
```

**Atenção:** nunca publique o arquivo `.env` ou sua chave de API no GitHub.

### Executar o dashboard

Na raiz do projeto:

```powershell
python -m streamlit run streamlit_app/app.py
```

Abra o endereço apresentado no terminal (normalmente `http://localhost:8501`).

### Executar a API

Em outro terminal, com o ambiente virtual ativo:

```powershell
python -m uvicorn api.main:app --reload
```

A documentação interativa ficará disponível normalmente em:

`http://127.0.0.1:8000/docs`

O dashboard utiliza diretamente os módulos Python da pasta `services`; a API FastAPI oferece uma forma adicional de acessar as funcionalidades por HTTP. Por isso, não é necessário iniciar a API em um segundo terminal apenas para utilizar o Streamlit.

## 7. Fluxo de funcionamento

1. O usuário escolhe campeonato, temporada e partida na interface.
2. O sistema consulta os dados públicos da StatsBomb.
3. Os serviços Python organizam eventos, jogadores e estatísticas.
4. O Streamlit apresenta tabelas, indicadores, gráficos e rankings.
5. Quando solicitado, o módulo de IA utiliza os dados disponíveis para gerar textos ou consultar ferramentas do agente.

## 8. Indicadores e metodologia

- **Precisão de passes (%)** = passes completados / passes realizados × 100.
- **Conversão de finalizações (%)** = gols registrados nas finalizações / total de finalizações × 100.
- **Indicador por 90 minutos** = total do indicador / minutos registrados × 90.
- **xG** = soma das probabilidades de gol atribuídas às finalizações pelo modelo disponibilizado nos dados da StatsBomb.

Os valores de xG são apresentados somente quando disponíveis. O xG expressa uma expectativa estatística, não uma previsão exata do placar. Os indicadores por 90 minutos precisam de cautela na interpretação para jogadores com poucos minutos. Em situações como gols contra, a quantidade de gols associada a eventos de finalização pode diferir do placar oficial.

## 9. Exemplos de utilização

**Consulta da partida:** selecionar a Bundesliga 2023/2024 e explorar os dados do confronto Bayer Leverkusen x Bayern Munich de 10/02/2024.

**Comparação de jogadores:** selecionar Florian Wirtz e Granit Xhaka para observar passes, precisão, finalizações e desarmes.

**Pergunta ao agente:** “Qual jogador teve mais finalizações no primeiro tempo?” O agente consulta os eventos da partida selecionada para fundamentar a resposta.

**Análise avançada:** visualizar a precisão dos passes, a eficiência das finalizações, o xG e os locais dos chutes em uma partida com dados disponíveis.

## 10. API e documentação

A API é desenvolvida com FastAPI, com documentação Swagger gerada automaticamente em `/docs`. Entre os recursos implementados estão consultas de competições, temporadas, partidas, estatísticas e eventos, além de funcionalidades de inteligência artificial. Os caminhos e parâmetros exatos devem ser consultados na documentação interativa da versão executada.

## 11. Limitações

- A cobertura depende das competições, temporadas e partidas publicadas na StatsBomb Open Data.
- Algumas partidas podem não conter todos os indicadores ou coordenadas necessárias para determinados gráficos.
- O xG pode não estar disponível em todos os conjuntos de dados.
- Os escudos são consultados em fonte externa e podem estar indisponíveis para determinadas equipes.
- A geração de texto depende de acesso ao modelo de linguagem, da chave Groq e dos limites do serviço.
- Resumos, narrações e respostas de IA podem conter interpretações incorretas; os dados originais devem ser priorizados.
- O histórico mostrado no Streamlit é mantido durante a sessão, sem armazenamento persistente em banco de dados.

## 12. Conclusão

O Football Analytics AI integra processamento de dados esportivos, API REST, dashboard interativo e inteligência artificial em uma única aplicação Python. O sistema permite analisar partidas e jogadores por diferentes perspectivas e demonstra, de forma prática, a construção de uma aplicação orientada a dados, desde a consulta à fonte até a apresentação de resultados ao usuário.

---

**Desenvolvido por Leonardo Luiz Tormem**  
**Disciplina:** Desenvolvimento de Data-Driven Apps com Python  
**Dados esportivos:** StatsBomb Open Data  
**Repositório:** https://github.com/Leotormem/AT_Football_Analytics_AI
