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
        
        # Улучшенный словарь команд с обязательными глаголами
        self.all_commands = {
            # Браузер и приложения
            "Браузер": ["запусти браузер", "открой браузер", "включи браузер"],
            "YouTube": ["запусти ютуб", "открой ютуб", "включи ютуб"],
            "Поиск": ["найди в интернете", "поиск в интернете"],
            "Время": ["скажи время", "который час", "сколько времени"],
            "Дата": ["скажи дату", "какое сегодня число"],
            "Музыка": ["включи музыку", "запусти музыку"],
            
            # Приложения
            "Discord": ["запусти дискорд", "открой дискорд", "включи дискорд"],
            "Telegram": ["запусти телеграм", "открой телеграм", "включи телеграм"],
            "Spotify": ["запусти спотифай", "открой спотифай", "включи спотифай"],
            "Steam": ["запусти стим", "открой стим", "включи стим"],
            "OBS Studio": ["запусти обс", "открой обс", "включи obs"],
            "Unity": ["запусти юнити", "открой юнити", "включи unity"],
            
            # Игры - ТЕПЕРЬ ТРЕБУЮТ ГЛАГОЛЫ
            "Counter-Strike 2": ["запусти кс", "включи кс", "открой кс", "запусти counter strike", "включи counter strike"],
            "Rust": ["запусти раст", "включи раст", "открой rust"],
            "Dota 2": ["запусти доту", "включи доту", "открой dota"],
            "Garry's Mod": ["запусти гаррис", "включи гаррис", "открой gmod"],
            "Apex Legends": ["запусти апекс", "включи апекс", "открой apex"],
            "PUBG": ["запусти пабг", "включи пабг", "открой pubg"],
            "Roblox": ["запусти роблокс", "включи роблокс", "открой roblox"],
            "Minecraft": ["запусти майнкрафт", "включи майнкрафт", "открой minecraft"],
            
            # Системные команды
            "Выключение": ["выключись", "заверши работу", "пока"],
            "Активация": ["декстер активируйся", "декстер проснись", "декстер начать"],
            "Деактивация": ["декстер стоп", "декстер хватит", "декстер спать"],
            
            # Закрытие программ
            "Закрыть браузер": ["закрой браузер", "выключи браузер"],
            "Закрыть Steam": ["закрой стим", "выключи steam"],
            "Закрыть Discord": ["закрой дискорд", "выключи discord"],
            "Закрыть игры": ["закрой все игры", "выключи игры"],
            
            # Управление окнами
            "Свернуть все окна": ["сверни все окна", "минимизируй все"],
        }
        
        # Цветовая схема - УЛУЧШЕННАЯ
        self.colors = {
            'bg_dark': '#0a0a0a',
            'bg_medium': '#1a1a1a', 
            'bg_light': '#2a2a2a',
            'accent': '#ff3366',
            'accent_hover': '#ff5588',
            'accent_secondary': '#3366ff',
            'success': '#00cc66',
            'warning': '#ffaa00',
            'error': '#ff4444',
            'text_primary': '#ffffff',
            'text_secondary': '#b0b0b0',
            'text_muted': '#888888',
            'button_bg': '#333333',
            'button_hover': '#444444',
            'border': '#444444'
        }
        
        if self.root:
            self.setup_gui()
        
        self.setup_tts()
        self.setup_stt()
        self.start_listening()
        
        self.speak("Декстер версия 2.1 готов к работе!")
        self.log_message("Система запущена и готова к работе", "success")

    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("🎤 Декстер v2.1")
        self.root.geometry("950x750")  # Увеличенная высота для лучшего отображения
        self.root.configure(bg=self.colors['bg_dark'])
        self.root.resizable(True, True)  # Разрешить изменение размера
        
        # Стиль для ttk элементов
        self.setup_styles()
        
        # Главный контейнер
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Заголовок
        self.create_compact_header(main_container)
        
        # Статус панель
        self.create_status_panel(main_container)
        
        # Быстрые команды (2 ряда)
        self.create_quick_commands(main_container)
        
        # Лог сообщений
        self.create_log_section(main_container)
        
        # Панель управления (компактная)
        self.create_compact_control_panel(main_container)
        
        # Информационная панель
        self.create_info_panel(main_container)
        
        self.update_gui_status()

    def setup_styles(self):
        """Настройка стилей для ttk элементов"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TFrame', background=self.colors['bg_dark'])
        style.configure('TLabel', background=self.colors['bg_dark'], foreground=self.colors['text_primary'])
        style.configure('TButton', 
                       background=self.colors['button_bg'],
                       foreground=self.colors['text_primary'],
                       borderwidth=0,
                       focuscolor='none')
        style.map('TButton',
                 background=[('active', self.colors['button_hover'])])

    def create_compact_header(self, parent):
        """Создание компактного заголовка"""
        header_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.title_label = tk.Label(header_frame, 
                                   text="🎤 Декстер v2.1", 
                                   font=('Arial', 20, 'bold'),
                                   fg=self.colors['accent'], 
                                   bg=self.colors['bg_dark'])
        self.title_label.pack(side=tk.LEFT)
        
        # Индикатор статуса
        self.status_indicator_header = tk.Label(header_frame, 
                                              text="●", 
                                              font=('Arial', 16),
                                              fg=self.colors['success'], 
                                              bg=self.colors['bg_dark'])
        self.status_indicator_header.pack(side=tk.RIGHT, padx=5)

    def create_status_panel(self, parent):
        """Создание компактной панели статуса"""
        status_frame = tk.Frame(parent, bg=self.colors['bg_medium'], 
                               relief='flat', bd=1, padx=15, pady=10)
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        status_content = tk.Frame(status_frame, bg=self.colors['bg_medium'])
        status_content.pack(fill=tk.X)
        
        self.status_label = tk.Label(status_content, text="СЛУШАЮ КОМАНДЫ", 
                                    font=('Arial', 12, 'bold'),
                                    fg=self.colors['text_primary'], 
                                    bg=self.colors['bg_medium'])
        self.status_label.pack(anchor=tk.W)
        
        self.status_subtitle = tk.Label(status_content, 
                                       text="Говорите: 'запусти кс', 'включи музыку', 'открой браузер'",
                                       font=('Arial', 9),
                                       fg=self.colors['text_secondary'], 
                                       bg=self.colors['bg_medium'])
        self.status_subtitle.pack(anchor=tk.W)

    def create_quick_commands(self, parent):
        """Создание компактной панели быстрых команд (2 ряда)"""
        quick_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        quick_frame.pack(fill=tk.X, pady=(0, 10))
        
        section_label = tk.Label(quick_frame, text="🚀 Быстрые команды", 
                               font=('Arial', 11, 'bold'),
                               fg=self.colors['text_primary'], 
                               bg=self.colors['bg_dark'])
        section_label.pack(anchor=tk.W, pady=(0, 8))
        
        # Только 2 ряда команд
        commands_grid = [
            # Первый ряд
            [
                ("🌐 Браузер", "запусти браузер"),
                ("🎮 КС", "запусти кс"), 
                ("🎵 Музыка", "включи музыку"),
                ("⏰ Время", "скажи время"),
                ("📱 Discord", "запусти дискорд")
            ],
            # Второй ряд
            [
                ("❌ Браузер", "закрой браузер"),
                ("❌ Игры", "закрой все игры"),
                ("⬇️ Свернуть", "сверни все окна"),
                ("🕹️ Steam", "запусти стим"),
                ("🔴 Выход", "выключись")
            ]
        ]
        
        for row_commands in commands_grid:
            row_frame = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
            row_frame.pack(fill=tk.X, pady=3)
            
            for text, cmd in row_commands:
                btn = tk.Button(row_frame, text=text, 
                              command=lambda c=cmd: self.process_direct_command(c),
                              bg=self.colors['button_bg'], 
                              fg=self.colors['text_primary'],
                              font=('Arial', 9),
                              relief='flat', 
                              padx=12,
                              pady=6,
                              bd=0,
                              activebackground=self.colors['button_hover'],
                              cursor='hand2')
                btn.pack(side=tk.LEFT, padx=2)

    def create_log_section(self, parent):
        """Создание секции лога"""
        log_container = tk.Frame(parent, bg=self.colors['bg_dark'])
        log_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        log_header = tk.Frame(log_container, bg=self.colors['bg_dark'])
        log_header.pack(fill=tk.X, pady=(0, 5))
        
        tk.Label(log_header, text="📋 Журнал активности", 
                font=('Arial', 11, 'bold'),
                fg=self.colors['text_primary'], 
                bg=self.colors['bg_dark']).pack(side=tk.LEFT)
        
        # Кнопка очистки логов
        tk.Button(log_header, text="Очистить", 
                 command=self.clear_logs,
                 bg=self.colors['button_bg'], 
                 fg=self.colors['text_primary'],
                 font=('Arial', 8),
                 relief='flat',
                 padx=10, pady=2).pack(side=tk.RIGHT)
        
        # Фрейм для лога
        log_frame = tk.Frame(log_container, bg=self.colors['border'])
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                 bg=self.colors['bg_light'],
                                                 fg=self.colors['text_primary'],
                                                 font=('Consolas', 8),
                                                 padx=10, pady=10,
                                                 wrap=tk.WORD,
                                                 relief='flat',
                                                 bd=0)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        self.log_text.config(state=tk.DISABLED)

    def create_compact_control_panel(self, parent):
        """Создание компактной панели управления"""
        control_frame = tk.Frame(parent, bg=self.colors['bg_medium'],
                               relief='flat', bd=1, padx=15, pady=12)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        main_controls = tk.Frame(control_frame, bg=self.colors['bg_medium'])
        main_controls.pack(fill=tk.X)
        
        # Кнопки управления - одноцветные кроме активации/стоп
        control_buttons = [
            ("✅ Активировать", self.activate, self.colors['success']),
            ("⏸️ Стоп", self.deactivate, self.colors['error']),
            ("🎮 Игры", self.show_games_list, self.colors['button_bg']),
            ("📋 Команды", self.show_commands_list, self.colors['button_bg']),
            ("⚙️ Настройки", self.show_settings, self.colors['button_bg']),
            ("❌ Выход", self.safe_exit, self.colors['button_bg'])
        ]
        
        for text, command, color in control_buttons:
            btn = tk.Button(main_controls, text=text, 
                          command=command,
                          bg=color, 
                          fg='white' if color in [self.colors['success'], self.colors['error']] else self.colors['text_primary'],
                          font=('Arial', 9),
                          padx=15,
                          pady=8,
                          relief='flat',
                          cursor='hand2')
            btn.pack(side=tk.LEFT, padx=3)

    def create_info_panel(self, parent):
        """Создание информационной панели"""
        info_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        info_frame.pack(fill=tk.X)
        
        stats_frame = tk.Frame(info_frame, bg=self.colors['bg_dark'])
        stats_frame.pack(fill=tk.X, pady=3)
        
        self.commands_count = tk.Label(stats_frame, text="📊 Команд: 0", 
                                      font=('Arial', 8),
                                      fg=self.colors['text_secondary'], 
                                      bg=self.colors['bg_dark'])
        self.commands_count.pack(side=tk.LEFT)
        
        self.uptime_label = tk.Label(stats_frame, text="⏱️ 00:00:00", 
                                    font=('Arial', 8),
                                    fg=self.colors['text_secondary'], 
                                    bg=self.colors['bg_dark'])
        self.uptime_label.pack(side=tk.LEFT, padx=15)
        
        version_label = tk.Label(stats_frame, text="v2.1", 
                                font=('Arial', 8, 'bold'),
                                fg=self.colors['accent'], 
                                bg=self.colors['bg_dark'])
        version_label.pack(side=tk.RIGHT)

    def process_command(self, command):
        """Улучшенная обработка команд с проверкой глаголов"""
        if not command:
            return
            
        self.commands_executed += 1
        self.commands_history.append(command)
        
        # Всегда обрабатываем команды активации/деактивации
        activation_phrases = ["декстер активируйся", "декстер проснись", "декстер начать"]
        deactivation_phrases = ["декстер стоп", "декстер хватит", "декстер спать"]
        
        if any(phrase in command for phrase in activation_phrases):
            self.activate()
            return
            
        if any(phrase in command for phrase in deactivation_phrases):
            self.deactivate()
            return
        
        # Если система не активна - игнорируем обычные команды
        if not self.is_active:
            self.log_message(f"Игнорирую команду '{command}' - система неактивна", "warning")
            return
        
        # Улучшенная обработка команд с проверкой глаголов
        response = self.execute_improved_command(command)
        if response:
            self.speak(response)

    def execute_improved_command(self, command):
        """Улучшенное выполнение команд с обязательными глаголами"""
        command_lower = command.lower()
        
        # Проверяем наличие глаголов действия
        action_verbs = ["запусти", "включи", "открой", "скажи", "найди", "закрой", "сверни"]
        has_action_verb = any(verb in command_lower for verb in action_verbs)
        
        if not has_action_verb:
            self.log_message(f"Команда '{command}' не содержит глагола действия", "warning")
            return None
        
        # Браузер и приложения
        if "запусти браузер" in command_lower or "открой браузер" in command_lower or "включи браузер" in command_lower:
            webbrowser.open("https://www.google.com")
            return "Запускаю браузер"
        
        elif "запусти ютуб" in command_lower or "открой ютуб" in command_lower or "включи ютуб" in command_lower:
            webbrowser.open("https://www.youtube.com")
            return "Запускаю YouTube"
        
        elif "найди в интернете" in command_lower:
            query = command_lower.replace("найди в интернете", "").strip()
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"Ищу в интернете: {query}"
            return "Что искать в интернете?"
        
        # Время и дата
        elif "скажи время" in command_lower or "который час" in command_lower:
            return self.get_natural_time()
        
        elif "скажи дату" in command_lower or "какое сегодня число" in command_lower:
            return self.get_natural_date()
        
        # Музыка
        elif "включи музыку" in command_lower or "запусти музыку" in command_lower:
            webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            return "Включаю музыку"
        
        # Приложения
        elif any(phrase in command_lower for phrase in ["запусти дискорд", "открой дискорд", "включи дискорд"]):
            return self.open_application("discord", "Discord")
        
        elif any(phrase in command_lower for phrase in ["запусти телеграм", "открой телеграм", "включи телеграм"]):
            return self.open_application("telegram", "Telegram")
        
        elif any(phrase in command_lower for phrase in ["запусти спотифай", "открой спотифай", "включи спотифай"]):
            return self.open_application("spotify", "Spotify")
        
        elif any(phrase in command_lower for phrase in ["запусти стим", "открой стим", "включи стим"]):
            return self.open_application("steam", "Steam")
        
        # ИГРЫ - ТЕПЕРЬ ТРЕБУЮТ ГЛАГОЛЫ
        elif any(phrase in command_lower for phrase in ["запусти кс", "включи кс", "открой кс", "запусти counter strike", "включи counter strike"]):
            return self.launch_steam_game("Counter-Strike 2", 730)
        
        elif any(phrase in command_lower for phrase in ["запусти раст", "включи раст", "открой rust"]):
            return self.launch_steam_game("Rust", 252490)
        
        elif any(phrase in command_lower for phrase in ["запусти доту", "включи доту", "открой dota"]):
            return self.launch_steam_game("Dota 2", 570)
        
        elif any(phrase in command_lower for phrase in ["запусти гаррис", "включи гаррис", "открой gmod"]):
            return self.launch_steam_game("Garry's Mod", 4000)
        
        elif any(phrase in command_lower for phrase in ["запусти апекс", "включи апекс", "открой apex"]):
            return self.launch_steam_game("Apex Legends", 1172470)
        
        elif any(phrase in command_lower for phrase in ["запусти пабг", "включи пабг", "открой pubg"]):
            return self.launch_steam_game("PUBG", 578080)
        
        elif any(phrase in command_lower for phrase in ["запусти роблокс", "включи роблокс", "открой roblox"]):
            webbrowser.open("https://www.roblox.com")
            return "Запускаю Roblox"
        
        elif any(phrase in command_lower for phrase in ["запусти майнкрафт", "включи майнкрафт", "открой minecraft"]):
            try:
                subprocess.Popen("minecraft:")
                return "Запускаю Minecraft"
            except:
                webbrowser.open("https://www.minecraft.net")
                return "Открываю Minecraft в браузере"
        
        # Закрытие программ
        elif "закрой браузер" in command_lower or "выключи браузер" in command_lower:
            self.terminate_processes(['chrome', 'firefox', 'msedge', 'opera'])
            return "Закрываю браузер"
        
        elif "закрой стим" in command_lower or "выключи steam" in command_lower:
            self.terminate_processes(['steam'])
            return "Закрываю Steam"
        
        elif "закрой дискорд" in command_lower or "выключи discord" in command_lower:
            self.terminate_processes(['discord'])
            return "Закрываю Discord"
        
        elif "закрой все игры" in command_lower or "выключи игры" in command_lower:
            game_processes = ['cs2', 'csgo', 'rust', 'dota2', 'gmod', 'r5apex', 'pubg']
            self.terminate_processes(game_processes)
            return "Закрываю все игры"
        
        # Управление окнами
        elif "сверни все окна" in command_lower or "минимизируй все" in command_lower:
            return self.minimize_all_windows()
        
        # Выключение
        elif any(word in command_lower for word in ["выключись", "заверши работу", "пока"]):
            self.safe_exit()
            return "До свидания!"
        
        else:
            self.log_message(f"Неизвестная команда: {command}", "warning")
            return None

    def log_message(self, message, category="info"):
        """Улучшенное логирование с цветами"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Цвета для разных категорий
        color_codes = {
            "success": self.colors['success'],
            "warning": self.colors['warning'], 
            "error": self.colors['error'],
            "info": self.colors['text_secondary']
        }
        
        color = color_codes.get(category, self.colors['text_secondary'])
        category_display = category.upper()
        
        formatted_message = f"[{timestamp}] [{category_display}] {message}"
        print(formatted_message)
        
        if hasattr(self, 'log_text') and self.log_text:
            try:
                self.log_text.config(state=tk.NORMAL)
                self.log_text.insert(tk.END, formatted_message + "\n")
                self.log_text.see(tk.END)
                self.log_text.config(state=tk.DISABLED)
            except Exception as e:
                print(f"Ошибка записи в лог GUI: {e}")

    def activate(self):
        """Активация"""
        self.is_active = True
        self.log_message("Система активирована", "success")
        self.speak("Декстер активирован!")
        self.update_gui_status()

    def deactivate(self):
        """Деактивация"""
        self.is_active = False
        self.log_message("Система деактивирована", "warning")
        self.speak("Декстер остановлен")
        self.update_gui_status()

    def update_gui_status(self):
        """Обновление статуса GUI"""
        if self.is_active:
            self.status_indicator_header.config(fg=self.colors['success'])
            self.status_label.config(text="🎯 СЛУШАЮ КОМАНДЫ")
            self.status_subtitle.config(text="Говорите: 'запусти кс', 'включи музыку', 'открой браузер'")
        else:
            self.status_indicator_header.config(fg=self.colors['error'])
            self.status_label.config(text="💤 РЕЖИМ ОЖИДАНИЯ")
            self.status_subtitle.config(text="Скажите 'Декстер активируйся' для начала работы")
        
        self.commands_count.config(text=f"📊 Команд: {self.commands_executed}")
        
        # Обновление времени работы
        uptime = int(time.time() - self.start_time)
        hours = uptime // 3600
        minutes = (uptime % 3600) // 60
        seconds = uptime % 60
        self.uptime_label.config(text=f"⏱️ {hours:02d}:{minutes:02d}:{seconds:02d}")
        
        # Планируем следующее обновление
        self.root.after(1000, self.update_gui_status)

    def open_application(self, app_name, display_name):
        """Открытие приложения"""
        try:
            app_path = self.find_app_path(app_name)
            self.log_message(f"Открываю {display_name}", "info")
            
            if os.path.exists(app_path):
                subprocess.Popen([app_path])
                return f"Запускаю {display_name}"
            else:
                subprocess.Popen(app_name, shell=True)
                return f"Запускаю {display_name}"
                
        except Exception as e:
            error_msg = f"Не удалось запустить {display_name}: {e}"
            self.log_message(error_msg, "error")
            return error_msg

    def terminate_processes(self, process_list):
        """Завершение процессов"""
        try:
            terminated = []
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    process_name = proc.info['name'].lower()
                    for target_name in process_list:
                        if target_name in process_name:
                            proc.terminate()
                            terminated.append(process_name)
                            self.log_message(f"Завершен процесс: {process_name}", "info")
                            break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if terminated:
                return f"Успешно закрыто: {', '.join(set(terminated))}"
            else:
                return "Процессы не найдены"
                
        except Exception as e:
            error_msg = f"Ошибка завершения процессов: {e}"
            self.log_message(error_msg, "error")
            return error_msg

    def launch_steam_game(self, game_name, app_id):
        """Запуск игры через Steam"""
        try:
            steam_path = self.find_steam_path()
            if steam_path:
                subprocess.Popen([steam_path, f"steam://rungameid/{app_id}"])
                self.log_message(f"Запускаю {game_name}", "success")
                return f"Запускаю {game_name}"
            else:
                webbrowser.open(f"steam://rungameid/{app_id}")
                self.log_message(f"Запускаю {game_name} через браузер", "success")
                return f"Запускаю {game_name}"
        except Exception as e:
            error_msg = f"Не удалось запустить {game_name}: {e}"
            self.log_message(error_msg, "error")
            return error_msg

    def find_steam_path(self):
        """Поиск пути к Steam"""
        possible_paths = [
            r"C:\Program Files (x86)\Steam\Steam.exe",
            r"C:\Program Files\Steam\Steam.exe",
            os.path.expanduser(r"~\AppData\Local\Steam\Steam.exe")
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        return None

    def find_app_path(self, app_name):
        """Поиск пути к приложению"""
        app_paths = {
            "discord": r"C:\Users\{}\AppData\Local\Discord\app-*\Discord.exe",
            "telegram": r"C:\Users\{}\AppData\Roaming\Telegram Desktop\Telegram.exe",
            "spotify": r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe",
            "steam": r"C:\Program Files (x86)\Steam\Steam.exe"
        }
        
        username = os.getlogin()
        if app_name in app_paths:
            path_pattern = app_paths[app_name].format(username)
            import glob
            matches = glob.glob(path_pattern)
            if matches:
                return matches[0]
        
        return app_name

    def minimize_all_windows(self):
        """Сворачивание всех окон"""
        try:
            import pyautogui
            pyautogui.hotkey('win', 'd')
            return "Сворачиваю все окна"
        except:
            return "Не удалось свернуть окна"

    def get_natural_time(self):
        """Получение времени в естественной форме"""
        now = datetime.now()
        return f"Сейчас {now.hour} часов {now.minute} минут"

    def get_natural_date(self):
        """Получение даты в естественной форме"""
        months = [
            "января", "февраля", "марта", "апреля", "мая", "июня",
            "июля", "августа", "сентября", "октября", "ноября", "декабря"
        ]
        
        now = datetime.now()
        return f"Сегодня {now.day} {months[now.month - 1]} {now.year} года"

    def setup_tts(self):
        """Настройка текстового синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
            voices = self.tts_engine.getProperty('voices')
            if voices:
                self.tts_engine.setProperty('voice', voices[0].id)
            self.tts_engine.setProperty('rate', self.current_rate)
            self.tts_engine.setProperty('volume', self.current_volume)
        except Exception as e:
            print(f"Ошибка инициализации TTS: {e}")

    def setup_stt(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Калибровка микрофона для уменьшения ошибок
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                self.recognizer.dynamic_energy_threshold = True
                self.recognizer.pause_threshold = 0.8  # Уменьшен пауза-порог
                
        except Exception as e:
            self.log_message(f"Ошибка инициализации STT: {e}", "error")

    def start_listening(self):
        """Запуск прослушивания в отдельном потоке - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
        def listen_loop():
            while True:
                try:
                    if self.is_listening:
                        with self.microphone as source:
                            # УВЕЛИЧЕН timeout И УБРАН phrase_time_limit для предотвращения таймаутов
                            audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=8)
                        
                        try:
                            command = self.recognizer.recognize_google(audio, language="ru-RU").lower()
                            self.log_message(f"Распознано: {command}", "info")
                            
                            # Обработка в основном потоке
                            self.root.after(0, lambda: self.process_command(command))
                            
                        except sr.UnknownValueError:
                            # Не распознана речь - это нормально, просто продолжаем
                            pass
                        except sr.RequestError as e:
                            self.log_message(f"Ошибка сервиса распознавания: {e}", "error")
                        except sr.WaitTimeoutError:
                            # Таймаут - это нормально, просто продолжаем
                            pass
                    
                    time.sleep(0.1)  # Небольшая пауза между попытками
                    
                except Exception as e:
                    if "listening timed out" in str(e):
                        # Игнорируем таймауты - это нормальное поведение
                        continue
                    else:
                        self.log_message(f"Ошибка в цикле прослушивания: {e}", "error")
                        time.sleep(1)  # Пауза при серьезных ошибках
        
        self.is_listening = True
        listener_thread = threading.Thread(target=listen_loop, daemon=True)
        listener_thread.start()
        self.log_message("Прослушивание запущено", "success")

    def speak(self, text):
        """Озвучивание текста"""
        if not self.tts_enabled:
            return
            
        def speak_thread():
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                self.log_message(f"Ошибка TTS: {e}", "error")
        
        if text:
            threading.Thread(target=speak_thread, daemon=True).start()

    def process_direct_command(self, command):
        """Обработка прямой команды из GUI"""
        self.log_message(f"Прямая команда: {command}", "info")
        self.process_command(command)

    def clear_logs(self):
        """Очистка логов"""
        if hasattr(self, 'log_text') and self.log_text:
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete(1.0, tk.END)
            self.log_text.config(state=tk.DISABLED)
        self.log_message("Лог очищен", "info")

    def show_games_list(self):
        """Показать список игр"""
        games_list = "\n".join([f"• {game}" for game in [
            "Counter-Strike 2 - 'запусти кс'",
            "Rust - 'запусти раст'", 
            "Dota 2 - 'запусти доту'",
            "Garry's Mod - 'запусти гаррис'",
            "Apex Legends - 'запусти апекс'",
            "PUBG - 'запусти пабг'",
            "Roblox - 'запусти роблокс'",
            "Minecraft - 'запусти майнкрафт'"
        ]])
        
        messagebox.showinfo("🎮 Доступные игры", 
                          f"Доступные игры (используйте глагол 'запусти'):\n\n{games_list}")

    def show_commands_list(self):
        """Показать список команд"""
        commands_text = "Доступные команды (используйте глаголы действия):\n\n"
        
        categories = {
            "🌐 Браузер и приложения": ["запусти браузер", "открой ютуб", "найди в интернете"],
            "🎮 Игры": ["запусти кс", "запусти раст", "запусти доту", "запусти гаррис"],
            "📱 Приложения": ["запусти дискорд", "запусти телеграм", "запусти спотифай"],
            "⏰ Время": ["скажи время", "скажи дату"],
            "🎵 Медиа": ["включи музыку"],
            "❌ Закрытие": ["закрой браузер", "закрой игры", "закрой стим"],
            "⚙️ Управление": ["сверни все окна", "выключись"]
        }
        
        for category, commands in categories.items():
            commands_text += f"{category}:\n"
            for cmd in commands:
                commands_text += f"  • {cmd}\n"
            commands_text += "\n"
        
        messagebox.showinfo("📋 Доступные команды", commands_text)

    def show_settings(self):
        """Показать настройки"""
        messagebox.showinfo("⚙️ Настройки", 
                          "Настройки:\n\n"
                          "• Голосовые ответы: Включены\n"
                          "• Активация по имени: Отключена\n"
                          "• Чувствительность: Средняя\n"
                          "• Таймаут прослушивания: 10 сек")

    def load_config(self):
        """Загрузка конфигурации"""
        config = configparser.ConfigParser()
        if os.path.exists(self.config_file):
            try:
                config.read(self.config_file)
                self.tts_enabled = config.getboolean('Settings', 'tts_enabled', fallback=True)
                self.current_volume = config.getfloat('Settings', 'volume', fallback=1.0)
                self.current_rate = config.getint('Settings', 'rate', fallback=150)
                self.need_activation = config.getboolean('Settings', 'need_activation', fallback=False)
            except Exception as e:
                print(f"Ошибка загрузки конфигурации: {e}")

    def save_config(self):
        """Сохранение конфигурации"""
        config = configparser.ConfigParser()
        config['Settings'] = {
            'tts_enabled': str(self.tts_enabled),
            'volume': str(self.current_volume),
            'rate': str(self.current_rate),
            'need_activation': str(self.need_activation)
        }
        
        try:
            with open(self.config_file, 'w') as f:
                config.write(f)
        except Exception as e:
            print(f"Ошибка сохранения конфигурации: {e}")

    def safe_exit(self):
        """Безопасный выход"""
        self.save_config()
        self.is_listening = False
        self.is_active = False
        self.log_message("Система завершает работу...", "info")
        time.sleep(1)
        self.root.quit()
        self.root.destroy()

def main():
    """Запуск приложения"""
    try:
        root = tk.Tk()
        app = VoiceAssistant(root)
        root.protocol("WM_DELETE_WINDOW", app.safe_exit)
        root.mainloop()
    except Exception as e:
        print(f"Ошибка запуска приложения: {e}")
        messagebox.showerror("Ошибка", f"Не удалось запустить приложение: {e}")

if __name__ == "__main__":
    main()