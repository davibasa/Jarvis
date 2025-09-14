import pyttsx3  # pip install pyttsx3 - usado para transformar texto em fala
import datetime  # para trabalhar com datas e horas
import locale  # para definir a localidade
import speech_recognition as sr  # pip install SpeechRecognition - usado para reconhecer fala do microfone
import whisper  # biblioteca Whisper para transcrição de áudio
import webbrowser as web
from time import sleep
import pyautogui
import wikipediaapi  # pip install wikipedia-api
import wikipedia
from googletrans import Translator  # pip install googletrans==4.0.0-rc1
# import pywhatkit
import requests
from newsapi import NewsApiClient
import clipboard
import os
# Inicializar o motor de conversão de texto em fala
engine = pyttsx3.init()

# Definir a localidade para português
locale.setlocale(locale.LC_TIME, 'Portuguese_Brazil.1252')

# Carregar o modelo Whisper
model = whisper.load_model("base")

# Configurar a Wikipedia para português com um User-Agent válido
wiki_wiki = wikipediaapi.Wikipedia(
    language='pt',
    user_agent='MyJarvisBot/1.0 (https://example.com/my-jarvis-bot; myemail@example.com)'
)

language_codes = {
    'português': 'pt',
    'ingles': 'en',
    'espanhol': 'es',
    'francês': 'fr',
    'alemão': 'de',
    'italiano': 'it'
    # Adicione outros idiomas conforme necessário
}

# Inicializar o tradutor
translator = Translator()

def speak(text: str) -> None:
    """Converte texto em fala"""
    engine.say(text)
    engine.runAndWait()

def get_current_time() -> str:
    """Retorna o horário atual no formato HH:MM"""
    return datetime.datetime.now().strftime("%H:%M")

def get_current_date() -> str:
    """Retorna a data atual no formato dia/mês/ano"""
    now = datetime.datetime.now()
    return f"{now.day}/{now.month}/{now.year}"

def get_weekday() -> str:
    """Retorna o dia da semana atual"""
    return datetime.datetime.now().strftime("%A")

def time() -> None:
    """Informa o horário atual"""
    speak("O horário atual é:")
    speak(get_current_time())

def date() -> None:
    """Informa a data e o dia da semana atuais"""
    speak(f"A data atual é: {get_current_date()}")
    speak(f"É um: {get_weekday()}")

def greeting() -> None:
    """Faz uma saudação baseada na hora do dia"""
    hour = datetime.datetime.now().hour
    if 6 <= hour < 12:
        speak("Bom dia Davi Bazã!")
    elif 12 <= hour < 18:
        speak("Boa tarde Davi Bazã!")
    else:
        speak("Boa noite Davi Bazã!")

def wishme() -> None:
    """Saúda o usuário e informa a data e hora atuais"""
    speak("Bem vindo de volta Davi")
    time()
    date()
    greeting()
    speak("Jarvis está ao seu serviço, como posso ajudar?")

def take_command_cmd() -> str:
    """Recebe comando do usuário via input de texto"""
    return input("Como posso ajudar?\n")

def take_command_mic() -> str:
    """Recebe comando do usuário via microfone"""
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
        # Salvar o áudio como um arquivo WAV
        with open("audio.wav", "wb") as f:
            f.write(audio.get_wav_data())
        
        # Usar o Whisper para transcrever o áudio
        result = model.transcribe("audio.wav", language="pt")
        query = result["text"]
        print(f"O usuário disse: {query}")
    except Exception as e:
        print(f"Erro: {e}")
        speak("Não entendi, pode repetir?")
        return "None"
    return query.lower()

def search_wikipedia(query: str) -> None:
    speak('Pesquisando no wikipedia...')
    query = query.replace("wikipedia", "")
    result = wikipedia.summary(query, sentences = 2)
    print(result)
    print(translate_text(result,"pt"))
    speak(translate_text(result,"pt"))

def translate_text(text: str, dest_language: str) -> str:
    """Traduz o texto para o idioma de destino"""
    translated = translator.translate(text, dest=dest_language)
    return translated.text

def send_whats_msg(phone_number: str, message: str) -> None:
    """Envia uma mensagem no WhatsApp para o número especificado"""
    web.open(f'https://web.whatsapp.com/send?phone={phone_number}&text={message}')
    sleep(10)
    pyautogui.press('enter')

def search_google():
    speak("O que gostaria de pesquisar?")
    search = take_command_mic()
    web.open(f"https://google.com/search?q={search}")


def fetch_and_translate_news(newsapi, category=None, query=None):
    if category:
        data = newsapi.get_top_headlines(category=category, page_size=1)
    elif query:
        data = newsapi.get_top_headlines(q=query, page_size=1)
    
    newsdata = data['articles']
    
    for idx, article in enumerate(newsdata):
        title = article.get('title')
        description = article.get('description')
        
        if description == '[Removed]' or description is None:
            continue
        
        news_translate_title = translate_text(title, "pt") if title else "No Title"
        news_translate_description = translate_text(description, "pt") if description else "No Description"
        
        print(f"{idx + 1} - Título: {news_translate_title}")
        print(f"{idx + 1} - Resumo: {news_translate_description}")
        
        speak(f"{idx + 1} - Título: {news_translate_title}")
        speak(f"{idx + 1} - Resumo: {news_translate_description}")

def news():
    newsapi = NewsApiClient(api_key="b3ad2854e70c44d193b4d1235c22cbff")

    speak('Quais são os tópicos a mais que você quer saber?')
    topic = take_command_mic()
    topics = topic.split()
    categories = ['business', 'technology']
    queries = [
        'entrepreneurship', 'management', 'finance', 'marketing', 'innovation', 
        'artificial intelligence', 'cybersecurity', 'big data', 'quantum computing'
    ]

    for category in categories:
        category_translate = translate_text(category, "pt") 
        speak(f"O tema comentado agora é:{category_translate}")
        fetch_and_translate_news(newsapi, category=category)
    
    for query in queries:
        query_translate = translate_text(query, "pt") 
        speak(f"O tema comentado agora é:{query_translate}")
        fetch_and_translate_news(newsapi, query=query)
    
    for query in topics:
        query_translate = translate_text(query, "pt") 
        speak(f"O tema comentado agora é:{query_translate}")
        fetch_and_translate_news(newsapi, query=query)

    speak("Agora você está atualizado!")

def text_to_speech():
    text = clipboard.paste()
    print(text)
    speak(text)
















if __name__ == "__main__":
    # wishme()  # Executa a saudação inicial
    print('OK')
    speak('fala brow')
    while True:
        command = take_command_mic().lower()
        print(command)
        if 'horário' in command or 'horas' in command or 'hora' in command:
            time()
        elif 'wikipedia' in command:
            search_wikipedia(command)
        elif "data" in command or "dia" in command:
            date()
        elif 'mensagem' in command:
            user_name = {
                'davi.': '+55 11 94142 0472',
                'pai.': '+55 11 99893 7410',
                'mãe.': '+55 11 97538 1597',
                'caio.': '+55 11 96831 6110',
                'morango.': '+55 11 98938 5329',
            } 
            try:
                speak("Para quem gostaria de enviar a mensagem?")
                name = take_command_mic().lower().strip()
                print(name)
                phone_number = user_name.get(name, None)
                if phone_number:
                    print('entrou')
                    speak("O que gostaria de dizer?")
                    message = take_command_mic()
                    send_whats_msg(phone_number, message)
                    speak("Mensagem enviada")
                else:
                    speak("Não encontrei o contato especificado.")
            except Exception as e:
                print(e)
                speak("Permita mandar mensagem via WhatsApp")
        elif 'traduzir' in command:
            try:
                speak("Qual texto você gostaria de traduzir?")
                text_to_translate = take_command_mic()
                speak("Para qual idioma você gostaria de traduzir?")
                dest_language_input = take_command_mic().lower().strip()
                dest_language = language_codes.get(dest_language_input, 'pt')  # Padrão para português se não encontrado
                translated_text = translate_text(text_to_translate, dest_language)
                print(translated_text)
                speak(f"A tradução é: {translated_text}")
            except Exception as e:
                print(e)
                speak("Desculpe, não consegui traduzir o texto.")
        elif 'pesquise' in command or "pequisar" in command or "pequisa" in command or "google" in command:
            search_google()
        elif 'youtube' in command or 'video' in command:
            speak("O que gostaria de assistir?")
            topic = take_command_mic()
            # pywhatkit.playonyt(topic)
        elif "clima" in command or "tempo" in command:
            city = 'san paulo'
            url=f"https://api.openweathermap.org/data/2.5/weather?q={city}&units=imperial&lang=pt_br&appid=06b623e2ce8bda147a478e30b0894469"
            res = requests.get(url)
            data = res.json()

            weather = data['weather'] [0] ["main"]
            temp = data['main'] ['temp']
            desp = data['weather'] [0] ['description']
            temp = round((temp - 32) * 5/9)
            print(weather)
            print(temp)
            print(desp)
            speak(f"O clima em {city} está:")
            speak(f"Temperatura está em: {temp} graus celsius")
            speak(f"O tempo está: {desp}")
        elif "noticia" in command or "notícia" in command or "notícias" in command or "noticias" in command:
            news()
        elif "leia" in command:
            text_to_speech()
        elif 'code' in command and 'abra' in command: 
            codepath = 'C:\\Users\\Inteli\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe'
            os.startfile(codepath)
        elif "lembre" in command or "lembrete" in command or "lembrar" in command:
            speak("O que você precisa lembrar?")
            data = take_command_mic()
            speak(f"Você me disse para lembrar de {data}")
            remember = open('data.txt','w')
            remember.write(data)
            remember.close()
        elif "sabe" in command:
            remember = open("data.txt","r")
            speak(f"Você disse para eu te lembrar de {remember}")
        elif 'offline' in command:
            quit()