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
        
        # Словарь игр и их AppID в Steam
        self.steam_games = {
            'кс': 730, 'cs': 730, 'контр страйк': 730, 'counter strike': 730,
            'раст': 252490, 'rust': 252490, 'доту': 570, 'dota': 570, 'dota 2': 570,
            'гаррис': 4000, 'gmod': 4000, 'garrys mod': 4000,
            'апекс': 1172470, 'apex': 1172470, 'apex legends': 1172470,
            'пабг': 578080, 'pubg': 578080, 'гта': 271590, 'gta': 271590,
            'скайрим': 489830, 'skyrim': 489830, 'фоллаут': 377160, 'fallout': 377160,
            'витчер': 292030, 'witcher': 292030, 'майнкрафт': None, 'minecraft': None,
            'слайм ранчер': 433340, 'slime rancher': 433340, 'терария': 105600,
            'terraria': 105600, 'андертейл': 391540, 'undertale': 391540,
            'фар край 4': 298110, 'far cry 4': 298110, 'фростпанк': 323190,
            'frostpunk': 323190, 'бакшот рулет': 1782210, 'buckshot roulette': 1782210,
            'обс студио': 1281930, 'obs studio': 1281930, 'пайдей 2': 218620,
            'payday 2': 218620, 'рафт': 648800, 'raft': 648800, 'миндастри': 555160,
            'mindustry': 555160, 'амонг ас': 945360, 'among us': 945360,
            'ассасин крид': 341800, 'assassin creed': 341800, 'бехолдер': 475550,
            'beholder': 475550, 'блэк меса': 362890, 'black mesa': 362890,
            'бордерлендс': 49520, 'borderlands': 49520, 'бридж конструктор': 684410,
            'bridge constructor': 684410, 'контр страйк сорс': 240,
            'counter strike source': 240, 'крю': 646910, 'the crew': 646910,
            'дейз': 221100, 'dayz': 221100, 'девил мэй кри': 601150,
            'devil may cry': 601150, 'дум': 379720, 'doom': 379720,
            'дайинг лайт': 239140, 'dying light': 239140, 'евро трак': 227300,
            'euro truck': 227300, 'фар край 3': 220240, 'far cry 3': 220240,
            'форест': 242760, 'the forest': 242760, 'форза': 1293830, 'forza': 1293830,
            'хеллдайверс': 394510, 'helldivers': 394510, 'хотлайн майами': 219150,
            'hotline miami': 219150, 'хотлайн майами 2': 274170, 'hotline miami 2': 274170
        }
        
        # Словарь процессов для закрытия
        self.process_names = {
            'браузер': ['chrome', 'firefox', 'msedge', 'opera', 'browser'],
            'стим': ['steam'], 'дискорд': ['discord'], 'телеграм': ['telegram'],
            'спотифай': ['spotify'], 'обс': ['obs', 'obs64'], 'юнити': ['unity'],
            'кс': ['cs2', 'csgo', 'counter-strike'], 'раст': ['rust'], 'доту': ['dota2'],
            'гаррис': ['gmod'], 'апекс': ['r5apex'], 'пабг': ['pubg'], 'гта': ['gta5', 'gtav'],
            'роблокс': ['roblox'], 'слайм ранчер': ['slimerancher'], 'терария': ['terraria'],
            'андертейл': ['undertale'], 'фар край': ['farcry'], 'фростпанк': ['frostpunk'],
            'бакшот рулет': ['buckshot'], 'пайдей': ['payday2'], 'рафт': ['raft'],
            'миндастри': ['mindustry'], 'скайрим': ['skyrim'], 'фоллаут': ['fallout'],
            'витчер': ['witcher'], 'майнкрафт': ['minecraft', 'javaw'],
            'амонг ас': ['among us'], 'ассасин крид': ['acunity', 'assassin'],
            'бехолдер': ['beholder'], 'блэк меса': ['blackmesa'], 'бордерлендс': ['borderlands2'],
            'бридж конструктор': ['bridge'], 'контр страйк сорс': ['hl2', 'source'],
            'крю': ['thecrew2'], 'дейз': ['dayz'], 'девил мэй кри': ['devilmaycry5'],
            'дум': ['doometernal'], 'дайинг лайт': ['dyinglight'], 'евро трак': ['eurotruck2'],
            'фар край 3': ['farcry3'], 'форест': ['theforest'], 'форза': ['forza'],
            'хеллдайверс': ['helldivers'], 'хотлайн майами': ['hotlinemiami'],
            'хотлайн майами 2': ['hotlinemiami2'],
            'все игры': ['cs2', 'csgo', 'rust', 'dota2', 'gmod', 'r5apex', 'pubg', 'gta5', 
                        'slimerancher', 'terraria', 'undertale', 'farcry', 'frostpunk', 
                        'buckshot', 'payday2', 'raft', 'mindustry', 'skyrim', 'fallout', 
                        'witcher', 'minecraft', 'javaw', 'among us', 'acunity', 'assassin',
                        'beholder', 'blackmesa', 'borderlands2', 'bridge', 'hl2', 'source',
                        'thecrew2', 'dayz', 'devilmaycry5', 'doometernal', 'dyinglight',
                        'eurotruck2', 'farcry3', 'theforest', 'forza', 'helldivers',
                        'hotlinemiami', 'hotlinemiami2']
        }
        
        # Пути к приложениям
        self.app_paths = {
            'discord': [
                r"C:\Users\{}\AppData\Local\Discord\app-*\Discord.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Discord\Discord.exe",
                "discord"
            ],
            'telegram': [
                r"C:\Users\{}\AppData\Roaming\Telegram Desktop\Telegram.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Telegram Desktop\Telegram.exe",
                "telegram"
            ],
            'spotify': [
                r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe".format(os.getenv('USERNAME')),
                "spotify"
            ],
            'steam': [
                r"C:\Program Files (x86)\Steam\steam.exe",
                r"C:\Program Files\Steam\steam.exe",
                "steam"
            ],
            'obs': [
                r"C:\Program Files\obs-studio\bin\64bit\obs64.exe",
                "obs64"
            ],
            'unity': [
                r"C:\Program Files\Unity Hub\Unity Hub.exe",
                "unityhub"
            ]
        }
        
        # КРАСНО-СЕРАЯ ЦВЕТОВАЯ СХЕМА
        self.colors = {
            'bg_dark': '#1a1a1a', 'bg_medium': '#2d2d2d', 'bg_light': '#404040',
            'accent': '#ff4444', 'accent_hover': '#cc3333', 'success': '#44ff44',
            'warning': '#ffaa44', 'error': '#ff4444', 'text_primary': '#ffffff',
            'text_secondary': '#cccccc', 'button_bg': '#333333', 'button_hover': '#444444'
        }
        
        if self.root:
            self.setup_gui()
        
        self.setup_tts()
        self.setup_stt()
        self.start_listening()
        
        self.speak("Голосовой помощник Декстер версия 2.0 готов к работе! Говорите команды.")
        self.log_message("Система запущена и готова к работе", "Система")
        
    def get_natural_time(self):
        """Получить время в естественном формате"""
        now = datetime.now()
        hour = now.hour
        minute = now.minute
        
        if hour == 0: hour_text = "полночь"
        elif hour == 12: hour_text = "полдень"
        elif hour < 10: hour_text = f"ноль {hour} часов"
        else: hour_text = f"{hour} часов"
        
        if minute == 0: minute_text = "ровно"
        elif minute == 1: minute_text = "одна минута"
        elif minute == 2: minute_text = "две минуты"
        elif minute == 21: minute_text = "двадцать одна минута"
        elif minute == 31: minute_text = "тридцать одна минута"
        elif minute == 41: minute_text = "сорок одна минута"
        elif minute == 51: minute_text = "пятьдесят одна минута"
        else: minute_text = f"{minute} минут"
        
        return f"Сейчас {hour_text} {minute_text}"

    def get_natural_date(self):
        """Получить дату в естественном формате"""
        now = datetime.now()
        day = now.day
        month = now.month
        year = now.year
        
        day_texts = {
            1: "первое", 2: "второе", 3: "третье", 4: "четвертое", 5: "пятое",
            6: "шестое", 7: "седьмое", 8: "восьмое", 9: "девятое", 10: "десятое",
            11: "одиннадцатое", 12: "двенадцатое", 13: "тринадцатое", 14: "четырнадцатое",
            15: "пятнадцатое", 16: "шестнадцатое", 17: "семнадцатое", 18: "восемнадцатое",
            19: "девятнадцатое", 20: "двадцатое", 21: "двадцать первое", 22: "двадцать второе",
            23: "двадцать третье", 24: "двадцать четвертое", 25: "двадцать пятое",
            26: "двадцать шестое", 27: "двадцать седьмое", 28: "двадцать восьмое",
            29: "двадцать девятое", 30: "тридцатое", 31: "тридцать первое"
        }
        
        month_texts = {
            1: "января", 2: "февраля", 3: "марта", 4: "апреля", 5: "мая", 6: "июня",
            7: "июля", 8: "августа", 9: "сентября", 10: "октября", 11: "ноября", 12: "декабря"
        }
        
        return f"Сегодня {day_texts.get(day, str(day))} {month_texts.get(month, '')} {year} года"
        
    def find_app_path(self, app_name):
        """Поиск пути к приложению"""
        if app_name in self.app_paths:
            for path_template in self.app_paths[app_name]:
                try:
                    if '*' in path_template:
                        import glob
                        paths = glob.glob(path_template)
                        if paths: return paths[0]
                    else:
                        if os.path.exists(path_template): return path_template
                except: continue
        return app_name
    
    def open_application(self, app_name, display_name):
        """Открытие приложения"""
        try:
            app_path = self.find_app_path(app_name)
            self.log_message(f"Открываю {display_name}: {app_path}", "Система")
            
            if os.path.exists(app_path):
                subprocess.Popen([app_path])
                return f"Запускаю {display_name}"
            else:
                subprocess.Popen(app_name, shell=True)
                return f"Запускаю {display_name}"
        except Exception as e:
            self.log_message(f"Ошибка открытия {display_name}: {e}", "Ошибка")
            return f"Не удалось запустить {display_name}"
    
    def load_config(self):
        """Загрузка конфигурации"""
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
                'tts_enabled': 'True', 'volume': '1.0', 'rate': '150', 'activation_required': 'False'
            }
            self.save_config()
    
    def save_config(self):
        """Сохранение конфигурации"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            self.config.write(f)
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("🎤 Декстер - Голосовой помощник v2.0")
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
        
        title_label = tk.Label(header_frame, text="🎤 Декстер v2.0", 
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
            ("🌐 Браузер", "браузер"), ("📺 YouTube", "ютуб"), ("🎮 CS2", "кс2"),
            ("🎮 Rust", "раст"), ("🎮 Dota 2", "доту"), ("🎮 GMod", "гаррис"),
            ("⏰ Время", "время"), ("📅 Дата", "дата")
        ]
        
        for text, cmd in commands1:
            btn = tk.Button(buttons_frame1, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                          font=('Arial', 9), relief='flat', padx=10, pady=5,
                          activebackground=self.colors['button_hover'])
            btn.pack(side=tk.LEFT, padx=2)
        
        # Второй ряд кнопок
        buttons_frame2 = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame2.pack(fill=tk.X, pady=5)
        
        commands2 = [
            ("🎮 Roblox", "роблокс"), ("🎵 Spotify", "спотифай"), ("📱 Telegram", "телеграм"),
            ("💬 Discord", "дискорд"), ("🎮 Among Us", "амонг ас"), ("🎮 Assassin's Creed", "ассасин крид"),
            ("🎮 DOOM", "дум"), ("❌ Выход", "выход")
        ]
        
        for text, cmd in commands2:
            btn = tk.Button(buttons_frame2, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                          font=('Arial', 9), relief='flat', padx=10, pady=5,
                          activebackground=self.colors['button_hover'])
            btn.pack(side=tk.LEFT, padx=2)
        
        # Третий ряд кнопок (закрытие программ)
        buttons_frame3 = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame3.pack(fill=tk.X, pady=5)
        
        commands3 = [
            ("❌ Браузер", "закрой браузер"), ("❌ Steam", "закрой стим"), ("❌ Discord", "закрой дискорд"),
            ("❌ Telegram", "закрой телеграм"), ("❌ Spotify", "закрой спотифай"), ("❌ OBS", "закрой обс"),
            ("❌ CS2", "закрой кс2"), ("⬇️ Свернуть все", "сверни всё")
        ]
        
        for text, cmd in commands3:
            btn = tk.Button(buttons_frame3, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['error'] if '❌' in text else self.colors['warning'],
                          fg='white', font=('Arial', 9), relief='flat', padx=10, pady=5,
                          activebackground=self.colors['accent_hover'])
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
                                     bg=self.colors['success'], fg='black',
                                     font=('Arial', 10, 'bold'), padx=15)
        self.activate_btn.pack(side=tk.LEFT, padx=5)
        
        self.deactivate_btn = tk.Button(main_controls, text="⏸️ Пауза", 
                                      command=self.deactivate,
                                      bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                                      font=('Arial', 10), padx=15)
        self.deactivate_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="🎮 Игры", 
                 command=self.show_games_list,
                 bg=self.colors['accent'], fg='white',
                 font=('Arial', 10), padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="📋 Команды", 
                 command=self.show_commands_list,
                 bg=self.colors['warning'], fg='white',
                 font=('Arial', 10), padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="⚙️ Настройки", 
                 command=self.show_settings,
                 bg=self.colors['accent'], fg='white',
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
        
        version_label = tk.Label(info_frame, text="Версия 2.0", 
                                font=('Arial', 9, 'bold'),
                                fg=self.colors['accent'], 
                                bg=self.colors['bg_dark'])
        version_label.pack(side=tk.RIGHT)
    
    def minimize_all_windows(self):
        """Сворачивание всех окон"""
        try:
            import pyautogui
            pyautogui.hotkey('win', 'd')
            return "Сворачиваю все окна"
        except:
            return "Не удалось свернуть окна"
    
    def minimize_browser_windows(self):
        """Сворачивание окон браузера"""
        try:
            browser_processes = ['chrome', 'firefox', 'msedge', 'opera']
            minimized_count = 0
            
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name'].lower()
                    for browser in browser_processes:
                        if browser in proc_name:
                            minimized_count += 1
                            break
                except: continue
            
            return f"Свернуто {minimized_count} окон браузера"
        except:
            return "Не удалось свернуть браузер"
    
    def setup_tts(self):
        """Настройка синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', self.current_rate)
            self.tts_engine.setProperty('volume', self.current_volume)
        except: pass
    
    def setup_stt(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        except: pass
    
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
            except: pass
    
    def speak(self, text):
        """Озвучивание текста"""
        if not self.tts_enabled: return
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except: pass
    
    def listen(self):
        """Прослушивание команд"""
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
            return self.recognizer.recognize_google(audio, language="ru-RU").lower()
        except: return None
    
    def process_direct_command(self, command):
        """Обработка прямой команды"""
        self.log_message(f"Прямая команда: {command}", "Система")
        self.process_command(command)
    
    def process_command(self, command):
        """Обработка голосовой команды"""
        if not command: return
        
        self.commands_executed += 1
        self.commands_history.append(command)
        
        # Команды управления
        if any(phrase in command for phrase in ["декстер хватит", "декстер стоп"]):
            self.deactivate()
            return
        if any(phrase in command for phrase in ["декстер здарова", "декстер привет"]):
            self.activate()
            return
        
        if not self.is_active: return
        
        response = self.execute_command(command)
        if response: self.speak(response)
    
    def execute_command(self, command):
        """Выполнение команды"""
        cmd = command.lower()
        
        # Браузер и YouTube
        if any(word in cmd for word in ["браузер", "интернет"]):
            webbrowser.open("https://www.google.com")
            return "Открываю браузер"
        elif "ютуб" in cmd:
            webbrowser.open("https://www.youtube.com")
            return "Открываю YouTube"
        
        # Поиск
        elif "найди" in cmd:
            query = cmd.replace("найди", "").strip()
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"Ищу {query}"
        
        # Время и дата
        elif "время" in cmd:
            return self.get_natural_time()
        elif "дата" in cmd:
            return self.get_natural_date()
        
        # Музыка
        elif "музыка" in cmd:
            webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            return "Включаю музыку"
        
        # Приложения
        elif "дискорд" in cmd:
            return self.open_application("discord", "Discord")
        elif "телеграм" in cmd:
            return self.open_application("telegram", "Telegram")
        elif "спотифай" in cmd:
            return self.open_application("spotify", "Spotify")
        elif "стим" in cmd:
            return self.open_application("steam", "Steam")
        elif "обс" in cmd:
            return self.open_application("obs", "OBS Studio")
        elif "юнити" in cmd:
            return self.open_application("unity", "Unity")
        
        # Roblox
        elif "роблокс" in cmd:
            webbrowser.open("https://www.roblox.com")
            return "Запускаю Roblox"
        
        # Сворачивание окон
        elif "сверни все" in cmd:
            return self.minimize_all_windows()
        elif "сверни браузер" in cmd:
            return self.minimize_browser_windows()
        
        # Закрытие программ
        elif any(word in cmd for word in ["закрой", "заверши", "выключи"]):
            return self.close_programs(cmd)
        
        # Запуск игр через Steam
        for game_name, game_id in self.steam_games.items():
            if game_name in cmd:
                return self.launch_steam_game(game_name, game_id)
        
        # Выключение
        elif any(word in cmd for word in ["выход", "выключись", "пока"]):
            self.safe_exit()
            return "До свидания!"
        
        else:
            return "Не понял команду. Попробуйте еще раз."
    
    def close_programs(self, command):
        """Закрытие программ"""
        for app_name, process_names in self.process_names.items():
            if app_name in command:
                self.terminate_processes(process_names)
                return f"Закрываю {app_name}"
        return "Не понял, какую программу закрыть"
    
    def terminate_processes(self, process_list):
        """Завершение процессов"""
        terminated = []
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                process_name = proc.info['name'].lower()
                for target_name in process_list:
                    if target_name in process_name:
                        proc.terminate()
                        terminated.append(process_name)
                        break
            except: continue
        return "Успешно" if terminated else "Не найдено процессов"
    
    def launch_steam_game(self, game_name, app_id):
        """Запуск игры через Steam"""
        try:
            if app_id:
                webbrowser.open(f"steam://rungameid/{app_id}")
            else:
                if game_name == "майнкрафт":
                    subprocess.Popen("minecraft:", shell=True)
                elif game_name == "роблокс":
                    webbrowser.open("https://www.roblox.com")
            return f"Запускаю {game_name}"
        except:
            return f"Не удалось запустить {game_name}"
    
    def activate(self):
        """Активация помощника"""
        self.is_active = True
        self.log_message("Система активирована", "Система")
        self.speak("Декстер активирован! Слушаю ваши команды")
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
            self.activate_btn.config(bg=self.colors['success'])
            self.deactivate_btn.config(bg=self.colors['button_bg'])
        else:
            self.status_indicator.config(fg=self.colors['error'])
            self.status_label.config(text="СИСТЕМА НЕАКТИВНА")
            self.status_subtitle.config(text="Скажите 'Декстер привет' для активации")
            self.stats_label.config(text="🔴 Ожидание", fg=self.colors['warning'])
            self.activate_btn.config(bg=self.colors['accent'])
            self.deactivate_btn.config(bg=self.colors['error'])
        
        self.commands_count.config(text=f"Команд выполнено: {self.commands_executed}")
        
        # Обновление времени работы
        uptime = int(time.time() - self.start_time)
        hours = uptime // 3600
        minutes = (uptime % 3600) // 60
        seconds = uptime % 60
        self.uptime_label.config(text=f"Время работы: {hours:02d}:{minutes:02d}:{seconds:02d}")
        
        self.root.after(1000, self.update_gui_status)
    
    def start_listening(self):
        """Запуск прослушивания"""
        self.is_listening = True
        def listen_loop():
            while self.is_listening:
                command = self.listen()
                if command: self.process_command(command)
                time.sleep(0.1)
        
        threading.Thread(target=listen_loop, daemon=True).start()
    
    def safe_exit(self):
        """Безопасный выход"""
        self.log_message("Завершение работы...", "Система")
        self.speak("Декстер завершает работу! До свидания!")
        self.is_listening = False
        self.save_config()
        if self.root: self.root.quit()
        else: sys.exit(0)

    def show_settings(self):
        """Окно настроек"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("⚙️ Настройки Декстера")
        settings_window.geometry("500x400")
        settings_window.configure(bg=self.colors['bg_dark'])
        
        title_frame = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=20)
        tk.Label(title_frame, text="⚙️ Настройки Декстера", 
                font=('Arial', 16, 'bold'), fg=self.colors['accent'], 
                bg=self.colors['bg_dark']).pack()
        
        main_frame = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Настройки TTS
        tts_frame = tk.Frame(main_frame, bg=self.colors['bg_medium'], padx=15, pady=15)
        tts_frame.pack(fill=tk.X, pady=10)
        
        self.tts_var = tk.BooleanVar(value=self.tts_enabled)
        tts_check = tk.Checkbutton(tts_frame, text="Включить озвучку", 
                                  variable=self.tts_var, command=self.toggle_tts,
                                  font=('Arial', 11), fg=self.colors['text_primary'], 
                                  bg=self.colors['bg_medium'])
        tts_check.pack(anchor=tk.W)
        
        # Настройки активации
        activation_frame = tk.Frame(main_frame, bg=self.colors['bg_medium'], padx=15, pady=15)
        activation_frame.pack(fill=tk.X, pady=10)
        
        self.activation_var = tk.BooleanVar(value=self.need_activation)
        activation_check = tk.Checkbutton(activation_frame, 
                                        text="Требовать активацию по имени", 
                                        variable=self.activation_var,
                                        command=self.toggle_activation,
                                        font=('Arial', 11),
                                        fg=self.colors['text_primary'], 
                                        bg=self.colors['bg_medium'])
        activation_check.pack(anchor=tk.W)
        
        # Кнопки
        button_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        button_frame.pack(fill=tk.X, pady=20)
        
        tk.Button(button_frame, text="💾 Сохранить", 
                 command=lambda: self.save_settings(settings_window),
                 bg=self.colors['accent'], fg='white', font=('Arial', 12),
                 padx=20, pady=8).pack(pady=10)
        
        tk.Button(button_frame, text="Закрыть", 
                 command=settings_window.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                 font=('Arial', 10), padx=15, pady=5).pack()
    
    def toggle_tts(self):
        """Включение/выключение озвучки"""
        self.tts_enabled = self.tts_var.get()
        self.config['Settings']['tts_enabled'] = str(self.tts_enabled)
        self.save_config()
    
    def toggle_activation(self):
        """Включение/выключение активации"""
        self.need_activation = self.activation_var.get()
        self.config['Settings']['activation_required'] = str(self.need_activation)
        self.save_config()
    
    def save_settings(self, window):
        """Сохранение настроек"""
        self.save_config()
        messagebox.showinfo("Успех", "Настройки сохранены!")
        window.destroy()

    def show_games_list(self):
        """Показать список игр"""
        games_window = tk.Toplevel(self.root)
        games_window.title("🎮 Доступные игры")
        games_window.geometry("500x500")
        games_window.configure(bg=self.colors['bg_dark'])
        
        title_frame = tk.Frame(games_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=10)
        tk.Label(title_frame, text="🎮 Доступные игры", 
                font=('Arial', 16, 'bold'), fg=self.colors['accent'], 
                bg=self.colors['bg_dark']).pack()
        
        # Список игр в текстовом поле
        games_text = scrolledtext.ScrolledText(games_window, 
                                              bg=self.colors['bg_medium'],
                                              fg=self.colors['text_primary'],
                                              font=('Arial', 10))
        games_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        games_list = "\n".join([f"• {game} - команды: {', '.join([k for k,v in self.steam_games.items() if v == app_id][:3])}" 
                               for game, app_id in self.steam_games.items()])
        games_text.insert(tk.END, games_list)
        games_text.config(state=tk.DISABLED)
        
        tk.Button(games_window, text="Закрыть", 
                 command=games_window.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                 pady=5).pack(pady=10)

    def show_commands_list(self):
        """Показать список команд"""
        commands_window = tk.Toplevel(self.root)
        commands_window.title("📋 Все команды")
        commands_window.geometry("600x500")
        commands_window.configure(bg=self.colors['bg_dark'])
        
        title_frame = tk.Frame(commands_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=10)
        tk.Label(title_frame, text="📋 Все команды", 
                font=('Arial', 16, 'bold'), fg=self.colors['accent'], 
                bg=self.colors['bg_dark']).pack()
        
        commands_text = scrolledtext.ScrolledText(commands_window, 
                                                bg=self.colors['bg_medium'],
                                                fg=self.colors['text_primary'],
                                                font=('Arial', 10))
        commands_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        commands_info = """
🌐 Браузер и приложения:
• Браузер, интернет, открой браузер
• Ютуб, youtube, включи ютуб  
• Найди [запрос], поиск
• Дискорд, discord
• Телеграм, telegram
• Стим, steam
• OBS, обс

🎮 Игры:
• Кс, cs, контр страйк (CS2)
• Раст, rust
• Доту, dota
• Гаррис, gmod
• Апекс, apex
• Майнкрафт, minecraft
• И многие другие...

❌ Закрытие программ:
• Закрой браузер, закрой стим
• Закрой дискорд, закрой телеграм
• Закрой кс, закрой раст

⬇️ Управление окнами:
• Сверни все, сверни всё
• Сверни браузер

📅 Система:
• Время, который час
• Дата, какое число
• Выход, выключись

🎯 Активация:
• Декстер привет, Декстер слушай
• Декстер стоп, Декстер хватит
        """
        commands_text.insert(tk.END, commands_info)
        commands_text.config(state=tk.DISABLED)
        
        tk.Button(commands_window, text="Закрыть", 
                 command=commands_window.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                 pady=5).pack(pady=10)

def main():
    """Главная функция"""
    try:
        root = tk.Tk()
        assistant = VoiceAssistant(root)
        root.protocol("WM_DELETE_WINDOW", assistant.safe_exit)
        root.mainloop()
    except Exception as e:
        print(f"Ошибка: {e}")
        input("Нажмите Enter...")

if __name__ == "__main__":
    main()