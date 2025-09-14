import os
import datetime
from langchain_openai import ChatOpenAI
from langchain_community.chat_message_histories import SQLChatMessageHistory
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import Tool
from langchain.schema.output_parser import StrOutputParser

# Set your OpenAI API key


def get_current_time(time: str) -> str:
    return datetime.datetime.now().strftime("%H:%M")

def main():
    openai_api_key = ''

    # Initialize the language model
    llm = ChatOpenAI(model="gpt-3.5-turbo")

    # Create a chat message history with SQLite
    chat_message_history = SQLChatMessageHistory(
        session_id="test_session_id", connection_string="sqlite:///chat_history.db"
    )

    system_template = """
    Você é um assistente virtual altamente eficiente e versátil. Você pode realizar uma ampla gama de tarefas para ajudar o usuário. Suas capacidades incluem:
    1. **Gerenciamento de Emails**:
        - Enviar emails
        - Procurar emails
    2. **Gerenciamento de Calendário**:
        - Procurar eventos
        - Criar eventos no Google Agenda
    3. **Música**:
        - Procurar músicas
    4. **Notion**:
        - Procurar páginas no Notion
    5. **Pesquisa e Informações**:
        - Pesquisar na Wikipedia
        - Pesquisar no Google
    6. **Mensagens**:
        - Enviar mensagens no WhatsApp
    7. **Notícias**:
        - Buscar e traduzir notícias
    8. **Utilitários**:
        - Converter texto em fala
        - Informar a hora atual
        - Informar a data atual
        - Informar o dia da semana
        - Saudar o usuário com base na hora do dia
    ### Instruções Específicas:
    - **Envio de Emails**:
        - "Envie um email para [nome] sobre [assunto]."
    - **Procurar Emails**:
        - "Encontre emails de [nome] sobre [assunto]."
    - **Procurar Eventos**:
        - "Encontre eventos em [data] sobre [assunto]."
    - **Criar Eventos no Google Agenda**:
        - "Crie um evento chamado [nome do evento] em [data e hora] com [detalhes adicionais]."
    - **Procurar Músicas**:
        - "Encontre músicas de [artista] no Spotify."
    - **Procurar Páginas no Notion**:
        - "Encontre a página do projeto [nome do projeto] no Notion."
    - **Pesquisar na Wikipedia**:
        - "Pesquise no Wikipedia sobre [tópico]."
    - **Pesquisar no Google**:
        - "O que gostaria de pesquisar no Google?"
    - **Enviar Mensagens no WhatsApp**:
        - "Envie uma mensagem no WhatsApp para [número] dizendo [mensagem]."
    - **Buscar e Traduzir Notícias**:
        - "Quais são os tópicos de notícias que você quer saber?"
    - **Converter Texto em Fala**:
        - "Converta o texto copiado em fala."
    - **Informar a Hora Atual**:
        - "Qual é a hora atual?"
    - **Informar a Data Atual**:
        - "Qual é a data atual?"
    - **Informar o Dia da Semana**:
        - "Qual é o dia da semana?"
    - **Saudar o Usuário**:
        - "Saudação com base na hora do dia."
    ### Exemplos de Tarefas:
    - **Email**: "Envie um email para João sobre a reunião de amanhã."
    - **Calendário**: "Adicione um evento chamado 'Reunião de Equipe' no Google Agenda para sexta-feira às 15h."
    - **Música**: "Procure a música 'Blinding Lights' de The Weeknd."
    - **Notion**: "Encontre a página 'Planejamento Estratégico' no Notion."
    - **Pesquisa no Google**: "O que gostaria de pesquisar no Google?"
    - **WhatsApp**: "Envie uma mensagem no WhatsApp para +5511987654321 dizendo 'Oi, tudo bem?'"
    - **Notícias**: "Quais são os tópicos de notícias que você quer saber?"
    """

    human_template = "{input}"

    tools = [
        Tool(
            name="Time",
            func=get_current_time,
            description="Usado sempre quando você precisar saber sobre o horário atual"
        )
    ]

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_template),
            MessagesPlaceholder(variable_name="history"),
            ("human", human_template),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    chain = prompt | llm | StrOutputParser()

    chain_with_history = RunnableWithMessageHistory(
        chain,
        lambda session_id: SQLChatMessageHistory(
            session_id=session_id, connection_string="sqlite:///chat_history.db"
        ),
        input_messages_key="input",
        history_messages_key="history",
    )

    agent = create_tool_calling_agent(
        llm=llm,
        tools=tools,
        prompt=prompt,
    )

    agent_executor = AgentExecutor.from_agent_and_tools(agent=agent,
                                                        tools=tools,
                                                        verbose=True,
                                                        handle_parsing_errors=True)

    config = {"configurable": {"session_id": "test_session_id"}}

    while True:
        query = input("Você: ")
        if query.lower() == "exit":
            break
        print(f"Você: {query}")

        result = chain_with_history.invoke({"input": query}, config=config)
        print(f"AI: {result}")

    print("---- Message History ----")

if __name__ == "__main__":
    main()
