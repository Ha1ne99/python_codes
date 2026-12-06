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
        
        # Кэш для ускорения работы
        self.command_cache = {}
        self.process_cache = {}
        self.last_cache_update = 0
        self.cache_timeout = 30
        
        # Загрузка конфигурации
        self.config_file = "config.cfg"
        self.load_config()
        
        # Оптимизированные словари
        self.setup_optimized_dictionaries()
        
        if self.root:
            self.setup_gui()
        
        self.setup_tts()
        self.setup_stt()
        
        # Предварительная компиляция регулярных выражений
        self.setup_regex_patterns()
        
        # ЗАПУСКАЕМ ПРОСЛУШИВАНИЕ СРАЗУ
        self.start_listening()
        
        self.speak("Голосовой помощник Декстер версия 1.9 готов к работе! Говорите команды.")
        self.log_message("Система запущена и готова к работе", "Система")
        
    def setup_optimized_dictionaries(self):
        """Оптимизированные словари для быстрого поиска"""
        # Основные команды с приоритетами
        self.quick_commands = {
            "браузер": ("browser", self.open_browser),
            "интернет": ("browser", self.open_browser),
            "ютуб": ("youtube", self.open_youtube),
            "youtube": ("youtube", self.open_youtube),
            "время": ("time", self.speak_time),
            "час": ("time", self.speak_time),
            "времени": ("time", self.speak_time),
            "дата": ("date", self.speak_date),
            "число": ("date", self.speak_date),
            "числа": ("date", self.speak_date),
            "музыка": ("music", self.open_music),
            "музыку": ("music", self.open_music),
        }
        
        # Приложения для быстрого запуска
        self.app_commands = {
            "дискорд": ("discord", "Discord"),
            "discord": ("discord", "Discord"),
            "телеграм": ("telegram", "Telegram"),
            "telegram": ("telegram", "Telegram"),
            "тг": ("telegram", "Telegram"),
            "спотифай": ("spotify", "Spotify"),
            "spotify": ("spotify", "Spotify"),
            "стим": ("steam", "Steam"),
            "steam": ("steam", "Steam"),
        }
        
        # Игры Steam
        self.steam_games_optimized = {
            'кс': 730, 'cs': 730, 'кс2': 730, 'cs2': 730,
            'раст': 252490, 'rust': 252490,
            'доту': 570, 'dota': 570, 'dota 2': 570,
            'гаррис': 4000, 'gmod': 4000,
            'апекс': 1172470, 'apex': 1172470,
            'пабг': 578080, 'pubg': 578080,
            'роблокс': ("browser", "https://www.roblox.com"),
            'roblox': ("browser", "https://www.roblox.com"),
        }
        
        # Команды закрытия
        self.close_commands = {
            'браузер': ['chrome', 'firefox', 'msedge', 'opera'],
            'стим': ['steam'],
            'дискорд': ['discord'],
            'телеграм': ['telegram'],
            'спотифай': ['spotify'],
            'обс': ['obs', 'obs64'],
            'кс': ['cs2', 'csgo'],
        }

    def setup_regex_patterns(self):
        """Предварительная компиляция регулярных выражений для ускорения"""
        self.search_pattern = re.compile(r'(найди|поиск)\s+(.+)', re.IGNORECASE)
        self.activation_pattern = re.compile(r'декстер\s+(здарова|привет|слушай|начни)', re.IGNORECASE)
        self.deactivation_pattern = re.compile(r'декстер\s+(хватит|стоп|молчи|остановись)', re.IGNORECASE)
        self.close_pattern = re.compile(r'(закрой|заверши|выключи)\s+(.+)', re.IGNORECASE)
        self.minimize_pattern = re.compile(r'(сверни|минимизируй|спрячь|скрой)\s+(.+)', re.IGNORECASE)

    def speak_time(self):
        """Озвучивание времени с полным форматом"""
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        hour = now.hour
        minute = now.minute
        
        # Создаем красивый текст для озвучки
        if minute == 0:
            time_text = f"Сейчас ровно {hour} часов"
        elif minute <= 20:
            minutes_words = ["ноль", "одна", "две", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять",
                           "десять", "одиннадцать", "двенадцать", "тринадцать", "четырнадцать", "пятнадцать",
                           "шестнадцать", "семнадцать", "восемнадцать", "девятнадцать", "двадцать"]
            time_text = f"Сейчас {hour} часов {minutes_words[minute]} минут"
        else:
            tens = minute // 10
            ones = minute % 10
            tens_words = ["двадцать", "тридцать", "сорок", "пятьдесят"]
            ones_words = ["", "одна", "две", "три", "четыре", "пять", "шесть", "семь", "восемь", "девять"]
            time_text = f"Сейчас {hour} часов {tens_words[tens-2]} {ones_words[ones]} минут"
        
        self.log_message(f"Озвучка времени: {current_time}", "Система")
        return time_text

    def speak_date(self):
        """Озвучивание даты с полным форматом"""
        now = datetime.now()
        current_date = now.strftime("%d.%m.%Y")
        
        # Русские названия месяцев
        months = [
            "января", "февраля", "марта", "апреля", "мая", "июня",
            "июля", "августа", "сентября", "октября", "ноября", "декабря"
        ]
        
        day = now.day
        month = months[now.month - 1]
        year = now.year
        
        # Склонение дня
        if day == 1:
            day_str = "первое"
        elif day == 2:
            day_str = "второе"
        elif day == 3:
            day_str = "третье"
        elif day == 4:
            day_str = "четвертое"
        elif day == 5:
            day_str = "пятое"
        elif day == 6:
            day_str = "шестое"
        elif day == 7:
            day_str = "седьмое"
        elif day == 8:
            day_str = "восьмое"
        elif day == 9:
            day_str = "девятое"
        elif day == 10:
            day_str = "десятое"
        elif day == 11:
            day_str = "одиннадцатое"
        elif day == 12:
            day_str = "двенадцатое"
        elif day == 13:
            day_str = "тринадцатое"
        elif day == 14:
            day_str = "четырнадцатое"
        elif day == 15:
            day_str = "пятнадцатое"
        elif day == 16:
            day_str = "шестнадцатое"
        elif day == 17:
            day_str = "семнадцатое"
        elif day == 18:
            day_str = "восемнадцатое"
        elif day == 19:
            day_str = "девятнадцатое"
        elif day == 20:
            day_str = "двадцатое"
        elif day == 21:
            day_str = "двадцать первое"
        elif day == 22:
            day_str = "двадцать второе"
        elif day == 23:
            day_str = "двадцать третье"
        elif day == 24:
            day_str = "двадцать четвертое"
        elif day == 25:
            day_str = "двадцать пятое"
        elif day == 26:
            day_str = "двадцать шестое"
        elif day == 27:
            day_str = "двадцать седьмое"
        elif day == 28:
            day_str = "двадцать восьмое"
        elif day == 29:
            day_str = "двадцать девятое"
        elif day == 30:
            day_str = "тридцатое"
        else:
            day_str = "тридцать первое"
        
        date_text = f"Сегодня {day_str} {month} {year} года"
        
        self.log_message(f"Озвучка даты: {current_date}", "Система")
        return date_text

    def open_browser(self):
        """Быстрое открытие браузера"""
        webbrowser.open("https://www.google.com")
        return "Открываю браузер"

    def open_youtube(self):
        """Быстрое открытие YouTube"""
        webbrowser.open("https://www.youtube.com")
        return "Открываю YouTube"

    def open_music(self):
        """Быстрое открытие музыки"""
        webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        return "Включаю музыку"

    def load_config(self):
        """Быстрая загрузка конфигурации"""
        self.config = configparser.ConfigParser()
        if os.path.exists(self.config_file):
            try:
                self.config.read(self.config_file, encoding='utf-8')
                if 'Settings' in self.config:
                    self.tts_enabled = self.config['Settings'].getboolean('tts_enabled', True)
                    self.current_volume = float(self.config['Settings'].get('volume', '1.0'))
                    self.current_rate = int(self.config['Settings'].get('rate', '150'))
                    self.need_activation = self.config['Settings'].getboolean('activation_required', False)
            except Exception as e:
                self.log_message(f"Ошибка загрузки конфига: {e}, использую настройки по умолчанию", "Ошибка")
                self.create_default_config()
        else:
            self.create_default_config()

    def create_default_config(self):
        """Создание конфигурации по умолчанию"""
        self.config['Settings'] = {
            'tts_enabled': 'True',
            'volume': '1.0',
            'rate': '150',
            'activation_required': 'False',
            'microphone_index': '0'
        }
        self.save_config()

    def save_config(self):
        """Быстрое сохранение конфигурации"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as configfile:
                self.config.write(configfile)
        except Exception as e:
            self.log_message(f"Ошибка сохранения конфига: {e}", "Ошибка")

    def update_cache(self):
        """Обновление кэша процессов"""
        current_time = time.time()
        if current_time - self.last_cache_update > self.cache_timeout:
            self.process_cache.clear()
            self.last_cache_update = current_time

    def find_app_path(self, app_name):
        """Быстрый поиск пути к приложению с кэшированием"""
        if app_name in self.command_cache:
            return self.command_cache[app_name]
            
        paths = {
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
            ]
        }
        
        if app_name in paths:
            for path_template in paths[app_name]:
                try:
                    if '*' in path_template:
                        import glob
                        found_paths = glob.glob(path_template)
                        if found_paths:
                            self.command_cache[app_name] = found_paths[0]
                            return found_paths[0]
                    elif os.path.exists(path_template):
                        self.command_cache[app_name] = path_template
                        return path_template
                except:
                    continue
        
        self.command_cache[app_name] = app_name
        return app_name

    def open_application(self, app_name, display_name):
        """Оптимизированное открытие приложения"""
        try:
            app_path = self.find_app_path(app_name)
            
            if os.path.exists(app_path):
                subprocess.Popen([app_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Запускаю {display_name}"
            else:
                # Быстрый запуск через консоль
                subprocess.Popen(app_name, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Запускаю {display_name}"
                    
        except Exception as e:
            self.log_message(f"Ошибка при открытии {display_name}: {e}", "Ошибка")
            return f"Не удалось запустить {display_name}"

    def setup_tts(self):
        """Оптимизированная настройка синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
            # Устанавливаем русский голос если доступен
            voices = self.tts_engine.getProperty('voices')
            for voice in voices:
                if 'russian' in voice.name.lower() or 'russian' in voice.id.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
                elif voice.languages and 'ru' in voice.languages[0].lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
            
            self.tts_engine.setProperty('rate', self.current_rate)
            self.tts_engine.setProperty('volume', self.current_volume)
        except Exception as e:
            self.log_message(f"Ошибка инициализации TTS: {e}", "Ошибка")

    def setup_stt(self):
        """Оптимизированная настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 300
            self.recognizer.pause_threshold = 0.8
            self.microphone = sr.Microphone()
            
            # Быстрая калибровка в отдельном потоке
            def calibrate():
                try:
                    with self.microphone as source:
                        self.recognizer.adjust_for_ambient_noise(source, duration=1)
                except:
                    pass
            
            calibration_thread = threading.Thread(target=calibrate, daemon=True)
            calibration_thread.start()
                
        except Exception as e:
            self.log_message(f"Ошибка инициализации STT: {e}", "Ошибка")

    def log_message(self, message, category="Инфо"):
        """Оптимизированное логирование"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] [{category}] {message}"
        
        print(formatted_message)
        
        if hasattr(self, 'log_text') and self.log_text:
            try:
                self.log_text.config(state=tk.NORMAL)
                self.log_text.insert(tk.END, formatted_message + "\n")
                # Ограничиваем длину лога для производительности
                lines = int(self.log_text.index('end-1c').split('.')[0])
                if lines > 1000:
                    self.log_text.delete(1.0, "500.0")
                self.log_text.see(tk.END)
                self.log_text.config(state=tk.DISABLED)
            except Exception as e:
                print(f"Ошибка записи в лог GUI: {e}")

    def speak(self, text):
        """Оптимизированная озвучка текста"""
        if not self.tts_enabled:
            return
            
        try:
            self.log_message(f"Озвучка: {text}", "TTS")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.log_message(f"Ошибка озвучки: {e}", "Ошибка")

    def listen(self):
        """Оптимизированное прослушивание"""
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=3, phrase_time_limit=4)
                
            text = self.recognizer.recognize_google(audio, language="ru-RU").lower()
            self.log_message(f"Распознано: {text}", "Распознавание")
            return text
            
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except Exception as e:
            self.log_message(f"Ошибка прослушивания: {e}", "Ошибка")
            return None

    def process_command(self, command):
        """Оптимизированная обработка команд"""
        if not command:
            return
            
        self.commands_executed += 1
        self.commands_history.append(command)
        
        # Быстрая проверка команд активации/деактивации
        if self.deactivation_pattern.search(command):
            self.deactivate()
            return
            
        if self.activation_pattern.search(command):
            self.activate()
            return
        
        if not self.is_active:
            return
        
        # Основная обработка команд
        response = self.execute_command_optimized(command)
        if response:
            self.speak(response)

    def execute_command_optimized(self, command):
        """Оптимизированное выполнение команд"""
        command_lower = command.lower()
        
        # Быстрая проверка по кэшированным командам
        for cmd_key, (cmd_type, handler) in self.quick_commands.items():
            if cmd_key in command_lower:
                return handler()
        
        # Проверка приложений
        for app_cmd, (app_name, display_name) in self.app_commands.items():
            if app_cmd in command_lower:
                return self.open_application(app_name, display_name)
        
        # Поиск в интернете
        search_match = self.search_pattern.search(command_lower)
        if search_match:
            query = search_match.group(2).strip()
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"Ищу {query}"
            else:
                return "Что искать?"
        
        # Запуск игр через Steam
        for game_cmd, game_data in self.steam_games_optimized.items():
            if game_cmd in command_lower:
                if isinstance(game_data, tuple) and game_data[0] == "browser":
                    webbrowser.open(game_data[1])
                    return f"Запускаю {game_cmd}"
                else:
                    return self.launch_steam_game(game_cmd, game_data)
        
        # Закрытие программ
        close_match = self.close_pattern.search(command_lower)
        if close_match:
            target = close_match.group(2).strip()
            return self.close_programs_optimized(target)
        
        # Сворачивание окон
        minimize_match = self.minimize_pattern.search(command_lower)
        if minimize_match:
            target = minimize_match.group(2).strip()
            if 'браузер' in target:
                return self.minimize_browser_windows_fast()
            else:
                return self.minimize_all_windows_fast()
        
        # Выключение
        if any(word in command_lower for word in ["выход", "выключись", "пока"]):
            self.safe_exit()
            return "До свидания!"
        
        return "Не понял команду. Попробуйте еще раз."

    def launch_steam_game(self, game_name, app_id):
        """Быстрый запуск игры через Steam"""
        try:
            steam_url = f"steam://rungameid/{app_id}"
            webbrowser.open(steam_url)
            return f"Запускаю {game_name}"
        except Exception as e:
            return f"Не удалось запустить {game_name}"

    def close_programs_optimized(self, target):
        """Оптимизированное закрытие программ"""
        self.update_cache()
        
        for close_cmd, process_list in self.close_commands.items():
            if close_cmd in target:
                result = self.terminate_processes_fast(process_list)
                if "не найдено" in result.lower() and close_cmd == 'кс':
                    return self.force_close_cs2_fast()
                return f"Закрываю {close_cmd}"
        
        return "Не понял, какую программу закрыть"

    def terminate_processes_fast(self, process_list):
        """Быстрое завершение процессов"""
        try:
            terminated = []
            current_time = time.time()
            
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    process_name = proc.info['name'].lower()
                    for target_name in process_list:
                        if target_name in process_name:
                            proc_key = f"{process_name}_{proc.info['pid']}"
                            if proc_key not in self.process_cache:
                                self.process_cache[proc_key] = current_time
                                proc.terminate()
                                terminated.append(process_name)
                            break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return "Успешно" if terminated else "Не найдено процессов"
                
        except Exception as e:
            return f"Ошибка: {e}"

    def force_close_cs2_fast(self):
        """Быстрое принудительное закрытие CS2"""
        try:
            cs_processes = ['cs2.exe', 'cs2']
            killed = 0
            
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name'].lower()
                    for cs_proc in cs_processes:
                        if cs_proc in proc_name:
                            proc.terminate()
                            killed += 1
                            break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return f"Успешно закрыто {killed} процессов Counter-Strike" if killed > 0 else "Counter-Strike не запущен"
                
        except Exception as e:
            return "Ошибка при закрытии Counter-Strike"

    def minimize_all_windows_fast(self):
        """Быстрое сворачивание всех окон"""
        try:
            import pyautogui
            pyautogui.hotkey('win', 'd')
            return "Сворачиваю все окна"
        except:
            try:
                subprocess.run(["powershell", "-command", "(New-Object -ComObject Shell.Application).MinimizeAll()"], 
                             capture_output=True, timeout=2)
                return "Сворачиваю все окна"
            except:
                return "Не удалось свернуть окна"

    def minimize_browser_windows_fast(self):
        """Быстрое сворачивание окон браузера"""
        try:
            browser_processes = ['chrome', 'firefox', 'msedge', 'opera']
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
                            ], capture_output=True, timeout=1)
                            minimized_count += 1
                            break
                except:
                    continue
            
            return f"Свернуто {minimized_count} окон браузера" if minimized_count > 0 else "Не найдено окон браузера"
                
        except Exception as e:
            return "Не удалось свернуть браузер"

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

    def start_listening(self):
        """Оптимизированный запуск прослушивания"""
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                command = self.listen()
                if command:
                    self.process_command(command)
                time.sleep(0.05)
        
        self.listen_thread = threading.Thread(target=listen_loop, daemon=True)
        self.listen_thread.start()

    def stop_listening(self):
        """Остановка прослушивания"""
        self.is_listening = False

    def safe_exit(self):
        """Безопасный выход"""
        self.log_message("Завершение работы...", "Система")
        self.speak("Декстер завершает работу! До свидания!")
        self.stop_listening()
        self.save_config()
        if self.root:
            self.root.quit()
        else:
            sys.exit(0)

    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("🎤 Декстер - Голосовой помощник v1.9")
        self.root.geometry("1000x700")
        self.root.configure(bg=self.colors['bg_dark'])
        self.root.resizable(True, True)
        
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        self.create_header(main_container)
        self.create_status_panel(main_container)
        self.create_quick_commands(main_container)
        self.create_log_section(main_container)
        self.create_control_panel(main_container)
        self.create_info_panel(main_container)
        
        self.update_gui_status()

    def create_header(self, parent):
        """Создание заголовка"""
        header_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(header_frame, text="🎤 Декстер v1.9", 
                              font=('Arial', 20, 'bold'), 
                              fg=self.colors['accent'], bg=self.colors['bg_dark'])
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = tk.Label(header_frame, text="Голосовой помощник", 
                                 font=('Arial', 10), 
                                 fg=self.colors['text_secondary'], bg=self.colors['bg_dark'])
        subtitle_label.pack(side=tk.LEFT, padx=10)
        
        self.stats_label = tk.Label(header_frame, text="🔴 Ожидание", 
                                   font=('Arial', 9), 
                                   fg=self.colors['warning'], bg=self.colors['bg_dark'])
        self.stats_label.pack(side=tk.RIGHT)

    def create_status_panel(self, parent):
        """Создание панели статуса"""
        status_frame = tk.Frame(parent, bg=self.colors['bg_medium'], 
                               relief='flat', bd=1, padx=10, pady=8)
        status_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.status_indicator = tk.Label(status_frame, text="●", 
                                        font=('Arial', 16),
                                        fg=self.colors['success'], 
                                        bg=self.colors['bg_medium'])
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 8))
        
        status_text_frame = tk.Frame(status_frame, bg=self.colors['bg_medium'])
        status_text_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.status_label = tk.Label(status_text_frame, text="СИСТЕМА АКТИВНА", 
                                    font=('Arial', 10, 'bold'),
                                    fg=self.colors['text_primary'], 
                                    bg=self.colors['bg_medium'])
        self.status_label.pack(anchor=tk.W)
        
        self.status_subtitle = tk.Label(status_text_frame, 
                                       text="Скажите 'Декстер привет' для активации",
                                       font=('Arial', 8),
                                       fg=self.colors['text_secondary'], 
                                       bg=self.colors['bg_medium'])
        self.status_subtitle.pack(anchor=tk.W)

    def create_quick_commands(self, parent):
        """Создание панели быстрых команд"""
        quick_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        quick_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(quick_frame, text="🚀 Быстрые команды", 
                font=('Arial', 11, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        buttons_frame = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame.pack(fill=tk.X, pady=5)
        
        commands = [
            ("🌐 Браузер", "браузер"),
            ("📺 YouTube", "ютуб"),
            ("🎮 CS2", "кс"),
            ("⏰ Время", "время"),
            ("📅 Дата", "дата"),
            ("🎵 Музыка", "музыка"),
            ("💬 Discord", "дискорд"),
            ("❌ Выход", "выход")
        ]
        
        for text, cmd in commands:
            btn = tk.Button(buttons_frame, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                          font=('Arial', 8), relief='flat', padx=8, pady=4)
            btn.pack(side=tk.LEFT, padx=2)

    def create_log_section(self, parent):
        """Создание секции лога сообщений"""
        log_container = tk.Frame(parent, bg=self.colors['bg_dark'])
        log_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        tk.Label(log_container, text="📋 Журнал активности", 
                font=('Arial', 11, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        log_frame = tk.Frame(log_container, bg=self.colors['bg_medium'], 
                            relief='flat', bd=1)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                 bg=self.colors['bg_light'],
                                                 fg=self.colors['text_primary'],
                                                 font=('Consolas', 8),
                                                 padx=8, pady=8,
                                                 wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        self.log_text.config(state=tk.DISABLED)

    def create_control_panel(self, parent):
        """Создание панели управления"""
        control_frame = tk.Frame(parent, bg=self.colors['bg_medium'],
                               relief='flat', bd=1, padx=10, pady=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        main_controls = tk.Frame(control_frame, bg=self.colors['bg_medium'])
        main_controls.pack(fill=tk.X)
        
        self.activate_btn = tk.Button(main_controls, text="✅ Активировать", 
                                     command=self.activate,
                                     bg=self.colors['accent'], fg='black',
                                     font=('Arial', 9, 'bold'), padx=12)
        self.activate_btn.pack(side=tk.LEFT, padx=3)
        
        self.deactivate_btn = tk.Button(main_controls, text="⏸️ Пауза", 
                                      command=self.deactivate,
                                      bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                                      font=('Arial', 9), padx=12)
        self.deactivate_btn.pack(side=tk.LEFT, padx=3)
        
        tk.Button(main_controls, text="⚙️ Настройки", 
                 command=self.show_simple_settings,
                 bg=self.colors['accent'], fg='black',
                 font=('Arial', 9), padx=12).pack(side=tk.LEFT, padx=3)
        
        tk.Button(main_controls, text="❌ Выход", 
                 command=self.safe_exit,
                 bg=self.colors['error'], fg='white',
                 font=('Arial', 9, 'bold'), padx=12).pack(side=tk.RIGHT, padx=3)

    def create_info_panel(self, parent):
        """Создание информационной панели"""
        info_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        info_frame.pack(fill=tk.X)
        
        self.commands_count = tk.Label(info_frame, text="Команд выполнено: 0", 
                                      font=('Arial', 8),
                                      fg=self.colors['text_secondary'], 
                                      bg=self.colors['bg_dark'])
        self.commands_count.pack(side=tk.LEFT)
        
        self.uptime_label = tk.Label(info_frame, text="Время работы: 00:00:00", 
                                    font=('Arial', 8),
                                    fg=self.colors['text_secondary'], 
                                    bg=self.colors['bg_dark'])
        self.uptime_label.pack(side=tk.LEFT, padx=15)
        
        version_label = tk.Label(info_frame, text="Версия 1.9", 
                                font=('Arial', 8, 'bold'),
                                fg=self.colors['accent'], 
                                bg=self.colors['bg_dark'])
        version_label.pack(side=tk.RIGHT)

    def process_direct_command(self, command):
        """Обработка прямой команды (из кнопки)"""
        self.log_message(f"Прямая команда: {command}", "Система")
        self.process_command(command)

    def update_gui_status(self):
        """Обновление статуса в GUI"""
        if hasattr(self, 'root') and self.root:
            try:
                if self.is_active:
                    self.status_indicator.config(fg=self.colors['success'])
                    self.status_label.config(text="СИСТЕМА АКТИВНА")
                    self.status_subtitle.config(text="Скажите 'Декстер стоп' для паузы")
                    self.stats_label.config(text="✅ Активен", fg=self.colors['success'])
                else:
                    self.status_indicator.config(fg=self.colors['error'])
                    self.status_label.config(text="СИСТЕМА НЕАКТИВНА")
                    self.status_subtitle.config(text="Скажите 'Декстер привет' для активации")
                    self.stats_label.config(text="🔴 Ожидание", fg=self.colors['warning'])
                
                self.commands_count.config(text=f"Команд выполнено: {self.commands_executed}")
                
                uptime = int(time.time() - self.start_time)
                hours = uptime // 3600
                minutes = (uptime % 3600) // 60
                seconds = uptime % 60
                self.uptime_label.config(text=f"Время работы: {hours:02d}:{minutes:02d}:{seconds:02d}")
                
                self.root.after(1000, self.update_gui_status)
                
            except Exception as e:
                print(f"Ошибка обновления GUI: {e}")

    def show_simple_settings(self):
        """Простое окно настроек"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("⚙️ Настройки")
        settings_window.geometry("400x300")
        settings_window.configure(bg=self.colors['bg_dark'])
        
        title_frame = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(title_frame, text="⚙️ Настройки Декстера", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()
        
        content_frame = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Настройки озвучки
        tts_frame = tk.Frame(content_frame, bg=self.colors['bg_medium'], padx=15, pady=10)
        tts_frame.pack(fill=tk.X, pady=5)
        
        self.tts_var = tk.BooleanVar(value=self.tts_enabled)
        tts_check = tk.Checkbutton(tts_frame, text="Включить озвучку", 
                                  variable=self.tts_var,
                                  command=self.toggle_tts,
                                  font=('Arial', 10),
                                  fg=self.colors['text_primary'], 
                                  bg=self.colors['bg_medium'],
                                  selectcolor=self.colors['bg_light'])
        tts_check.pack(anchor=tk.W)
        
        # Громкость
        volume_frame = tk.Frame(content_frame, bg=self.colors['bg_medium'], padx=15, pady=10)
        volume_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(volume_frame, text="Громкость:", 
                font=('Arial', 10),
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
        rate_frame = tk.Frame(content_frame, bg=self.colors['bg_medium'], padx=15, pady=10)
        rate_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(rate_frame, text="Скорость речи:", 
                font=('Arial', 10),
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
        button_frame = tk.Frame(content_frame, bg=self.colors['bg_dark'], pady=15)
        button_frame.pack(fill=tk.X)
        
        tk.Button(button_frame, text="💾 Сохранить", 
                 command=lambda: self.save_settings(settings_window),
                 bg=self.colors['success'], fg='white',
                 font=('Arial', 10), padx=20).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Закрыть", 
                 command=settings_window.destroy,
                 bg=self.colors['bg_light'], fg=self.colors['text_primary'],
                 font=('Arial', 10), padx=20).pack(side=tk.LEFT, padx=5)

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
            messagebox.showerror("Ошибка", f"Не удалось сохранить настройки: {e}")

    @property
    def colors(self):
        return {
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

if __name__ == "__main__":
    main()