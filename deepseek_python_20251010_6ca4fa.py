import speech_recognition as sr
import pyttsx3
import webbrowser
import re
from datetime import datetime
import os
import subprocess
import random
import time
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import sys
import psutil
import json
import configparser

class VoiceAssistant:
    def __init__(self, root=None):
        self.root = root
        self.is_active = True
        self.is_listening = False
        self.log_text = None
        self.tts_enabled = True
        self.commands_history = []
        self.current_volume = 1.0
        self.current_rate = 150
        self.commands_executed = 0
        self.start_time = time.time()
        self.need_activation = False
        
        # Загрузка конфигурации
        self.config_file = "config.cfg"
        self.load_config()
        
        # Улучшенный словарь игр с новыми играми
        self.steam_games = {
            'кс': 730, 'cs': 730, 'контр страйк': 730, 'counter strike': 730,
            'раст': 252490, 'rust': 252490,
            'доту': 570, 'dota': 570, 'dota 2': 570,
            'гаррис': 4000, 'gmod': 4000, 'garrys mod': 4000,
            'апекс': 1172470, 'apex': 1172470, 'apex legends': 1172470,
            'пабг': 578080, 'pubg': 578080,
            'гта': 271590, 'gta': 271590, 'gta 5': 271590,
            'скайрим': 489830, 'skyrim': 489830,
            'фоллаут': 377160, 'fallout': 377160, 'fallout 4': 377160,
            'витчер': 292030, 'witcher': 292030, 'witcher 3': 292030,
            'майнкрафт': None, 'minecraft': None,
            'слайм ранчер': 433340, 'slime rancher': 433340,
            'терария': 105600, 'terraria': 105600,
            'андертейл': 391540, 'undertale': 391540,
            'фар край 4': 298110, 'far cry 4': 298110,
            'фростпанк': 323190, 'frostpunk': 323190,
            'бакшот рулет': 1782210, 'buckshot roulette': 1782210,
            'пайдей 2': 218620, 'payday 2': 218620,
            'рафт': 648800, 'raft': 648800,
            'миндастри': 555160, 'mindustry': 555160,
            
            # Новые игры из изображения
            'блэк меса': 362890, 'black mesa': 362890,
            'бордерлендс 2': 49520, 'borderlands 2': 49520,
            'бридж конструктор портал': 684410, 'bridge constructor portal': 684410,
            'дэйзи': 221100, 'dayz': 221100,
            'девил май край 5': 601150, 'devil may cry 5': 601150,
            'дум этэрнал': 782330, 'doom eternal': 782330,
            'дайинг лайт': 239140, 'dying light': 239140,
            'евро трак симулятор 2': 227300, 'euro truck simulator 2': 227300,
            'фар край 3': 220240, 'far cry 3': 220240,
            'зе форрест': 242760, 'the forest': 242760,
            'форза хорайзон 4': 1293830, 'forza horizon 4': 1293830,
            'гранни': None, 'granny': None,
            'хеллдайверс': 553850, 'helldivers': 553850,
            'хотлайн майами': 219150, 'hotline miami': 219150,
            'хотлайн майами 2': 274170, 'hotline miami 2': 274170,
            'хьюман фол флэт': 477160, 'human fall flat': 477160,
            'лосслесс скейлинг': 993090, 'lossless scaling': 993090,
            'метро 2033': 286690, 'metro 2033': 286690,
            'зе крю 2': 646910, 'the crew 2': 646910,
        }
        
        # Словарь процессов
        self.process_names = {
            'браузер': ['chrome', 'firefox', 'msedge', 'opera'],
            'стим': ['steam'],
            'дискорд': ['discord'],
            'телеграм': ['telegram'],
            'спотифай': ['spotify'],
            'обс': ['obs', 'obs64'],
            'кс': ['cs2', 'csgo'],
            'раст': ['rust'],
            'доту': ['dota2'],
        }
        
        # Цветовая схема
        self.colors = {
            'bg_dark': '#0f0f23',
            'bg_medium': '#1a1a2e',
            'bg_light': '#252545',
            'accent': '#00d4ff',
            'success': '#00ff88',
            'warning': '#ffaa00',
            'error': '#ff4444',
            'text_primary': '#ffffff',
            'text_secondary': '#b0b0b0'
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
        if os.path.exists(self.config_file):
            self.config.read(self.config_file, encoding='utf-8')
        else:
            self.config['Settings'] = {
                'tts_enabled': 'True',
                'volume': '1.0',
                'rate': '150'
            }
            self.save_config()
    
    def save_config(self):
        """Сохранение конфигурации"""
        with open(self.config_file, 'w', encoding='utf-8') as configfile:
            self.config.write(configfile)
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("Декстер v2.0")
        self.root.geometry("1000x700")
        self.root.configure(bg=self.colors['bg_dark'])
        
        # Основные фреймы
        main_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Заголовок
        header_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        header_frame.pack(fill=tk.X, pady=5)
        
        title_label = tk.Label(header_frame, text="🎤 Декстер v2.0", 
                              font=('Arial', 20, 'bold'),
                              fg=self.colors['accent'], bg=self.colors['bg_dark'])
        title_label.pack()
        
        # Статус
        status_frame = tk.Frame(main_frame, bg=self.colors['bg_medium'])
        status_frame.pack(fill=tk.X, pady=5)
        
        self.status_label = tk.Label(status_frame, text="✅ СИСТЕМА АКТИВНА", 
                                    font=('Arial', 12, 'bold'),
                                    fg=self.colors['success'], bg=self.colors['bg_medium'])
        self.status_label.pack(pady=5)
        
        # Быстрые команды
        commands_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        commands_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(commands_frame, text="Быстрые команды:", 
                font=('Arial', 10, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        buttons_frame = tk.Frame(commands_frame, bg=self.colors['bg_dark'])
        buttons_frame.pack(fill=tk.X, pady=5)
        
        commands = [
            ("🌐 Браузер", "браузер"),
            ("📺 YouTube", "ютуб"),
            ("🎮 CS2", "кс"),
            ("🎮 Rust", "раст"),
            ("⏰ Время", "время"),
            ("📅 Дата", "дата"),
            ("🎵 Музыка", "музыка"),
            ("❌ Выход", "выход")
        ]
        
        for text, cmd in commands:
            btn = tk.Button(buttons_frame, text=text,
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                          font=('Arial', 8), relief='flat', padx=8, pady=4)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Лог
        log_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        tk.Label(log_frame, text="Журнал:", 
                font=('Arial', 10, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        self.log_text = scrolledtext.ScrolledText(log_frame,
                                                 bg=self.colors['bg_light'],
                                                 fg=self.colors['text_primary'],
                                                 font=('Consolas', 8),
                                                 wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.config(state=tk.DISABLED)
        
        # Панель управления
        control_frame = tk.Frame(main_frame, bg=self.colors['bg_medium'])
        control_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(control_frame, text="✅ Активировать", 
                 command=self.activate,
                 bg=self.colors['success'], fg='white',
                 font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="⏸️ Пауза", 
                 command=self.deactivate,
                 bg=self.colors['warning'], fg='white',
                 font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="⚙️ Настройки", 
                 command=self.show_settings,
                 bg=self.colors['accent'], fg='black',
                 font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="❌ Выход", 
                 command=self.safe_exit,
                 bg=self.colors['error'], fg='white',
                 font=('Arial', 9)).pack(side=tk.RIGHT, padx=5)
        
        # Статистика
        stats_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.stats_label = tk.Label(stats_frame, text="Команд: 0 | Время: 00:00:00", 
                                   font=('Arial', 8),
                                   fg=self.colors['text_secondary'], bg=self.colors['bg_dark'])
        self.stats_label.pack()
    
    def setup_tts(self):
        """Настройка синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', self.current_rate)
            self.tts_engine.setProperty('volume', self.current_volume)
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
    
    def log_message(self, message, category="Инфо"):
        """Логирование сообщений"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] {message}"
        
        print(formatted)
        
        if self.log_text:
            try:
                self.log_text.config(state=tk.NORMAL)
                self.log_text.insert(tk.END, formatted + "\n")
                self.log_text.see(tk.END)
                self.log_text.config(state=tk.DISABLED)
            except:
                pass
    
    def speak(self, text):
        """Озвучивание текста"""
        if not self.tts_enabled:
            return
            
        try:
            self.log_message(f"Озвучка: {text}")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.log_message(f"Ошибка озвучки: {e}")
    
    def listen(self):
        """Прослушивание команд"""
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
            text = self.recognizer.recognize_google(audio, language="ru-RU").lower()
            self.log_message(f"Распознано: {text}")
            return text
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except Exception as e:
            self.log_message(f"Ошибка прослушивания: {e}")
            return None
    
    def process_direct_command(self, command):
        """Обработка команды из кнопки"""
        self.process_command(command)
    
    def process_command(self, command):
        """Обработка голосовой команды"""
        if not command:
            return
            
        self.commands_executed += 1
        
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
    
    def execute_command(self, command):
        """Выполнение команды"""
        command_lower = command.lower()
        
        # Браузер
        if any(word in command_lower for word in ["браузер", "интернет"]):
            webbrowser.open("https://google.com")
            return "Открываю браузер"
        
        # YouTube
        elif any(word in command_lower for word in ["ютуб", "youtube"]):
            webbrowser.open("https://youtube.com")
            return "Открываю YouTube"
        
        # Время с улучшенной озвучкой
        elif any(word in command_lower for word in ["время", "час"]):
            return self.get_spoken_time()
        
        # Дата с улучшенной озвучкой
        elif any(word in command_lower for word in ["дата", "число"]):
            return self.get_spoken_date()
        
        # Музыка
        elif any(word in command_lower for word in ["музыка", "музыку"]):
            webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            return "Включаю музыку"
        
        # Поиск
        elif any(word in command_lower for word in ["найди", "поиск"]):
            query = command_lower.replace("найди", "").replace("поиск", "").strip()
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"Ищу {query}"
            return "Что искать?"
        
        # Запуск игр
        elif any(word in command_lower for word in ["кс", "cs", "counter strike"]):
            return self.launch_steam_game("Counter-Strike 2", 730)
        
        elif any(word in command_lower for word in ["раст", "rust"]):
            return self.launch_steam_game("Rust", 252490)
        
        elif any(word in command_lower for word in ["доту", "dota"]):
            return self.launch_steam_game("Dota 2", 570)
        
        elif any(word in command_lower for word in ["блэк меса", "black mesa"]):
            return self.launch_steam_game("Black Mesa", 362890)
        
        elif any(word in command_lower for word in ["бордерлендс", "borderlands"]):
            return self.launch_steam_game("Borderlands 2", 49520)
        
        elif any(word in command_lower for word in ["дум", "doom"]):
            return self.launch_steam_game("DOOM Eternal", 782330)
        
        # Выключение
        elif any(word in command_lower for word in ["выход", "выключись"]):
            self.safe_exit()
            return "До свидания!"
        
        return "Не понял команду"
    
    def get_spoken_time(self):
        """Улучшенная озвучка времени"""
        now = datetime.now()
        hours = now.hour
        minutes = now.minute
        
        # Правильные склонения
        if hours == 1 or hours == 21:
            hour_word = "час"
        elif 2 <= hours <= 4 or 22 <= hours <= 23:
            hour_word = "часа"
        else:
            hour_word = "часов"
        
        if minutes == 1 or minutes == 21 or minutes == 31 or minutes == 41 or minutes == 51:
            minute_word = "минута"
        elif (2 <= minutes <= 4 or 22 <= minutes <= 24 or 32 <= minutes <= 34 or 
              42 <= minutes <= 44 or 52 <= minutes <= 54):
            minute_word = "минуты"
        else:
            minute_word = "минут"
        
        if minutes == 0:
            return f"Сейчас ровно {hours} {hour_word}"
        else:
            return f"Сейчас {hours} {hour_word} {minutes} {minute_word}"
    
    def get_spoken_date(self):
        """Улучшенная озвучка даты"""
        now = datetime.now()
        day = now.day
        month = now.month
        year = now.year
        
        months = {
            1: "января", 2: "февраля", 3: "марта", 4: "апреля",
            5: "мая", 6: "июня", 7: "июля", 8: "августа",
            9: "сентября", 10: "октября", 11: "ноября", 12: "декабря"
        }
        
        if day == 1 or day == 21 or day == 31:
            day_suffix = "ое"
        elif day == 2 or day == 22:
            day_suffix = "ое"
        else:
            day_suffix = "ое"
        
        month_name = months.get(month, "")
        
        return f"Сегодня {day}-{day_suffix} {month_name} {year} года"
    
    def launch_steam_game(self, game_name, app_id):
        """Запуск игры через Steam"""
        try:
            if app_id is None:
                if "minecraft" in game_name.lower():
                    webbrowser.open("https://www.minecraft.net")
                    return "Открываю Minecraft"
                else:
                    webbrowser.open("https://store.steampowered.com")
                    return f"{game_name} не установлена"
            else:
                steam_url = f"steam://rungameid/{app_id}"
                webbrowser.open(steam_url)
                return f"Запускаю {game_name}"
        except Exception as e:
            return f"Ошибка запуска {game_name}"
    
    def activate(self):
        """Активация помощника"""
        self.is_active = True
        self.status_label.config(text="✅ СИСТЕМА АКТИВНА", fg=self.colors['success'])
        self.speak("Декстер на связи!")
    
    def deactivate(self):
        """Деактивация помощника"""
        self.is_active = False
        self.status_label.config(text="🔴 СИСТЕМА НЕАКТИВНА", fg=self.colors['error'])
        self.speak("Перехожу в режим ожидания")
    
    def update_gui_status(self):
        """Обновление статуса GUI"""
        uptime = int(time.time() - self.start_time)
        hours = uptime // 3600
        minutes = (uptime % 3600) // 60
        seconds = uptime % 60
        
        self.stats_label.config(text=f"Команд: {self.commands_executed} | Время: {hours:02d}:{minutes:02d}:{seconds:02d}")
        
        if self.root:
            self.root.after(1000, self.update_gui_status)
    
    def start_listening(self):
        """Запуск прослушивания"""
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                try:
                    command = self.listen()
                    if command:
                        if self.root:
                            self.root.after(0, lambda: self.process_command(command))
                    time.sleep(0.1)
                except Exception as e:
                    time.sleep(1)
        
        thread = threading.Thread(target=listen_loop, daemon=True)
        thread.start()
    
    def safe_exit(self):
        """Безопасный выход"""
        self.is_listening = False
        self.speak("До свидания!")
        self.save_config()
        if self.root:
            self.root.quit()
        else:
            sys.exit(0)
    
    def show_settings(self):
        """Показать настройки"""
        settings = tk.Toplevel(self.root)
        settings.title("Настройки")
        settings.geometry("400x300")
        settings.configure(bg=self.colors['bg_dark'])
        
        tk.Label(settings, text="Настройки Декстера", 
                font=('Arial', 14, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack(pady=10)
        
        # Настройка озвучки
        tts_var = tk.BooleanVar(value=self.tts_enabled)
        tts_check = tk.Checkbutton(settings, text="Включить озвучку", 
                                  variable=tts_var,
                                  command=lambda: self.toggle_tts(tts_var.get()),
                                  font=('Arial', 10),
                                  fg=self.colors['text_primary'], 
                                  bg=self.colors['bg_dark'])
        tts_check.pack(pady=5)
        
        # Громкость
        volume_frame = tk.Frame(settings, bg=self.colors['bg_dark'])
        volume_frame.pack(fill=tk.X, pady=10, padx=20)
        
        tk.Label(volume_frame, text="Громкость:", 
                font=('Arial', 10),
                fg=self.colors['text_primary'], 
                bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        volume_scale = tk.Scale(volume_frame, from_=0.0, to=1.0, resolution=0.1,
                               orient=tk.HORIZONTAL, 
                               command=self.change_volume,
                               bg=self.colors['bg_medium'], 
                               fg=self.colors['text_primary'])
        volume_scale.set(self.current_volume)
        volume_scale.pack(fill=tk.X)
        
        # Кнопка закрытия
        tk.Button(settings, text="Закрыть", 
                 command=settings.destroy,
                 bg=self.colors['accent'], fg='black',
                 font=('Arial', 10)).pack(pady=20)
    
    def toggle_tts(self, enabled):
        """Включение/выключение озвучки"""
        self.tts_enabled = enabled
        self.config['Settings']['tts_enabled'] = str(enabled)
        self.save_config()
    
    def change_volume(self, value):
        """Изменение громкости"""
        self.current_volume = float(value)
        self.tts_engine.setProperty('volume', self.current_volume)
        self.config['Settings']['volume'] = str(self.current_volume)
        self.save_config()

def main():
    """Главная функция"""
    try:
        root = tk.Tk()
        app = VoiceAssistant(root)
        app.update_gui_status()
        root.mainloop()
    except Exception as e:
        print(f"Ошибка: {e}")
        input("Нажмите Enter...")

if __name__ == "__main__":
    main()