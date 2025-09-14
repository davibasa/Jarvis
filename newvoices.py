import os
import pygame
import subprocess
import shlex
from time import sleep

def split_text(text, max_length=300):
    """Divide o texto em partes menores de comprimento máximo especificado."""
    words = text.split()
    current_part = []
    current_length = 0
    for word in words:
        if current_length + len(word) + 1 > max_length:
            yield " ".join(current_part)
            current_part = [word]
            current_length = len(word) + 1
        else:
            current_part.append(word)
            current_length += len(word) + 1
    if current_part:
        yield " ".join(current_part)

def clean_text(text):
    """Remove links e formatação Markdown do texto"""
    import re

    # Remove links e formatação Markdown
    cleaned_text = re.sub(r'\[.*?\]\(.*?\)', '', text)
    cleaned_text = re.sub(r'\*\*', '', cleaned_text)
    
    return cleaned_text


def speak(text):
    voice = 'pt-BR-FranciscaNeural'

    if type(text) == str:
        text = text.replace('"', "'")  # Substitui todas as aspas duplas por aspas simples
    
    text = clean_text(text)  # Substitui todas as aspas duplas por aspas simples

    for i, part in enumerate(split_text(text)):
        pygame.init()
        pygame.mixer.init()
        audio_file = f"data_{i}.mp3"
        command = f'edge-tts --voice "{voice}" --text {shlex.quote(part)} --write-media {shlex.quote(audio_file)}'
        
        try:
            subprocess.run(shlex.split(command), check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error executing command: {e}")
            continue
        
        pygame.mixer.music.load(audio_file)
        try:
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(50)
            sleep(0.1)  # Pausa para garantir que o arquivo seja liberado
        except Exception as e:
            print(e)
        finally:
            pygame.mixer.music.stop()
            sleep(0.1)  # Pausa para garantir que o arquivo seja liberado
            pygame.mixer.quit()
            os.remove(audio_file)


