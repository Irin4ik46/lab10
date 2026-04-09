import requests
import json
import os
import urllib.request
from vosk import Model, KaldiRecognizer
import pyaudio
import pyttsx3
import sys
import threading
from datetime import datetime

class VoiceAssistant:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)  
        self.engine.setProperty('volume', 0.9)  
        
        self.current_user = None
        
        self.setup_voice_recognition()
        
    def setup_voice_recognition(self):
        
        model_path = "vosk-model-small-ru-0.22" 
        
        if not os.path.exists(model_path):
            self.speak("Модель распознавания не найдена. Скачайте её с сайта Vosk.")
            print("Скачайте модель с: https://alphacephei.com/vosk/models")
            print("Рекомендуемая модель: vosk-model-small-ru-0.22")
            sys.exit(1)
        
        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, 16000)
        
    def speak(self, text):
        print(f"Ассистент: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
    
    def listen(self):
        p = pyaudio.PyAudio()
        stream = p.open(format=pyaudio.paInt16,
                       channels=1,
                       rate=16000,
                       input=True,
                       frames_per_buffer=8000)
        
        print("Слушаю...")
        
        try:
            while True:
                data = stream.read(4000, exception_on_overflow=False)
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get('text', '')
                    if text:
                        print(f"Распознано: {text}")
                        return text.lower()
        except Exception as e:
            print(f"Ошибка распознавания: {e}")
            return ""
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()
    
    def get_random_user(self):
        try:
            response = requests.get("https://randomuser.me/api/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                self.current_user = data['results'][0]
                return True
            else:
                self.speak("Ошибка получения данных от API")
                return False
        except requests.exceptions.RequestException as e:
            self.speak("Ошибка подключения к серверу")
            print(f"Ошибка: {e}")
            return False
    
    def command_create(self):
        if self.get_random_user():
            self.speak("Пользователь создан")
            return True
        return False
    
    def command_name(self):
        if not self.current_user:
            self.speak("Сначала создайте пользователя командой создать")
            return
        
        name = self.current_user['name']
        full_name = f"{name['first']} {name['last']}"
        self.speak(f"Имя пользователя: {full_name}")
    
    def command_country(self):
        if not self.current_user:
            self.speak("Сначала создайте пользователя командой создать")
            return
        
        country = self.current_user['location']['country']
        self.speak(f"Страна пользователя: {country}")
    
    def command_profile(self):
        if not self.current_user:
            self.speak("Сначала создайте пользователя командой создать")
            return
        
        user = self.current_user
        profile = (
            f"Имя: {user['name']['first']} {user['name']['last']}\n"
            f"Пол: {user['gender']}\n"
            f"Страна: {user['location']['country']}\n"
            f"Город: {user['location']['city']}\n"
            f"Email: {user['email']}\n"
            f"Телефон: {user['phone']}\n"
            f"Возраст: {user['dob']['age']}"
        )
        
        print("\n=== АНКЕТА ПОЛЬЗОВАТЕЛЯ ===")
        print(profile)
        print("============================\n")
        
        self.speak("Анкета сформирована. Информация выведена на экран.")
        
        filename = f"user_{user['login']['username']}.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(profile)
        self.speak(f"Анкета сохранена в файл {filename}")
    
    def command_save_photo(self):
        if not self.current_user:
            self.speak("Сначала создайте пользователя командой создать")
            return
        
        photo_url = self.current_user['picture']['large']
        username = self.current_user['login']['username']
        
        try:
            filename = f"photo_{username}.jpg"
            urllib.request.urlretrieve(photo_url, filename)
            self.speak(f"Фотография сохранена как {filename}")
        except Exception as e:
            self.speak("Ошибка при сохранении фотографии")
            print(f"Ошибка: {e}")
    
    def process_command(self, text):
        if not text:
            self.speak("Извините, я не расслышал команду")
            return
        
        commands = {
            'создать': self.command_create,
            'имя': self.command_name,
            'страна': self.command_country,
            'анкета': self.command_profile,
            'сохранить': self.command_save_photo,
            'помощь': self.command_help,
            'выход': self.command_exit
        }

        for cmd, func in commands.items():
            if cmd in text:
                func()
                return
        
        self.speak("Команда не распознана. Скажите помощь для списка команд.")
    
    def command_help(self):
        help_text = (
            "Доступные команды:\n"
            "создать - создать нового случайного пользователя\n"
            "имя - узнать имя текущего пользователя\n"
            "страна - узнать страну текущего пользователя\n"
            "анкета - сформировать полную анкету\n"
            "сохранить - сохранить фотографию пользователя\n"
            "помощь - показать этот список\n"
            "выход - завершить работу"
        )
        print(help_text)
        self.speak("Список команд выведен на экран")
    
    def command_exit(self):
        self.speak("До свидания!")
        sys.exit(0)
    
    def run(self):
        self.speak("Здравствуйте! Я ваш голосовой ассистент для Random User API")
        self.speak("Скажите создать для получения случайного пользователя")
        
        while True:
            text = self.listen()
            self.process_command(text)

if __name__ == "__main__":
    try:
        assistant = VoiceAssistant()
        assistant.run()
    except KeyboardInterrupt:
        print("\nПрограмма завершена")
        sys.exit(0)
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        sys.exit(1)