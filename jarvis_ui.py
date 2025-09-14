import os
import datetime
from langchain_openai import ChatOpenAI
from langchain_community.chat_message_histories import SQLChatMessageHistory
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent, create_react_agent
from langchain_core.tools import Tool, StructuredTool 
from langchain.schema.output_parser import StrOutputParser
from langchain.schema.messages import HumanMessage, SystemMessage
import pyttsx3  # pip install pyttsx3 - usado para transformar texto em fala
import datetime  # para trabalhar com datas e horas
import locale  # para definir a localidade
import requests
import speech_recognition as sr  # pip install SpeechRecognition - usado para reconhecer fala do microfone
# import whisper  # biblioteca Whisper para transcrição de áudio
import webbrowser as web
from time import sleep
import pyautogui
import wikipediaapi  # pip install wikipedia-api
import wikipedia
import clipboard
import gradio as gr
import os
# Import things that are needed generically
from langchain.pydantic_v1 import BaseModel, Field
from langchain.tools import BaseTool, StructuredTool, tool
from langchain_community.utilities import GoogleSearchAPIWrapper
from googleapiclient.discovery import build
from langchain_community.tools.yahoo_finance_news import YahooFinanceNewsTool
import os
import requests
from notion_client import Client
from newvoices import speak
# Inicializar o motor de conversão de texto em fala
engine = pyttsx3.init()

# Set your OpenAI API key
# Definir a localidade para português
locale.setlocale(locale.LC_TIME, 'Portuguese_Brazil.1252')

# Carregar o modelo Whisper
# model = whisper.load_model("base")

# Configurar a Wikipedia para português com um User-Agent válido
wiki_wiki = wikipediaapi.Wikipedia(
    language='pt',
    user_agent='MyJarvisBot/1.0 (https://example.com/my-jarvis-bot; myemail@example.com)'
)




search = GoogleSearchAPIWrapper()

class WhatsAppInput(BaseModel):
    phone_number: str = Field(description="Number phone")
    message: str = Field(description="Message")

class GoogleQuery(BaseModel):
    query: str = Field(description="Pesquisa para a internet ou google")

class Remember(BaseModel):
    data: str = Field(description="Algo para salvar para lembrete")

class Notion(BaseModel):
    search_term: str = Field(description="Pesquisa de contéudo no Notion")


# def speak(text: str) -> str:
#     """Converte texto em fala"""
#     engine.say(text)
#     engine.runAndWait()



# Inicialize o cliente da API do Notion
notion = Client(auth=NOTION_API_KEY)

def get_all_databases():
    """Recupera todos os bancos de dados do Notion"""
    databases = []
    has_more = True
    next_cursor = None
    print("entrou database")
    while has_more:
        response = notion.search(filter={"property": "object", "value": "database"}, start_cursor=next_cursor)
        databases.extend(response["results"])
        has_more = response.get("has_more", False)
        next_cursor = response.get("next_cursor", None)

    return databases

def get_database_pages(database_id):
    """Recupera todas as páginas de um banco de dados do Notion"""
    results = []
    has_more = True
    next_cursor = None
    print("entrou pages")
    while has_more:
        response = notion.databases.query(
            **{
                "database_id": database_id,
                "start_cursor": next_cursor
            }
        )
        results.extend(response["results"])
        has_more = response["has_more"]
        next_cursor = response["next_cursor"]

    return results

def get_page_content(page_id):
    """Função para ler o conteúdo da página do Notion"""
    url = f'https://api.notion.com/v1/blocks/{page_id}/children'
    print("entrou content")
    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Notion-Version": "2021-05-13"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        return response.json()
    else:
        return response

def search_in_page_content(page_content, search_term):
    """Procura um termo específico no conteúdo da página"""
    if not page_content:
        return False
    
    for block in page_content.get('results', []):
        if block['type'] == 'paragraph':
            if search_term.lower() in block['paragraph']['text'][0]['plain_text'].lower():
                return True
        elif block['type'] in ['heading_1', 'heading_2', 'heading_3']:
            heading_text = block[block['type']]['text'][0]['plain_text']
            if search_term.lower() in heading_text.lower():
                return True
    return False

def search_in_all_databases(search_term):
    """Procura um termo específico em todas as páginas de todos os bancos de dados do Notion"""
    print("entrou")
    databases = get_all_databases()
    for database in databases:
        print("entrou2")
        database_id = database['id']
        pages = get_database_pages(database_id)
        for page in pages:
            print("entrou3")
            page_id = page['id']
            page_content = get_page_content(page_id)
            if search_in_page_content(page_content, search_term):
                print("entrou4")
                return(f"Termo '{search_term}' encontrado na página: {page_id}")

def get_current_time(arg: str) -> str:
    return datetime.datetime.now().strftime("%H:%M")

def get_current_date(arg: str) -> str:
    now = datetime.datetime.now()
    return f"{now.day}/{now.month}/{now.year}"

def get_weekday(arg: str) -> str:
    return datetime.datetime.now().strftime("%A")

def greeting(arg: str) -> str:
    hour = datetime.datetime.now().hour
    if 6 <= hour < 12:
        speak("Bom dia Davi Bazã!")
        print("Bom dia Davi Bazã!")
    elif 12 <= hour < 18:
        speak("Boa tarde Davi Bazã!")
        print("Boa tarde Davi Bazã!")
    else:
        speak("Boa noite Davi Bazã!")
        print("Boa noite Davi Bazã!")

# def top5_results(query):
#     return search.results(query, 5)


def google_search(query):
    service = build("customsearch", "v1", developerKey=google_api_key)
    res = service.cse().list(q=query, cx=google_cse_id).execute()
    return res['items']
    # return res['items'][:5]

def time() -> None:
    """Informa o horário atual"""
    speak("O horário atual é:")
    print("O horário atual é:")
    speak(get_current_time(''))
    print(get_current_time(''))

def date() -> None:
    """Informa a data e o dia da semana atuais"""
    speak(f"A data atual é: {get_current_date('')}")
    print(f"A data atual é: {get_current_date('')}")
    speak(f"É: {get_weekday('')}")
    print(f"É: {get_weekday('')}")

def wishme(arg: str) -> str:
    speak("Bem vindo de volta Davi")
    print("Bem vindo de volta Davi")
    time()
    date()
    greeting('')
    # speak(read_remember(""))
    print(read_remember(""))
    speak("Jarvis está ao seu serviço, como posso ajudar?")
    print("Jarvis está ao seu serviço, como posso ajudar?")

def take_command_mic(arg: str) -> str:
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Escutando...")
        recognizer.pause_threshold = 0.8
        recognizer.non_speaking_duration = 0.3
        recognizer.energy_threshold = 300
        recognizer.dynamic_energy_threshold = True
        audio = recognizer.listen(source)
    try:
        print("Reconhecendo...")
        with open("audio.wav", "wb") as f:
            f.write(audio.get_wav_data())
        result = model.transcribe("audio.wav", language="pt")
        query = result["text"]
        print(f"O usuário disse: {query}")
    except Exception as e:
        print(f"Erro: {e}")
        speak("Não entendi, pode repetir?")
        return "None"
    return query.lower()

def send_whats_msg(phone_number: str, message: str) -> str:
    """Send message for a number in whatsapp"""
    print(phone_number)
    web.open(f'https://web.whatsapp.com/send?phone={phone_number}&text={message}')
    sleep(10)
    pyautogui.press('enter')

def text_to_speech(arg: str) -> str:
    text = clipboard.paste()
    print(text)
    speak(text)

def add_remember(data: str) -> str:
    # data_old = open("data.txt","r")
    remember = open('data.txt','w')
    # remember.write(data_old.readlines().)
    remember.write(data)
    remember.close()
    return f"Foi anotado para ser lembrado: {data}"

def read_remember(arg: str) -> str:    
    remember = open("data.txt","r")
    return remember


def transform_to_single_line(text: str) -> str:
    # Remove quebras de linha e substituir por espaço
    single_line_text = " ".join(text.split())
    return single_line_text

def wheater(arg: str) -> str:
    city = 'san paulo'
    url=f"https://api.openweathermap.org/data/2.5/weather?q={city}&units=imperial&lang=pt_br&appid=06b623e2ce8bda147a478e30b0894469"
    res = requests.get(url)
    data = res.json()

    weather = data['weather'] [0] ["main"]
    temp = data['main'] ['temp']
    desp = data['weather'] [0] ['description']
    temp = round((temp - 32) * 5/9)
    return data

def finance_news(query: str) -> str:
    yahoo = YahooFinanceNewsTool()
    return yahoo.run(query)


def main():
    # openai_api_key = ''

    # Initialize the language model
    llm = ChatOpenAI(model="gpt-3.5-turbo")

    # Create a chat message history with SQLite
    # chat_message_history = SQLChatMessageHistory(
    #     session_id="test_session_id", connection_string="sqlite:///chat_history.db"
    # )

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
    
    Ferramentas Disponíveis: {tools} & {tool_names}
    """


    human_template = "{input}"
    agent_scratchpad_template = "{agent_scratchpad}"
    tools = [
    Tool(
        name="Time",
        func=get_current_time,
        description="Retorna o horário atual no formato HH:MM"
    ),
    Tool(
        name="Date",
        func=get_current_date,
        description="Retorna a data atual no formato dia/mês/ano"
    ),
    Tool(
        name="Weekday",
        func=get_weekday,
        description="Retorna o dia da semana atual"
    ),
    Tool(
        name="Greeting",
        func=greeting,
        description="Faz uma saudação baseada na hora do dia, sempre na primeira interação"
    ),
    Tool(
        name="WishMe",
        func=wishme,
        description="Saúda o usuário e informa a data e hora atuais"
    ),
    Tool(
        name="Wheater",
        func=wheater,
        description="Retorna os dados sobre clima, temperatura e sempre retornar dados de temperatura como Celcius"
    ),
    # Tool(
    #     name="TakeCommandVoice",
    #     func=take_command_mic,
    #     description="Recebe comando do usuário via microfone"
    # ),
    StructuredTool(
        name="SendWhatsAppMessage",
        func=send_whats_msg,
        description="Envia uma mensagem no WhatsApp para o número especificado",
        args_schema=WhatsAppInput,
    ),
    Tool(
        name="GoogleSearchSnippets",
        description="Pesquisa no google e retornas sites e conteúdos de sites.",
        func=google_search,
        args_schema=GoogleQuery
    ),
    # Tool(
    #     name="Notion",
    #     description="Pesquisa conteúdos em páginas do notion.",
    #     func=search_in_all_databases,
    #     args_schema=Notion
    # ),
    Tool(
        name="AddRemember",
        description="Guarda anotações importantes para ser relembradas depois",
        func=add_remember,
        args_schema=Remember
    ),
    Tool(
        name="ReadRemember",
        description="Lê anotações importantes que foram salvas",
        func=read_remember,
    ),
    Tool(
        name="FinanceNews",
        func=lambda query: finance_news(query),
        description="Retorna tudo voltado ao mercado financeiro"
    )
]

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_template),
            MessagesPlaceholder(variable_name="history"),
            ("human", human_template),
            ("placeholder", "{agent_scratchpad}"),
            ("placeholder", "{tool_names}"),
            ("placeholder", "{tools}"),
        ]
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

    agent_with_chat_history = RunnableWithMessageHistory(
        agent_executor,
        lambda session_id: SQLChatMessageHistory(
            session_id=session_id, connection_string="sqlite:///history.db"
        ),
        input_messages_key="input",
        history_messages_key="history",
        agent_scratchpad_key="agent_scratchpad"
    )
    now = datetime.datetime.now()
    config = {"configurable": {"session_id": f"session_id_{now.day}/{now.month}/{now.year}" }}

    return agent_with_chat_history, config

agent_with_chat_history, configuracao = main()

def bot_output(query,history):
    history = history or []
    s = list(sum(history, ()))
    s.append(query)
    inp = ''.join(s)
    if query == "":
        return
    print(f"Você: {query}")
    result = agent_with_chat_history.invoke({"input": query}, config=configuracao)
    one = transform_to_single_line(result['output'])
    print(one)
    history.append((query, result['output']))
    # speak(one)
    # return f"Você: {query}", f"AI: {result['output']}"
    return history,history

if __name__ == "__main__":
    # wishme("")
    block = gr.Blocks()
    with block:
        gr.Markdown("""<h1><center>Jarvis AI Assistant<h1><center>""")
        chatbot = gr.Chatbot()
        message = gr.Textbox(placeholder="Digite aqui...")
        state = gr.State()
        submit = gr.Button("SEND")
        submit.click(bot_output, inputs=[message,state],outputs=[chatbot, state])

    block.launch(debug=True)
    # while True:
    #     query = input("Você: ")
    #     if query.lower() == "exit":
    #         time()
    #         greeting('')
    #         break
    #     else:
    #         bot_output(query, agent_with_chat_history, config)
    # print("---- Message History ----")

