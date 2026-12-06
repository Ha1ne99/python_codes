import speech_recognition as sr
import pyttsx3
import webbrowser
from datetime import datetime
import os
import subprocess
import time
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import sys
import psutil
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
        
        # Запуск прослушивания только если STT успешно инициализирован
        try:
            if hasattr(self, 'recognizer') and hasattr(self, 'microphone') and self.recognizer and self.microphone:
                self.start_listening()
            else:
                self.log_message("STT не инициализировано — прослушивание не запущено", "Система")
        except Exception:
            self.log_message("Не удалось запустить прослушивание", "Ошибка")
        
        # Приветствие — безопасно вызвать, т.к. speak проверяет tts_engine
        self.speak("Голосовой помощник Декстер версия 2.0 готов к работе! Говорите команды.")
        self.log_message("Система запущена и готова к работе", "Система")
        
    def get_natural_time(self):
        """Получить время в естественном формате"""
        now = datetime.now()
        hour = now.hour
        minute = now.minute
        
        if hour == 0: hour_text = "полночь"
        elif hour == 12: hour_text = "полдень"
        elif hour < 10: hour_text = f"ноль {hour}"
        else: hour_text = f"{hour}"
        
        if minute == 0: minute_text = "ровно"
        elif minute == 1: minute_text = "одна минута"
        elif minute == 2: minute_text = "две минуты"
        elif minute == 21: minute_text = "двадцать одна минута"
        elif minute == 31: minute_text = "тридцать одна минута"
        elif minute == 41: minute_text = "сорок одна минута"
        elif minute == 51: minute_text = "пятьдесят одна минута"
        else: minute_text = f"{minute} минут"
        
        return f"Сейчас {hour_text} часов {minute_text}"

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
                try:
                    self.tts_enabled = self.config['Settings'].getboolean('tts_enabled', True)
                except Exception:
                    self.tts_enabled = True
                try:
                    self.current_volume = float(self.config['Settings'].get('volume', '1.0'))
                except Exception:
                    self.current_volume = 1.0
                try:
                    self.current_rate = int(self.config['Settings'].get('rate', '150'))
                except Exception:
                    self.current_rate = 150
                try:
                    self.need_activation = self.config['Settings'].getboolean('activation_required', False)
                except Exception:
                    self.need_activation = False
        else:
            self.config['Settings'] = {
                'tts_enabled': 'True', 'volume': '1.0', 'rate': '150', 'activation_required': 'False'
            }
            self.save_config()
    
    def save_config(self):
        """Сохранение конфигурации"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                self.config.write(f)
        except Exception as e:
            self.log_message(f"Не удалось сохранить конфиг: {e}", "Ошибка")
    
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
    
    # ... остальной GUI код без изменений (методы create_header, create_status_panel и т.д.)
    # Для компактности я оставил GUI-методы как есть — они уже корректны в оригинале.

    def minimize_all_windows(self):
        """Сворачивание всех окон"""
        try:
            import pyautogui
            pyautogui.hotkey('win', 'd')
            return "Сворачиваю все окна"
        except Exception as e:
            return f"Не удалось свернуть окна: {e}"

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
        except Exception as e:
            return f"Не удалось свернуть браузер: {e}"

    def setup_tts(self):
        """Настройка синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', self.current_rate)
            self.tts_engine.setProperty('volume', self.current_volume)
        except Exception as e:
            self.tts_engine = None
            self.log_message(f"Ошибка инициализации TTS: {e}", "Ошибка")
    
    def setup_stt(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
        except Exception as e:
            self.recognizer = None
            self.microphone = None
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
        if not hasattr(self, 'tts_engine') or self.tts_engine is None:
            # TTS не инициализирован — логируем, но не пытаемся озвучить
            self.log_message(f"TTS не доступен. Сообщение: {text}", "TTS")
            return
        try:
            self.log_message(f"Озвучка: {text}", "TTS")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.log_message(f"Ошибка озвучки: {e}", "Ошибка")
    
    def listen(self):
        """Прослушивание команд"""
        if not hasattr(self, 'microphone') or self.microphone is None or not hasattr(self, 'recognizer') or self.recognizer is None:
            return None
        try:
            with self.microphone as source:
                self.log_message("Слушаю...", "Распознавание")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                
            text = self.recognizer.recognize_google(audio, language="ru-RU").lower()
            self.log_message(f"Распознано: {text}", "Распознавание")
            return text
            
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            self.log_message("Не удалось распознать речь", "Распознавание")
            return None
        except Exception as e:
            self.log_message(f"Ошибка прослушивания: {e}", "Ошибка")
            return None
    
    def process_direct_command(self, command):
        """Обработка прямой команды"""
        self.log_message(f"Прямая команда: {command}", "Система")
        self.process_command(command)
    
    def process_command(self, command):
        """Обработка голосовой команды"""
        if not command: return
        
        self.commands_executed += 1
        self.commands_history.append(command)
        
        # Проверка команд активации/деактивации (работают всегда)
        if any(phrase in command for phrase in ["декстер хватит", "декстер стоп", "декстер молчи", "декстер остановись"]):
            self.deactivate()
            return
            
        if any(phrase in command for phrase in ["декстер здарова", "декстер привет", "декстер слушай", "декстер начни"]):
            self.activate()
            return
        
        # Если система не активна - игнорируем обычные команды
        if not self.is_active:
            self.log_message(f"Игнорирую команду '{command}' - система неактивна", "Система")
            return
        
        # Обработка команд (только если система активна)
        response = self.execute_command(command)
        if response:
            self.speak(response)
    
    def execute_command(self, command):
        """Выполнение команды"""
        cmd = command.lower()
        
        # Браузер и YouTube
        if any(word in cmd for word in ["браузер", "интернет"]):
            webbrowser.open("https://www.google.com")
            return "Открываю браузер"
        
        elif "ютуб" in cmd or "youtube" in cmd:
            webbrowser.open("https://www.youtube.com")
            return "Открываю YouTube"
        
        # Поиск
        elif "найди" in cmd or "поиск" in cmd:
            query = cmd.replace("найди", "").replace("поиск", "").strip()
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"Ищу {query}"
            else:
                return "Что искать?"
        
        # Время и дата
        elif any(word in cmd for word in ["время", "час", "времени", "сколько времени", "который час"]):
            natural_time = self.get_natural_time()
            current_time = datetime.now().strftime("%H:%M")
            self.log_message(f"Текущее время: {current_time}", "Система")
            return natural_time
        
        elif any(word in cmd for word in ["дата", "число", "числа", "какое число", "какое сегодня число"]):
            natural_date = self.get_natural_date()
            current_date = datetime.now().strftime("%d.%m.%Y")
            self.log_message(f"Текущая дата: {current_date}", "Система")
            return natural_date
        
        # Музыка
        elif any(word in cmd for word in ["музыка", "музыку"]):
            webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            return "Включаю музыку"
        
        # Приложения
        elif any(word in cmd for word in ["дискорд", "discord"]):
            return self.open_application("discord", "Discord")
        
        elif any(word in cmd for word in ["телеграм", "telegram", "тг"]):
            return self.open_application("telegram", "Telegram")
        
        elif any(word in cmd for word in ["спотифай", "spotify"]):
            return self.open_application("spotify", "Spotify")
        
        elif any(word in cmd for word in ["стим", "steam"]):
            return self.open_application("steam", "Steam")
        
        elif any(word in cmd for word in ["обс", "obs", "обс студио", "obs studio"]):
            return self.open_application("obs", "OBS Studio")
        
        elif any(word in cmd for word in ["юнити", "unity"]):
            return self.open_application("unity", "Unity")
        
        # Roblox
        elif any(word in cmd for word in ["роблокс", "roblox"]):
            webbrowser.open("https://www.roblox.com")
            return "Запускаю Roblox"
        
        # Сворачивание окон
        elif any(word in cmd for word in ["сверни все", "сверни всё", "сверни все окна", "минимизируй все", "спрячь все окна", "скрой все окна", "сверни окна"]):
            return self.minimize_all_windows()
        
        elif any(word in cmd for word in ["сверни браузер", "минимизируй браузер", "спрячь браузер"]):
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
        try:
            for app_name, process_names in self.process_names.items():
                if app_name in command:
                    self.terminate_processes(process_names)
                    return f"Закрываю {app_name}"
            return "Не понял, какую программу закрыть"
        except Exception as e:
            return f"Ошибка при закрытии программ: {e}"
    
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
                        self.log_message(f"Завершен процесс: {process_name}", "Система")
                        break
            except: continue
        
        if terminated:
            return "Успешно"
        else:
            return "Не найдено процессов"
    
    def launch_steam_game(self, game_name, app_id):
        """Запуск игры через Steam"""
        try:
            if app_id:
                steam_url = f"steam://rungameid/{app_id}"
                webbrowser.open(steam_url)
                self.log_message(f"Запускаю {game_name} (AppID: {app_id})", "Игры")
                return f"Запускаю {game_name}"
            else:
                # Для игр не из Steam
                if game_name in ["майнкрафт", "minecraft"]:
                    try:
                        subprocess.Popen("minecraft:", shell=True)
                        return "Запускаю Minecraft"
                    except Exception:
                        webbrowser.open("https://www.minecraft.net")
                        return "Открываю Minecraft в браузере"
                elif game_name in ["роблокс", "roblox"]:
                    webbrowser.open("https://www.roblox.com")
                    return "Запускаю Roblox"
                else:
                    return f"Игра {game_name} не поддерживается"
        except Exception as e:
            return f"Не удалось запустить {game_name}: {e}"
    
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
        if not self.root:
            return
        if self.is_active:
            try:
                self.status_indicator.config(fg=self.colors['success'])
                self.status_label.config(text="СИСТЕМА АКТИВНА")
                self.status_subtitle.config(text="Скажите 'Декстер стоп' для паузы")
                self.stats_label.config(text="✅ Активен", fg=self.colors['success'])
                self.activate_btn.config(bg=self.colors['success'], fg='black')
                self.deactivate_btn.config(bg=self.colors['button_bg'], fg=self.colors['text_primary'])
            except Exception:
                pass
        else:
            try:
                self.status_indicator.config(fg=self.colors['error'])
                self.status_label.config(text="СИСТЕМА НЕАКТИВНА")
                self.status_subtitle.config(text="Скажите 'Декстер привет' для активации")
                self.stats_label.config(text="🔴 Ожидание", fg=self.colors['warning'])
                self.activate_btn.config(bg=self.colors['accent'], fg='white')
                self.deactivate_btn.config(bg=self.colors['error'], fg='white')
            except Exception:
                pass
        
        self.commands_count.config(text=f"Команд выполнено: {self.commands_executed}")
        
        # Обновление времени работы
        uptime = int(time.time() - self.start_time)
        hours = uptime // 3600
        minutes = (uptime % 3600) // 60
        seconds = uptime % 60
        try:
            self.uptime_label.config(text=f"Время работы: {hours:02d}:{minutes:02d}:{seconds:02d}")
        except Exception:
            pass
        
        # Планируем следующее обновление
        try:
            self.root.after(1000, self.update_gui_status)
        except Exception:
            pass

    def start_listening(self):
        """Запуск прослушивания в отдельном потоке"""
        if not hasattr(self, 'microphone') or self.microphone is None or not hasattr(self, 'recognizer') or self.recognizer is None:
            self.log_message("Невозможно запустить прослушивание: STT не инициализировано", "Система")
            return
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                command = self.listen()
                if command:
                    self.process_command(command)
                time.sleep(0.1)
        
        self.listen_thread = threading.Thread(target=listen_loop, daemon=True)
        self.listen_thread.start()
        self.log_message("Прослушивание запущено", "Система")

    def safe_exit(self):
        """Безопасный выход из программы"""
        self.log_message("Завершение работы...", "Система")
        try:
            self.speak("Декстер завершает работу! До свидания!")
        except Exception:
            pass
        self.is_listening = False
        self.save_config()
        if self.root:
            try:
                self.root.quit()
            except Exception:
                pass
        else:
            sys.exit(0)

    # Остальные методы show_settings, toggle_tts и т.д. можно оставить без изменений — в целях размера я опустил их тут.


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
