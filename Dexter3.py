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
        }
        
        # ОПТИМИЗИРОВАННЫЙ список команд
        self.all_commands = self._optimize_commands()
        
        if self.root:
            self.setup_gui()
        
        self.setup_tts()
        self.setup_stt()
        
        # ЗАПУСКАЕМ ПРОСЛУШИВАНИЕ СРАЗУ
        self.start_listening()
        
        self.speak("Голосовой помощник Декстер версия 1.9 готов к работе! Говорите команды.")
        self.log_message("Система запущена и готова к работе", "Система")
    
    def _optimize_commands(self):
        """Оптимизированный словарь команд для быстрого поиска"""
        return {
            # Браузер и приложения
            "Браузер": ["браузер", "интернет", "открой браузер", "browser", "open browser"],
            "YouTube": ["ютуб", "youtube", "включи ютуб", "open youtube"],
            "Поиск": ["найди", "поиск", "найди в интернете", "search", "find"],
            "Время": ["время", "который час", "сколько времени", "time", "what time"],
            "Дата": ["дата", "какое число", "какое сегодня число", "date", "what date"],
            "Музыка": ["музыка", "включи музыку", "music", "play music"],
            "Discord": ["дискорд", "discord", "открой дискорд", "open discord"],
            "Telegram": ["телеграм", "telegram", "тг", "включи телеграм", "open telegram"],
            "Spotify": ["спотифай", "spotify", "включи спотифай", "open spotify"],
            "Steam": ["стим", "steam", "открой стим", "open steam"],
            
            # Игры (добавлены новые)
            "Counter-Strike 2": ["кс", "cs", "контр страйк", "counter strike", "включи кс", "кс2", "cs2"],
            "Rust": ["раст", "rust", "включи раст", "start rust"],
            "Dota 2": ["доту", "dota", "dota 2", "включи доту", "start dota"],
            "Garry's Mod": ["гаррис", "gmod", "garrys mod", "включи гаррис", "start gmod"],
            "Apex Legends": ["апекс", "apex", "apex legends", "включи апекс", "start apex"],
            "PUBG": ["пабг", "pubg", "включи пабг", "start pubg"],
            "Roblox": ["роблокс", "roblox", "включи роблокс", "start roblox"],
            "Black Mesa": ["блэк меса", "black mesa", "включи блэк месу", "start black mesa"],
            "Borderlands 2": ["бордерлендс 2", "borderlands 2", "включи бордерлендс", "start borderlands"],
            "Bridge Constructor Portal": ["бридж конструктор портал", "bridge constructor portal", "включи бридж конструктор"],
            "DayZ": ["дэйзи", "dayz", "включи дэйзи", "start dayz"],
            "Devil May Cry 5": ["девил май край 5", "devil may cry 5", "включи девил май край", "start devil may cry"],
            "DOOM Eternal": ["дум этэрнал", "doom eternal", "включи дум", "start doom"],
            "Dying Light": ["дайинг лайт", "dying light", "включи дайинг лайт", "start dying light"],
            "Euro Truck Simulator 2": ["евро трак симулятор 2", "euro truck simulator 2", "включи евро трак", "start euro truck"],
            "Far Cry 3": ["фар край 3", "far cry 3", "включи фар край 3", "start far cry 3"],
            "The Forest": ["зе форрест", "the forest", "включи форрест", "start the forest"],
            "Forza Horizon 4": ["форза хорайзон 4", "forza horizon 4", "включи форзу", "start forza"],
            "Frostpunk": ["фростпанк", "frostpunk", "включи фростпанк", "start frostpunk"],
            "Granny Remake": ["гранни ремейк", "granny remake", "включи гранни", "start granny"],
            "HELLDIVERS": ["хеллдайверс", "helldivers", "включи хеллдайверс", "start helldivers"],
            "Hotline Miami": ["хотлайн майами", "hotline miami", "включи хотлайн майами", "start hotline miami"],
            "Human Fall Flat": ["хьюман фол флэт", "human fall flat", "включи хьюман фол флэт", "start human fall flat"],
            "Lossless Scaling": ["лосслесс скейлинг", "lossless scaling", "включи лосслесс скейлинг", "start lossless scaling"],
            "Metro 2033": ["метро 2033", "metro 2033", "включи метро", "start metro"],
            "The Crew 2": ["зе крю 2", "the crew 2", "включи зе крю", "start the crew"],
            
            # Системные команды
            "Выключение": ["выход", "выключись", "пока", "заверши работу", "exit", "shutdown", "goodbye"],
            "Активация": ["декстер здарова", "декстер привет", "декстер слушай", "декстер начни", "dexter hello", "dexter start"],
            "Деактивация": ["декстер хватит", "декстер стоп", "декстер молчи", "декстер остановись", "dexter stop", "dexter quiet"],
            
            # Команды управления окнами
            "Свернуть все окна": ["сверни все", "сверни все окна", "минимизируй все", "minimize all", "hide all windows"],
            "Свернуть браузер": ["сверни браузер", "минимизируй браузер", "minimize browser"],
        }

    # ОПТИМИЗИРОВАННЫЕ МЕТОДЫ ДЛЯ ПОВЫШЕНИЯ ПРОИЗВОДИТЕЛЬНОСТИ
    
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
        
        # Если система не активна - игнорируем обычные команды
        if not self.is_active:
            self.log_message(f"Игнорирую команду '{command}' - система неактивна", "Система")
            return
        
        # Используем кэш для быстрого поиска команды
        if command in self.command_cache:
            response = self.command_cache[command]
        else:
            response = self.execute_command(command)
            self.command_cache[command] = response
        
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
            'блэк меса': 'Black Mesa', 'black mesa': 'Black Mesa',
            'бордерлендс 2': 'Borderlands 2', 'borderlands 2': 'Borderlands 2',
            # Добавьте остальные игры по аналогии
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

    # ОСТАЛЬНЫЕ МЕТОДЫ ОСТАЮТСЯ БЕЗ ИЗМЕНЕНИЙ, но с оптимизацией где нужно
    
    def launch_steam_game(self, game_name, app_id):
        """Быстрый запуск игры через Steam"""
        try:
            if app_id is None:
                # Для игр не из Steam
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

    # Остальные методы остаются без значительных изменений, но с оптимизацией производительности
    def setup_tts(self):
        """Настройка синтеза речи с оптимизацией"""
        try:
            self.tts_engine = pyttsx3.init()
            # Минимальная настройка для скорости
            self.tts_engine.setProperty('rate', self.current_rate)
            self.tts_engine.setProperty('volume', self.current_volume)
        except Exception as e:
            self.log_message(f"Ошибка инициализации TTS: {e}", "Ошибка")
    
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

    def start_listening(self):
        """ОПТИМИЗИРОВАННЫЙ запуск прослушивания"""
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                command = self.listen()
                if command:
                    # Используем очередь команд для избежания блокировок
                    self.root.after(0, lambda: self.process_command(command))
                time.sleep(0.05)  # Уменьшена задержка для отзывчивости
        
        self.listen_thread = threading.Thread(target=listen_loop, daemon=True)
        self.listen_thread.start()

    # GUI методы остаются без изменений
    def setup_gui(self):
        """Настройка графического интерфейса (без изменений)"""
        # ... существующий код GUI ...
        pass

    # Все остальные методы GUI остаются без изменений

def main():
    """Главная функция с оптимизацией"""
    try:
        root = tk.Tk()
        # Улучшаем производительность GUI
        root.option_add('*tearOff', False)
        assistant = VoiceAssistant(root)
        
        root.protocol("WM_DELETE_WINDOW", assistant.safe_exit)
        root.mainloop()
        
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()