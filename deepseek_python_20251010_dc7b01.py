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
        
        # Кэш для оптимизации
        self.command_cache = {}
        self.last_command_time = 0
        self.command_cooldown = 0.5
        
        # Загрузка конфигурации
        self.config_file = "config.cfg"
        self.load_config()
        
        # ОПТИМИЗИРОВАННЫЙ словарь игр и их AppID в Steam
        self.steam_games = {
            # Существующие игры
            'кс': 730, 'cs': 730, 'контр страйк': 730, 'counter strike': 730,
            'раст': 252490, 'rust': 252490,
            'доту': 570, 'dota': 570, 'dota 2': 570,
            'гаррис': 4000, 'gmod': 4000, 'garrys mod': 4000,
            'апекс': 1172470, 'apex': 1172470, 'apex legends': 1172470,
            'пабг': 578080, 'pubg': 578080, 'playerunknowns battlegrounds': 578080,
            'гта': 271590, 'gta': 271590, 'gta 5': 271590, 'grand theft auto': 271590,
            'скайрим': 489830, 'skyrim': 489830,
            'фоллаут': 377160, 'fallout': 377160, 'fallout 4': 377160,
            'витчер': 292030, 'witcher': 292030, 'witcher 3': 292030,
            'майнкрафт': None, 'minecraft': None,
            'слайм ранчер': 433340, 'slime rancher': 433340,
            'муд ранер': 608800, 'mudrunner': 608800,
            'терария': 105600, 'terraria': 105600,
            'андертейл': 391540, 'undertale': 391540,
            'фар край 4': 298110, 'far cry 4': 298110,
            'фростпанк': 323190, 'frostpunk': 323190,
            'бакшот рулет': 1782210, 'buckshot roulette': 1782210,
            'обс студио': 1281930, 'obs studio': 1281930,
            'пайдей 2': 218620, 'payday 2': 218620,
            'рафт': 648800, 'raft': 648800,
            'волпепер енджин': 1621690, 'wallpaper engine': 1621690,
            'миндастри': 555160, 'mindustry': 555160,
            
            # НОВЫЕ ИГРЫ из изображения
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
            'гранни ремейк': None, 'granny remake': None,
            'хеллдайверс': 553850, 'helldivers': 553850,
            'хотлайн майами': 219150, 'hotline miami': 219150,
            'хотлайн майами 2': 274170, 'hotline miami 2': 274170,
            'хьюман фол флэт': 477160, 'human fall flat': 477160,
            'лайарс бар': None, 'liars bar': None,
            'лосслесс скейлинг': 993090, 'lossless scaling': 993090,
            'метро 2033': 286690, 'metro 2033': 286690,
            'зе крю 2': 646910, 'the crew 2': 646910,
        }
        
        # ОПТИМИЗИРОВАННЫЙ словарь процессов
        self.process_names = {
            'браузер': ['chrome', 'firefox', 'msedge', 'opera', 'browser', 'iexplore', 'safari', 'vivaldi', 'brave'],
            'browser': ['chrome', 'firefox', 'msedge', 'opera', 'browser', 'iexplore', 'safari', 'vivaldi', 'brave'],
            'стим': ['steam'], 'steam': ['steam'],
            'дискорд': ['discord'], 'discord': ['discord'],
            'телеграм': ['telegram'], 'telegram': ['telegram'],
            'спотифай': ['spotify'], 'spotify': ['spotify'],
            'обс': ['obs', 'obs64'], 'obs': ['obs', 'obs64'],
            'кс': ['cs2', 'csgo', 'counter-strike'], 'cs': ['cs2', 'csgo', 'counter-strike'],
            'раст': ['rust'], 'rust': ['rust'],
            'доту': ['dota2'], 'dota': ['dota2'],
            'гаррис': ['gmod'], 'gmod': ['gmod'],
            'апекс': ['r5apex'], 'apex': ['r5apex'],
            'пабг': ['pubg'], 'pubg': ['pubg'],
            'гта': ['gta5', 'gtav'], 'gta': ['gta5', 'gtav'],
            'роблокс': ['roblox'], 'roblox': ['roblox'],
            
            # НОВЫЕ ПРОЦЕССЫ
            'блэк меса': ['bms'], 'black mesa': ['bms'],
            'бордерлендс': ['borderlands2'], 'borderlands': ['borderlands2'],
            'бридж конструктор': ['bridgeconstructor'], 'bridge constructor': ['bridgeconstructor'],
            'дэйзи': ['dayz_x64'], 'dayz': ['dayz_x64'],
            'девил май край': ['devilmaycry5'], 'devil may cry': ['devilmaycry5'],
            'дум': ['doometernal'], 'doom': ['doometernal'],
            'дайинг лайт': ['dyinglight'], 'dying light': ['dyinglight'],
            'евро трак': ['eurotruck2'], 'euro truck': ['eurotruck2'],
            'зе форрест': ['theforest'], 'the forest': ['theforest'],
            'форза': ['forza'], 'forza': ['forza'],
            'гранни': ['granny'], 'granny': ['granny'],
            'хеллдайверс': ['helldivers'], 'helldivers': ['helldivers'],
            'хотлайн майами': ['hotlinemiami'], 'hotline miami': ['hotlinemiami'],
            'хьюман фол флэт': ['humanfallflat'], 'human fall flat': ['humanfallflat'],
            'метро': ['metro2033'], 'metro': ['metro2033'],
            'зе крю': ['thecrew2'], 'the crew': ['thecrew2'],
            
            'все игры': ['cs2', 'csgo', 'counter-strike', 'rust', 'dota2', 'gmod', 'r5apex', 'pubg', 'gta5', 'gtav', 'roblox', 
                        'slimerancher', 'terraria', 'undertale', 'farcry', 'frostpunk', 'buckshot', 'payday2', 
                        'raft', 'mindustry', 'skyrim', 'fallout', 'witcher', 'minecraft', 'javaw', 'bms', 'borderlands2',
                        'bridgeconstructor', 'dayz_x64', 'devilmaycry5', 'doometernal', 'dyinglight', 'eurotruck2',
                        'theforest', 'forza', 'granny', 'helldivers', 'hotlinemiami', 'humanfallflat', 'metro2033', 'thecrew2'],
            'all games': ['cs2', 'csgo', 'counter-strike', 'rust', 'dota2', 'gmod', 'r5apex', 'pubg', 'gta5', 'gtav', 'roblox', 
                         'slimerancher', 'terraria', 'undertale', 'farcry', 'frostpunk', 'buckshot', 'payday2', 
                         'raft', 'mindustry', 'skyrim', 'fallout', 'witcher', 'minecraft', 'javaw', 'bms', 'borderlands2',
                         'bridgeconstructor', 'dayz_x64', 'devilmaycry5', 'doometernal', 'dyinglight', 'eurotruck2',
                         'theforest', 'forza', 'granny', 'helldivers', 'hotlinemiami', 'humanfallflat', 'metro2033', 'thecrew2']
        }
        
        # Пути к приложениям
        self.app_paths = {
            'discord': [
                r"C:\Users\{}\AppData\Local\Discord\app-*\Discord.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Discord\Discord.exe",
                r"C:\Users\{}\AppData\Local\Discord\Update.exe --processStart Discord.exe".format(os.getenv('USERNAME')),
                "discord"
            ],
            'telegram': [
                r"C:\Users\{}\AppData\Roaming\Telegram Desktop\Telegram.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Telegram Desktop\Telegram.exe",
                "telegram"
            ],
            'spotify': [
                r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\WindowsApps\SpotifyAB.SpotifyMusic_*\Spotify.exe",
                r"%APPDATA%\Spotify\Spotify.exe",
                "spotify"
            ],
            'steam': [
                r"C:\Program Files (x86)\Steam\steam.exe",
                r"C:\Program Files\Steam\steam.exe",
                r"D:\Steam\steam.exe",
                "steam"
            ]
        }
        
        # Цветовая схема
        self.colors = {
            'bg_dark': '#0f0f23',
            'bg_medium': '#1a1a2e',
            'bg_light': '#252545',
            'accent': '#00d4ff',
            'accent_hover': '#00a8cc',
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
        
        # ЗАПУСКАЕМ ПРОСЛУШИВАНИЕ СРАЗУ
        self.start_listening()
        
        self.speak("Голосовой помощник Декстер версия 1.9 готов к работе! Говорите команды.")
        self.log_message("Система запущена и готова к работе", "Система")
    
    def load_config(self):
        """Загрузка конфигурации из файла"""
        self.config = configparser.ConfigParser()
        if os.path.exists(self.config_file):
            self.config.read(self.config_file, encoding='utf-8')
            if 'Settings' in self.config:
                self.tts_enabled = self.config['Settings'].getboolean('tts_enabled', True)
                self.current_volume = float(self.config['Settings'].get('volume', '1.0'))
                self.current_rate = int(self.config['Settings'].get('rate', '150'))
                self.need_activation = self.config['Settings'].getboolean('activation_required', False)
        else:
            self.config['Settings'] = {
                'tts_enabled': 'True',
                'volume': '1.0',
                'rate': '150',
                'activation_required': 'False',
                'microphone_index': '0'
            }
            self.save_config()
    
    def save_config(self):
        """Сохранение конфигурации в файл"""
        with open(self.config_file, 'w', encoding='utf-8') as configfile:
            self.config.write(configfile)
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("🎤 Декстер - Голосовой помощник v1.9")
        self.root.geometry("1200x900")
        self.root.configure(bg=self.colors['bg_dark'])
        self.root.resizable(True, True)
        
        # Главный контейнер
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок
        self.create_header(main_container)
        
        # Статус панель
        self.create_status_panel(main_container)
        
        # Быстрые команды
        self.create_quick_commands(main_container)
        
        # Лог сообщений
        self.create_log_section(main_container)
        
        # Панель управления
        self.create_control_panel(main_container)
        
        # Информационная панель
        self.create_info_panel(main_container)
        
        self.update_gui_status()
    
    def create_header(self, parent):
        """Создание заголовка"""
        header_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(header_frame, text="🎤 Декстер v1.9", 
                              font=('Arial', 24, 'bold'), 
                              fg=self.colors['accent'], bg=self.colors['bg_dark'])
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = tk.Label(header_frame, text="Голосовой помощник", 
                                 font=('Arial', 12), 
                                 fg=self.colors['text_secondary'], bg=self.colors['bg_dark'])
        subtitle_label.pack(side=tk.LEFT, padx=10)
        
        self.stats_label = tk.Label(header_frame, text="🔴 Ожидание", 
                                   font=('Arial', 10), 
                                   fg=self.colors['warning'], bg=self.colors['bg_dark'])
        self.stats_label.pack(side=tk.RIGHT)
    
    def create_status_panel(self, parent):
        """Создание панели статуса"""
        status_frame = tk.Frame(parent, bg=self.colors['bg_medium'], 
                               relief='flat', bd=1, padx=15, pady=10)
        status_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.status_indicator = tk.Label(status_frame, text="●", 
                                        font=('Arial', 20),
                                        fg=self.colors['success'], 
                                        bg=self.colors['bg_medium'])
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 10))
        
        status_text_frame = tk.Frame(status_frame, bg=self.colors['bg_medium'])
        status_text_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.status_label = tk.Label(status_text_frame, text="СИСТЕМА АКТИВНА", 
                                    font=('Arial', 12, 'bold'),
                                    fg=self.colors['text_primary'], 
                                    bg=self.colors['bg_medium'])
        self.status_label.pack(anchor=tk.W)
        
        self.status_subtitle = tk.Label(status_text_frame, 
                                       text="Скажите 'Декстер привет' для активации",
                                       font=('Arial', 9),
                                       fg=self.colors['text_secondary'], 
                                       bg=self.colors['bg_medium'])
        self.status_subtitle.pack(anchor=tk.W)
    
    def create_quick_commands(self, parent):
        """Создание панели быстрых команд"""
        quick_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        quick_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(quick_frame, text="🚀 Быстрые команды", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        # Первый ряд кнопок
        buttons_frame1 = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame1.pack(fill=tk.X, pady=5)
        
        commands1 = [
            ("🌐 Браузер", "браузер"),
            ("📺 YouTube", "ютуб"),
            ("🎮 CS2", "кс2"),
            ("🎮 Rust", "раст"),
            ("🎮 Dota 2", "доту"),
            ("🎮 Black Mesa", "блэк меса"),
            ("⏰ Время", "время"),
            ("📅 Дата", "дата")
        ]
        
        for text, cmd in commands1:
            btn = tk.Button(buttons_frame1, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                          font=('Arial', 9), relief='flat', padx=10, pady=5)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Второй ряд кнопок
        buttons_frame2 = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame2.pack(fill=tk.X, pady=5)
        
        commands2 = [
            ("🎮 Borderlands 2", "бордерлендс 2"),
            ("🎮 DOOM Eternal", "дум этэрнал"),
            ("🎮 The Forest", "зе форрест"),
            ("🎮 Forza Horizon 4", "форза хорайзон 4"),
            ("🎵 Spotify", "спотифай"),
            ("📱 Telegram", "телеграм"),
            ("💬 Discord", "дискорд"),
            ("❌ Выход", "выход")
        ]
        
        for text, cmd in commands2:
            btn = tk.Button(buttons_frame2, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                          font=('Arial', 9), relief='flat', padx=10, pady=5)
            btn.pack(side=tk.LEFT, padx=2)
    
    def create_log_section(self, parent):
        """Создание секции лога сообщений"""
        log_container = tk.Frame(parent, bg=self.colors['bg_dark'])
        log_container.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        tk.Label(log_container, text="📋 Журнал активности", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        log_frame = tk.Frame(log_container, bg=self.colors['bg_medium'], 
                            relief='flat', bd=1)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                 bg=self.colors['bg_light'],
                                                 fg=self.colors['text_primary'],
                                                 font=('Consolas', 9),
                                                 padx=10, pady=10,
                                                 wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        self.log_text.config(state=tk.DISABLED)
    
    def create_control_panel(self, parent):
        """Создание панели управления"""
        control_frame = tk.Frame(parent, bg=self.colors['bg_medium'],
                               relief='flat', bd=1, padx=15, pady=15)
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        main_controls = tk.Frame(control_frame, bg=self.colors['bg_medium'])
        main_controls.pack(fill=tk.X)
        
        self.activate_btn = tk.Button(main_controls, text="✅ Активировать", 
                                     command=self.activate,
                                     bg=self.colors['accent'], fg='black',
                                     font=('Arial', 10, 'bold'), padx=15)
        self.activate_btn.pack(side=tk.LEFT, padx=5)
        
        self.deactivate_btn = tk.Button(main_controls, text="⏸️ Пауза", 
                                      command=self.deactivate,
                                      bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                                      font=('Arial', 10), padx=15)
        self.deactivate_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="🎮 Игры", 
                 command=self.show_games_list,
                 bg=self.colors['success'], fg='white',
                 font=('Arial', 10), padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="📋 Команды", 
                 command=self.show_commands_list,
                 bg=self.colors['warning'], fg='white',
                 font=('Arial', 10), padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="⚙️ Настройки", 
                 command=self.show_settings,
                 bg=self.colors['accent'], fg='black',
                 font=('Arial', 10), padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="❌ Выход", 
                 command=self.safe_exit,
                 bg=self.colors['error'], fg='white',
                 font=('Arial', 10, 'bold'), padx=15).pack(side=tk.RIGHT, padx=5)
    
    def create_info_panel(self, parent):
        """Создание информационной панели"""
        info_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        info_frame.pack(fill=tk.X)
        
        self.commands_count = tk.Label(info_frame, text="Команд выполнено: 0", 
                                      font=('Arial', 9),
                                      fg=self.colors['text_secondary'], 
                                      bg=self.colors['bg_dark'])
        self.commands_count.pack(side=tk.LEFT)
        
        self.uptime_label = tk.Label(info_frame, text="Время работы: 00:00:00", 
                                    font=('Arial', 9),
                                    fg=self.colors['text_secondary'], 
                                    bg=self.colors['bg_dark'])
        self.uptime_label.pack(side=tk.LEFT, padx=20)
        
        version_label = tk.Label(info_frame, text="Версия 1.9", 
                                font=('Arial', 9, 'bold'),
                                fg=self.colors['accent'], 
                                bg=self.colors['bg_dark'])
        version_label.pack(side=tk.RIGHT)
    
    def setup_tts(self):
        """Настройка синтеза речи с оптимизацией"""
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', self.current_rate)
            self.tts_engine.setProperty('volume', self.current_volume)
        except Exception as e:
            self.log_message(f"Ошибка инициализации TTS: {e}", "Ошибка")
    
    def setup_stt(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
        except Exception as e:
            self.log_message(f"Ошибка инициализации STT: {e}", "Ошибка")
    
    def log_message(self, message, category="Инфо"):
        """Логирование сообщений"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] [{category}] {message}"
        
        print(formatted_message)
        
        if hasattr(self, 'log_text') and self.log_text:
            try:
                self.log_text.config(state=tk.NORMAL)
                self.log_text.insert(tk.END, formatted_message + "\n")
                self.log_text.see(tk.END)
                self.log_text.config(state=tk.DISABLED)
            except Exception as e:
                print(f"Ошибка записи в лог GUI: {e}")
    
    def speak(self, text):
        """Озвучивание текста"""
        if not self.tts_enabled:
            return
            
        try:
            self.log_message(f"Озвучка: {text}", "TTS")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.log_message(f"Ошибка озвучки: {e}", "Ошибка")
    
    def listen(self):
        """ОПТИМИЗИРОВАННОЕ прослушивание с таймаутом"""
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=4)
            text = self.recognizer.recognize_google(audio, language="ru-RU").lower()
            self.log_message(f"Распознано: {text}", "Распознавание")
            return text
        except sr.WaitTimeoutError:
            return None
        except Exception as e:
            return None

    def process_direct_command(self, command):
        """Обработка прямой команды (из кнопки)"""
        self.log_message(f"Прямая команда: {command}", "Система")
        self.process_command(command)
    
    def process_command(self, command):
        """ОПТИМИЗИРОВАННАЯ обработка голосовой команды"""
        if not command:
            return
            
        # Защита от слишком частых команд
        current_time = time.time()
        if current_time - self.last_command_time < self.command_cooldown:
            return
        self.last_command_time = current_time
        
        self.commands_executed += 1
        self.commands_history.append(command)
        
        # Быстрая проверка команд активации/деактивации
        activation_phrases = {"декстер хватит", "декстер стоп", "декстер молчи", "декстер остановись", "dexter stop"}
        deactivation_phrases = {"декстер здарова", "декстер привет", "декстер слушай", "декстер начни", "dexter hello"}
        
        if any(phrase in command for phrase in activation_phrases):
            self.deactivate()
            return
            
        if any(phrase in command for phrase in deactivation_phrases):
            self.activate()
            return
        
        if not self.is_active:
            self.log_message(f"Игнорирую команду '{command}' - система неактивна", "Система")
            return
        
        response = self.execute_command(command)
        
        if response:
            self.speak(response)
    
    def execute_command(self, command):
        """ОПТИМИЗИРОВАННОЕ выполнение команды"""
        command_lower = command.lower()
        
        # Используем быстрые проверки через множества
        browser_keywords = {"браузер", "интернет", "browser"}
        youtube_keywords = {"ютуб", "youtube"}
        time_keywords = {"время", "час", "времени", "time"}
        date_keywords = {"дата", "число", "числа", "date"}
        
        # Быстрая проверка категорий команд
        if any(word in command_lower for word in browser_keywords):
            webbrowser.open("https://www.google.com")
            return "Открываю браузер"
        
        elif any(word in command_lower for word in youtube_keywords):
            webbrowser.open("https://www.youtube.com")
            return "Открываю YouTube"
        
        elif any(word in command_lower for word in time_keywords):
            return self.get_spoken_time()
        
        elif any(word in command_lower for word in date_keywords):
            return self.get_spoken_date()
        
        # Поиск
        elif any(word in command_lower for word in ["найди", "поиск", "search", "find"]):
            query = self.extract_search_query(command_lower)
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"Ищу {query}"
            return "Что искать?"
        
        # Музыка
        elif any(word in command_lower for word in ["музыка", "музыку", "music"]):
            webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            return "Включаю музыку"
        
        # Приложения
        elif any(word in command_lower for word in ["дискорд", "discord"]):
            return self.open_application("discord", "Discord")
        
        elif any(word in command_lower for word in ["телеграм", "telegram", "тг"]):
            return self.open_application("telegram", "Telegram")
        
        elif any(word in command_lower for word in ["спотифай", "spotify"]):
            return self.open_application("spotify", "Spotify")
        
        elif any(word in command_lower for word in ["стим", "steam"]):
            return self.open_application("steam", "Steam")
        
        # Управление окнами
        elif any(word in command_lower for word in ["сверни все", "минимизируй все", "minimize all"]):
            return self.minimize_all_windows()
        
        elif any(word in command_lower for word in ["сверни браузер", "минимизируй браузер"]):
            return self.minimize_browser_windows()
        
        # Закрытие программ
        elif any(word in command_lower for word in ["закрой", "заверши", "выключи", "close", "exit"]):
            return self.close_programs(command_lower)
        
        # Запуск игр через Steam
        for game_keywords, app_id in self.steam_games.items():
            if game_keywords in command_lower:
                game_name = self.get_game_name(game_keywords)
                return self.launch_steam_game(game_name, app_id)
        
        # Выключение
        elif any(word in command_lower for word in ["выход", "выключись", "пока", "exit", "shutdown"]):
            self.safe_exit()
            return "До свидания!"
        
        return "Не понял команду. Попробуйте еще раз."
    
    def extract_search_query(self, command):
        """Быстрое извлечение поискового запроса"""
        for trigger in ["найди", "поиск", "search", "find"]:
            if trigger in command:
                return command.replace(trigger, "").strip()
        return ""
    
    def get_game_name(self, game_key):
        """Получение красивого имени игры"""
        game_names = {
            'кс': 'Counter-Strike 2', 'cs': 'Counter-Strike 2',
            'раст': 'Rust', 'rust': 'Rust',
            'доту': 'Dota 2', 'dota': 'Dota 2',
            'гаррис': 'Garry\'s Mod', 'gmod': 'Garry\'s Mod',
            'апекс': 'Apex Legends', 'apex': 'Apex Legends',
            'пабг': 'PUBG', 'pubg': 'PUBG',
            'гта': 'Grand Theft Auto V', 'gta': 'Grand Theft Auto V',
            'скайрим': 'Skyrim', 'skyrim': 'Skyrim',
            'фоллаут': 'Fallout 4', 'fallout': 'Fallout 4',
            'витчер': 'Witcher 3', 'witcher': 'Witcher 3',
            'майнкрафт': 'Minecraft', 'minecraft': 'Minecraft',
            'блэк меса': 'Black Mesa', 'black mesa': 'Black Mesa',
            'бордерлендс 2': 'Borderlands 2', 'borderlands 2': 'Borderlands 2',
            'бридж конструктор портал': 'Bridge Constructor Portal', 'bridge constructor portal': 'Bridge Constructor Portal',
            'дэйзи': 'DayZ', 'dayz': 'DayZ',
            'девил май край 5': 'Devil May Cry 5', 'devil may cry 5': 'Devil May Cry 5',
            'дум этэрнал': 'DOOM Eternal', 'doom eternal': 'DOOM Eternal',
            'дайинг лайт': 'Dying Light', 'dying light': 'Dying Light',
            'евро трак симулятор 2': 'Euro Truck Simulator 2', 'euro truck simulator 2': 'Euro Truck Simulator 2',
            'фар край 3': 'Far Cry 3', 'far cry 3': 'Far Cry 3',
            'зе форрест': 'The Forest', 'the forest': 'The Forest',
            'форза хорайзон 4': 'Forza Horizon 4', 'forza horizon 4': 'Forza Horizon 4',
            'гранни ремейк': 'Granny Remake', 'granny remake': 'Granny Remake',
            'хеллдайверс': 'HELLDIVERS', 'helldivers': 'HELLDIVERS',
            'хотлайн майами': 'Hotline Miami', 'hotline miami': 'Hotline Miami',
            'хьюман фол флэт': 'Human Fall Flat', 'human fall flat': 'Human Fall Flat',
            'метро 2033': 'Metro 2033', 'metro 2033': 'Metro 2033',
            'зе крю 2': 'The Crew 2', 'the crew 2': 'The Crew 2',
        }
        return game_names.get(game_key, game_key.title())
    
    def get_spoken_time(self):
        """УЛУЧШЕННАЯ озвучка времени с склонениями"""
        now = datetime.now()
        hours = now.hour
        minutes = now.minute
        
        # Правильное склонение часов
        if hours == 1 or hours == 21:
            hour_word = "час"
        elif 2 <= hours <= 4 or 22 <= hours <= 23:
            hour_word = "часа"
        else:
            hour_word = "часов"
        
        # Правильное склонение минут
        if minutes == 1 or minutes == 21 or minutes == 31 or minutes == 41 or minutes == 51:
            minute_word = "минута"
        elif (2 <= minutes <= 4 or 22 <= minutes <= 24 or 32 <= minutes <= 34 or 
              42 <= minutes <= 44 or 52 <= minutes <= 54):
            minute_word = "минуты"
        else:
            minute_word = "минут"
        
        # Особые случаи для ровного времени
        if minutes == 0:
            return f"Сейчас ровно {hours} {hour_word}"
        else:
            return f"Сейчас {hours} {hour_word} {minutes} {minute_word}"
    
    def get_spoken_date(self):
        """УЛУЧШЕННАЯ озвучка даты с правильными склонениями"""
        now = datetime.now()
        day = now.day
        month = now.month
        year = now.year
        
        # Названия месяцев в правильном падеже
        months = {
            1: "января", 2: "февраля", 3: "марта", 4: "апреля",
            5: "мая", 6: "июня", 7: "июля", 8: "августа",
            9: "сентября", 10: "октября", 11: "ноября", 12: "декабря"
        }
        
        # Правильное склонение числа
        if day == 1 or day == 21 or day == 31:
            day_suffix = "ое"
        elif day == 2 or day == 22:
            day_suffix = "ое"
        else:
            day_suffix = "ое"
        
        month_name = months.get(month, "месяца")
        
        return f"Сегодня {day}-{day_suffix} {month_name} {year} года"

    def find_app_path(self, app_name):
        """Поиск пути к приложению"""
        if app_name in self.app_paths:
            for path_template in self.app_paths[app_name]:
                try:
                    if '*' in path_template:
                        import glob
                        paths = glob.glob(path_template)
                        if paths:
                            return paths[0]
                    else:
                        if os.path.exists(path_template):
                            return path_template
                except:
                    continue
        return app_name
    
    def open_application(self, app_name, display_name):
        """Открытие приложения с поиском пути и через консоль"""
        try:
            app_path = self.find_app_path(app_name)
            self.log_message(f"Пытаюсь открыть {display_name} по пути: {app_path}", "Система")
            
            if os.path.exists(app_path):
                subprocess.Popen([app_path])
                return f"Запускаю {display_name}"
            else:
                try:
                    console_commands = {
                        'discord': ['discord'],
                        'telegram': ['telegram'],
                        'spotify': ['spotify'],
                        'steam': ['steam']
                    }
                    
                    if app_name in console_commands:
                        command = console_commands[app_name]
                        self.log_message(f"Запускаю через консоль: {command}", "Система")
                        subprocess.Popen(command, shell=True)
                        return f"Запускаю {display_name} через консоль"
                    else:
                        self.log_message(f"Пытаюсь запустить: {app_name}", "Система")
                        subprocess.Popen(app_name, shell=True)
                        return f"Запускаю {display_name}"
                        
                except Exception as console_error:
                    self.log_message(f"Ошибка при запуске через консоль: {console_error}", "Ошибка")
                    try:
                        subprocess.Popen(f"start {app_name}", shell=True)
                        return f"Запускаю {display_name} через системную команду"
                    except Exception as start_error:
                        self.log_message(f"Ошибка при запуске через start: {start_error}", "Ошибка")
                        raise console_error
                    
        except Exception as e:
            self.log_message(f"Ошибка при открытии {display_name}: {e}", "Ошибка")
            return f"Не удалось запустить {display_name}"
    
    def minimize_all_windows(self):
        """Сворачивание всех окон Windows"""
        try:
            import pyautogui
            pyautogui.hotkey('win', 'd')
            self.log_message("Все окна свернуты", "Система")
            return "Сворачиваю все окна"
        except Exception as e:
            self.log_message(f"Ошибка при сворачивании окон: {e}", "Ошибка")
            try:
                subprocess.run(["powershell", "-command", "(New-Object -ComObject Shell.Application).MinimizeAll()"], 
                             capture_output=True, timeout=5)
                return "Сворачиваю все окна"
            except:
                return "Не удалось свернуть окна"
    
    def minimize_browser_windows(self):
        """Сворачивание окон браузера"""
        try:
            browser_processes = ['chrome', 'firefox', 'msedge', 'opera', 'iexplore']
            minimized_count = 0
            
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name'].lower()
                    for browser in browser_processes:
                        if browser in proc_name:
                            pid = proc.info['pid']
                            subprocess.run([
                                "powershell", "-command", 
                                f"Get-Process -Id {pid} | ForEach-Object {{ $_.MainWindowHandle }} | ForEach-Object {{ if ($_ -ne 0) {{ Add-Type -Name Window -Namespace Console -UsingNamespace System.Windows; [Console.Window]::ShowWindow($_, 2) }} }}"
                            ], capture_output=True, timeout=3)
                            minimized_count += 1
                            self.log_message(f"Свернуто окно браузера: {proc_name}", "Система")
                except (psutil.NoSuchProcess, psutil.AccessDenied, subprocess.TimeoutExpired):
                    continue
            
            if minimized_count > 0:
                return f"Свернуто {minimized_count} окон браузера"
            else:
                return "Не найдено окон браузера для сворачивания"
                
        except Exception as e:
            self.log_message(f"Ошибка при сворачивании браузера: {e}", "Ошибка")
            return "Не удалось свернуть браузер"
    
    def close_programs(self, command):
        """ОПТИМИЗИРОВАННОЕ закрытие программ"""
        try:
            close_keywords = {
                'браузер': 'браузер',
                'browser': 'браузер',
                'стим': 'стим', 
                'steam': 'стим',
                'дискорд': 'дискорд',
                'discord': 'дискорд',
                'телеграм': 'телеграм',
                'telegram': 'телеграм',
                'спотифай': 'спотифай',
                'spotify': 'спотифай',
                'обс': 'обс',
                'obs': 'обс',
                'кс': 'кс',
                'cs': 'кс',
                'раст': 'раст',
                'rust': 'раст',
                'доту': 'доту',
                'dota': 'доту',
                'все игры': 'все игры',
                'all games': 'все игры'
            }
            
            for keyword, process_key in close_keywords.items():
                if keyword in command:
                    if process_key in self.process_names:
                        self.terminate_processes(self.process_names[process_key])
                        return f"Закрываю {process_key}"
            
            return "Не понял, какую программу закрыть"
                
        except Exception as e:
            error_msg = f"Ошибка при закрытии программ: {e}"
            self.log_message(error_msg, "Ошибка")
            return error_msg

    def terminate_processes(self, process_list):
        """Завершение процессов по списку имен"""
        try:
            terminated = []
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    process_name = proc.info['name'].lower()
                    for target_name in process_list:
                        if target_name in process_name:
                            proc.terminate()
                            terminated.append(process_name)
                            self.log_message(f"Завершен процесс: {process_name}", "Система")
                            break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if terminated:
                self.log_message(f"Завершены процессы: {', '.join(terminated)}", "Система")
                return "Успешно"
            else:
                self.log_message("Не найдено процессов для завершения", "Система")
                return "Не найдено процессов"
                
        except Exception as e:
            self.log_message(f"Ошибка завершения процессов: {e}", "Ошибка")
            return f"Ошибка: {e}"
    
    def launch_steam_game(self, game_name, app_id):
        """Быстрый запуск игры через Steam"""
        try:
            if app_id is None:
                if "minecraft" in game_name.lower() or "майнкрафт" in game_name.lower():
                    try:
                        subprocess.Popen("minecraft:")
                        return "Запускаю Minecraft"
                    except:
                        webbrowser.open("https://www.minecraft.net")
                        return "Открываю Minecraft в браузере"
                elif "granny" in game_name.lower() or "гранни" in game_name.lower():
                    webbrowser.open("https://store.steampowered.com")
                    return "Granny Remake не установлена. Открываю Steam"
                else:
                    webbrowser.open("https://store.steampowered.com")
                    return f"{game_name} не установлена. Открываю Steam"
            else:
                steam_url = f"steam://rungameid/{app_id}"
                webbrowser.open(steam_url)
                self.log_message(f"Запускаю {game_name} (AppID: {app_id})", "Игры")
                return f"Запускаю {game_name}"
        except Exception as e:
            error_msg = f"Не удалось запустить {game_name}: {e}"
            self.log_message(error_msg, "Ошибка")
            return error_msg

    def activate(self):
        """Активация помощника"""
        self.is_active = True
        self.log_message("Система активирована", "Система")
        self.speak("Декстер на связи! Слушаю вас")
        self.update_gui_status()
    
    def deactivate(self):
        """Деактивация помощника"""
        self.is_active = False
        self.log_message("Система деактивирована", "Система")
        self.speak("Декстер переходит в режим ожидания")
        self.update_gui_status()
    
    def update_gui_status(self):
        """Обновление статуса в GUI"""
        if self.is_active:
            self.status_indicator.config(fg=self.colors['success'])
            self.status_label.config(text="СИСТЕМА АКТИВНА")
            self.status_subtitle.config(text="Скажите 'Декстер стоп' для паузы")
            self.stats_label.config(text="✅ Активен", fg=self.colors['success'])
            self.activate_btn.config(bg=self.colors['success'], fg='white')
            self.deactivate_btn.config(bg=self.colors['bg_light'], fg=self.colors['text_primary'])
        else:
            self.status_indicator.config(fg=self.colors['error'])
            self.status_label.config(text="СИСТЕМА НЕАКТИВНА")
            self.status_subtitle.config(text="Скажите 'Декстер привет' для активации")
            self.stats_label.config(text="🔴 Ожидание", fg=self.colors['warning'])
            self.activate_btn.config(bg=self.colors['accent'], fg='black')
            self.deactivate_btn.config(bg=self.colors['error'], fg='white')
        
        self.commands_count.config(text=f"Команд выполнено: {self.commands_executed}")
        
        uptime = int(time.time() - self.start_time)
        hours = uptime // 3600
        minutes = (uptime % 3600) // 60
        seconds = uptime % 60
        self.uptime_label.config(text=f"Время работы: {hours:02d}:{minutes:02d}:{seconds:02d}")
        
        self.root.after(1000, self.update_gui_status)
    
    def start_listening(self):
        """ОПТИМИЗИРОВАННЫЙ запуск прослушивания"""
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                command = self.listen()
                if command:
                    self.root.after(0, lambda: self.process_command(command))
                time.sleep(0.05)
        
        self.listen_thread = threading.Thread(target=listen_loop, daemon=True)
        self.listen_thread.start()
        self.log_message("Прослушивание запущено", "Система")
    
    def stop_listening(self):
        """Остановка прослушивания"""
        self.is_listening = False
        self.log_message("Прослушивание остановлено", "Система")
    
    def safe_exit(self):
        """Безопасный выход из программы"""
        self.log_message("Завершение работы...", "Система")
        self.speak("Декстер завершает работу! До свидания!")
        self.stop_listening()
        self.save_config()
        if self.root:
            self.root.quit()
        else:
            sys.exit(0)

    def show_settings(self):
        """Окно настроек"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("⚙️ Настройки Декстера")
        settings_window.geometry("600x500")
        settings_window.configure(bg=self.colors['bg_dark'])
        
        tk.Label(settings_window, text="⚙️ Настройки Декстера", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack(pady=20)
        
        # Простые настройки
        settings_frame = tk.Frame(settings_window, bg=self.colors['bg_medium'], padx=20, pady=20)
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Настройки озвучки
        self.tts_var = tk.BooleanVar(value=self.tts_enabled)
        tts_check = tk.Checkbutton(settings_frame, text="Включить озвучку", 
                                  variable=self.tts_var,
                                  command=self.toggle_tts,
                                  font=('Arial', 12),
                                  fg=self.colors['text_primary'], 
                                  bg=self.colors['bg_medium'])
        tts_check.pack(anchor=tk.W, pady=10)
        
        # Громкость
        volume_frame = tk.Frame(settings_frame, bg=self.colors['bg_medium'])
        volume_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(volume_frame, text="Громкость:", 
                font=('Arial', 12),
                fg=self.colors['text_primary'], 
                bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        self.volume_scale = tk.Scale(volume_frame, from_=0.0, to=1.0, resolution=0.1,
                                   orient=tk.HORIZONTAL, command=self.change_volume,
                                   bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                                   length=400)
        self.volume_scale.set(self.current_volume)
        self.volume_scale.pack(fill=tk.X, pady=5)
        
        # Скорость речи
        rate_frame = tk.Frame(settings_frame, bg=self.colors['bg_medium'])
        rate_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(rate_frame, text="Скорость речи:", 
                font=('Arial', 12),
                fg=self.colors['text_primary'], 
                bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        self.rate_scale = tk.Scale(rate_frame, from_=100, to=300, resolution=10,
                                 orient=tk.HORIZONTAL, command=self.change_rate,
                                 bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                                 length=400)
        self.rate_scale.set(self.current_rate)
        self.rate_scale.pack(fill=tk.X, pady=5)
        
        # Кнопки
        button_frame = tk.Frame(settings_frame, bg=self.colors['bg_medium'])
        button_frame.pack(fill=tk.X, pady=20)
        
        tk.Button(button_frame, text="💾 Сохранить", 
                 command=lambda: self.save_settings(settings_window),
                 bg=self.colors['accent'], fg='black',
                 font=('Arial', 12), padx=20, pady=8).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="Закрыть", 
                 command=settings_window.destroy,
                 bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                 font=('Arial', 12), padx=20, pady=8).pack(side=tk.LEFT, padx=10)
    
    def toggle_tts(self):
        """Включение/выключение озвучки"""
        self.tts_enabled = self.tts_var.get()
        self.config['Settings']['tts_enabled'] = str(self.tts_enabled)
        status = "включена" if self.tts_enabled else "выключена"
        self.log_message(f"Озвучка {status}", "Система")
    
    def change_volume(self, value):
        """Изменение громкости"""
        self.current_volume = float(value)
        self.tts_engine.setProperty('volume', self.current_volume)
        self.config['Settings']['volume'] = str(self.current_volume)
    
    def change_rate(self, value):
        """Изменение скорости речи"""
        self.current_rate = int(value)
        self.tts_engine.setProperty('rate', self.current_rate)
        self.config['Settings']['rate'] = str(self.current_rate)
    
    def save_settings(self, window):
        """Сохранение настроек"""
        try:
            self.save_config()
            self.log_message("Настройки сохранены", "Система")
            messagebox.showinfo("Успех", "Настройки успешно сохранены!")
            window.destroy()
        except Exception as e:
            self.log_message(f"Ошибка сохранения настроек: {e}", "Ошибка")
            messagebox.showerror("Ошибка", f"Не удалось сохранить настройки: {e}")

    def show_games_list(self):
        """Показать список игр"""
        games_window = tk.Toplevel(self.root)
        games_window.title("🎮 Доступные игры")
        games_window.geometry("500x400")
        games_window.configure(bg=self.colors['bg_dark'])
        
        tk.Label(games_window, text="🎮 Доступные игры", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack(pady=10)
        
        # Список игр в текстовом поле
        games_text = scrolledtext.ScrolledText(games_window, 
                                             bg=self.colors['bg_light'],
                                             fg=self.colors['text_primary'],
                                             font=('Consolas', 10),
                                             padx=10, pady=10,
                                             wrap=tk.WORD,
                                             height=15)
        games_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        games_list = [
            "Counter-Strike 2 - кс, cs, контр страйк",
            "Rust - раст, rust", 
            "Dota 2 - доту, dota",
            "Black Mesa - блэк меса, black mesa",
            "Borderlands 2 - бордерлендс 2, borderlands 2",
            "DOOM Eternal - дум этэрнал, doom eternal",
            "The Forest - зе форрест, the forest",
            "Forza Horizon 4 - форза хорайзон 4, forza horizon 4",
            "И еще 20+ игр... Говорите названия на русском или английском"
        ]
        
        games_text.insert(tk.END, "\n".join(games_list))
        games_text.config(state=tk.DISABLED)
        
        tk.Button(games_window, text="Закрыть", 
                 command=games_window.destroy,
                 bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                 font=('Arial', 10), padx=20, pady=5).pack(pady=10)

    def show_commands_list(self):
        """Показать список команд"""
        commands_window = tk.Toplevel(self.root)
        commands_window.title("📋 Все команды")
        commands_window.geometry("500x400")
        commands_window.configure(bg=self.colors['bg_dark'])
        
        tk.Label(commands_window, text="📋 Все команды", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack(pady=10)
        
        commands_text = scrolledtext.ScrolledText(commands_window, 
                                                bg=self.colors['bg_light'],
                                                fg=self.colors['text_primary'],
                                                font=('Consolas', 9),
                                                padx=10, pady=10,
                                                wrap=tk.WORD,
                                                height=15)
        commands_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        commands_list = [
            "🌐 Браузер: 'браузер', 'browser'",
            "📺 YouTube: 'ютуб', 'youtube'", 
            "⏰ Время: 'время', 'time'",
            "📅 Дата: 'дата', 'date'",
            "🎮 Игры: названия на рус/англ",
            "❌ Закрыть: 'закрой браузер', 'close browser'",
            "⬇️ Свернуть: 'сверни все', 'minimize all'",
            "🔊 Управление: 'декстер привет', 'декстер стоп'"
        ]
        
        commands_text.insert(tk.END, "\n".join(commands_list))
        commands_text.config(state=tk.DISABLED)
        
        tk.Button(commands_window, text="Закрыть", 
                 command=commands_window.destroy,
                 bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                 font=('Arial', 10), padx=20, pady=5).pack(pady=10)

def main():
    """Главная функция"""
    try:
        root = tk.Tk()
        assistant = VoiceAssistant(root)
        
        root.protocol("WM_DELETE_WINDOW", assistant.safe_exit)
        root.mainloop()
        
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        input("Нажмите Enter для выхода...")
        sys.exit(1)

if __name__ == "__main__":
    main()