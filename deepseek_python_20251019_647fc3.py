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
        
        # Базовая конфигурация
        self.config_file = "config.cfg"
        self.load_config()
        
        # Основные команды
        self.steam_games = {
            'кс': 730, 'раст': 252490, 'доту': 570, 'гаррис': 4000,
            'апекс': 1172470, 'пабг': 578080, 'майнкрафт': None
        }
        
        # Цветовая схема
        self.colors = {
            'bg_dark': '#1a1a1a', 'bg_medium': '#2d2d2d', 'bg_light': '#404040',
            'accent': '#ff4444', 'success': '#44ff44', 'warning': '#ffaa44',
            'error': '#ff4444', 'text_primary': '#ffffff', 'text_secondary': '#cccccc',
            'button_bg': '#333333', 'button_hover': '#444444'
        }
        
        if self.root:
            self.setup_gui()
        
        self.setup_tts()
        self.setup_stt()
        self.start_listening()
        
        self.speak("Декстер версия 2.0 готов к работе!")
        self.log_message("Система запущена", "Система")
    
    def load_config(self):
        """Загрузка конфигурации"""
        self.config = configparser.ConfigParser()
        try:
            if os.path.exists(self.config_file):
                self.config.read(self.config_file)
        except:
            pass
    
    def save_config(self):
        """Сохранение конфигурации"""
        try:
            with open(self.config_file, 'w') as f:
                self.config.write(f)
        except:
            pass
    
    def setup_tts(self):
        """Настройка синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
        except Exception as e:
            print(f"Ошибка TTS: {e}")
    
    def setup_stt(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
        except Exception as e:
            print(f"Ошибка STT: {e}")
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("Декстер v2.0")
        self.root.geometry("1000x700")
        self.root.configure(bg=self.colors['bg_dark'])
        
        # Главный контейнер
        main_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок
        title_label = tk.Label(main_frame, text="🎤 Декстер v2.0", 
                              font=('Arial', 20, 'bold'),
                              fg=self.colors['accent'], bg=self.colors['bg_dark'])
        title_label.pack(pady=10)
        
        # Статус
        status_frame = tk.Frame(main_frame, bg=self.colors['bg_medium'], padx=15, pady=10)
        status_frame.pack(fill=tk.X, pady=10)
        
        self.status_indicator = tk.Label(status_frame, text="●", font=('Arial', 16),
                                        fg=self.colors['success'], bg=self.colors['bg_medium'])
        self.status_indicator.pack(side=tk.LEFT, padx=10)
        
        self.status_label = tk.Label(status_frame, text="СИСТЕМА АКТИВНА", 
                                    font=('Arial', 12, 'bold'),
                                    fg=self.colors['text_primary'], bg=self.colors['bg_medium'])
        self.status_label.pack(side=tk.LEFT)
        
        # Быстрые команды
        commands_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        commands_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(commands_frame, text="🚀 Быстрые команды", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        # Первый ряд кнопок
        buttons_frame1 = tk.Frame(commands_frame, bg=self.colors['bg_dark'])
        buttons_frame1.pack(fill=tk.X, pady=5)
        
        commands1 = [
            ("🌐 Браузер", "браузер"), ("📺 YouTube", "ютуб"), ("🎮 CS2", "кс"),
            ("🎮 Rust", "раст"), ("⏰ Время", "время"), ("📅 Дата", "дата")
        ]
        
        for text, cmd in commands1:
            btn = tk.Button(buttons_frame1, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                          font=('Arial', 9), padx=10, pady=5)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Второй ряд кнопок
        buttons_frame2 = tk.Frame(commands_frame, bg=self.colors['bg_dark'])
        buttons_frame2.pack(fill=tk.X, pady=5)
        
        commands2 = [
            ("💬 Discord", "дискорд"), ("📱 Telegram", "телеграм"), ("🎵 Spotify", "спотифай"),
            ("🎮 Steam", "стим"), ("❌ Выход", "выход")
        ]
        
        for text, cmd in commands2:
            btn = tk.Button(buttons_frame2, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                          font=('Arial', 9), padx=10, pady=5)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Лог
        log_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        tk.Label(log_frame, text="📋 Журнал активности", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                 bg=self.colors['bg_light'],
                                                 fg=self.colors['text_primary'],
                                                 font=('Consolas', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Панель управления
        control_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="✅ Активировать", 
                 command=self.activate, bg=self.colors['success']).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="⏸️ Пауза", 
                 command=self.deactivate, bg=self.colors['warning']).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="❌ Выход", 
                 command=self.safe_exit, bg=self.colors['error']).pack(side=tk.RIGHT, padx=5)
        
        # Информация
        info_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        info_frame.pack(fill=tk.X)
        
        self.commands_count = tk.Label(info_frame, text="Команд: 0", 
                                      fg=self.colors['text_secondary'], bg=self.colors['bg_dark'])
        self.commands_count.pack(side=tk.LEFT)
        
        self.uptime_label = tk.Label(info_frame, text="Время: 00:00:00", 
                                    fg=self.colors['text_secondary'], bg=self.colors['bg_dark'])
        self.uptime_label.pack(side=tk.LEFT, padx=20)
        
        self.update_gui_status()
    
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
                try:
                    command = self.listen()
                    if command:
                        self.process_command(command)
                    time.sleep(0.1)
                except Exception as e:
                    print(f"Ошибка в цикле прослушивания: {e}")
                    time.sleep(1)
        
        thread = threading.Thread(target=listen_loop, daemon=True)
        thread.start()
        self.log_message("Прослушивание запущено", "Система")
    
    def process_direct_command(self, command):
        """Обработка прямой команды"""
        self.log_message(f"Прямая команда: {command}", "Система")
        self.process_command(command)
    
    def process_command(self, command):
        """Обработка команды"""
        if not command:
            return
        
        self.commands_executed += 1
        
        # Команды управления
        if any(phrase in command for phrase in ["декстер стоп", "декстер хватит"]):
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
    
    def execute_command(self, command):
        """Выполнение команды"""
        cmd = command.lower()
        
        # Базовые команды
        if "браузер" in cmd:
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
        
        # Приложения
        elif "дискорд" in cmd:
            try:
                subprocess.Popen("discord", shell=True)
                return "Запускаю Discord"
            except:
                return "Не удалось запустить Discord"
        
        elif "телеграм" in cmd:
            try:
                subprocess.Popen("telegram", shell=True)
                return "Запускаю Telegram"
            except:
                return "Не удалось запустить Telegram"
        
        elif "спотифай" in cmd:
            try:
                subprocess.Popen("spotify", shell=True)
                return "Запускаю Spotify"
            except:
                return "Не удалось запустить Spotify"
        
        elif "стим" in cmd:
            try:
                subprocess.Popen("steam", shell=True)
                return "Запускаю Steam"
            except:
                return "Не удалось запустить Steam"
        
        # Игры
        for game_name, game_id in self.steam_games.items():
            if game_name in cmd:
                return self.launch_game(game_name, game_id)
        
        # Выключение
        elif "выход" in cmd:
            self.safe_exit()
            return "До свидания!"
        
        return "Не понял команду"
    
    def launch_game(self, game_name, game_id):
        """Запуск игры"""
        if game_id:
            webbrowser.open(f"steam://rungameid/{game_id}")
        else:
            if game_name == "майнкрафт":
                webbrowser.open("https://minecraft.net")
        
        return f"Запускаю {game_name}"
    
    def activate(self):
        """Активация"""
        self.is_active = True
        self.status_indicator.config(fg=self.colors['success'])
        self.status_label.config(text="СИСТЕМА АКТИВНА")
        self.speak("Активирован!")
    
    def deactivate(self):
        """Деактивация"""
        self.is_active = False
        self.status_indicator.config(fg=self.colors['error'])
        self.status_label.config(text="СИСТЕМА НЕАКТИВНА")
        self.speak("Деактивирован!")
    
    def update_gui_status(self):
        """Обновление статуса GUI"""
        self.commands_count.config(text=f"Команд: {self.commands_executed}")
        
        uptime = int(time.time() - self.start_time)
        hours = uptime // 3600
        minutes = (uptime % 3600) // 60
        seconds = uptime % 60
        self.uptime_label.config(text=f"Время: {hours:02d}:{minutes:02d}:{seconds:02d}")
        
        self.root.after(1000, self.update_gui_status)
    
    def safe_exit(self):
        """Безопасный выход"""
        self.speak("До свидания!")
        self.is_listening = False
        self.save_config()
        self.root.quit()

def main():
    """Главная функция"""
    try:
        root = tk.Tk()
        app = VoiceAssistant(root)
        root.protocol("WM_DELETE_WINDOW", app.safe_exit)
        root.mainloop()
    except Exception as e:
        print(f"Ошибка: {e}")
        input("Нажмите Enter...")

if __name__ == "__main__":
    main()