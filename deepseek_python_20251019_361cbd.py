import speech_recognition as sr
import pyttsx3
import webbrowser
from datetime import datetime
import os
import subprocess
import time
import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import sys
import psutil
import configparser

class VoiceAssistant:
    def __init__(self, root=None):
        self.root = root
        self.is_active = True
        self.is_listening = False
        self.tts_enabled = True
        self.commands_executed = 0
        self.start_time = time.time()
        self.need_activation = False
        
        # Конфигурация
        self.config_file = "config.cfg"
        self.load_config()
        
        # Команды и приложения
        self.setup_commands()
        
        # Цветовая схема
        self.colors = {
            'bg_dark': '#1a1a1a', 'bg_medium': '#2d2d2d', 'bg_light': '#404040',
            'accent': '#ff4444', 'accent_hover': '#cc3333', 'success': '#44ff44',
            'warning': '#ffaa44', 'error': '#ff4444', 'text_primary': '#ffffff'
        }
        
        if self.root:
            self.setup_gui()
        
        self.setup_tts()
        self.setup_stt()
        self.start_listening()
        
        self.speak("Декстер версия 2.0 готов к работе!")
        self.log_message("Система запущена", "Система")
    
    def setup_commands(self):
        """Настройка команд и приложений"""
        self.steam_games = {
            'кс': 730, 'раст': 252490, 'доту': 570, 'гаррис': 4000,
            'апекс': 1172470, 'пабг': 578080, 'роблокс': None,
            'майнкрафт': None, 'терария': 105600, 'андертейл': 391540,
            'фар край 4': 298110, 'фростпанк': 323190, 'пайдей 2': 218620,
            'рафт': 648800, 'миндастри': 555160, 'скайрим': 489830,
            'фоллаут': 377160, 'витчер': 292030, 'амонг ас': 945360
        }
        
        self.process_names = {
            'браузер': ['chrome', 'firefox', 'msedge', 'opera'],
            'стим': ['steam'], 'дискорд': ['discord'], 'телеграм': ['telegram'],
            'спотифай': ['spotify'], 'обс': ['obs', 'obs64'], 'юнити': ['unity'],
            'кс': ['cs2', 'csgo'], 'раст': ['rust'], 'доту': ['dota2'],
            'гаррис': ['gmod'], 'апекс': ['r5apex'], 'пабг': ['pubg']
        }
    
    def load_config(self):
        """Загрузка конфигурации"""
        self.config = configparser.ConfigParser()
        if os.path.exists(self.config_file):
            self.config.read(self.config_file, encoding='utf-8')
            if 'Settings' in self.config:
                self.tts_enabled = self.config['Settings'].getboolean('tts_enabled', True)
                self.need_activation = self.config['Settings'].getboolean('activation_required', False)
        else:
            self.config['Settings'] = {
                'tts_enabled': 'True', 'activation_required': 'False'
            }
            self.save_config()
    
    def save_config(self):
        """Сохранение конфигурации"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            self.config.write(f)
    
    def setup_tts(self):
        """Настройка синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 150)
            self.tts_engine.setProperty('volume', 1.0)
        except:
            self.log_message("Ошибка TTS", "Ошибка")
    
    def setup_stt(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        except:
            self.log_message("Ошибка STT", "Ошибка")
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("Декстер v2.0")
        self.root.geometry("800x600")
        self.root.configure(bg=self.colors['bg_dark'])
        
        # Основные элементы
        main_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовок
        title = tk.Label(main_frame, text="🎤 Декстер v2.0", 
                        font=('Arial', 20, 'bold'),
                        fg=self.colors['accent'], bg=self.colors['bg_dark'])
        title.pack(pady=10)
        
        # Статус
        self.status_label = tk.Label(main_frame, text="✅ АКТИВЕН", 
                                   font=('Arial', 12, 'bold'),
                                   fg=self.colors['success'], bg=self.colors['bg_dark'])
        self.status_label.pack()
        
        # Лог
        log_label = tk.Label(main_frame, text="Журнал:", 
                           fg=self.colors['text_primary'], bg=self.colors['bg_dark'])
        log_label.pack(anchor=tk.W, pady=(20,5))
        
        self.log_text = scrolledtext.ScrolledText(main_frame, height=15,
                                                 bg=self.colors['bg_medium'],
                                                 fg=self.colors['text_primary'])
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Панель управления
        control_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="Активировать", 
                 command=self.activate, bg=self.colors['success']).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="Пауза", 
                 command=self.deactivate, bg=self.colors['warning']).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="Выход", 
                 command=self.safe_exit, bg=self.colors['error']).pack(side=tk.RIGHT, padx=5)
        
        # Информация
        info_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        info_frame.pack(fill=tk.X)
        
        self.counter_label = tk.Label(info_frame, text="Команд: 0", 
                                     fg=self.colors['text_primary'], bg=self.colors['bg_dark'])
        self.counter_label.pack(side=tk.LEFT)
    
    def log_message(self, message, category="Инфо"):
        """Логирование сообщений"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] {message}"
        
        print(formatted)
        if hasattr(self, 'log_text'):
            self.log_text.insert(tk.END, formatted + "\n")
            self.log_text.see(tk.END)
    
    def speak(self, text):
        """Озвучивание текста"""
        if not self.tts_enabled:
            return
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except:
            pass
    
    def listen(self):
        """Прослушивание команд"""
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=5)
            return self.recognizer.recognize_google(audio, language="ru-RU").lower()
        except:
            return None
    
    def start_listening(self):
        """Запуск прослушивания"""
        self.is_listening = True
        def listen_loop():
            while self.is_listening:
                command = self.listen()
                if command:
                    self.process_command(command)
                time.sleep(0.1)
        
        threading.Thread(target=listen_loop, daemon=True).start()
    
    def process_command(self, command):
        """Обработка команды"""
        if not command:
            return
        
        # Команды управления
        if any(phrase in command for phrase in ["декстер хватит", "декстер стоп"]):
            self.deactivate()
            return
        if any(phrase in command for phrase in ["декстер привет", "декстер слушай"]):
            self.activate()
            return
        
        if not self.is_active:
            return
        
        response = self.execute_command(command)
        if response:
            self.speak(response)
        
        self.commands_executed += 1
        if hasattr(self, 'counter_label'):
            self.counter_label.config(text=f"Команд: {self.commands_executed}")
    
    def execute_command(self, command):
        """Выполнение команды"""
        cmd = command.lower()
        
        # Базовые команды
        if any(word in cmd for word in ["браузер", "интернет"]):
            webbrowser.open("https://google.com")
            return "Открываю браузер"
        
        elif "ютуб" in cmd:
            webbrowser.open("https://youtube.com")
            return "Открываю YouTube"
        
        elif "время" in cmd:
            time_str = datetime.now().strftime("%H:%M")
            return f"Сейчас {time_str}"
        
        elif "дата" in cmd:
            date_str = datetime.now().strftime("%d.%m.%Y")
            return f"Сегодня {date_str}"
        
        # Поиск
        elif "найди" in cmd:
            query = cmd.replace("найди", "").strip()
            if query:
                webbrowser.open(f"https://google.com/search?q={query}")
                return f"Ищу {query}"
        
        # Приложения
        elif any(word in cmd for word in ["дискорд", "discord"]):
            self.open_app("discord")
            return "Запускаю Discord"
        
        elif any(word in cmd for word in ["телеграм", "telegram"]):
            self.open_app("telegram")
            return "Запускаю Telegram"
        
        elif any(word in cmd for word in ["спотифай", "spotify"]):
            self.open_app("spotify")
            return "Запускаю Spotify"
        
        elif any(word in cmd for word in ["стим", "steam"]):
            self.open_app("steam")
            return "Запускаю Steam"
        
        # Игры
        for game_name, game_id in self.steam_games.items():
            if game_name in cmd:
                return self.launch_game(game_name, game_id)
        
        # Закрытие
        elif "закрой" in cmd:
            for app_name, processes in self.process_names.items():
                if app_name in cmd:
                    self.close_app(processes)
                    return f"Закрываю {app_name}"
        
        # Сворачивание окон
        elif "сверни" in cmd:
            self.minimize_windows()
            return "Сворачиваю окна"
        
        # Выключение
        elif any(word in cmd for word in ["выход", "выключись"]):
            self.safe_exit()
            return "До свидания!"
        
        return "Не понял команду"
    
    def open_app(self, app_name):
        """Открытие приложения"""
        try:
            subprocess.Popen(app_name, shell=True)
        except:
            self.log_message(f"Не удалось открыть {app_name}", "Ошибка")
    
    def launch_game(self, game_name, game_id):
        """Запуск игры"""
        if game_id:
            webbrowser.open(f"steam://rungameid/{game_id}")
        else:
            # Для игр не из Steam
            if game_name == "майнкрафт":
                subprocess.Popen("minecraft:", shell=True)
            elif game_name == "роблокс":
                webbrowser.open("https://roblox.com")
        
        return f"Запускаю {game_name}"
    
    def close_app(self, processes):
        """Закрытие приложения"""
        for proc in psutil.process_iter(['name']):
            try:
                if any(target in proc.info['name'].lower() for target in processes):
                    proc.terminate()
            except:
                continue
    
    def minimize_windows(self):
        """Сворачивание окон"""
        try:
            import pyautogui
            pyautogui.hotkey('win', 'd')
        except:
            pass
    
    def activate(self):
        """Активация"""
        self.is_active = True
        self.status_label.config(text="✅ АКТИВЕН", fg=self.colors['success'])
        self.speak("Активирован")
    
    def deactivate(self):
        """Деактивация"""
        self.is_active = False
        self.status_label.config(text="🔴 НЕАКТИВЕН", fg=self.colors['error'])
        self.speak("Деактивирован")
    
    def safe_exit(self):
        """Безопасный выход"""
        self.speak("До свидания!")
        self.is_listening = False
        self.save_config()
        if self.root:
            self.root.quit()
        else:
            sys.exit(0)

def main():
    """Главная функция"""
    root = tk.Tk()
    assistant = VoiceAssistant(root)
    root.protocol("WM_DELETE_WINDOW", assistant.safe_exit)
    root.mainloop()

if __name__ == "__main__":
    main()