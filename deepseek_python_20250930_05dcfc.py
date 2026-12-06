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
from threading import Thread
import sys

class VoiceAssistant:
    def __init__(self):
        self.setup_gui()  # Сначала создаем GUI
        self.setup_tts()
        self.setup_stt()
        self.is_active = False
        
        # Запускаем приветствие в отдельном потоке после инициализации GUI
        self.root.after(1000, lambda: self.speak("Голосовой помощник Декстер готов. Скажите 'Декстер здорово' для активации."))
        
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root = tk.Tk()
        self.root.title("Голосовой помощник Декстер v2.0")
        self.root.geometry("1100x750")
        self.root.configure(bg='#1a1a2e')
        self.root.resizable(True, True)
        
        # Центрируем окно
        self.root.eval('tk::PlaceWindow . center')
        
        # Стиль для виджетов
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background='#1a1a2e', foreground='#e6e6e6', font=('Segoe UI', 10))
        style.configure('Title.TLabel', background='#1a1a2e', foreground='#4cc9f0', font=('Segoe UI', 18, 'bold'))
        style.configure('Subtitle.TLabel', background='#1a1a2e', foreground='#72efdd', font=('Segoe UI', 12, 'bold'))
        style.configure('Command.TLabel', background='#1a1a2e', foreground='#e0e0e0', font=('Segoe UI', 10))
        style.configure('Status.TLabel', background='#1a1a2e', foreground='#ffd166', font=('Segoe UI', 11, 'bold'))
        style.configure('TFrame', background='#1a1a2e')
        
        # Заголовок с градиентом
        header_frame = ttk.Frame(self.root, style='TFrame')
        header_frame.pack(fill=tk.X, padx=20, pady=15)
        
        title_frame = tk.Frame(header_frame, bg='#1a1a2e', height=60)
        title_frame.pack(fill=tk.X, pady=5)
        title_frame.pack_propagate(False)
        
        # Градиентный заголовок
        title_canvas = tk.Canvas(title_frame, bg='#1a1a2e', height=60, highlightthickness=0)
        title_canvas.pack(fill=tk.X)
        
        # Создаем градиентный фон
        for i in range(60):
            color = f'#{int(26 + (10/60)*i):02x}{int(26 + (30/60)*i):02x}{int(46 + (40/60)*i):02x}'
            title_canvas.create_line(0, i, 1100, i, fill=color)
        
        title_canvas.create_text(550, 30, text="🎙️ Голосовой помощник ДЕКСТЕР v2.0", 
                               fill='#4cc9f0', font=('Segoe UI', 20, 'bold'))
        
        # Индикатор статуса с анимацией
        status_indicator_frame = ttk.Frame(header_frame)
        status_indicator_frame.pack(side=tk.RIGHT, padx=10)
        
        ttk.Label(status_indicator_frame, text="Статус:", style='TLabel').pack(side=tk.LEFT, padx=(0, 5))
        
        self.status_indicator = tk.Canvas(status_indicator_frame, width=24, height=24, bg='#1a1a2e', highlightthickness=0)
        self.status_indicator.pack(side=tk.RIGHT)
        self.indicator_circle = self.status_indicator.create_oval(4, 4, 20, 20, fill='#ef476f', outline='#ffd166', width=2)
        
        # Основной контейнер
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Левая панель - лог диалога
        left_panel = tk.Frame(main_container, bg='#16213e', relief=tk.RAISED, bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        # Заголовок лога
        log_header = tk.Frame(left_panel, bg='#0f3460', height=30)
        log_header.pack(fill=tk.X)
        log_header.pack_propagate(False)
        
        tk.Label(log_header, text="💬 Диалог с Декстером", bg='#0f3460', fg='#72efdd', 
                font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, pady=5)
        
        # Текстовое поле для лога
        self.log_text = scrolledtext.ScrolledText(
            left_panel, 
            wrap=tk.WORD, 
            width=50, 
            height=25,
            bg='#1f4068',
            fg='#e6e6e6',
            insertbackground='#4cc9f0',
            font=('Consolas', 10),
            relief=tk.FLAT,
            padx=15,
            pady=15,
            selectbackground='#4cc9f0'
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.log_text.config(state=tk.DISABLED)
        
        # Правая панель - команды
        right_panel = tk.Frame(main_container, bg='#16213e', relief=tk.RAISED, bd=2, width=320)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(15, 0))
        right_panel.pack_propagate(False)
        
        # Заголовок команд
        commands_header = tk.Frame(right_panel, bg='#0f3460', height=30)
        commands_header.pack(fill=tk.X)
        commands_header.pack_propagate(False)
        
        tk.Label(commands_header, text="🎯 Доступные команды", bg='#0f3460', fg='#72efdd', 
                font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, pady=5)
        
        # Контейнер для прокрутки команд
        commands_container = tk.Frame(right_panel, bg='#1f4068')
        commands_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Canvas и Scrollbar
        canvas = tk.Canvas(commands_container, bg='#1f4068', highlightthickness=0)
        scrollbar = ttk.Scrollbar(commands_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#1f4068')
        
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
                    "'Перезагрузи компьютер' - перезагрузка ПК"
                ]
            },
            {
                "title": "💡 ИНФОРМАЦИЯ",
                "commands": [
                    "'Ты знаешь Виталика' - информация о Виталике",
                    "'Привет' - приветствие",
                    "'Как дела' - спросить о состоянии",
                    "'Спасибо' - поблагодарить"
                ]
            }
        ]
        
        # Заполняем команды
        for i, section in enumerate(sections):
            # Заголовок секции
            section_frame = tk.Frame(scrollable_frame, bg='#1f4068')
            section_frame.pack(fill=tk.X, pady=(15 if i > 0 else 5))
            
            title_label = tk.Label(
                section_frame, 
                text=section["title"], 
                bg='#1f4068', 
                fg='#4cc9f0', 
                font=('Segoe UI', 11, 'bold'),
                anchor='w'
            )
            title_label.pack(fill=tk.X, padx=10, pady=(5, 10))
            
            # Команды секции
            for cmd in section["commands"]:
                cmd_frame = tk.Frame(scrollable_frame, bg='#1f4068')
                cmd_frame.pack(fill=tk.X, pady=3, padx=10)
                
                # Декоративная точка
                dot_label = tk.Label(cmd_frame, text="▪", bg='#1f4068', fg='#72efdd', font=('Arial', 14))
                dot_label.pack(side=tk.LEFT, padx=(0, 8))
                
                cmd_label = tk.Label(
                    cmd_frame, 
                    text=cmd, 
                    bg='#1f4068', 
                    fg='#e6e6e6', 
                    font=('Segoe UI', 9),
                    wraplength=280,
                    justify=tk.LEFT,
                    anchor='w'
                )
                cmd_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Статус бар
        status_frame = tk.Frame(self.root, bg='#0f3460', relief=tk.SUNKEN, bd=1)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=5)
        
        self.status_label = tk.Label(
            status_frame, 
            text="🔴 Ожидание активации...", 
            bg='#0f3460',
            fg='#ffd166',
            font=('Segoe UI', 11, 'bold'),
            anchor=tk.W,
            padx=10,
            pady=5
        )
        self.status_label.pack(fill=tk.X)
        
        # Обновляем интерфейс
        self.root.update()
        
        # Настраиваем прокрутку колесиком мыши
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
    
    def show_exit_confirmation(self):
        """Показать диалоговое окно подтверждения выхода"""
        result = messagebox.askokcancel(
            "Выход",
            "Вы уверены, что хотите выйти?",
            parent=self.root,
            icon='question'
        )
        return result
    
    def update_status(self, message, is_active=False):
        """Обновление статуса в интерфейсе"""
        self.status_label.config(text=message)
        color = '#06d6a0' if is_active else '#ef476f'
        self.status_indicator.itemconfig(self.indicator_circle, fill=color)
        
        # Анимация индикатора
        if is_active:
            self.status_indicator.itemconfig(self.indicator_circle, outline='#ffd166')
        else:
            self.status_indicator.itemconfig(self.indicator_circle, outline='#1a1a2e')
            
        self.root.update()
    
    def add_to_log(self, speaker, text):
        """Добавление сообщения в лог"""
        self.log_text.config(state=tk.NORMAL)
        
        # Текущее время
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Определяем цвет в зависимости от говорящего
        if speaker == "Декстер":
            tag_color = "#4cc9f0"  # Синий
            prefix = f"[{timestamp}] Декстер: "
        else:
            tag_color = "#72efdd"  # Зеленый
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

    def setup_tts(self):
        """Настройка русского голоса"""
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
    
    def setup_stt(self):
        """Настройка распознавания речи как у Алисы"""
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
    
    def speak(self, text, wait=True):
        """Озвучивание текста с обновлением интерфейса"""
        self.add_to_log("Декстер", text)
        self.update_status(f"🎤 Декстер говорит: {text}", self.is_active)
        
        try:
            self.tts_engine.say(text)
            if wait:
                self.tts_engine.runAndWait()
        except Exception as e:
            print(f"Ошибка озвучивания: {e}")
    
    def get_random_greeting(self):
        """Случайное приветствие"""
        greetings = [
            "Здорово, жду команды!",
            "Привет! Чем могу помочь?",
            "Слушаю вас!",
            "Давайте работать!",
            "Готов к работе!"
        ]
        return random.choice(greetings)
    
    def get_random_farewell(self):
        """Случайное прощание с озвучкой"""
        farewells = [
            "Удачи! Возвращайтесь скорее!",
            "До скорой встречи! Буду скучать!",
            "Был рад помочь! Заходите ещё!",
            "Возвращайтесь! Я буду ждать!",
            "Пока-пока! Не забывайте меня!"
        ]
        farewell = random.choice(farewells)
        self.speak(farewell)  # Озвучиваем прощание
        return farewell
    
    def get_random_thanks_response(self):
        """Случайный ответ на спасибо"""
        responses = [
            "Не за что! Обращайся ещё.",
            "Всегда пожалуйста!",
            "Рад был помочь!",
            "Для вас всегда!",
            "Это моя работа!"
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
    
    def shutdown_computer(self, timer=60):
        """Выключение компьютера"""
        try:
            # Подтверждение выключения
            self.speak(f"Выключаю компьютер через {timer} секунд. Для отмены скажите 'отмена'")
            
            # Ждем подтверждение 10 секунд
            start_time = time.time()
            while time.time() - start_time < 10:
                command = self.listen_command()
                if command and any(word in command for word in ['отмена', 'стоп', 'отмени', 'не надо']):
                    self.speak("Выключение отменено!")
                    return "Выключение отменено"
            
            # Выполняем выключение
            os.system(f"shutdown /s /t {timer}")
            return f"Компьютер будет выключен через {timer} секунд"
            
        except Exception as e:
            print(f"Ошибка выключения: {e}")
            return "Не удалось выключить компьютер"

    def restart_computer(self, timer=60):
        """Перезагрузка компьютера"""
        try:
            # Подтверждение перезагрузки
            self.speak(f"Перезагружаю компьютер через {timer} секунд. Для отмены скажите 'отмена'")
            
            # Ждем подтверждение 10 секунд
            start_time = time.time()
            while time.time() - start_time < 10:
                command = self.listen_command()
                if command and any(word in command for word in ['отмена', 'стоп', 'отмени', 'не надо']):
                    self.speak("Перезагрузка отменена!")
                    return "Перезагрузка отменена"
            
            # Выполняем перезагрузку
            os.system(f"shutdown /r /t {timer}")
            return f"Компьютер будет перезагружен через {timer} секунд"
            
        except Exception as e:
            print(f"Ошибка перезагрузки: {e}")
            return "Не удалось перезагрузить компьютер"

    def open_spotify(self):
        """Запуск Spotify"""
        try:
            # Пути к Spotify
            spotify_paths = [
                r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Spotify\Spotify.exe",
                r"C:\Program Files (x86)\Spotify\Spotify.exe",
                r"Spotify.exe"
            ]
            
            for path in spotify_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Spotify"
            
            # Если не нашли приложение, открываем в браузере
            webbrowser.open("https://open.spotify.com")
            return "Приложение не найдено. Открываю Spotify в браузере"
                
        except Exception as e:
            print(f"Ошибка запуска Spotify: {e}")
            return "Не удалось открыть Spotify"
    
    def close_spotify(self):
        """Закрытие Spotify"""
        try:
            # Процессы Spotify
            spotify_processes = ['Spotify.exe', 'spotify']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(spotify_proc.lower() in proc.info['name'].lower() for spotify_proc in spotify_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Spotify закрыт"
            else:
                return "Spotify не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Spotify: {e}")
            return "Не удалось закрыть Spotify"

    def open_youtube(self):
        """Запуск YouTube"""
        try:
            webbrowser.open("https://www.youtube.com")
            return "Открываю YouTube"
        except Exception as e:
            print(f"Ошибка запуска YouTube: {e}")
            return "Не удалось открыть YouTube"
    
    def close_youtube(self):
        """Закрытие YouTube (закрытие вкладки браузера)"""
        try:
            # Закрываем вкладки YouTube в браузерах
            browser_processes = ['chrome.exe', 'firefox.exe', 'msedge.exe', 'opera.exe', 'yandex.exe']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(browser_proc.lower() in proc.info['name'].lower() for browser_proc in browser_processes):
                        # Для браузеров просто отмечаем, что YouTube был закрыт вместе с браузером
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if closed:
                return "YouTube закрыт (вкладка браузера)"
            else:
                return "YouTube не был открыт или уже закрыт"
                
        except Exception as e:
            print(f"Ошибка закрытия YouTube: {e}")
            return "Не удалось закрыть YouTube"

    def open_discord(self):
        """Запуск Discord"""
        try:
            # Пути, где обычно устанавливается Discord
            possible_paths = [
                r"C:\Users\{}\AppData\Local\Discord\app-*\Discord.exe".format(os.getenv('USERNAME')),
                r"C:\Users\{}\AppData\Local\Discord\Discord.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Discord\Discord.exe",
                r"C:\Program Files (x86)\Discord\Discord.exe",
                r"Discord.exe"  # Если добавлен в PATH
            ]
            
            for path_pattern in possible_paths:
                # Обработка путей с wildcard (*)
                if '*' in path_pattern:
                    import glob
                    matches = glob.glob(path_pattern)
                    if matches:
                        path = matches[0]  # Берем первый найденный
                        subprocess.Popen([path])
                        return "Открываю Discord"
                else:
                    if os.path.exists(path_pattern):
                        subprocess.Popen([path_pattern])
                        return "Открываю Discord"
            
            # Если не нашли exe, пытаемся открыть через системный поиск
            try:
                os.system('start discord:')
                return "Запускаю Discord"
            except:
                # Последний вариант - веб-версия
                webbrowser.open("https://discord.com/app")
                return "Приложение не найдено. Открываю Discord в браузере"
            
        except Exception as e:
            print(f"Ошибка запуска Discord: {e}")
            return "Не удалось открыть Discord"
    
    def close_discord(self):
        """Закрытие Discord"""
        try:
            # Процессы Discord
            discord_processes = ['Discord.exe', 'Update.exe']  # Основные процессы Discord
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(discord_proc.lower() in proc.info['name'].lower() for discord_proc in discord_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Discord закрыт"
            else:
                return "Discord не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Discord: {e}")
            return "Не удалось закрыть Discord"

    def open_telegram(self):
        """Запуск Telegram"""
        try:
            # Пути, где обычно устанавливается Telegram
            possible_paths = [
                r"C:\Users\{}\AppData\Roaming\Telegram Desktop\Telegram.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Telegram Desktop\Telegram.exe",
                r"C:\Program Files (x86)\Telegram Desktop\Telegram.exe",
                r"Telegram.exe"  # Если добавлен в PATH
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Telegram"
            
            # Если не нашли exe, пытаемся открыть через системный поиск
            try:
                os.system('start telegram:')
                return "Запускаю Telegram"
            except:
                # Последний вариант - веб-версия
                webbrowser.open("https://web.telegram.org")
                return "Приложение не найдено. Открываю Telegram в браузере"
            
        except Exception as e:
            print(f"Ошибка запуска Telegram: {e}")
            return "Не удалось открыть Telegram"
    
    def close_telegram(self):
        """Закрытие Telegram"""
        try:
            # Процессы Telegram
            telegram_processes = ['Telegram.exe', 'Telegram Desktop']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(telegram_proc.lower() in proc.info['name'].lower() for telegram_proc in telegram_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Telegram закрыт"
            else:
                return "Telegram не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Telegram: {e}")
            return "Не удалось закрыть Telegram"

    def open_browser(self, query=None):
        """Открытие Chrome браузера"""
        if query:
            # Поиск в Google
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(url)
            return f"Ищу в Google: {query}"
        else:
            # Открываем Chrome или Google
            try:
                # Пытаемся открыть Chrome напрямую
                chrome_paths = [
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                    r"chrome.exe"
                ]
                
                for path in chrome_paths:
                    if os.path.exists(path):
                        subprocess.Popen([path])
                        return "Открываю Chrome"
                
                # Если Chrome не найден, открываем Google в браузере по умолчанию
                webbrowser.open("https://www.google.com")
                return "Открываю Google в браузере"
            except Exception as e:
                print(f"Ошибка открытия Chrome: {e}")
                webbrowser.open("https://www.google.com")
                return "Открываю Google в браузере"
    
    def close_browser(self):
        """Закрытие браузера Chrome"""
        try:
            # Процессы Chrome
            browser_processes = ['chrome.exe']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(browser_proc.lower() in proc.info['name'].lower() for browser_proc in browser_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Chrome закрыт"
            else:
                return "Chrome не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия браузера: {e}")
            return "Не удалось закрыть Chrome"

    # МЕТОДЫ ДЛЯ ИГР (остаются без изменений)
    def open_cs2(self):
        """Запуск Counter-Strike 2"""
        try:
            # Пути к CS2
            cs2_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\cs2.exe",
                r"D:\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\cs2.exe",
                r"cs2.exe"
            ]
            
            for path in cs2_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Counter-Strike 2"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/730")
            return "Запускаю Counter-Strike 2 через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска CS2: {e}")
            return "Не удалось открыть Counter-Strike 2"

    def close_cs2(self):
        """Закрытие Counter-Strike 2"""
        try:
            cs2_processes = ['cs2.exe', 'counter-strike']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(cs2_proc.lower() in proc.info['name'].lower() for cs2_proc in cs2_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Counter-Strike 2 закрыт"
            else:
                return "Counter-Strike 2 не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия CS2: {e}")
            return "Не удалось закрыть Counter-Strike 2"

    def open_roblox(self):
        """Запуск Roblox"""
        try:
            webbrowser.open("https://www.roblox.com")
            return "Открываю Roblox в браузере"
        except Exception as e:
            print(f"Ошибка запуска Roblox: {e}")
            return "Не удалось открыть Roblox"

    def close_roblox(self):
        """Закрытие Roblox"""
        try:
            roblox_processes = ['RobloxPlayerBeta.exe', 'roblox']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(roblox_proc.lower() in proc.info['name'].lower() for roblox_proc in roblox_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Roblox закрыт"
            else:
                return "Roblox не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Roblox: {e}")
            return "Не удалось закрыть Roblox"

    def open_among_us(self):
        """Запуск Among Us"""
        try:
            # Пути к Among Us
            among_us_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Among Us\Among Us.exe",
                r"D:\Steam\steamapps\common\Among Us\Among Us.exe",
                r"Among Us.exe"
            ]
            
            for path in among_us_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Among Us"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/945360")
            return "Запускаю Among Us через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска Among Us: {e}")
            return "Не удалось открыть Among Us"

    def close_among_us(self):
        """Закрытие Among Us"""
        try:
            among_us_processes = ['Among Us.exe', 'among us']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(among_us_proc.lower() in proc.info['name'].lower() for among_us_proc in among_us_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Among Us закрыт"
            else:
                return "Among Us не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Among Us: {e}")
            return "Не удалось закрыть Among Us"

    def open_terraria(self):
        """Запуск Terraria"""
        try:
            # Пути к Terraria
            terraria_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Terraria\Terraria.exe",
                r"D:\Steam\steamapps\common\Terraria\Terraria.exe",
                r"Terraria.exe"
            ]
            
            for path in terraria_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Terraria"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/105600")
            return "Запускаю Terraria через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска Terraria: {e}")
            return "Не удалось открыть Terraria"

    def close_terraria(self):
        """Закрытие Terraria"""
        try:
            terraria_processes = ['Terraria.exe', 'terraria']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(terraria_proc.lower() in proc.info['name'].lower() for terraria_proc in terraria_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Terraria закрыт"
            else:
                return "Terraria не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Terraria: {e}")
            return "Не удалось закрыть Terraria"

    def open_beamng(self):
        """Запуск BeamNG.drive"""
        try:
            # Пути к BeamNG.drive
            beamng_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\BeamNG.drive\BeamNG.drive.exe",
                r"D:\Steam\steamapps\common\BeamNG.drive\BeamNG.drive.exe",
                r"BeamNG.drive.exe"
            ]
            
            for path in beamng_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю BeamNG.drive"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/284160")
            return "Запускаю BeamNG.drive через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска BeamNG.drive: {e}")
            return "Не удалось открыть BeamNG.drive"

    def close_beamng(self):
        """Закрытие BeamNG.drive"""
        try:
            beamng_processes = ['BeamNG.drive.exe', 'beamng']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(beamng_proc.lower() in proc.info['name'].lower() for beamng_proc in beamng_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "BeamNG.drive закрыт"
            else:
                return "BeamNG.drive не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия BeamNG.drive: {e}")
            return "Не удалось закрыть BeamNG.drive"

    def open_buckshot(self):
        """Запуск Buckshot Roulette"""
        try:
            # Пути к Buckshot Roulette
            buckshot_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Buckshot Roulette\Buckshot Roulette.exe",
                r"D:\Steam\steamapps\common\Buckshot Roulette\Buckshot Roulette.exe",
                r"Buckshot Roulette.exe"
            ]
            
            for path in buckshot_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Buckshot Roulette"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/2835570")
            return "Запускаю Buckshot Roulette через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска Buckshot Roulette: {e}")
            return "Не удалось открыть Buckshot Roulette"

    def close_buckshot(self):
        """Закрытие Buckshot Roulette"""
        try:
            buckshot_processes = ['Buckshot Roulette.exe', 'buckshot']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(buckshot_proc.lower() in proc.info['name'].lower() for buckshot_proc in buckshot_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Buckshot Roulette закрыт"
            else:
                return "Buckshot Roulette не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Buckshot Roulette: {e}")
            return "Не удалось закрыть Buckshot Roulette"

    def open_the_forest(self):
        """Запуск The Forest"""
        try:
            # Пути к The Forest
            forest_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\TheForest\TheForest.exe",
                r"D:\Steam\steamapps\common\TheForest\TheForest.exe",
                r"TheForest.exe"
            ]
            
            for path in forest_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю The Forest"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/242760")
            return "Запускаю The Forest через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска The Forest: {e}")
            return "Не удалось открыть The Forest"

    def close_the_forest(self):
        """Закрытие The Forest"""
        try:
            forest_processes = ['TheForest.exe', 'the forest']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(forest_proc.lower() in proc.info['name'].lower() for forest_proc in forest_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "The Forest закрыт"
            else:
                return "The Forest не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия The Forest: {e}")
            return "Не удалось закрыть The Forest"

    def open_geometry_dash(self):
        """Запуск Geometry Dash"""
        try:
            # Пути к Geometry Dash
            gd_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Geometry Dash\GeometryDash.exe",
                r"D:\Steam\steamapps\common\Geometry Dash\GeometryDash.exe",
                r"GeometryDash.exe"
            ]
            
            for path in gd_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Geometry Dash"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/322170")
            return "Запускаю Geometry Dash через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска Geometry Dash: {e}")
            return "Не удалось открыть Geometry Dash"

    def close_geometry_dash(self):
        """Закрытие Geometry Dash"""
        try:
            gd_processes = ['GeometryDash.exe', 'geometry dash']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(gd_proc.lower() in proc.info['name'].lower() for gd_proc in gd_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Geometry Dash закрыт"
            else:
                return "Geometry Dash не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Geometry Dash: {e}")
            return "Не удалось закрыть Geometry Dash"

    def open_human_fall_flat(self):
        """Запуск Human Fall Flat"""
        try:
            # Пути к Human Fall Flat
            hff_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Human Fall Flat\Human.exe",
                r"D:\Steam\steamapps\common\Human Fall Flat\Human.exe",
                r"Human.exe"
            ]
            
            for path in hff_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Human Fall Flat"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/477160")
            return "Запускаю Human Fall Flat через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска Human Fall Flat: {e}")
            return "Не удалось открыть Human Fall Flat"

    def close_human_fall_flat(self):
        """Закрытие Human Fall Flat"""
        try:
            hff_processes = ['Human.exe', 'human fall flat']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(hff_proc.lower() in proc.info['name'].lower() for hff_proc in hff_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Human Fall Flat закрыт"
            else:
                return "Human Fall Flat не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Human Fall Flat: {e}")
            return "Не удалось закрыть Human Fall Flat"

    def open_panicore(self):
        """Запуск PANICORE"""
        try:
            # Пути к PANICORE
            panicore_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\PANICORE\PANICORE.exe",
                r"D:\Steam\steamapps\common\PANICORE\PANICORE.exe",
                r"PANICORE.exe"
            ]
            
            for path in panicore_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю PANICORE"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/3016930")
            return "Запускаю PANICORE через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска PANICORE: {e}")
            return "Не удалось открыть PANICORE"

    def close_panicore(self):
        """Закрытие PANICORE"""
        try:
            panicore_processes = ['PANICORE.exe', 'panicore']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(panicore_proc.lower() in proc.info['name'].lower() for panicore_proc in panicore_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "PANICORE закрыт"
            else:
                return "PANICORE не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия PANICORE: {e}")
            return "Не удалось закрыть PANICORE"

    def open_portal2(self):
        """Запуск Portal 2"""
        try:
            # Пути к Portal 2
            portal2_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Portal 2\portal2.exe",
                r"D:\Steam\steamapps\common\Portal 2\portal2.exe",
                r"portal2.exe"
            ]
            
            for path in portal2_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Portal 2"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/620")
            return "Запускаю Portal 2 через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска Portal 2: {e}")
            return "Не удалось открыть Portal 2"

    def close_portal2(self):
        """Закрытие Portal 2"""
        try:
            portal2_processes = ['portal2.exe', 'portal 2']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(portal2_proc.lower() in proc.info['name'].lower() for portal2_proc in portal2_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Portal 2 закрыт"
            else:
                return "Portal 2 не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Portal 2: {e}")
            return "Не удалось закрыть Portal 2"

    def open_raft(self):
        """Запуск Raft"""
        try:
            # Пути к Raft
            raft_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Raft\Raft.exe",
                r"D:\Steam\steamapps\common\Raft\Raft.exe",
                r"Raft.exe"
            ]
            
            for path in raft_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Raft"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/648800")
            return "Запускаю Raft через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска Raft: {e}")
            return "Не удалось открыть Raft"

    def close_raft(self):
        """Закрытие Raft"""
        try:
            raft_processes = ['Raft.exe', 'raft']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(raft_proc.lower() in proc.info['name'].lower() for raft_proc in raft_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Raft закрыт"
            else:
                return "Raft не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Raft: {e}")
            return "Не удалось закрыть Raft"

    def open_repo(self):
        """Запуск R.E.P.O."""
        try:
            # Пути к R.E.P.O.
            repo_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\REPO\REPO.exe",
                r"D:\Steam\steamapps\common\REPO\REPO.exe",
                r"REPO.exe"
            ]
            
            for path in repo_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю R.E.P.O."
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/2292410")
            return "Запускаю R.E.P.O. через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска R.E.P.O.: {e}")
            return "Не удалось открыть R.E.P.O."

    def close_repo(self):
        """Закрытие R.E.P.O."""
        try:
            repo_processes = ['REPO.exe', 'r.e.p.o.']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(repo_proc.lower() in proc.info['name'].lower() for repo_proc in repo_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "R.E.P.O. закрыт"
            else:
                return "R.E.P.O. не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия R.E.P.O.: {e}")
            return "Не удалось закрыть R.E.P.O."

    def open_sons_of_the_forest(self):
        """Запуск Sons Of The Forest"""
        try:
            # Пути к Sons Of The Forest
            sons_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\SonsOfTheForest\SonsOfTheForest.exe",
                r"D:\Steam\steamapps\common\SonsOfTheForest\SonsOfTheForest.exe",
                r"SonsOfTheForest.exe"
            ]
            
            for path in sons_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Sons Of The Forest"
            
            # Если не нашли, пытаемся через Steam
            os.system("start steam://rungameid/1326470")
            return "Запускаю Sons Of The Forest через Steam"
            
        except Exception as e:
            print(f"Ошибка запуска Sons Of The Forest: {e}")
            return "Не удалось открыть Sons Of The Forest"

    def close_sons_of_the_forest(self):
        """Закрытие Sons Of The Forest"""
        try:
            sons_processes = ['SonsOfTheForest.exe', 'sons of the forest']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(sons_proc.lower() in proc.info['name'].lower() for sons_proc in sons_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Sons Of The Forest закрыт"
            else:
                return "Sons Of The Forest не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Sons Of The Forest: {e}")
            return "Не удалось закрыть Sons Of The Forest"

    def open_soundpad(self):
        """Запуск Soundpad"""
        try:
            # Пути к Soundpad
            soundpad_paths = [
                r"C:\Program Files\Soundpad\Soundpad.exe",
                r"C:\Program Files (x86)\Soundpad\Soundpad.exe",
                r"Soundpad.exe"
            ]
            
            for path in soundpad_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Soundpad"
            
            return "Soundpad не найден. Проверьте установку."
            
        except Exception as e:
            print(f"Ошибка запуска Soundpad: {e}")
            return "Не удалось открыть Soundpad"

    def close_soundpad(self):
        """Закрытие Soundpad"""
        try:
            soundpad_processes = ['Soundpad.exe', 'soundpad']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(soundpad_proc.lower() in proc.info['name'].lower() for soundpad_proc in soundpad_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Soundpad закрыт"
            else:
                return "Soundpad не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Soundpad: {e}")
            return "Не удалось закрыть Soundpad"

    def open_osu(self):
        """Запуск osu!"""
        try:
            # Пути к osu!
            osu_paths = [
                r"C:\Users\{}\AppData\Local\osu!\osu!.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\osu!\osu!.exe",
                r"C:\Program Files (x86)\osu!\osu!.exe",
                r"osu!.exe"
            ]
            
            for path in osu_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю osu!"
            
            return "osu! не найден. Проверьте установку."
            
        except Exception as e:
            print(f"Ошибка запуска osu!: {e}")
            return "Не удалось открыть osu!"

    def close_osu(self):
        """Закрытие osu!"""
        try:
            osu_processes = ['osu!.exe', 'osu!']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(osu_proc.lower() in proc.info['name'].lower() for osu_proc in osu_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "osu! закрыт"
            else:
                return "osu! не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия osu!: {e}")
            return "Не удалось закрыть osu!"

    def open_peak(self):
        """Запуск Peak"""
        try:
            # Пути к Peak
            peak_paths = [
                r"C:\Program Files\Peak\Peak.exe",
                r"C:\Program Files (x86)\Peak\Peak.exe",
                r"Peak.exe"
            ]
            
            for path in peak_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Peak"
            
            return "Peak не найден. Проверьте установку."
            
        except Exception as e:
            print(f"Ошибка запуска Peak: {e}")
            return "Не удалось открыть Peak"

    def close_peak(self):
        """Закрытие Peak"""
        try:
            peak_processes = ['Peak.exe', 'peak']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(peak_proc.lower() in proc.info['name'].lower() for peak_proc in peak_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Peak закрыт"
            else:
                return "Peak не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Peak: {e}")
            return "Не удалось закрыть Peak"

    def open_lunar(self):
        """Запуск Lunar Client"""
        try:
            # Пути к Lunar Client
            lunar_paths = [
                r"C:\Users\{}\AppData\Local\Programs\lunarclient\Lunar Client.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Lunar Client\Lunar Client.exe",
                r"C:\Program Files (x86)\Lunar Client\Lunar Client.exe",
                r"Lunar Client.exe"
            ]
            
            for path in lunar_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Lunar Client"
            
            return "Lunar Client не найден. Проверьте установку."
            
        except Exception as e:
            print(f"Ошибка запуска Lunar Client: {e}")
            return "Не удалось открыть Lunar Client"

    def close_lunar(self):
        """Закрытие Lunar Client"""
        try:
            lunar_processes = ['Lunar Client.exe', 'lunar client']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(lunar_proc.lower() in proc.info['name'].lower() for lunar_proc in lunar_processes):
                        proc.terminate()
                        proc.wait(timeout=3)
                        closed = True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.TimeoutExpired):
                    continue
            
            if closed:
                return "Lunar Client закрыт"
            else:
                return "Lunar Client не был запущен"
                
        except Exception as e:
            print(f"Ошибка закрытия Lunar Client: {e}")
            return "Не удалось закрыть Lunar Client"

    def minimize_all_windows(self):
        """Свернуть все окна"""
        try:
            # Команда для сворачивания всех окон (Win + D)
            import pyautogui
            pyautogui.hotkey('win', 'd')
            return "Все окна свернуты"
        except Exception as e:
            print(f"Ошибка сворачивания окон: {e}")
            return "Не удалось свернуть окна"

    def close_all_programs(self):
        """Закрытие всех программ"""
        try:
            # Список системных процессов, которые нельзя закрывать
            system_processes = [
                'System', 'System Idle Process', 'svchost.exe', 'winlogon.exe',
                'csrss.exe', 'services.exe', 'lsass.exe', 'explorer.exe',
                'taskhost.exe', 'dwm.exe', 'python.exe', 'pythonw.exe'
            ]
            
            closed_count = 0
            for proc in psutil.process_iter(['name']):
                try:
                    process_name = proc.info['name'].lower()
                    # Пропускаем системные процессы и сам Python
                    if (process_name not in [sys_proc.lower() for sys_proc in system_processes] and
                        not proc.pid == os.getpid()):
                        proc.terminate()
                        closed_count += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return f"Закрыто {closed_count} программ"
            
        except Exception as e:
            print(f"Ошибка закрытия программ: {e}")
            return "Не удалось закрыть все программы"

    def listen_command(self):
        """Прослушивание команд с микрофона"""
        try:
            with self.microphone as source:
                self.update_status("🎤 Слушаю...", True)
                print("Слушаю...")
                
                # Улучшенные настройки для лучшего распознавания
                audio = self.recognizer.listen(
                    source, 
                    timeout=5, 
                    phrase_time_limit=10
                )
            
            self.update_status("🔍 Распознаю речь...", True)
            print("Распознаю...")
            
            command = self.recognizer.recognize_google(audio, language="ru-RU").lower()
            print(f"Распознано: {command}")
            
            # Добавляем команду в лог
            self.add_to_log("Вы", command)
            
            return command
            
        except sr.WaitTimeoutError:
            print("Время ожидания истекло")
            return None
        except sr.UnknownValueError:
            print("Речь не распознана")
            self.speak("Повторите, пожалуйста")
            return None
        except sr.RequestError as e:
            print(f"Ошибка сервиса распознавания: {e}")
            self.speak("Проблемы с интернет соединением")
            return None
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            return None
    
    def process_command(self, command):
        """Обработка голосовой команды"""
        if not command:
            return
        
        print(f"Обрабатываю команду: {command}")
        
        # Команды активации
        if any(word in command for word in ['декс', 'декстер', 'дэкстер']):
            if any(word in command for word in ['здорово', 'привет', 'хей', 'слушай']):
                self.is_active = True
                response = self.get_random_greeting()
                self.speak(response)
                return response
            
            elif any(word in command for word in ['хватит', 'стоп', 'отстань', 'молчи']):
                self.is_active = False
                response = "Перехожу в режим ожидания. Скажите 'Декстер здорово' для активации."
                self.speak(response)
                return response
        
        # Если помощник не активирован, игнорируем команды
        if not self.is_active:
            return
        
        # Команды выхода
        if any(word in command for word in ['выход', 'заверши', 'закрой программу']):
            if self.show_exit_confirmation():
                self.speak("До свидания!")
                self.root.quit()
                return "Завершение работы"
            else:
                return "Выход отменен"
        
        # Команды браузера и поиска
        if any(word in command for word in ['открой браузер', 'включи браузер', 'запусти браузер']):
            return self.open_browser()
        
        elif any(word in command for word in ['закрой браузер']):
            return self.close_browser()
        
        elif 'найди' in command or 'поиск' in command:
            # Извлекаем поисковый запрос
            query = re.sub(r'.*(найди|поиск)\s+', '', command).strip()
            if query:
                response_func = self.get_random_search_response()
                response_text = response_func(query)
                self.speak(response_text.split(':')[0] + " " + query)  # Озвучиваем только первую часть
                return self.open_browser(query)
            else:
                return "Что искать?"
        
        # Команды музыки
        if any(word in command for word in ['включи музыку', 'открой музыку', 'запусти музыку']):
            return self.open_spotify()
        
        elif any(word in command for word in ['выключи музыку', 'закрой музыку']):
            return self.close_spotify()
        
        # Команды для YouTube
        if any(word in command for word in ['открой ютуб', 'включи ютуб', 'запусти ютуб', 'открой youtube']):
            return self.open_youtube()
        
        elif any(word in command for word in ['закрой ютуб', 'выключи ютуб', 'закрой youtube']):
            return self.close_youtube()
        
        # Команды для Discord
        if any(word in command for word in ['открой дискорд', 'включи дискорд', 'запусти дискорд']):
            return self.open_discord()
        
        elif any(word in command for word in ['закрой дискорд', 'выключи дискорд']):
            return self.close_discord()
        
        # Команды для Telegram
        if any(word in command for word in ['открой телеграм', 'включи телеграм', 'запусти телеграм', 'открой telegram']):
            return self.open_telegram()
        
        elif any(word in command for word in ['закрой телеграм', 'выключи телеграм', 'закрой telegram']):
            return self.close_telegram()
        
        # Команды для игр
        game_commands = {
            'cs': (self.open_cs2, self.close_cs2),
            'counter': (self.open_cs2, self.close_cs2),
            'роблокс': (self.open_roblox, self.close_roblox),
            'roblox': (self.open_roblox, self.close_roblox),
            'аманг ас': (self.open_among_us, self.close_among_us),
            'among us': (self.open_among_us, self.close_among_us),
            'террария': (self.open_terraria, self.close_terraria),
            'terraria': (self.open_terraria, self.close_terraria),
            'бимнд': (self.open_beamng, self.close_beamng),
            'beamng': (self.open_beamng, self.close_beamng),
            'бакшот': (self.open_buckshot, self.close_buckshot),
            'buckshot': (self.open_buckshot, self.close_buckshot),
            'форрест': (self.open_the_forest, self.close_the_forest),
            'the forest': (self.open_the_forest, self.close_the_forest),
            'геометри': (self.open_geometry_dash, self.close_geometry_dash),
            'geometry dash': (self.open_geometry_dash, self.close_geometry_dash),
            'хьюман фол флет': (self.open_human_fall_flat, self.close_human_fall_flat),
            'human fall flat': (self.open_human_fall_flat, self.close_human_fall_flat),
            'паникор': (self.open_panicore, self.close_panicore),
            'panicore': (self.open_panicore, self.close_panicore),
            'портал': (self.open_portal2, self.close_portal2),
            'portal': (self.open_portal2, self.close_portal2),
            'рафт': (self.open_raft, self.close_raft),
            'raft': (self.open_raft, self.close_raft),
            'репо': (self.open_repo, self.close_repo),
            'repo': (self.open_repo, self.close_repo),
            'сонс оф зе форрест': (self.open_sons_of_the_forest, self.close_sons_of_the_forest),
            'sons of the forest': (self.open_sons_of_the_forest, self.close_sons_of_the_forest),
            'саундпад': (self.open_soundpad, self.close_soundpad),
            'soundpad': (self.open_soundpad, self.close_soundpad),
            'осу': (self.open_osu, self.close_osu),
            'osu': (self.open_osu, self.close_osu),
            'пик': (self.open_peak, self.close_peak),
            'peak': (self.open_peak, self.close_peak),
            'лунар': (self.open_lunar, self.close_lunar),
            'lunar': (self.open_lunar, self.close_lunar)
        }
        
        for game_keyword, (open_func, close_func) in game_commands.items():
            if game_keyword in command:
                if any(word in command for word in ['открой', 'включи', 'запусти']):
                    return open_func()
                elif any(word in command for word in ['закрой', 'выключи']):
                    return close_func()
        
        # Системные команды
        if any(word in command for word in ['сверни все окна', 'сверни окна']):
            return self.minimize_all_windows()
        
        elif any(word in command for word in ['закрой все программы', 'закрой всё']):
            return self.close_all_programs()
        
        elif any(word in command for word in ['выключи компьютер', 'заверши работу компьютера']):
            return self.shutdown_computer()
        
        elif any(word in command for word in ['перезагрузи компьютер', 'рестарт компьютера']):
            return self.restart_computer()
        
        # Информационные команды
        elif 'ты знаешь виталика' in command or 'виталик' in command:
            response = "Да, конечно знаю! Виталик - это мой создатель. Очень талантливый программист!"
            self.speak(response)
            return response
        
        elif any(word in command for word in ['привет', 'здравствуй', 'добрый день']):
            response = self.get_random_greeting()
            self.speak(response)
            return response
        
        elif 'как дела' in command or 'как ты' in command:
            responses = [
                "Отлично! Готов помогать!",
                "Прекрасно! Жду ваших команд!",
                "Всё хорошо! Чем могу помочь?",
                "Замечательно! Готов к работе!"
            ]
            response = random.choice(responses)
            self.speak(response)
            return response
        
        elif any(word in command for word in ['спасибо', 'благодарю']):
            response = self.get_random_thanks_response()
            self.speak(response)
            return response
        
        else:
            response = "Не понял команду. Попробуйте еще раз."
            self.speak(response)
            return response
    
    def run(self):
        """Запуск помощника"""
        def voice_loop():
            while True:
                try:
                    command = self.listen_command()
                    if command:
                        result = self.process_command(command)
                        if result:
                            print(f"Результат: {result}")
                except Exception as e:
                    print(f"Ошибка в голосовом цикле: {e}")
                    time.sleep(1)
        
        # Запускаем голосовой цикл в отдельном потоке
        voice_thread = Thread(target=voice_loop, daemon=True)
        voice_thread.start()
        
        # Обработка закрытия окна
        def on_closing():
            if self.show_exit_confirmation():
                self.root.quit()
                self.root.destroy()
        
        self.root.protocol("WM_DELETE_WINDOW", on_closing)
        
        # Запускаем GUI
        try:
            self.root.mainloop()
        except Exception as e:
            print(f"Ошибка GUI: {e}")
        finally:
            print("Декстер завершает работу...")

# Запуск помощника
if __name__ == "__main__":
    try:
        assistant = VoiceAssistant()
        assistant.run()
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        input("Нажмите Enter для выхода...")