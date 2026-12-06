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
import requests
import screen_brightness_control as sbc
import pyautogui
import cv2
import numpy as np
from PIL import Image, ImageTk
import pygame
import wolframalpha
import wikipedia
import pyjokes
import speedtest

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
        self.weather_api_key = "your_api_key_here"  # Получите на openweathermap.org
        self.wolfram_client = wolframalpha.Client("your_app_id_here")  # Получите на wolframalpha.com
        
        # Инициализация pygame для звуковых эффектов
        pygame.mixer.init()
        
        # Загрузка конфигурации
        self.config_file = "config.cfg"
        self.load_config()
        
        # Словарь игр и их AppID в Steam (оптимизированная версия)
        self.steam_games = self.load_steam_games()
        
        # Словарь процессов для закрытия
        self.process_names = self.load_process_names()
        
        # Пути к приложениям
        self.app_paths = self.load_app_paths()
        
        # Полный список команд
        self.all_commands = self.load_commands()
        
        # Цветовая схема
        self.colors = {
            'bg_dark': '#1a1a1a',
            'bg_medium': '#2d2d2d',
            'bg_light': '#404040',
            'accent': '#ff4444',
            'accent_hover': '#cc3333',
            'success': '#44ff44',
            'warning': '#ffaa44',
            'error': '#ff4444',
            'text_primary': '#ffffff',
            'text_secondary': '#cccccc',
            'button_bg': '#333333',
            'button_hover': '#444444'
        }
        
        if self.root:
            self.setup_gui()
        
        self.setup_tts()
        self.setup_stt()
        
        # Запуск прослушивания
        self.start_listening()
        
        self.speak("Голосовой помощник Декстер версия 3.0 готов к работе! Говорите команды.")
        self.log_message("Система запущена и готова к работе", "Система")
        self.play_sound("startup")
        
        # Запуск мониторинга системы
        self.start_system_monitor()

    def load_steam_games(self):
        """Загрузка списка игр Steam из файла"""
        games = {
            'кс': 730, 'cs': 730, 'контр страйк': 730, 'counter strike': 730,
            'раст': 252490, 'rust': 252490,
            'доту': 570, 'dota': 570, 'dota 2': 570,
            # ... остальные игры из вашего списка
        }
        
        # Попытка загрузить из файла
        try:
            with open('steam_games.json', 'r', encoding='utf-8') as f:
                custom_games = json.load(f)
                games.update(custom_games)
        except:
            pass
            
        return games

    def load_process_names(self):
        """Загрузка имен процессов"""
        return {
            'браузер': ['chrome', 'firefox', 'msedge', 'opera', 'browser'],
            'steam': ['steam'],
            'discord': ['discord'],
            # ... остальные процессы
        }

    def load_app_paths(self):
        """Загрузка путей к приложениям"""
        return {
            'discord': [
                r"C:\Users\{}\AppData\Local\Discord\app-*\Discord.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Discord\Discord.exe",
                "discord"
            ],
            # ... остальные приложения
        }

    def load_commands(self):
        """Загрузка команд"""
        commands = {
            "Браузер": ["браузер", "интернет", "открой браузер"],
            "YouTube": ["ютуб", "youtube", "включи ютуб"],
            # ... базовые команды
        }
        
        # Добавляем новые команды
        new_commands = {
            "Погода": ["погода", "какая погода", "погода сегодня"],
            "Шутка": ["расскажи шутку", "пошути", "рассмеши меня"],
            "Калькулятор": ["посчитай", "калькулятор", "вычисли"],
            "Переводчик": ["переведи", "перевод", "как будет по английски"],
            "Системная информация": ["системная информация", "информация о системе", "статус системы"],
            "Скриншот": ["сделай скриншот", "скриншот", "сохрани экран"],
            "Яркость экрана": ["яркость", "измени яркость", "настрой яркость"],
            "Скорость интернета": ["скорость интернета", "проверь интернет", "тест скорости"],
            "Википедия": ["википедия", "найди в википедии", "что такое"],
            "Музыкальный плеер": ["включи музыку", "музыка", "следующий трек", "пауза", "продолжить"],
            "Таймер": ["таймер", "засеки время", "поставь таймер"],
            "Будильник": ["будильник", "поставь будильник", "разбуди меня"],
        }
        
        commands.update(new_commands)
        return commands

    def setup_gui(self):
        """Настройка графического интерфейса с вкладками"""
        self.root.title("🎤 Декстер - Голосовой помощник v3.0")
        self.root.geometry("1400x950")
        self.root.configure(bg=self.colors['bg_dark'])
        self.root.resizable(True, True)
        
        # Создание вкладок
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Основная вкладка
        self.main_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.main_frame, text="🎤 Основная панель")
        
        # Вкладка мониторинга системы
        self.monitor_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.monitor_frame, text="📊 Мониторинг")
        
        # Вкладка настроек
        self.settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_frame, text="⚙️ Настройки")
        
        self.setup_main_tab()
        self.setup_monitor_tab()
        self.setup_settings_tab()

    def setup_main_tab(self):
        """Настройка основной вкладки"""
        # Заголовок
        header_frame = tk.Frame(self.main_frame, bg=self.colors['bg_dark'])
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(header_frame, text="🎤 Декстер v3.0", 
                              font=('Arial', 24, 'bold'), 
                              fg=self.colors['accent'], bg=self.colors['bg_dark'])
        title_label.pack(side=tk.LEFT)
        
        # Статус панель
        self.create_status_panel(self.main_frame)
        
        # Быстрые команды
        self.create_quick_commands(self.main_frame)
        
        # Лог сообщений
        self.create_log_section(self.main_frame)
        
        # Панель управления
        self.create_control_panel(self.main_frame)
        
        # Информационная панель
        self.create_info_panel(self.main_frame)

    def setup_monitor_tab(self):
        """Настройка вкладки мониторинга"""
        # Заголовок
        title_label = tk.Label(self.monitor_frame, text="📊 Мониторинг системы", 
                              font=('Arial', 20, 'bold'), 
                              fg=self.colors['accent'], bg=self.colors['bg_dark'])
        title_label.pack(pady=10)
        
        # Контейнер для метрик
        metrics_frame = tk.Frame(self.monitor_frame, bg=self.colors['bg_dark'])
        metrics_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # CPU
        cpu_frame = tk.Frame(metrics_frame, bg=self.colors['bg_medium'], padx=15, pady=10)
        cpu_frame.pack(fill=tk.X, pady=5)
        
        self.cpu_label = tk.Label(cpu_frame, text="CPU: 0%", font=('Arial', 12),
                                 fg=self.colors['text_primary'], bg=self.colors['bg_medium'])
        self.cpu_label.pack(anchor=tk.W)
        
        self.cpu_bar = ttk.Progressbar(cpu_frame, orient=tk.HORIZONTAL, length=300, mode='determinate')
        self.cpu_bar.pack(fill=tk.X, pady=5)
        
        # RAM
        ram_frame = tk.Frame(metrics_frame, bg=self.colors['bg_medium'], padx=15, pady=10)
        ram_frame.pack(fill=tk.X, pady=5)
        
        self.ram_label = tk.Label(ram_frame, text="RAM: 0%", font=('Arial', 12),
                                 fg=self.colors['text_primary'], bg=self.colors['bg_medium'])
        self.ram_label.pack(anchor=tk.W)
        
        self.ram_bar = ttk.Progressbar(ram_frame, orient=tk.HORIZONTAL, length=300, mode='determinate')
        self.ram_bar.pack(fill=tk.X, pady=5)
        
        # Диск
        disk_frame = tk.Frame(metrics_frame, bg=self.colors['bg_medium'], padx=15, pady=10)
        disk_frame.pack(fill=tk.X, pady=5)
        
        self.disk_label = tk.Label(disk_frame, text="Диск C: 0%", font=('Arial', 12),
                                  fg=self.colors['text_primary'], bg=self.colors['bg_medium'])
        self.disk_label.pack(anchor=tk.W)
        
        self.disk_bar = ttk.Progressbar(disk_frame, orient=tk.HORIZONTAL, length=300, mode='determinate')
        self.disk_bar.pack(fill=tk.X, pady=5)
        
        # Сетевой трафик
        network_frame = tk.Frame(metrics_frame, bg=self.colors['bg_medium'], padx=15, pady=10)
        network_frame.pack(fill=tk.X, pady=5)
        
        self.network_label = tk.Label(network_frame, text="Сеть: ↓ 0 KB/s ↑ 0 KB/s", 
                                     font=('Arial', 12), fg=self.colors['text_primary'], 
                                     bg=self.colors['bg_medium'])
        self.network_label.pack(anchor=tk.W)

    def setup_settings_tab(self):
        """Настройка вкладки настроек"""
        # Здесь будет расширенная версия настроек из вашего кода
        pass

    def start_system_monitor(self):
        """Запуск мониторинга системы"""
        def monitor_loop():
            old_network = psutil.net_io_counters()
            while True:
                try:
                    # CPU
                    cpu_percent = psutil.cpu_percent(interval=1)
                    self.cpu_bar['value'] = cpu_percent
                    self.cpu_label.config(text=f"CPU: {cpu_percent}%")
                    
                    # RAM
                    ram = psutil.virtual_memory()
                    ram_percent = ram.percent
                    self.ram_bar['value'] = ram_percent
                    self.ram_label.config(text=f"RAM: {ram_percent}% ({ram.used//1024//1024}MB / {ram.total//1024//1024}MB)")
                    
                    # Диск
                    disk = psutil.disk_usage('C:\\')
                    disk_percent = disk.percent
                    self.disk_bar['value'] = disk_percent
                    self.disk_label.config(text=f"Диск C: {disk_percent}%")
                    
                    # Сеть
                    new_network = psutil.net_io_counters()
                    download_speed = (new_network.bytes_recv - old_network.bytes_recv) / 1024
                    upload_speed = (new_network.bytes_sent - old_network.bytes_sent) / 1024
                    self.network_label.config(text=f"Сеть: ↓ {download_speed:.1f} KB/s ↑ {upload_speed:.1f} KB/s")
                    old_network = new_network
                    
                except Exception as e:
                    self.log_message(f"Ошибка мониторинга: {e}", "Ошибка")
                
                time.sleep(2)
        
        monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        monitor_thread.start()

    # НОВЫЕ ФУНКЦИИ

    def get_weather(self, city=None):
        """Получение погоды"""
        try:
            if not city:
                # Автоматическое определение города по IP
                response = requests.get('http://ip-api.com/json/')
                location_data = response.json()
                city = location_data.get('city', 'Moscow')
            
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={self.weather_api_key}&units=metric&lang=ru"
            response = requests.get(url)
            data = response.json()
            
            if response.status_code == 200:
                temp = data['main']['temp']
                description = data['weather'][0]['description']
                return f"В {city} сейчас {temp}°C, {description}"
            else:
                return "Не удалось получить данные о погоде"
                
        except Exception as e:
            return "Ошибка получения погоды"

    def tell_joke(self):
        """Рассказать шутку"""
        try:
            joke = pyjokes.get_joke(language='ru')
            return joke
        except:
            jokes = [
                "Почему программисты путают Хэллоуин и Рождество? Потому что Oct 31 == Dec 25!",
                "Сколько программистов нужно, чтобы вкрутить лампочку? Ни одного, это hardware проблема!",
                "Почему Python не смог переплыть реку? Потому что у него не было __float__!"
            ]
            return random.choice(jokes)

    def calculate_expression(self, expression):
        """Вычисление математических выражений"""
        try:
            # Безопасное вычисление
            allowed_chars = set('0123456789+-*/.() ')
            if all(c in allowed_chars for c in expression):
                result = eval(expression)
                return f"Результат: {result}"
            else:
                return "Недопустимое выражение"
        except:
            return "Не удалось вычислить выражение"

    def take_screenshot(self):
        """Сделать скриншот"""
        try:
            screenshot_dir = "screenshots"
            if not os.path.exists(screenshot_dir):
                os.makedirs(screenshot_dir)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{screenshot_dir}/screenshot_{timestamp}.png"
            
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            
            self.log_message(f"Скриншот сохранен: {filename}", "Система")
            return f"Скриншот сохранен как {filename}"
        except Exception as e:
            return f"Ошибка при создании скриншота: {e}"

    def set_brightness(self, level):
        """Установка яркости экрана"""
        try:
            if 0 <= level <= 100:
                sbc.set_brightness(level)
                return f"Яркость установлена на {level}%"
            else:
                return "Уровень яркости должен быть от 0 до 100"
        except Exception as e:
            return f"Ошибка настройки яркости: {e}"

    def internet_speed_test(self):
        """Тест скорости интернета"""
        try:
            self.speak("Проверяю скорость интернета, это может занять некоторое время")
            st = speedtest.Speedtest()
            download_speed = st.download() / 1024 / 1024  # MBps
            upload_speed = st.upload() / 1024 / 1024  # MBps
            
            return f"Скорость интернета: Скачивание {download_speed:.1f} Мбит/с, Отправка {upload_speed:.1f} Мбит/с"
        except Exception as e:
            return f"Ошибка проверки скорости: {e}"

    def wikipedia_search(self, query):
        """Поиск в Wikipedia"""
        try:
            wikipedia.set_lang("ru")
            summary = wikipedia.summary(query, sentences=2)
            return summary
        except wikipedia.exceptions.DisambiguationError as e:
            return f"Уточните запрос: {e.options[:3]}"
        except wikipedia.exceptions.PageError:
            return "Страница не найдена"
        except Exception as e:
            return f"Ошибка поиска: {e}"

    def set_timer(self, minutes):
        """Установка таймера"""
        try:
            seconds = int(minutes) * 60
            def timer_thread():
                time.sleep(seconds)
                self.speak("Время вышло! Таймер завершен.")
                self.play_sound("alarm")
            
            threading.Thread(target=timer_thread, daemon=True).start()
            return f"Таймер установлен на {minutes} минут"
        except:
            return "Ошибка установки таймера"

    def play_sound(self, sound_type):
        """Воспроизведение звуковых эффектов"""
        if not self.tts_enabled:
            return
            
        sounds = {
            "startup": "path_to_startup_sound.wav",
            "success": "path_to_success_sound.wav",
            "error": "path_to_error_sound.wav",
            "alarm": "path_to_alarm_sound.wav"
        }
        
        # Здесь можно добавить загрузку звуковых файлов
        # pygame.mixer.Sound(sounds[sound_type]).play()

    def execute_command(self, command):
        """Расширенная обработка команд"""
        command_lower = command.lower()
        
        # Существующие команды...
        
        # НОВЫЕ КОМАНДЫ:
        
        # Погода
        elif any(word in command_lower for word in ["погода", "какая погода"]):
            city = None
            if "в " in command_lower:
                city = command_lower.split("в ")[1].split()[0]
            return self.get_weather(city)
        
        # Шутка
        elif any(word in command_lower for word in ["шутка", "пошути", "рассмеши"]):
            return self.tell_joke()
        
        # Калькулятор
        elif any(word in command_lower for word in ["посчитай", "вычисли", "сколько будет"]):
            expression = command_lower.replace("посчитай", "").replace("вычисли", "").replace("сколько будет", "").strip()
            return self.calculate_expression(expression)
        
        # Скриншот
        elif any(word in command_lower for word in ["скриншот", "сделай скриншот"]):
            return self.take_screenshot()
        
        # Яркость
        elif any(word in command_lower for word in ["яркость"]):
            if "на " in command_lower:
                level = command_lower.split("на ")[1].split()[0]
                try:
                    return self.set_brightness(int(level))
                except:
                    return "Укажите уровень яркости от 0 до 100"
            else:
                return "Укажите уровень яркости, например: яркость на 50"
        
        # Скорость интернета
        elif any(word in command_lower for word in ["скорость интернета", "проверь интернет"]):
            return self.internet_speed_test()
        
        # Википедия
        elif any(word in command_lower for word in ["википедия", "что такое", "кто такой"]):
            query = command_lower.replace("википедия", "").replace("что такое", "").replace("кто такой", "").strip()
            return self.wikipedia_search(query)
        
        # Таймер
        elif any(word in command_lower for word in ["таймер", "засеки время"]):
            if "на " in command_lower:
                minutes = command_lower.split("на ")[1].split()[0]
                return self.set_timer(minutes)
            else:
                return "Укажите время для таймера, например: таймер на 5 минут"
        
        else:
            return "Не понял команду. Попробуйте еще раз."

    def create_quick_commands(self, parent):
        """Обновленная панель быстрых команд"""
        quick_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        quick_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(quick_frame, text="🚀 Быстрые команды", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        # Новые команды в быстром доступе
        commands = [
            ("🌤️ Погода", "погода"),
            ("😂 Шутка", "расскажи шутку"),
            ("📸 Скриншот", "сделай скриншот"),
            ("💡 Яркость 50%", "яркость на 50"),
            ("🌐 Скорость интернета", "скорость интернета"),
            ("⏰ Таймер 5 мин", "таймер на 5"),
            ("📚 Википедия", "википедия python"),
            ("🧮 Калькулятор", "посчитай 2+2"),
        ]
        
        buttons_frame = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame.pack(fill=tk.X, pady=5)
        
        for text, cmd in commands:
            btn = tk.Button(buttons_frame, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                          font=('Arial', 9), relief='flat', padx=10, pady=5,
                          activebackground=self.colors['button_hover'])
            btn.pack(side=tk.LEFT, padx=2)

    # Остальные методы из вашего кода остаются без изменений...
    # (create_status_panel, create_log_section, create_control_panel, create_info_panel и т.д.)

    def safe_exit(self):
        """Безопасный выход с сохранением состояния"""
        self.log_message("Завершение работы...", "Система")
        self.speak("Декстер завершает работу! До свидания!")
        self.play_sound("shutdown")
        self.stop_listening()
        self.save_config()
        
        # Сохранение истории команд
        try:
            with open('commands_history.json', 'w', encoding='utf-8') as f:
                json.dump(self.commands_history[-100:], f, ensure_ascii=False, indent=2)
        except:
            pass
            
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
        input("Нажмите Enter для выхода...")
        sys.exit(1)

if __name__ == "__main__":
    main()