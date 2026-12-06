import speech_recognition as sr
import pyttsx3
import webbrowser
import re
from datetime import datetime
import os
import subprocess
import random
import time
import psutil  # Для управления процессами
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from threading import Thread, Lock
import sys
import traceback
import requests  # Для получения новостей
import json

class VoiceAssistant:
    def __init__(self):
        self.setup_gui()  # Сначала создаем GUI
        self.setup_tts()
        self.setup_stt()
        self.is_active = False
        self.processing_lock = Lock()  # Блокировка для предотвращения конфликтов
        self.shutdown_flag = False  # Флаг для корректного завершения
        
        # Запускаем приветствие в отдельном потоке после инициализации GUI
        self.root.after(1000, lambda: self.safe_speak("Голосовой помощник Декстер версия 2.3 готов к работе. Скажите 'Декстер здорово' для активации."))
        
    def setup_gui(self):
        """Настройка графического интерфейса"""
        try:
            self.root = tk.Tk()
            self.root.title("Голосовой помощник Декстер v2.3")
            self.root.geometry("1100x750")
            self.root.configure(bg='#0a0a0a')  # Черный фон
            self.root.resizable(True, True)
            
            # Обработка закрытия окна
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
            # Центрируем окно
            self.root.eval('tk::PlaceWindow . center')
            
            # Стиль для виджетов
            style = ttk.Style()
            style.theme_use('clam')
            style.configure('TLabel', background='#0a0a0a', foreground='#e6e6e6', font=('Segoe UI', 10))
            style.configure('Title.TLabel', background='#0a0a0a', foreground='#ff3333', font=('Segoe UI', 18, 'bold'))  # Красный
            style.configure('Subtitle.TLabel', background='#0a0a0a', foreground='#ff6666', font=('Segoe UI', 12, 'bold'))  # Светло-красный
            style.configure('Command.TLabel', background='#0a0a0a', foreground='#e0e0e0', font=('Segoe UI', 10))
            style.configure('Status.TLabel', background='#0a0a0a', foreground='#ff4444', font=('Segoe UI', 11, 'bold'))  # Красный
            style.configure('TFrame', background='#0a0a0a')
            
            # Заголовок с градиентом
            header_frame = ttk.Frame(self.root, style='TFrame')
            header_frame.pack(fill=tk.X, padx=20, pady=15)
            
            title_frame = tk.Frame(header_frame, bg='#0a0a0a', height=60)
            title_frame.pack(fill=tk.X, pady=5)
            title_frame.pack_propagate(False)
            
            # Градиентный заголовок
            title_canvas = tk.Canvas(title_frame, bg='#0a0a0a', height=60, highlightthickness=0)
            title_canvas.pack(fill=tk.X)
            
            # Создаем градиентный фон (черно-красный)
            for i in range(60):
                color = f'#{int(10 + (40/60)*i):02x}{int(10):02x}{int(10):02x}'
                title_canvas.create_line(0, i, 1100, i, fill=color)
            
            title_canvas.create_text(550, 30, text="🎙️ Голосовой помощник ДЕКСТЕР", 
                                   fill='#ff3333', font=('Segoe UI', 20, 'bold'))  # Красный
            
            # Индикатор статуса
            status_indicator_frame = ttk.Frame(header_frame)
            status_indicator_frame.pack(side=tk.RIGHT, padx=10)
            
            ttk.Label(status_indicator_frame, text="Статус:", style='TLabel').pack(side=tk.LEFT, padx=(0, 5))
            
            self.status_indicator = tk.Canvas(status_indicator_frame, width=24, height=24, bg='#0a0a0a', highlightthickness=0)
            self.status_indicator.pack(side=tk.RIGHT)
            self.indicator_circle = self.status_indicator.create_oval(4, 4, 20, 20, fill='#666666', outline='#ff6666', width=2)  # Серый по умолчанию
            
            # Основной контейнер
            main_container = ttk.Frame(self.root)
            main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            # Левая панель - лог диалога
            left_panel = tk.Frame(main_container, bg='#1a1a1a', relief=tk.RAISED, bd=2)  # Темно-серый
            left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
            
            # Заголовок лога
            log_header = tk.Frame(left_panel, bg='#2a0a0a', height=30)  # Темно-красный
            log_header.pack(fill=tk.X)
            log_header.pack_propagate(False)
            
            tk.Label(log_header, text="💬 Диалог с Декстером", bg='#2a0a0a', fg='#ff6666',  # Светло-красный
                    font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, pady=5)
            
            # Текстовое поле для лога
            self.log_text = scrolledtext.ScrolledText(
                left_panel, 
                wrap=tk.WORD, 
                width=50, 
                height=25,
                bg='#2a2a2a',  # Серый
                fg='#e6e6e6',
                insertbackground='#ff3333',  # Красный
                font=('Consolas', 10),
                relief=tk.FLAT,
                padx=15,
                pady=15,
                selectbackground='#ff3333'  # Красный
            )
            self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.log_text.config(state=tk.DISABLED)
            
            # Правая панель - команды
            right_panel = tk.Frame(main_container, bg='#1a1a1a', relief=tk.RAISED, bd=2, width=320)  # Темно-серый
            right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(15, 0))
            right_panel.pack_propagate(False)
            
            # Заголовок команд
            commands_header = tk.Frame(right_panel, bg='#2a0a0a', height=30)  # Темно-красный
            commands_header.pack(fill=tk.X)
            commands_header.pack_propagate(False)
            
            tk.Label(commands_header, text="🎯 Доступные команды", bg='#2a0a0a', fg='#ff6666',  # Светло-красный
                    font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, pady=5)
            
            # Контейнер для прокрутки команд
            commands_container = tk.Frame(right_panel, bg='#2a2a2a')  # Серый
            commands_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            # Canvas и Scrollbar
            canvas = tk.Canvas(commands_container, bg='#2a2a2a', highlightthickness=0)  # Серый
            scrollbar = ttk.Scrollbar(commands_container, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg='#2a2a2a')  # Серый
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Секции команд
            sections = [
                {
                    "title": "🔮 КОМАНДЫ АКТИВАЦИИ",
                    "commands": [
                        "'Декстер здорово' - активировать помощника",
                        "'Декстер привет' - приветствие и активация",
                        "'Декстер хватит' - режим ожидания", 
                        "'Выход' - завершить работу"
                    ]
                },
                {
                    "title": "🧮 МАТЕМАТИКА",
                    "commands": [
                        "'Посчитай [выражение]' - решить математическое выражение",
                        "'Сколько будет [выражение]' - решить математическое выражение",
                        "'Умножь [число] на [число]' - умножение",
                        "'Раздели [число] на [число]' - деление",
                        "'Прибавь [число] к [число]' - сложение",
                        "'Вычти [число] из [число]' - вычитание"
                    ]
                },
                {
                    "title": "📰 НОВОСТИ",
                    "commands": [
                        "'Какие новости' - последние новости",
                        "'Расскажи новости' - последние новости",
                        "'Что нового в мире' - мировые новости"
                    ]
                },
                {
                    "title": "🌐 БРАУЗЕР И ПОИСК",
                    "commands": [
                        "'Открой/Включи/Запусти браузер' - запустить Chrome",
                        "'Закрой браузер' - закрыть Chrome",
                        "'Найди [запрос]' - поиск в Google",
                        "'Поиск [запрос]' - поиск в Google"
                    ]
                },
                {
                    "title": "🎵 МУЗЫКА",
                    "commands": [
                        "'Включи музыку' - запустить Spotify",
                        "'Выключи музыку' - закрыть Spotify"
                    ]
                },
                {
                    "title": "🎮 ИГРЫ (ЗАПУСК/ЗАКРЫТИЕ)",
                    "commands": [
                        "'Открой/Включи/Запусти/Закрой CS' - Counter-Strike 2",
                        "'Открой/Включи/Запусти/Закрой roblox' - Roblox",
                        "'Открой/Включи/Запусти/Закрой Among Us' - Among Us",
                        "'Открой/Включи/Запусти/Закрой Terraria' - Terraria",
                        "'Открой/Включи/Запусти/Закрой BeamNG' - BeamNG.drive",
                        "'Открой/Включи/Запусти/Закрой Buckshot' - Buckshot Roulette",
                        "'Открой/Включи/Запусти/Закрой The Forest' - The Forest",
                        "'Открой/Включи/Запусти/Закрой Geometry Dash' - Geometry Dash",
                        "'Открой/Включи/Запусти/Закрой Human Fall Flat' - Human Fall Flat",
                        "'Открой/Включи/Запусти/Закрой PANICORE' - PANICORE",
                        "'Открой/Включи/Запусти/Закрой Portal 2' - Portal 2",
                        "'Открой/Включи/Запусти/Закрой Raft' - Raft",
                        "'Открой/Включи/Запусти/Закрой REPO' - R.E.P.O.",
                        "'Открой/Включи/Запусти/Закрой Sons Of The Forest' - Sons Of The Forest",
                        "'Открой/Включи/Запусти/Закрой Soundpad' - Soundpad",
                        "'Открой/Включи/Запусти/Закрой osu' - osu!",
                        "'Открой/Включи/Запусти/Закрой пик' - Peak",
                        "'Открой/Включи/Запусти/Закрой lunar' - Lunar Client"
                    ]
                },
                {
                    "title": "💬 СОЦСЕТИ",
                    "commands": [
                        "'Открой/Включи/Запусти/Закрой Discord' - запустить Discord",
                        "'Открой/Включи/Запусти/Закрой Telegram' - запустить Telegram",
                        "'Открой/Включи/Запусти/Закрой YouTube' - запустить YouTube"
                    ]
                },
                {
                    "title": "⚙️ СИСТЕМА",
                    "commands": [
                        "'Сверни все окна' - минимизировать окна",
                        "'Закрой все программы' - закрыть все приложения",
                        "'Выключи компьютер' - завершение работы ПК",
                        "'Перезагрузи компьютер' - перезагрузка ПК",
                        "'Статус системы' - информация о системе"
                    ]
                },
                {
                    "title": "💡 ИНФОРМАЦИЯ",
                    "commands": [
                        "'Ты знаешь Виталика' - информация о Виталике",
                        "'Привет' - приветствие",
                        "'Как дела' - спросить о состоянии",
                        "'Спасибо' - поблагодарить",
                        "'Версия' - информация о версии"
                    ]
                }
            ]
            
            # Заполняем команды
            for i, section in enumerate(sections):
                # Заголовок секции
                section_frame = tk.Frame(scrollable_frame, bg='#2a2a2a')  # Серый
                section_frame.pack(fill=tk.X, pady=(15 if i > 0 else 5))
                
                title_label = tk.Label(
                    section_frame, 
                    text=section["title"], 
                    bg='#2a2a2a',  # Серый
                    fg='#ff3333',  # Красный
                    font=('Segoe UI', 11, 'bold'),
                    anchor='w'
                )
                title_label.pack(fill=tk.X, padx=10, pady=(5, 10))
                
                # Команды секции
                for cmd in section["commands"]:
                    cmd_frame = tk.Frame(scrollable_frame, bg='#2a2a2a')  # Серый
                    cmd_frame.pack(fill=tk.X, pady=3, padx=10)
                    
                    # Декоративная точка
                    dot_label = tk.Label(cmd_frame, text="▪", bg='#2a2a2a', fg='#ff6666', font=('Arial', 14))  # Светло-красный
                    dot_label.pack(side=tk.LEFT, padx=(0, 8))
                    
                    cmd_label = tk.Label(
                        cmd_frame, 
                        text=cmd, 
                        bg='#2a2a2a',  # Серый
                        fg='#e6e6e6', 
                        font=('Segoe UI', 9),
                        wraplength=280,
                        justify=tk.LEFT,
                        anchor='w'
                    )
                    cmd_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            # Статус бар
            status_frame = tk.Frame(self.root, bg='#2a0a0a', relief=tk.SUNKEN, bd=1)  # Темно-красный
            status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=5)
            
            # Левый side - статус активации
            left_status_frame = tk.Frame(status_frame, bg='#2a0a0a')
            left_status_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            self.status_label = tk.Label(
                left_status_frame, 
                text="🔴 Ожидание активации...", 
                bg='#2a0a0a',  # Темно-красный
                fg='#ff6666',  # Светло-красный
                font=('Segoe UI', 11, 'bold'),
                anchor=tk.W,
                padx=10,
                pady=5
            )
            self.status_label.pack(side=tk.LEFT)
            
            # Правый side - версия
            right_status_frame = tk.Frame(status_frame, bg='#2a0a0a')
            right_status_frame.pack(side=tk.RIGHT)
            
            self.version_label = tk.Label(
                right_status_frame, 
                text="v2.3", 
                bg='#2a0a0a',  # Темно-красный
                fg='#ff6666',  # Светло-красный
                font=('Segoe UI', 11, 'bold'),
                anchor=tk.E,
                padx=10,
                pady=5
            )
            self.version_label.pack(side=tk.RIGHT)
            
            # Обновляем интерфейс
            self.root.update()
            
            # Настраиваем прокрутку колесиком мыши
            def _on_mousewheel(event):
                canvas.yview_scroll(int(-1*(event.delta/120)), "units")
            canvas.bind_all("<MouseWheel>", _on_mousewheel)
            
        except Exception as e:
            print(f"Ошибка инициализации GUI: {e}")
            traceback.print_exc()
            raise
    
    def on_closing(self):
        """Обработка закрытия окна"""
        if self.show_exit_confirmation():
            self.shutdown_flag = True
            self.root.quit()
            self.root.destroy()
    
    def safe_speak(self, text, wait=True):
        """Безопасное озвучивание с обработкой ошибок"""
        try:
            self.speak(text, wait)
        except Exception as e:
            print(f"Ошибка в safe_speak: {e}")
            self.add_to_log("Система", f"Ошибка озвучивания: {str(e)}")
    
    def show_exit_confirmation(self):
        """Показать диалоговое окно подтверждения выхода"""
        try:
            result = messagebox.askokcancel(
                "Выход - Декстер v2.3",
                "Вы уверены, что хотите выйти?",
                parent=self.root,
                icon='question'
            )
            return result
        except Exception as e:
            print(f"Ошибка в диалоге выхода: {e}")
            return True
    
    def update_status(self, message, is_active=False):
        """Обновление статуса в интерфейсе"""
        try:
            if self.shutdown_flag:
                return
                
            # Обновляем текст статуса с информацией об активации
            status_text = f"{message}"
            if is_active:
                status_text += " | 🟢 АКТИВИРОВАН"
            else:
                status_text += " | 🔴 НЕ АКТИВИРОВАН"
                
            self.status_label.config(text=status_text)
            
            # Обновляем цвет индикатора
            color = '#ff3333' if is_active else '#666666'  # Красный активный, серый неактивный
            self.status_indicator.itemconfig(self.indicator_circle, fill=color)
            
            # Анимация индикатора
            if is_active:
                self.status_indicator.itemconfig(self.indicator_circle, outline='#ff6666')  # Светло-красный
            else:
                self.status_indicator.itemconfig(self.indicator_circle, outline='#0a0a0a')  # Черный
                
            self.root.update_idletasks()
        except Exception as e:
            print(f"Ошибка обновления статуса: {e}")
    
    def add_to_log(self, speaker, text):
        """Добавление сообщения в лог"""
        try:
            if self.shutdown_flag:
                return
                
            self.log_text.config(state=tk.NORMAL)
            
            # Текущее время
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # Определяем цвет в зависимости от говорящего
            if speaker == "Декстер":
                tag_color = "#ff3333"  # Красный
                prefix = f"[{timestamp}] Декстер: "
            else:
                tag_color = "#ff6666"  # Светло-красный
                prefix = f"[{timestamp}] Вы: "
            
            # Добавляем сообщение
            self.log_text.insert(tk.END, prefix, speaker)
            self.log_text.insert(tk.END, f"{text}\n")
            
            # Применяем цвет
            self.log_text.tag_add(speaker, "end-2c", "end-1c")
            self.log_text.tag_config(speaker, foreground=tag_color, font=('Consolas', 10, 'bold'))
            
            # Прокручиваем до конца
            self.log_text.see(tk.END)
            self.log_text.config(state=tk.DISABLED)
            
        except Exception as e:
            print(f"Ошибка добавления в лог: {e}")

    def setup_tts(self):
        """Настройка русского голоса"""
        try:
            self.tts_engine = pyttsx3.init()
            
            voices = self.tts_engine.getProperty('voices')
            
            # Ищем русские голоса
            russian_voices = []
            for voice in voices:
                voice_lower = voice.name.lower() + " " + voice.id.lower()
                if any(word in voice_lower for word in ['russian', 'ru-', 'ирена', 'елена']):
                    russian_voices.append(voice)
            
            if russian_voices:
                self.tts_engine.setProperty('voice', russian_voices[0].id)
                print(f"✅ Выбран голос: {russian_voices[0].name}")
            else:
                print("⚠ Русский голос не найден, используется стандартный")
            
            self.tts_engine.setProperty('rate', 150)
            self.tts_engine.setProperty('volume', 1.0)
            
        except Exception as e:
            print(f"Ошибка инициализации TTS: {e}")
            # Создаем заглушку для TTS
            self.tts_engine = None
    
    def setup_stt(self):
        """Настройка распознавания речи как у Алисы"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Улучшенные настройки для лучшего распознавания (как у Алисы)
            self.recognizer.energy_threshold = 300  # Более чувствительный порог
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.dynamic_energy_adjustment_damping = 0.15
            self.recognizer.pause_threshold = 0.8  # Пауза для определения конца фразы
            self.recognizer.operation_timeout = None
            self.recognizer.phrase_threshold = 0.3  # Порог для начала распознавания
            self.recognizer.non_speaking_duration = 0.5  # Минимальная тишина после фразы
            
            print("Калибровка микрофона для улучшенного распознавания...")
            with self.microphone as source:
                # Более длительная калибровка для лучшего качества
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
            print("Калибровка завершена!")
            
        except Exception as e:
            print(f"Ошибка инициализации STT: {e}")
            self.recognizer = None
            self.microphone = None

    def calculate_math(self, expression):
        """Вычисление математического выражения"""
        try:
            # Заменяем русские слова на математические операторы
            expression = expression.lower()
            expression = expression.replace('умножь', '*').replace('умножить', '*')
            expression = expression.replace('раздели', '/').replace('разделить', '/')
            expression = expression.replace('прибавь', '+').replace('прибавить', '+')
            expression = expression.replace('плюс', '+')
            expression = expression.replace('вычти', '-').replace('вычесть', '-')
            expression = expression.replace('минус', '-')
            expression = expression.replace('на', '').replace('к', '').replace('из', '')
            
            # Убираем лишние слова
            expression = re.sub(r'(сколько будет|посчитай|вычисли|реши)', '', expression)
            
            # Извлекаем числа и операторы
            numbers = re.findall(r'\d+\.?\d*', expression)
            operators = re.findall(r'[\+\-\*\/]', expression)
            
            if len(numbers) < 2 or len(operators) < 1:
                return "Не могу понять математическое выражение"
            
            # Преобразуем числа в float
            nums = [float(num) for num in numbers]
            
            # Выполняем вычисление
            result = nums[0]
            for i, op in enumerate(operators):
                if op == '+':
                    result += nums[i+1]
                elif op == '-':
                    result -= nums[i+1]
                elif op == '*':
                    result *= nums[i+1]
                elif op == '/':
                    if nums[i+1] == 0:
                        return "Ошибка: деление на ноль"
                    result /= nums[i+1]
            
            return f"Результат: {result}"
            
        except Exception as e:
            return f"Ошибка вычисления: {str(e)}"

    def get_news(self):
        """Получение последних новостей"""
        try:
            # Используем News API (бесплатный ключ для демо)
            # В реальном приложении нужно получить API ключ на newsapi.org
            api_key = "demo_key"  # Замените на реальный API ключ
            url = f"https://newsapi.org/v2/top-headlines?country=ru&apiKey={api_key}"
            
            # Если нет API ключа, используем заглушку
            if api_key == "demo_key":
                news_items = [
                    "Обновление Декстер до версии 2.3 с математикой и новостями",
                    "Искусственный интеллект продолжает развиваться быстрыми темпами",
                    "Новые технологии делают голосовых помощников умнее",
                    "Программирование становится доступнее для всех"
                ]
                news_text = "Последние новости: " + ". ".join(news_items)
                return news_text
            
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                news_data = response.json()
                articles = news_data.get('articles', [])[:5]  # Берем 5 последних новостей
                
                if not articles:
                    return "Новости временно недоступны"
                
                news_items = []
                for article in articles:
                    title = article.get('title', '').split(' - ')[0]  # Убираем источник из заголовка
                    if title:
                        news_items.append(title)
                
                news_text = "Последние новости: " + ". ".join(news_items)
                return news_text
            else:
                return "Не удалось получить новости"
                
        except Exception as e:
            print(f"Ошибка получения новостей: {e}")
            return "Новости временно недоступны. Проверьте подключение к интернету."

    def get_random_greeting(self):
        """Случайное приветствие"""
        greetings = [
            "Здорово, жду команды! Версия 2.3 готова к работе!",
            "Привет! Декстер версия 2.3 к вашим услугам!",
            "Слушаю вас! Обновленная версия 2.3 работает стабильно!",
            "Давайте работать! Версия 2.3 улучшена и оптимизирована!",
            "Готов к работе! Декстер 2.3 ждет ваших команд!"
        ]
        return random.choice(greetings)
    
    def get_random_farewell(self):
        """Случайное прощание с озвучкой"""
        farewells = [
            "Удачи! Возвращайтесь скорее! Декстер 2.3 будет ждать!",
            "До скорой встречи! Буду скучать! Версия 2.3 всегда на посту!",
            "Был рад помочь! Заходите ещё! Обновления продолжаются!",
            "Возвращайтесь! Я буду ждать! Версия 2.3 готова к работе!",
            "Пока-пока! Не забывайте меня! Декстер 2.3 всегда на связи!"
        ]
        farewell = random.choice(farewells)
        self.safe_speak(farewell)  # Озвучиваем прощание
        return farewell
    
    def get_random_thanks_response(self):
        """Случайный ответ на спасибо"""
        responses = [
            "Не за что! Обращайся ещё! Версия 2.3 всегда готова помочь!",
            "Всегда пожалуйста! Рад работать стабильнее в версии 2.3!",
            "Рад был помочь! Декстер 2.3 становится лучше!",
            "Для вас всегда! Обновленная версия 2.3 работает без сбоев!",
            "Это моя работа! Спасибо за использование Декстер 2.3!"
        ]
        return random.choice(responses)
    
    def get_random_search_response(self):
        """Случайный ответ на поиск"""
        responses = [
            "Ищу в Google: {}",
            "Сейчас найду в Google: {}",
            "Поиск по запросу в Google: {}",
            "Ищу информацию о: {}",
            "Запускаю поиск в Google: {}"
        ]
        return random.choice(responses).format

    def get_system_status(self):
        """Получение статуса системы"""
        try:
            # Загрузка CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Использование памяти
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_used_gb = memory.used / (1024 ** 3)
            memory_total_gb = memory.total / (1024 ** 3)
            
            # Дисковое пространство
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            disk_free_gb = disk.free / (1024 ** 3)
            disk_total_gb = disk.total / (1024 ** 3)
            
            status_report = (
                f"Статус системы:\n"
                f"• Процессор: {cpu_percent}% загружен\n"
                f"• Память: {memory_percent}% ({memory_used_gb:.1f}ГБ / {memory_total_gb:.1f}ГБ)\n"
                f"• Диск: {disk_percent}% свободно ({disk_free_gb:.1f}ГБ / {disk_total_gb:.1f}ГБ)\n"
                f"• Декстер v2.3: Работает стабильно"
            )
            
            return status_report
            
        except Exception as e:
            return f"Не удалось получить статус системы: {str(e)}"

    def safe_subprocess_popen(self, command):
        """Безопасный запуск процесса"""
        try:
            if isinstance(command, list):
                return subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                return subprocess.Popen(command, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as e:
            print(f"Ошибка запуска процесса {command}: {e}")
            return None

    def safe_terminate_process(self, process_names, timeout=3):
        """Безопасное завершение процессов"""
        try:
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(proc_name.lower() in proc.info['name'].lower() for proc_name in process_names):
                        proc.terminate()
                        proc.wait(timeout=timeout)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            return closed
        except Exception as e:
            print(f"Ошибка завершения процессов {process_names}: {e}")
            return False

    def shutdown_computer(self, timer=60):
        """Выключение компьютера"""
        try:
            # Подтверждение выключения
            self.speak(f"Выключаю компьютер через {timer} секунд. Для отмены скажите 'отмена'. Декстер 2.3")
            
            # Ждем подтверждение 10 секунд
            start_time = time.time()
            while time.time() - start_time < 10:
                if self.shutdown_flag:
                    return "Выключение отменено"
                    
                command = self.listen_command(timeout=5)
                if command and any(word in command for word in ['отмена', 'стоп', 'отмени', 'не надо']):
                    self.speak("Выключение отменено! Декстер 2.3 продолжает работу")
                    return "Выключение отменено"
            
            # Выполняем выключение
            os.system(f"shutdown /s /t {timer}")
            return f"Компьютер будет выключен через {timer} секунд. Декстер 2.3"
            
        except Exception as e:
            print(f"Ошибка выключения: {e}")
            return "Не удалось выключить компьютер"

    def restart_computer(self, timer=60):
        """Перезагрузка компьютера"""
        try:
            # Подтверждение перезагрузки
            self.speak(f"Перезагружаю компьютер через {timer} секунд. Для отмены скажите 'отмена'. Декстер 2.3")
            
            # Ждем подтверждение 10 секунд
            start_time = time.time()
            while time.time() - start_time < 10:
                if self.shutdown_flag:
                    return "Перезагрузка отменена"
                    
                command = self.listen_command(timeout=5)
                if command and any(word in command for word in ['отмена', 'стоп', 'отмени', 'не надо']):
                    self.speak("Перезагрузка отменена! Декстер 2.3 продолжает работу")
                    return "Перезагрузка отменена"
            
            # Выполняем перезагрузку
            os.system(f"shutdown /r /t {timer}")
            return f"Компьютер будет перезагружен через {timer} секунд. Декстер 2.3"
            
        except Exception as e:
            print(f"Ошибка перезагрузки: {e}")
            return "Не удалось перезагрузить компьютер"

    def speak(self, text, wait=True):
        """Озвучивание текста с обработкой ошибок"""
        try:
            if not text or self.shutdown_flag:
                return
                
            print(f"Декстер: {text}")
            self.add_to_log("Декстер", text)
            
            if self.tts_engine:
                if wait:
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
                else:
                    self.tts_engine.say(text)
                    self.tts_engine.startLoop(False)
                    self.tts_engine.iterate()
                    self.tts_engine.endLoop()
                    
        except Exception as e:
            print(f"Ошибка озвучивания: {e}")
            self.add_to_log("Система", f"Ошибка озвучивания: {str(e)}")

    def listen_command(self, timeout=10):
        """Прослушивание команд с улучшенным распознаванием"""
        if not self.recognizer or not self.microphone:
            print("Распознавание речи недоступно")
            return None
            
        try:
            with self.microphone as source:
                print(f"🎤 Слушаю... (таймаут: {timeout} сек)")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Улучшенное прослушивание с лучшими параметрами
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout,
                    phrase_time_limit=8  # Максимальная длина фразы
                )
            
            print("🔍 Распознаю...")
            command = self.recognizer.recognize_google(audio, language="ru-RU")
            command = command.lower().strip()
            
            print(f"Вы сказали: {command}")
            self.add_to_log("Вы", command)
            
            return command
            
        except sr.WaitTimeoutError:
            print("⏰ Время ожидания команды истекло")
            return None
        except sr.UnknownValueError:
            print("❌ Не удалось распознать речь")
            self.add_to_log("Система", "Речь не распознана")
            return None
        except sr.RequestError as e:
            print(f"❌ Ошибка сервиса распознавания: {e}")
            self.add_to_log("Система", f"Ошибка сервиса распознавания: {str(e)}")
            return None
        except Exception as e:
            print(f"❌ Неожиданная ошибка при прослушивании: {e}")
            self.add_to_log("Система", f"Ошибка прослушивания: {str(e)}")
            return None

    def process_command(self, command):
        """Обработка команд с улучшенной логикой"""
        if not command:
            return False
            
        command_lower = command.lower()
        
        # Активация помощника
        if any(phrase in command_lower for phrase in ['декс', 'дестер', 'декстер']):
            if any(word in command_lower for word in ['здорово', 'привет', 'хей', 'эй', 'слушай']):
                self.is_active = True
                self.update_status("Активирован", True)
                response = self.get_random_greeting()
                self.safe_speak(response)
                return True
            elif any(word in command_lower for word in ['хватит', 'стоп', 'молчи', 'замолчи', 'отстань']):
                self.is_active = False
                self.update_status("Ожидание активации", False)
                self.safe_speak("Перехожу в режим ожидания. Скажите 'Декстер здорово' для активации.")
                return True
            elif any(word in command_lower for word in ['пока', 'выход', 'заверши', 'закройся']):
                self.safe_speak(self.get_random_farewell())
                self.root.after(2000, self.on_closing)
                return True
        
        # Если помощник не активирован, игнорируем команды
        if not self.is_active:
            return False
        
        # Математические операции
        if any(word in command_lower for word in ['посчитай', 'сколько будет', 'вычисли', 'реши']):
            result = self.calculate_math(command_lower)
            self.safe_speak(result)
            return True
            
        # Конкретные математические операции
        elif any(word in command_lower for word in ['умножь', 'умножить']):
            result = self.calculate_math(command_lower)
            self.safe_speak(result)
            return True
            
        elif any(word in command_lower for word in ['раздели', 'разделить']):
            result = self.calculate_math(command_lower)
            self.safe_speak(result)
            return True
            
        elif any(word in command_lower for word in ['прибавь', 'прибавить', 'плюс']):
            result = self.calculate_math(command_lower)
            self.safe_speak(result)
            return True
            
        elif any(word in command_lower for word in ['вычти', 'вычесть', 'минус']):
            result = self.calculate_math(command_lower)
            self.safe_speak(result)
            return True
        
        # Новости
        elif any(word in command_lower for word in ['новости', 'что нового', 'расскажи новости']):
            news = self.get_news()
            self.safe_speak(news)
            return True
        
        # Браузер
        elif any(phrase in command_lower for phrase in ['открой браузер', 'включи браузер', 'запусти браузер']):
            self.safe_speak("Открываю Google Chrome")
            self.safe_subprocess_popen("start chrome")
            return True
        elif any(phrase in command_lower for phrase in ['закрой браузер', 'выключи браузер']):
            self.safe_speak("Закрываю Google Chrome")
            self.safe_terminate_process(['chrome.exe', 'msedge.exe'])
            return True
        
        # Поиск в Google
        elif any(word in command_lower for word in ['найди', 'поиск', 'найти']):
            search_query = re.sub(r'(найди|поиск|найти)\s+', '', command_lower, flags=re.IGNORECASE).strip()
            if search_query:
                self.safe_speak(self.get_random_search_response()(search_query))
                webbrowser.open(f"https://www.google.com/search?q={search_query}")
            else:
                self.safe_speak("Что именно найти?")
            return True
        
        # Музыка
        elif any(phrase in command_lower for phrase in ['включи музыку', 'запусти музыку']):
            self.safe_speak("Включаю Spotify")
            self.safe_subprocess_popen("start spotify")
            return True
        elif any(phrase in command_lower for phrase in ['выключи музыку', 'останови музыку']):
            self.safe_speak("Выключаю Spotify")
            self.safe_terminate_process(['spotify.exe'])
            return True
        
        # Соцсети и мессенджеры
        elif any(phrase in command_lower for phrase in ['открой discord', 'включи discord', 'запусти discord']):
            self.safe_speak("Открываю Discord")
            self.safe_subprocess_popen("start discord")
            return True
        elif any(phrase in command_lower for phrase in ['закрой discord', 'выключи discord']):
            self.safe_speak("Закрываю Discord")
            self.safe_terminate_process(['discord.exe'])
            return True
        
        elif any(phrase in command_lower for phrase in ['открой telegram', 'включи telegram', 'запусти telegram']):
            self.safe_speak("Открываю Telegram")
            self.safe_subprocess_popen("start telegram")
            return True
        elif any(phrase in command_lower for phrase in ['закрой telegram', 'выключи telegram']):
            self.safe_speak("Закрываю Telegram")
            self.safe_terminate_process(['telegram.exe'])
            return True
        
        elif any(phrase in command_lower for phrase in ['открой youtube', 'включи youtube', 'запусти youtube']):
            self.safe_speak("Открываю YouTube")
            webbrowser.open("https://www.youtube.com")
            return True
        
        # Системные команды
        elif any(phrase in command_lower for phrase in ['сверни все окна', 'сверни окна']):
            self.safe_speak("Сворачиваю все окна")
            self.safe_subprocess_popen("powershell -command \"(New-Object -ComObject Shell.Application).MinimizeAll()\"")
            return True
        
        elif any(phrase in command_lower for phrase in ['закрой все программы', 'закрой все приложения']):
            self.safe_speak("Закрываю все программы")
            closed = self.safe_terminate_process([
                'chrome.exe', 'msedge.exe', 'spotify.exe', 'discord.exe', 
                'telegram.exe', 'steam.exe', 'code.exe'
            ])
            if closed:
                self.safe_speak("Все основные программы закрыты")
            else:
                self.safe_speak("Не все программы удалось закрыть")
            return True
        
        elif any(phrase in command_lower for phrase in ['выключи компьютер', 'выключи пк']):
            response = self.shutdown_computer()
            self.safe_speak(response)
            return True
        
        elif any(phrase in command_lower for phrase in ['перезагрузи компьютер', 'перезагрузи пк']):
            response = self.restart_computer()
            self.safe_speak(response)
            return True
        
        elif any(phrase in command_lower for phrase in ['статус системы', 'статус пк']):
            status = self.get_system_status()
            self.safe_speak(status)
            return True
        
        # Информационные команды
        elif any(phrase in command_lower for phrase in ['ты знаешь виталика', 'виталик']):
            response = "Да, конечно знаю! Виталик - это талантливый программист и создатель этого помощника. Он постоянно улучшает мои возможности, и сейчас работает версия 2.3!"
            self.safe_speak(response)
            return True
        
        elif any(word in command_lower for word in ['привет', 'здравствуй', 'добрый день']):
            self.safe_speak(self.get_random_greeting())
            return True
        
        elif any(phrase in command_lower for phrase in ['как дела', 'как ты']):
            responses = [
                "Отлично! Работаю стабильно в версии 2.3!",
                "Прекрасно! Обновления делают меня умнее!",
                "Замечательно! Готов к новым командам в версии 2.3!",
                "Лучше не бывает! Декстер 2.3 работает без сбоев!"
            ]
            self.safe_speak(random.choice(responses))
            return True
        
        elif any(word in command_lower for word in ['спасибо', 'благодарю']):
            self.safe_speak(self.get_random_thanks_response())
            return True
        
        elif any(word in command_lower for word in ['версия', 'версию']):
            self.safe_speak("Декстер версия 2.3. Добавлены математические операции и новости!")
            return True
        
        # Если команда не распознана
        self.safe_speak("Не понял команду. Попробуйте сказать 'помощь' для списка команд")
        return False

    def run(self):
        """Основной цикл работы помощника"""
        def main_loop():
            while not self.shutdown_flag:
                try:
                    # Слушаем команды только если GUI работает
                    if not self.root.winfo_exists():
                        break
                        
                    command = self.listen_command(timeout=5)
                    if command:
                        with self.processing_lock:
                            self.process_command(command)
                    
                    # Небольшая пауза для снижения нагрузки на CPU
                    time.sleep(0.1)
                    
                except Exception as e:
                    print(f"Ошибка в основном цикле: {e}")
                    time.sleep(1)  # Пауза при ошибке
        
        # Запускаем основной цикл в отдельном потоке
        loop_thread = Thread(target=main_loop, daemon=True)
        loop_thread.start()
        
        # Запускаем GUI в основном потоке
        try:
            self.root.mainloop()
        except Exception as e:
            print(f"Ошибка в GUI: {e}")
        finally:
            self.shutdown_flag = True

# Запуск помощника
if __name__ == "__main__":
    try:
        print("🚀 Запуск Декстер v2.3...")
        print("✨ Теперь с математическими операциями и новостями!")
        assistant = VoiceAssistant()
        assistant.run()
    except KeyboardInterrupt:
        print("\n⏹ Программа остановлена пользователем")
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        traceback.print_exc()
    finally:
        print("👋 Декстер v2.3 завершил работу")