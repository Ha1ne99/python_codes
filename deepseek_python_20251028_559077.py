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
            "Поиск": ["найди", "поиск", "найди в интернете"],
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
            
            # Игры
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
            "Активация": ["декстер привет", "декстер активируйся", "декстер проснись", "декстер начать", "декстер слушай"],
            "Деактивация": ["декстер стоп", "декстер хватит", "декстер спать", "декстер хватит", "декстер молчи"],
            
            # Закрытие программ
            "Закрыть браузер": ["закрой браузер", "выключи браузер"],
            "Закрыть Steam": ["закрой стим", "выключи steam"],
            "Закрыть Discord": ["закрой дискорд", "выключи discord"],
            "Закрыть игры": ["закрой все игры", "выключи игры"],
            
            # Управление окнами
            "Свернуть все окна": ["сверни все окна", "минимизируй все"],
        }
        
        # Цветовая схема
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
        self.root.geometry("1000x800")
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
        
        title_label = tk.Label(header_frame, text="🎤 Декстер v2.1", 
                              font=('Arial', 24, 'bold'), 
                              fg=self.colors['accent'], bg=self.colors['bg_dark'])
        title_label.pack(side=tk.LEFT)
        
        self.status_indicator_header = tk.Label(header_frame, text="●", 
                                              font=('Arial', 20),
                                              fg=self.colors['success'], 
                                              bg=self.colors['bg_dark'])
        self.status_indicator_header.pack(side=tk.RIGHT, padx=10)

    def create_status_panel(self, parent):
        """Создание панели статуса"""
        status_frame = tk.Frame(parent, bg=self.colors['bg_medium'], 
                               relief='flat', bd=1, padx=20, pady=15)
        status_frame.pack(fill=tk.X, pady=(0, 15))
        
        status_content = tk.Frame(status_frame, bg=self.colors['bg_medium'])
        status_content.pack(fill=tk.X)
        
        self.status_label = tk.Label(status_content, text="СИСТЕМА АКТИВНА", 
                                    font=('Arial', 14, 'bold'),
                                    fg=self.colors['text_primary'], 
                                    bg=self.colors['bg_medium'])
        self.status_label.pack(anchor=tk.W)
        
        self.status_subtitle = tk.Label(status_content, 
                                       text="Говорите команды: 'запусти кс', 'включи музыку', 'открой браузер'",
                                       font=('Arial', 10),
                                       fg=self.colors['text_secondary'], 
                                       bg=self.colors['bg_medium'])
        self.status_subtitle.pack(anchor=tk.W)

    def create_quick_commands(self, parent):
        """Создание панели быстрых команд"""
        quick_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        quick_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(quick_frame, text="🚀 Быстрые команды", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W, pady=(0, 10))
        
        # Два ряда команд
        commands_grid = [
            [
                ("🌐 Браузер", "запусти браузер"),
                ("🎮 Запусти КС", "запусти кс"), 
                ("🎵 Включи музыку", "включи музыку"),
                ("⏰ Скажи время", "скажи время"),
                ("📱 Discord", "запусти дискорд")
            ],
            [
                ("🎵 Spotify", "запусти спотифай"),
                ("🕹️ Steam", "запусти стим"),
                ("📱 Telegram", "запусти телеграм"),
                ("❌ Закрой всё", "закрой все игры"),
                ("🔴 Выключись", "выключись")
            ]
        ]
        
        for row_commands in commands_grid:
            row_frame = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
            row_frame.pack(fill=tk.X, pady=5)
            
            for text, cmd in row_commands:
                btn = tk.Button(row_frame, text=text, 
                              command=lambda c=cmd: self.process_direct_command(c),
                              bg=self.colors['button_bg'], 
                              fg=self.colors['text_primary'],
                              font=('Arial', 9), 
                              relief='flat', 
                              padx=15, 
                              pady=8,
                              bd=0,
                              activebackground=self.colors['button_hover'],
                              cursor='hand2')
                btn.pack(side=tk.LEFT, padx=3)

    def create_log_section(self, parent):
        """Создание секции лога"""
        log_container = tk.Frame(parent, bg=self.colors['bg_dark'])
        log_container.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        log_header = tk.Frame(log_container, bg=self.colors['bg_dark'])
        log_header.pack(fill=tk.X, pady=(0, 8))
        
        tk.Label(log_header, text="📋 Журнал активности", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], 
                bg=self.colors['bg_dark']).pack(side=tk.LEFT)
        
        # Кнопка очистки логов
        tk.Button(log_header, text="Очистить логи", 
                 command=self.clear_logs,
                 bg=self.colors['button_bg'], 
                 fg=self.colors['text_primary'],
                 font=('Arial', 8),
                 relief='flat',
                 padx=10, pady=3).pack(side=tk.RIGHT)
        
        # Фрейм для лога
        log_frame = tk.Frame(log_container, bg=self.colors['border'])
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                 bg=self.colors['bg_light'],
                                                 fg=self.colors['text_primary'],
                                                 font=('Consolas', 9),
                                                 padx=15, pady=15,
                                                 wrap=tk.WORD,
                                                 relief='flat',
                                                 bd=0)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        self.log_text.config(state=tk.DISABLED)

    def create_control_panel(self, parent):
        """Создание панели управления с округлыми кнопками"""
        control_frame = tk.Frame(parent, bg=self.colors['bg_medium'],
                               relief='flat', bd=1, padx=20, pady=20)
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        main_controls = tk.Frame(control_frame, bg=self.colors['bg_medium'])
        main_controls.pack(fill=tk.X)
        
        # Стилизованные кнопки с разными цветами
        control_buttons = [
            ("✅ Активировать", self.activate, self.colors['success']),
            ("⏸️ Остановить", self.deactivate, self.colors['error']),
            ("🎮 Игры", self.show_games_list, self.colors['accent']),
            ("📋 Команды", self.show_commands_list, self.colors['accent_secondary']),
            ("⚙️ Настройки", self.show_settings, self.colors['warning']),
            ("❌ Выход", self.safe_exit, self.colors['button_bg'])
        ]
        
        for text, command, color in control_buttons:
            btn = tk.Button(main_controls, text=text, 
                          command=command,
                          bg=color, 
                          fg='white',
                          font=('Arial', 10, 'bold'), 
                          padx=20, 
                          pady=10,
                          relief='flat',
                          bd=0,
                          cursor='hand2')
            btn.pack(side=tk.LEFT, padx=5)

    def create_info_panel(self, parent):
        """Создание информационной панели"""
        info_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        info_frame.pack(fill=tk.X)
        
        stats_frame = tk.Frame(info_frame, bg=self.colors['bg_dark'])
        stats_frame.pack(fill=tk.X, pady=5)
        
        self.commands_count = tk.Label(stats_frame, text="📊 Команд выполнено: 0", 
                                      font=('Arial', 9),
                                      fg=self.colors['text_secondary'], 
                                      bg=self.colors['bg_dark'])
        self.commands_count.pack(side=tk.LEFT)
        
        self.uptime_label = tk.Label(stats_frame, text="⏱️ Время работы: 00:00:00", 
                                    font=('Arial', 9),
                                    fg=self.colors['text_secondary'], 
                                    bg=self.colors['bg_dark'])
        self.uptime_label.pack(side=tk.LEFT, padx=20)
        
        version_label = tk.Label(stats_frame, text="🚀 Dexter v2.1", 
                                font=('Arial', 9, 'bold'),
                                fg=self.colors['accent'], 
                                bg=self.colors['bg_dark'])
        version_label.pack(side=tk.RIGHT)

    def process_command(self, command):
        """Обработка команд"""
        if not command:
            return
            
        self.commands_executed += 1
        self.commands_history.append(command)
        
        # Команды активации/деактивации (работают всегда)
        activation_phrases = [
            "декстер привет", "декстер активируйся", "декстер проснись", 
            "декстер начать", "декстер слушай"
        ]
        deactivation_phrases = [
            "декстер стоп", "декстер хватит", "декстер спать", 
            "декстер молчи", "декстер остановись"
        ]
        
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
        
        # Обработка команд
        response = self.execute_command(command)
        if response:
            self.speak(response)

    def execute_command(self, command):
        """Выполнение команд"""
        command_lower = command.lower()
        
        # Браузер
        if any(phrase in command_lower for phrase in ["запусти браузер", "открой браузер", "включи браузер"]):
            webbrowser.open("https://www.google.com")
            return "Открываю браузер"
        
        # YouTube
        elif any(phrase in command_lower for phrase in ["запусти ютуб", "открой ютуб", "включи ютуб"]):
            webbrowser.open("https://www.youtube.com")
            return "Открываю YouTube"
        
        # Поиск в интернете
        elif any(phrase in command_lower for phrase in ["найди", "поиск", "найди в интернете"]):
            # Извлекаем поисковый запрос
            query = command_lower
            for trigger in ["найди", "поиск", "найди в интернете"]:
                query = query.replace(trigger, "").strip()
            
            if query and len(query) > 2:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"Ищу в интернете: {query}"
            else:
                webbrowser.open("https://www.google.com")
                return "Открываю поиск в браузере"
        
        # Время
        elif any(phrase in command_lower for phrase in ["скажи время", "который час", "сколько времени"]):
            return self.get_natural_time()
        
        # Дата
        elif any(phrase in command_lower for phrase in ["скажи дату", "какое сегодня число"]):
            return self.get_natural_date()
        
        # Музыка
        elif any(phrase in command_lower for phrase in ["включи музыку", "запусти музыку"]):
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
        
        elif any(phrase in command_lower for phrase in ["запусти обс", "открой обс", "включи obs"]):
            return self.open_application("obs", "OBS Studio")
        
        elif any(phrase in command_lower for phrase in ["запусти юнити", "открой юнити", "включи unity"]):
            return self.open_application("unity", "Unity")
        
        # Игры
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
                # Попытка запуска Minecraft через приложение
                subprocess.Popen("minecraft:", shell=True)
                return "Запускаю Minecraft"
            except:
                # Если не получилось, открываем в браузере
                webbrowser.open("https://www.minecraft.net")
                return "Открываю Minecraft в браузере"
        
        # Закрытие программ
        elif any(phrase in command_lower for phrase in ["закрой браузер", "выключи браузер"]):
            result = self.terminate_processes(['chrome', 'firefox', 'msedge', 'opera', 'browser'])
            return result
        
        elif any(phrase in command_lower for phrase in ["закрой стим", "выключи steam"]):
            result = self.terminate_processes(['steam'])
            return result
        
        elif any(phrase in command_lower for phrase in ["закрой дискорд", "выключи discord"]):
            result = self.terminate_processes(['discord'])
            return result
        
        elif any(phrase in command_lower for phrase in ["закрой все игры", "выключи игры"]):
            game_processes = ['cs2', 'csgo', 'rust', 'dota2', 'gmod', 'r5apex', 'pubg', 'javaw']
            result = self.terminate_processes(game_processes)
            return result
        
        # Управление окнами
        elif any(phrase in command_lower for phrase in ["сверни все окна", "минимизируй все"]):
            return self.minimize_all_windows()
        
        # Выключение
        elif any(phrase in command_lower for phrase in ["выключись", "заверши работу", "пока"]):
            self.safe_exit()
            return "До свидания!"
        
        else:
            self.log_message(f"Неизвестная команда: {command}", "warning")
            return "Не понял команду. Попробуйте еще раз."

    def open_application(self, app_name, display_name):
        """Открытие приложения"""
        try:
            self.log_message(f"Пытаюсь открыть {display_name}", "info")
            
            # Простые команды для запуска приложений
            app_commands = {
                'discord': ['discord'],
                'telegram': ['telegram'],
                'spotify': ['spotify'],
                'steam': ['steam'],
                'obs': ['obs64'],
                'unity': ['unityhub']
            }
            
            if app_name in app_commands:
                command = app_commands[app_name]
                subprocess.Popen(command, shell=True)
                return f"Запускаю {display_name}"
            else:
                # Пытаемся запустить по имени
                subprocess.Popen(app_name, shell=True)
                return f"Запускаю {display_name}"
                
        except Exception as e:
            error_msg = f"Не удалось запустить {display_name}: {e}"
            self.log_message(error_msg, "error")
            return error_msg

    def launch_steam_game(self, game_name, app_id):
        """Запуск игры через Steam"""
        try:
            # Формируем steam:// ссылку
            steam_url = f"steam://rungameid/{app_id}"
            webbrowser.open(steam_url)
            self.log_message(f"Запускаю {game_name} (AppID: {app_id})", "success")
            return f"Запускаю {game_name}"
        except Exception as e:
            error_msg = f"Не удалось запустить {game_name}: {e}"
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

    def minimize_all_windows(self):
        """Сворачивание всех окон"""
        try:
            import pyautogui
            pyautogui.hotkey('win', 'd')
            return "Сворачиваю все окна"
        except Exception as e:
            self.log_message(f"Ошибка при сворачивании окон: {e}", "error")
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

    def log_message(self, message, category="info"):
        """Логирование сообщений"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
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
        """Активация помощника"""
        self.is_active = True
        self.log_message("Система активирована", "success")
        self.speak("Декстер активирован! Слушаю ваши команды.")
        self.update_gui_status()

    def deactivate(self):
        """Деактивация помощника"""
        self.is_active = False
        self.log_message("Система деактивирована", "warning")
        self.speak("Декстер переходит в режим ожидания.")
        self.update_gui_status()

    def update_gui_status(self):
        """Обновление статуса GUI"""
        if self.is_active:
            self.status_indicator_header.config(fg=self.colors['success'])
            self.status_label.config(text="СИСТЕМА АКТИВНА")
            self.status_subtitle.config(text="Говорите команды: 'запусти кс', 'включи музыку', 'открой браузер'")
        else:
            self.status_indicator_header.config(fg=self.colors['error'])
            self.status_label.config(text="СИСТЕМА НЕАКТИВНА")
            self.status_subtitle.config(text="Скажите 'Декстер привет' для активации")
        
        self.commands_count.config(text=f"📊 Команд выполнено: {self.commands_executed}")
        
        # Обновление времени работы
        uptime = int(time.time() - self.start_time)
        hours = uptime // 3600
        minutes = (uptime % 3600) // 60
        seconds = uptime % 60
        self.uptime_label.config(text=f"⏱️ Время работы: {hours:02d}:{minutes:02d}:{seconds:02d}")
        
        self.root.after(1000, self.update_gui_status)

    def setup_tts(self):
        """Настройка синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
            voices = self.tts_engine.getProperty('voices')
            if voices:
                self.tts_engine.setProperty('voice', voices[0].id)
            self.tts_engine.setProperty('rate', self.current_rate)
            self.tts_engine.setProperty('volume', self.current_volume)
        except Exception as e:
            self.log_message(f"Ошибка инициализации TTS: {e}", "error")

    def setup_stt(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
        except Exception as e:
            self.log_message(f"Ошибка инициализации STT: {e}", "error")

    def start_listening(self):
        """Запуск прослушивания"""
        def listen_loop():
            while True:
                try:
                    with self.microphone as source:
                        audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                    
                    try:
                        command = self.recognizer.recognize_google(audio, language="ru-RU").lower()
                        self.log_message(f"Распознано: {command}", "info")
                        self.root.after(0, lambda: self.process_command(command))
                        
                    except sr.UnknownValueError:
                        pass
                    except sr.RequestError as e:
                        self.log_message(f"Ошибка распознавания: {e}", "error")
                    
                except sr.WaitTimeoutError:
                    pass
                except Exception as e:
                    self.log_message(f"Ошибка прослушивания: {e}", "error")
                    time.sleep(1)
        
        self.is_listening = True
        listener_thread = threading.Thread(target=listen_loop, daemon=True)
        listener_thread.start()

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
        self.log_message("Логи очищены", "info")

    def show_games_list(self):
        """Показать список игр"""
        games_window = tk.Toplevel(self.root)
        games_window.title("🎮 Доступные игры")
        games_window.geometry("500x400")
        games_window.configure(bg=self.colors['bg_dark'])
        games_window.resizable(False, False)
        
        # Заголовок
        title_frame = tk.Frame(games_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(title_frame, text="🎮 Доступные игры", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()
        
        # Список игр
        games_list = tk.Frame(games_window, bg=self.colors['bg_dark'])
        games_list.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        games = [
            "Counter-Strike 2 - 'запусти кс'",
            "Rust - 'запусти раст'", 
            "Dota 2 - 'запусти доту'",
            "Garry's Mod - 'запусти гаррис'",
            "Apex Legends - 'запусти апекс'",
            "PUBG - 'запусти пабг'",
            "Roblox - 'запусти роблокс'",
            "Minecraft - 'запусти майнкрафт'"
        ]
        
        for game in games:
            game_label = tk.Label(games_list, text=f"• {game}", 
                                 font=('Arial', 10),
                                 fg=self.colors['text_primary'], 
                                 bg=self.colors['bg_dark'],
                                 justify=tk.LEFT)
            game_label.pack(anchor=tk.W, pady=2)
        
        # Кнопка закрытия
        close_btn = tk.Button(games_window, text="Закрыть", 
                             command=games_window.destroy,
                             bg=self.colors['button_bg'], 
                             fg=self.colors['text_primary'],
                             font=('Arial', 10),
                             padx=20, pady=5)
        close_btn.pack(pady=10)

    def show_commands_list(self):
        """Показать список команд"""
        commands_window = tk.Toplevel(self.root)
        commands_window.title("📋 Все команды")
        commands_window.geometry("600x500")
        commands_window.configure(bg=self.colors['bg_dark'])
        commands_window.resizable(False, False)
        
        # Заголовок
        title_frame = tk.Frame(commands_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(title_frame, text="📋 Все команды", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()
        
        # Контейнер с прокруткой
        container = tk.Frame(commands_window, bg=self.colors['bg_dark'])
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Canvas и Scrollbar
        canvas = tk.Canvas(container, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_dark'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Категории команд
        categories = {
            "🌐 Браузер и приложения": [
                "запусти браузер", "открой ютуб", "найди [запрос]",
                "запусти дискорд", "запусти телеграм", "запусти спотифай",
                "запусти стим", "запусти обс", "запусти юнити"
            ],
            "🎮 Игры": [
                "запусти кс", "запусти раст", "запусти доту",
                "запусти гаррис", "запусти апекс", "запусти пабг",
                "запусти роблокс", "запусти майнкрафт"
            ],
            "⏰ Система": [
                "скажи время", "скажи дату", "включи музыку",
                "сверни все окна"
            ],
            "❌ Закрытие": [
                "закрой браузер", "закрой стим", "закрой дискорд",
                "закрой все игры"
            ],
            "🎯 Управление": [
                "декстер привет", "декстер стоп", "выключись"
            ]
        }
        
        for category, commands in categories.items():
            # Категория
            cat_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_dark'])
            cat_frame.pack(fill=tk.X, pady=(15, 5))
            
            tk.Label(cat_frame, text=category, 
                    font=('Arial', 13, 'bold'),
                    fg=self.colors['accent'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
            
            # Команды категории
            for cmd in commands:
                cmd_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], 
                                    relief='flat', bd=1, padx=10, pady=6)
                cmd_frame.pack(fill=tk.X, pady=2)
                
                tk.Label(cmd_frame, text=f"🗣️ {cmd}", 
                        font=('Arial', 9),
                        fg=self.colors['text_primary'], 
                        bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Кнопка закрытия
        close_btn = tk.Button(commands_window, text="Закрыть", 
                             command=commands_window.destroy,
                             bg=self.colors['button_bg'], 
                             fg=self.colors['text_primary'],
                             font=('Arial', 10),
                             padx=20, pady=5)
        close_btn.pack(pady=10)

    def show_settings(self):
        """Окно настроек"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("⚙️ Настройки Декстера")
        settings_window.geometry("500x400")
        settings_window.configure(bg=self.colors['bg_dark'])
        settings_window.resizable(False, False)
        
        # Заголовок
        title_frame = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(title_frame, text="⚙️ Настройки Декстера", 
                font=('Arial', 18, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()
        
        # Основные настройки
        settings_frame = tk.Frame(settings_window, bg=self.colors['bg_medium'], padx=20, pady=20)
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Настройка TTS
        tts_frame = tk.Frame(settings_frame, bg=self.colors['bg_medium'])
        tts_frame.pack(fill=tk.X, pady=10)
        
        self.tts_var = tk.BooleanVar(value=self.tts_enabled)
        tts_check = tk.Checkbutton(tts_frame, text="Включить голосовые ответы", 
                                  variable=self.tts_var,
                                  command=self.toggle_tts,
                                  font=('Arial', 11),
                                  fg=self.colors['text_primary'], 
                                  bg=self.colors['bg_medium'],
                                  selectcolor=self.colors['bg_light'])
        tts_check.pack(anchor=tk.W)
        
        # Настройка активации
        activation_frame = tk.Frame(settings_frame, bg=self.colors['bg_medium'])
        activation_frame.pack(fill=tk.X, pady=10)
        
        self.activation_var = tk.BooleanVar(value=self.need_activation)
        activation_check = tk.Checkbutton(activation_frame, 
                                        text="Требовать активацию по имени", 
                                        variable=self.activation_var,
                                        command=self.toggle_activation,
                                        font=('Arial', 11),
                                        fg=self.colors['text_primary'], 
                                        bg=self.colors['bg_medium'],
                                        selectcolor=self.colors['bg_light'])
        activation_check.pack(anchor=tk.W)
        
        # Громкость
        volume_frame = tk.Frame(settings_frame, bg=self.colors['bg_medium'])
        volume_frame.pack(fill=tk.X, pady=15)
        
        tk.Label(volume_frame, text="Громкость:", 
                font=('Arial', 11),
                fg=self.colors['text_primary'], 
                bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        self.volume_scale = tk.Scale(volume_frame, from_=0.0, to=1.0, resolution=0.1,
                                   orient=tk.HORIZONTAL, command=self.change_volume,
                                   bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                                   troughcolor=self.colors['bg_light'],
                                   length=300)
        self.volume_scale.set(self.current_volume)
        self.volume_scale.pack(fill=tk.X, pady=5)
        
        # Скорость речи
        rate_frame = tk.Frame(settings_frame, bg=self.colors['bg_medium'])
        rate_frame.pack(fill=tk.X, pady=15)
        
        tk.Label(rate_frame, text="Скорость речи:", 
                font=('Arial', 11),
                fg=self.colors['text_primary'], 
                bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        self.rate_scale = tk.Scale(rate_frame, from_=100, to=300, resolution=10,
                                 orient=tk.HORIZONTAL, command=self.change_rate,
                                 bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                                 troughcolor=self.colors['bg_light'],
                                 length=300)
        self.rate_scale.set(self.current_rate)
        self.rate_scale.pack(fill=tk.X, pady=5)
        
        # Кнопки
        button_frame = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        button_frame.pack(fill=tk.X, pady=20)
        
        tk.Button(button_frame, text="Сохранить", 
                 command=lambda: self.save_settings(settings_window),
                 bg=self.colors['success'], fg='white',
                 font=('Arial', 11, 'bold'), padx=20, pady=8).pack(side=tk.RIGHT, padx=10)
        
        tk.Button(button_frame, text="Закрыть", 
                 command=settings_window.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                 font=('Arial', 11), padx=20, pady=8).pack(side=tk.RIGHT, padx=10)

    def toggle_tts(self):
        """Включение/выключение озвучки"""
        self.tts_enabled = self.tts_var.get()
        self.config['Settings']['tts_enabled'] = str(self.tts_enabled)
        status = "включена" if self.tts_enabled else "выключена"
        self.log_message(f"Озвучка {status}", "info")

    def toggle_activation(self):
        """Включение/выключение активации по имени"""
        self.need_activation = self.activation_var.get()
        self.config['Settings']['activation_required'] = str(self.need_activation)
        status = "включена" if self.need_activation else "выключена"
        self.log_message(f"Активация по имени {status}", "info")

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
            self.log_message("Настройки сохранены", "success")
            messagebox.showinfo("Успех", "Настройки успешно сохранены!")
            window.destroy()
        except Exception as e:
            self.log_message(f"Ошибка сохранения настроек: {e}", "error")
            messagebox.showerror("Ошибка", f"Не удалось сохранить настройки: {e}")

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
                'tts_enabled': 'True',
                'volume': '1.0',
                'rate': '150',
                'activation_required': 'False'
            }
            self.save_config()

    def save_config(self):
        """Сохранение конфигурации"""
        with open(self.config_file, 'w', encoding='utf-8') as configfile:
            self.config.write(configfile)

    def safe_exit(self):
        """Безопасный выход"""
        self.log_message("Завершение работы...", "info")
        self.speak("Декстер завершает работу! До свидания!")
        self.is_listening = False
        self.save_config()
        if self.root:
            self.root.quit()
        else:
            sys.exit(0)

def main():
    """Главная функция"""
    try:
        root = tk.Tk()
        assistant = VoiceAssistant(root)
        root.protocol("WM_DELETE_WINDOW", assistant.safe_exit)
        root.mainloop()
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        messagebox.showerror("Ошибка", f"Не удалось запустить приложение: {e}")

if __name__ == "__main__":
    main()