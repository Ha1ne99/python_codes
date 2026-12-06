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
from tkinter import ttk, scrolledtext, messagebox, filedialog
from threading import Thread
import sys
import json
import configparser

class VoiceAssistant:
    def __init__(self):
        self.settings_file = "assistant_settings.ini"
        self.load_settings()
        self.setup_gui()  # Сначала создаем GUI
        self.setup_tts()
        self.setup_stt()
        self.is_active = False
        self.last_command = ""
        
        # Запускаем приветствие в отдельном потоке после инициализации GUI
        self.root.after(1000, lambda: Thread(target=self.delayed_greeting, daemon=True).start())
        
    def delayed_greeting(self):
        """Отложенное приветствие"""
        time.sleep(1)
        self.speak("Голосовой помощник Декстер готов. Скажите 'Декстер здорово' для активации.")
    
    def load_settings(self):
        """Загрузка настроек из файла"""
        self.config = configparser.ConfigParser()
        
        # Значения по умолчанию
        self.settings = {
            'voice_rate': 150,
            'voice_volume': 1.0,
            'activation_phrase': 'декстер здорово',
            'timeout': 10,
            'spotify_path': r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe".format(os.getenv('USERNAME')),
            'chrome_path': r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            'discord_path': r"C:\Users\{}\AppData\Local\Discord\app-*\Discord.exe".format(os.getenv('USERNAME')),
            'telegram_path': r"C:\Users\{}\AppData\Roaming\Telegram Desktop\Telegram.exe".format(os.getenv('USERNAME'))
        }
        
        try:
            if os.path.exists(self.settings_file):
                self.config.read(self.settings_file, encoding='utf-8')
                if 'Settings' in self.config:
                    for key in self.settings.keys():
                        if key in self.config['Settings']:
                            if key in ['voice_rate', 'timeout']:
                                self.settings[key] = self.config['Settings'].getint(key)
                            elif key in ['voice_volume']:
                                self.settings[key] = self.config['Settings'].getfloat(key)
                            else:
                                self.settings[key] = self.config['Settings'][key]
        except Exception as e:
            print(f"Ошибка загрузки настроек: {e}")
    
    def save_settings(self):
        """Сохранение настроек в файл"""
        try:
            if not self.config.has_section('Settings'):
                self.config.add_section('Settings')
                
            for key, value in self.settings.items():
                self.config.set('Settings', key, str(value))
                
            with open(self.settings_file, 'w', encoding='utf-8') as configfile:
                self.config.write(configfile)
            return True
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")
            return False
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root = tk.Tk()
        self.root.title("Голосовой помощник Декстер v2.0")
        self.root.geometry("1100x750")
        self.root.configure(bg='#0a0a0a')  # Черный фон
        self.root.resizable(True, True)
        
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
        style.configure('TButton', background='#ff3333', foreground='black', font=('Segoe UI', 10))
        style.map('TButton', background=[('active', '#ff6666')])
        
        # Создаем меню
        menubar = tk.Menu(self.root, bg='#1a1a1a', fg='#e6e6e6')
        self.root.config(menu=menubar)
        
        # Меню "Файл"
        file_menu = tk.Menu(menubar, tearoff=0, bg='#1a1a1a', fg='#e6e6e6')
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Настройки", command=self.open_settings)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.exit_app)
        
        # Меню "Помощь"
        help_menu = tk.Menu(menubar, tearoff=0, bg='#1a1a1a', fg='#e6e6e6')
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(label="О программе", command=self.show_about)
        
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
        
        title_canvas.create_text(550, 30, text="🎙️ Голосовой помощник ДЕКСТЕР v2.0", 
                               fill='#ff3333', font=('Segoe UI', 20, 'bold'))  # Красный
        
        # Индикатор статуса с анимацией
        status_indicator_frame = ttk.Frame(header_frame)
        status_indicator_frame.pack(side=tk.RIGHT, padx=10)
        
        ttk.Label(status_indicator_frame, text="Статус:", style='TLabel').pack(side=tk.LEFT, padx=(0, 5))
        
        self.status_indicator = tk.Canvas(status_indicator_frame, width=24, height=24, bg='#0a0a0a', highlightthickness=0)
        self.status_indicator.pack(side=tk.RIGHT)
        self.indicator_circle = self.status_indicator.create_oval(4, 4, 20, 20, fill='#ff3333', outline='#ff6666', width=2)  # Красный
        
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
        
        self.status_label = tk.Label(
            status_frame, 
            text="🔴 Ожидание активации...", 
            bg='#2a0a0a',  # Темно-красный
            fg='#ff6666',  # Светло-красный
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
    
    def open_settings(self):
        """Открытие окна настроек"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Настройки Декстера")
        settings_window.geometry("600x500")
        settings_window.configure(bg='#0a0a0a')
        settings_window.resizable(False, False)
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Центрируем окно настроек
        settings_window.eval(f'tk::PlaceWindow {str(settings_window)} center')
        
        # Заголовок
        title_label = tk.Label(
            settings_window, 
            text="⚙️ Настройки голосового помощника", 
            bg='#0a0a0a', 
            fg='#ff3333',
            font=('Segoe UI', 16, 'bold')
        )
        title_label.pack(pady=20)
        
        # Основной контейнер настроек
        settings_container = tk.Frame(settings_window, bg='#0a0a0a')
        settings_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)
        
        # Секция голоса
        voice_frame = tk.LabelFrame(
            settings_container, 
            text=" Настройки голоса ", 
            bg='#1a1a1a', 
            fg='#ff6666',
            font=('Segoe UI', 11, 'bold'),
            padx=15,
            pady=15
        )
        voice_frame.pack(fill=tk.X, pady=10)
        
        # Скорость речи
        tk.Label(voice_frame, text="Скорость речи:", bg='#1a1a1a', fg='#e6e6e6', font=('Segoe UI', 10)).grid(row=0, column=0, sticky='w', pady=5)
        rate_var = tk.IntVar(value=self.settings['voice_rate'])
        rate_scale = tk.Scale(voice_frame, from_=100, to=300, variable=rate_var, orient=tk.HORIZONTAL, 
                             bg='#1a1a1a', fg='#e6e6e6', highlightbackground='#1a1a1a', troughcolor='#2a2a2a')
        rate_scale.grid(row=0, column=1, sticky='ew', pady=5, padx=10)
        
        # Громкость
        tk.Label(voice_frame, text="Громкость:", bg='#1a1a1a', fg='#e6e6e6', font=('Segoe UI', 10)).grid(row=1, column=0, sticky='w', pady=5)
        volume_var = tk.DoubleVar(value=self.settings['voice_volume'])
        volume_scale = tk.Scale(voice_frame, from_=0.1, to=1.0, resolution=0.1, variable=volume_var, orient=tk.HORIZONTAL,
                               bg='#1a1a1a', fg='#e6e6e6', highlightbackground='#1a1a1a', troughcolor='#2a2a2a')
        volume_scale.grid(row=1, column=1, sticky='ew', pady=5, padx=10)
        
        # Секция распознавания
        recognition_frame = tk.LabelFrame(
            settings_container, 
            text=" Настройки распознавания ", 
            bg='#1a1a1a', 
            fg='#ff6666',
            font=('Segoe UI', 11, 'bold'),
            padx=15,
            pady=15
        )
        recognition_frame.pack(fill=tk.X, pady=10)
        
        # Фраза активации
        tk.Label(recognition_frame, text="Фраза активации:", bg='#1a1a1a', fg='#e6e6e6', font=('Segoe UI', 10)).grid(row=0, column=0, sticky='w', pady=5)
        activation_var = tk.StringVar(value=self.settings['activation_phrase'])
        activation_entry = tk.Entry(recognition_frame, textvariable=activation_var, bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333')
        activation_entry.grid(row=0, column=1, sticky='ew', pady=5, padx=10)
        
        # Таймаут прослушивания
        tk.Label(recognition_frame, text="Таймаут (сек):", bg='#1a1a1a', fg='#e6e6e6', font=('Segoe UI', 10)).grid(row=1, column=0, sticky='w', pady=5)
        timeout_var = tk.IntVar(value=self.settings['timeout'])
        timeout_spinbox = tk.Spinbox(recognition_frame, from_=5, to=30, textvariable=timeout_var, bg='#2a2a2a', fg='#e6e6e6')
        timeout_spinbox.grid(row=1, column=1, sticky='w', pady=5, padx=10)
        
        # Секция путей к приложениям
        apps_frame = tk.LabelFrame(
            settings_container, 
            text=" Пути к приложениям ", 
            bg='#1a1a1a', 
            fg='#ff6666',
            font=('Segoe UI', 11, 'bold'),
            padx=15,
            pady=15
        )
        apps_frame.pack(fill=tk.X, pady=10)
        
        # Spotify
        tk.Label(apps_frame, text="Spotify:", bg='#1a1a1a', fg='#e6e6e6', font=('Segoe UI', 10)).grid(row=0, column=0, sticky='w', pady=5)
        spotify_var = tk.StringVar(value=self.settings['spotify_path'])
        spotify_entry = tk.Entry(apps_frame, textvariable=spotify_var, bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333', width=40)
        spotify_entry.grid(row=0, column=1, sticky='ew', pady=5, padx=10)
        tk.Button(apps_frame, text="Обзор", bg='#ff3333', fg='black', font=('Segoe UI', 9),
                 command=lambda: self.browse_file(spotify_var)).grid(row=0, column=2, padx=5)
        
        # Chrome
        tk.Label(apps_frame, text="Chrome:", bg='#1a1a1a', fg='#e6e6e6', font=('Segoe UI', 10)).grid(row=1, column=0, sticky='w', pady=5)
        chrome_var = tk.StringVar(value=self.settings['chrome_path'])
        chrome_entry = tk.Entry(apps_frame, textvariable=chrome_var, bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333', width=40)
        chrome_entry.grid(row=1, column=1, sticky='ew', pady=5, padx=10)
        tk.Button(apps_frame, text="Обзор", bg='#ff3333', fg='black', font=('Segoe UI', 9),
                 command=lambda: self.browse_file(chrome_var)).grid(row=1, column=2, padx=5)
        
        # Discord
        tk.Label(apps_frame, text="Discord:", bg='#1a1a1a', fg='#e6e6e6', font=('Segoe UI', 10)).grid(row=2, column=0, sticky='w', pady=5)
        discord_var = tk.StringVar(value=self.settings['discord_path'])
        discord_entry = tk.Entry(apps_frame, textvariable=discord_var, bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333', width=40)
        discord_entry.grid(row=2, column=1, sticky='ew', pady=5, padx=10)
        tk.Button(apps_frame, text="Обзор", bg='#ff3333', fg='black', font=('Segoe UI', 9),
                 command=lambda: self.browse_file(discord_var)).grid(row=2, column=2, padx=5)
        
        # Telegram
        tk.Label(apps_frame, text="Telegram:", bg='#1a1a1a', fg='#e6e6e6', font=('Segoe UI', 10)).grid(row=3, column=0, sticky='w', pady=5)
        telegram_var = tk.StringVar(value=self.settings['telegram_path'])
        telegram_entry = tk.Entry(apps_frame, textvariable=telegram_var, bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333', width=40)
        telegram_entry.grid(row=3, column=1, sticky='ew', pady=5, padx=10)
        tk.Button(apps_frame, text="Обзор", bg='#ff3333', fg='black', font=('Segoe UI', 9),
                 command=lambda: self.browse_file(telegram_var)).grid(row=3, column=2, padx=5)
        
        # Кнопки сохранения/отмены
        button_frame = tk.Frame(settings_window, bg='#0a0a0a')
        button_frame.pack(pady=20)
        
        def save_settings():
            self.settings.update({
                'voice_rate': rate_var.get(),
                'voice_volume': volume_var.get(),
                'activation_phrase': activation_var.get().lower(),
                'timeout': timeout_var.get(),
                'spotify_path': spotify_var.get(),
                'chrome_path': chrome_var.get(),
                'discord_path': discord_var.get(),
                'telegram_path': telegram_var.get()
            })
            
            if self.save_settings():
                # Применяем настройки голоса
                self.tts_engine.setProperty('rate', self.settings['voice_rate'])
                self.tts_engine.setProperty('volume', self.settings['voice_volume'])
                
                messagebox.showinfo("Успех", "Настройки сохранены!", parent=settings_window)
                settings_window.destroy()
            else:
                messagebox.showerror("Ошибка", "Не удалось сохранить настройки!", parent=settings_window)
        
        ttk.Button(button_frame, text="Сохранить", command=save_settings, style='TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Отмена", command=settings_window.destroy, style='TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="Сброс", command=lambda: self.reset_settings(
            rate_var, volume_var, activation_var, timeout_var, spotify_var, chrome_var, discord_var, telegram_var
        ), style='TButton').pack(side=tk.LEFT, padx=10)
    
    def browse_file(self, var):
        """Выбор файла через диалоговое окно"""
        filename = filedialog.askopenfilename(
            title="Выберите исполняемый файл",
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")]
        )
        if filename:
            var.set(filename)
    
    def reset_settings(self, *vars):
        """Сброс настроек к значениям по умолчанию"""
        default_settings = {
            'voice_rate': 150,
            'voice_volume': 1.0,
            'activation_phrase': 'декстер здорово',
            'timeout': 10,
            'spotify_path': r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe".format(os.getenv('USERNAME')),
            'chrome_path': r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            'discord_path': r"C:\Users\{}\AppData\Local\Discord\app-*\Discord.exe".format(os.getenv('USERNAME')),
            'telegram_path': r"C:\Users\{}\AppData\Roaming\Telegram Desktop\Telegram.exe".format(os.getenv('USERNAME'))
        }
        
        vars[0].set(default_settings['voice_rate'])  # rate_var
        vars[1].set(default_settings['voice_volume'])  # volume_var
        vars[2].set(default_settings['activation_phrase'])  # activation_var
        vars[3].set(default_settings['timeout'])  # timeout_var
        vars[4].set(default_settings['spotify_path'])  # spotify_var
        vars[5].set(default_settings['chrome_path'])  # chrome_var
        vars[6].set(default_settings['discord_path'])  # discord_var
        vars[7].set(default_settings['telegram_path'])  # telegram_var
    
    def show_about(self):
        """Показать информацию о программе"""
        about_text = """
Голосовой помощник Декстер v2.0

Разработчик: Виталик
Версия: 2.0
Дата сборки: 2024

Возможности:
- Голосовое управление приложениями
- Запуск и закрытие игр
- Поиск в интернете
- Управление системой
- Настройка голоса и команд

Для активации скажите: "Декстер здорово"
        """
        messagebox.showinfo("О программе", about_text)
    
    def exit_app(self):
        """Выход из приложения"""
        if self.show_exit_confirmation():
            self.speak("До свидания! Завершаю работу.")
            self.root.quit()
            sys.exit()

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
        color = '#ff3333' if is_active else '#666666'  # Красный активный, серый неактивный
        self.status_indicator.itemconfig(self.indicator_circle, fill=color)
        
        # Анимация индикатора
        if is_active:
            self.status_indicator.itemconfig(self.indicator_circle, outline='#ff6666')  # Светло-красный
        else:
            self.status_indicator.itemconfig(self.indicator_circle, outline='#0a0a0a')  # Черный
            
        self.root.update()
    
    def add_to_log(self, speaker, text):
        """Добавление сообщения в лог - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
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
        
        # Сохраняем текущую позицию для добавления тега
        start_pos = self.log_text.index(tk.END)
        
        # Добавляем сообщение
        self.log_text.insert(tk.END, prefix)
        self.log_text.insert(tk.END, f"{text}\n")
        
        # Применяем цвет ко всему сообщению
        end_pos = self.log_text.index(tk.END)
        self.log_text.tag_add(speaker, start_pos, end_pos)
        self.log_text.tag_config(speaker, foreground=tag_color, font=('Consolas', 10, 'bold'))
        
        # Прокручиваем до конца
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def setup_tts(self):
        """Настройка синтеза речи"""
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', self.settings['voice_rate'])
        self.tts_engine.setProperty('volume', self.settings['voice_volume'])
        
        # Получаем доступные голоса
        voices = self.tts_engine.getProperty('voices')
        if voices:
            # Пытаемся найти русский голос
            for voice in voices:
                if 'russian' in voice.name.lower() or 'russian' in voice.id.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
    
    def setup_stt(self):
        """Настройка распознавания речи"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Калибровка микрофона для фонового шума
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
    
    def speak(self, text):
        """Произнесение текста"""
        self.add_to_log("Декстер", text)
        self.update_status(f"🗣️ Говорит: {text}", True)
        
        def speak_thread():
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
                self.update_status("🔴 Ожидание активации...", False)
            except Exception as e:
                print(f"Ошибка озвучивания: {e}")
                self.update_status("❌ Ошибка озвучивания", False)
        
        Thread(target=speak_thread, daemon=True).start()
    
    def listen(self):
        """Прослушивание команды"""
        try:
            with self.microphone as source:
                self.update_status("🎤 Слушаю...", True)
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=self.settings['timeout'], phrase_time_limit=8)
            
            self.update_status("🔍 Распознаю...", True)
            text = self.recognizer.recognize_google(audio, language="ru-RU").lower()
            self.add_to_log("Вы", text)
            return text
        
        except sr.WaitTimeoutError:
            self.update_status("⏰ Таймаут прослушивания", False)
            return ""
        except sr.UnknownValueError:
            self.update_status("❌ Не удалось распознать речь", False)
            return ""
        except sr.RequestError as e:
            self.update_status(f"❌ Ошибка сервиса распознавания: {e}", False)
            return ""
    
    def run_command(self, command):
        """Выполнение голосовой команды"""
        command = command.lower()
        
        # Активация помощника
        if self.settings['activation_phrase'] in command or 'декстер привет' in command:
            self.is_active = True
            responses = [
                "Привет! Я слушаю вас.",
                "Здравствуйте! Чем могу помочь?",
                "Приветствую! Готов выполнять команды."
            ]
            self.speak(random.choice(responses))
            return
        
        # Выход из режима активного прослушивания
        if 'декстер хватит' in command or 'выход' in command or 'хватит' in command:
            self.is_active = False
            self.speak("Перехожу в режим ожидания. Для активации скажите 'Декстер здорово'.")
            return
        
        # Если помощник не активирован, игнорируем команды
        if not self.is_active:
            return
        
        # Браузер и поиск
        if any(word in command for word in ['открой браузер', 'включи браузер', 'запусти браузер']):
            self.open_browser()
        elif 'закрой браузер' in command:
            self.close_browser()
        elif 'найди' in command or 'поиск' in command:
            query = command.replace('найди', '').replace('поиск', '').strip()
            self.search_web(query)
        
        # Музыка
        elif 'включи музыку' in command:
            self.open_spotify()
        elif 'выключи музыку' in command:
            self.close_spotify()
        
        # Игры
        elif any(word in command for word in ['открой cs', 'включи cs', 'запусти cs', 'закрой cs']):
            self.control_game('cs')
        elif any(word in command for word in ['открой roblox', 'включи roblox', 'запусти roblox', 'закрой roblox']):
            self.control_game('roblox')
        elif any(word in command for word in ['открой among us', 'включи among us', 'запусти among us', 'закрой among us']):
            self.control_game('among us')
        elif any(word in command for word in ['открой terraria', 'включи terraria', 'запусти terraria', 'закрой terraria']):
            self.control_game('terraria')
        elif any(word in command for word in ['открой beamng', 'включи beamng', 'запусти beamng', 'закрой beamng']):
            self.control_game('beamng')
        elif any(word in command for word in ['открой buckshot', 'включи buckshot', 'запусти buckshot', 'закрой buckshot']):
            self.control_game('buckshot')
        elif any(word in command for word in ['открой the forest', 'включи the forest', 'запусти the forest', 'закрой the forest']):
            self.control_game('the forest')
        elif any(word in command for word in ['открой geometry dash', 'включи geometry dash', 'запусти geometry dash', 'закрой geometry dash']):
            self.control_game('geometry dash')
        elif any(word in command for word in ['открой human fall flat', 'включи human fall flat', 'запусти human fall flat', 'закрой human fall flat']):
            self.control_game('human fall flat')
        elif any(word in command for word in ['открой panicore', 'включи panicore', 'запусти panicore', 'закрой panicore']):
            self.control_game('panicore')
        elif any(word in command for word in ['открой portal 2', 'включи portal 2', 'запусти portal 2', 'закрой portal 2']):
            self.control_game('portal 2')
        elif any(word in command for word in ['открой raft', 'включи raft', 'запусти raft', 'закрой raft']):
            self.control_game('raft')
        elif any(word in command for word in ['открой repo', 'включи repo', 'запусти repo', 'закрой repo']):
            self.control_game('repo')
        elif any(word in command for word in ['открой sons of the forest', 'включи sons of the forest', 'запусти sons of the forest', 'закрой sons of the forest']):
            self.control_game('sons of the forest')
        elif any(word in command for word in ['открой soundpad', 'включи soundpad', 'запусти soundpad', 'закрой soundpad']):
            self.control_game('soundpad')
        elif any(word in command for word in ['открой osu', 'включи osu', 'запусти osu', 'закрой osu']):
            self.control_game('osu')
        elif any(word in command for word in ['открой пик', 'включи пик', 'запусти пик', 'закрой пик']):
            self.control_game('пик')
        elif any(word in command for word in ['открой lunar', 'включи lunar', 'запусти lunar', 'закрой lunar']):
            self.control_game('lunar')
        
        # Соцсети
        elif any(word in command for word in ['открой discord', 'включи discord', 'запусти discord', 'закрой discord']):
            self.control_app('discord')
        elif any(word in command for word in ['открой telegram', 'включи telegram', 'запусти telegram', 'закрой telegram']):
            self.control_app('telegram')
        elif any(word in command for word in ['открой youtube', 'включи youtube', 'запусти youtube', 'закрой youtube']):
            self.open_youtube()
        
        # Система
        elif 'сверни все окна' in command:
            self.minimize_windows()
        elif 'закрой все программы' in command:
            self.close_all_programs()
        elif 'выключи компьютер' in command:
            self.shutdown_computer()
        elif 'перезагрузи компьютер' in command:
            self.restart_computer()
        
        # Информация
        elif 'ты знаешь виталика' in command:
            self.speak("Да, конечно! Виталик - мой создатель. Очень талантливый разработчик!")
        elif 'привет' in command:
            self.speak("Привет! Рад вас видеть!")
        elif 'как дела' in command:
            responses = [
                "Отлично! Готов помогать вам.",
                "Прекрасно! А у вас как?",
                "Всё хорошо, спасибо что спросили!"
            ]
            self.speak(random.choice(responses))
        elif 'спасибо' in command:
            self.speak("Пожалуйста! Всегда рад помочь!")
        
        else:
            self.speak("Извините, я не понял команду. Попробуйте еще раз.")
    
    def open_spotify(self):
        """Запуск Spotify как приложения"""
        try:
            spotify_path = self.settings['spotify_path']
            
            # Если путь содержит звездочку (для версий Discord), находим актуальный путь
            if '*' in spotify_path:
                import glob
                matches = glob.glob(spotify_path)
                if matches:
                    spotify_path = matches[0]
            
            if os.path.exists(spotify_path):
                subprocess.Popen([spotify_path])
                self.speak("Запускаю Spotify")
            else:
                # Пытаемся найти Spotify в стандартных местах
                possible_paths = [
                    r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe".format(os.getenv('USERNAME')),
                    r"C:\Program Files\Spotify\Spotify.exe",
                    os.path.expanduser("~\\AppData\\Roaming\\Spotify\\Spotify.exe")
                ]
                
                for path in possible_paths:
                    if os.path.exists(path):
                        subprocess.Popen([path])
                        self.speak("Запускаю Spotify")
                        return
                
                # Если не нашли, открываем в браузере как запасной вариант
                self.speak("Не удалось найти приложение Spotify. Открываю в браузере.")
                webbrowser.open("https://open.spotify.com")
                
        except Exception as e:
            self.speak(f"Ошибка при запуске Spotify: {str(e)}")
            webbrowser.open("https://open.spotify.com")
    
    def close_spotify(self):
        """Закрытие Spotify"""
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                if proc.info['name'] and 'spotify' in proc.info['name'].lower():
                    proc.terminate()
                    self.speak("Закрываю Spotify")
                    return
            self.speak("Spotify не запущен")
        except Exception as e:
            self.speak(f"Ошибка при закрытии Spotify: {str(e)}")
    
    def open_browser(self):
        """Открытие браузера Chrome"""
        try:
            chrome_path = self.settings['chrome_path']
            if os.path.exists(chrome_path):
                subprocess.Popen([chrome_path])
                self.speak("Запускаю браузер")
            else:
                webbrowser.open("https://www.google.com")
                self.speak("Открываю браузер")
        except Exception as e:
            self.speak(f"Ошибка при запуске браузера: {str(e)}")
    
    def close_browser(self):
        """Закрытие браузера Chrome"""
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                if proc.info['name'] and 'chrome' in proc.info['name'].lower():
                    proc.terminate()
            self.speak("Закрываю браузер")
        except Exception as e:
            self.speak(f"Ошибка при закрытии браузера: {str(e)}")
    
    def search_web(self, query):
        """Поиск в интернете"""
        if query:
            webbrowser.open(f"https://www.google.com/search?q={query}")
            self.speak(f"Ищу {query}")
        else:
            self.speak("Что именно вы хотите найти?")
    
    def control_game(self, game_name):
        """Управление играми"""
        game_commands = {
            'cs': {
                'open': 'steam://rungameid/730',
                'close': 'cs2.exe'
            },
            'roblox': {
                'open': 'roblox://launch',
                'close': 'RobloxPlayerBeta.exe'
            },
            'among us': {
                'open': 'steam://rungameid/945360',
                'close': 'Among Us.exe'
            },
            'terraria': {
                'open': 'steam://rungameid/105600',
                'close': 'Terraria.exe'
            },
            'beamng': {
                'open': 'steam://rungameid/284160',
                'close': 'BeamNG.drive.exe'
            },
            'buckshot': {
                'open': 'steam://rungameid/2835570',
                'close': 'Buckshot Roulette.exe'
            },
            'the forest': {
                'open': 'steam://rungameid/242760',
                'close': 'TheForest.exe'
            },
            'geometry dash': {
                'open': 'steam://rungameid/322170',
                'close': 'GeometryDash.exe'
            },
            'human fall flat': {
                'open': 'steam://rungameid/477160',
                'close': 'Human.exe'
            },
            'panicore': {
                'open': 'steam://rungameid/3000780',
                'close': 'PANICORE.exe'
            },
            'portal 2': {
                'open': 'steam://rungameid/620',
                'close': 'portal2.exe'
            },
            'raft': {
                'open': 'steam://rungameid/648800',
                'close': 'Raft.exe'
            },
            'repo': {
                'open': 'steam://rungameid/3042120',
                'close': 'REPO.exe'
            },
            'sons of the forest': {
                'open': 'steam://rungameid/1326470',
                'close': 'SonsOfTheForest.exe'
            },
            'soundpad': {
                'open': 'soundpad://',
                'close': 'Soundpad.exe'
            },
            'osu': {
                'open': 'osu://',
                'close': 'osu!.exe'
            },
            'пик': {
                'open': 'steam://rungameid/1625450',
                'close': 'Peak.exe'
            },
            'lunar': {
                'open': os.path.expanduser(r"~\AppData\Local\Programs\lunarclient\Lunar Client.exe"),
                'close': 'Lunar Client.exe'
            }
        }
        
        if game_name in game_commands:
            game = game_commands[game_name]
            
            if 'закрой' in self.last_command:
                # Закрытие игры
                try:
                    closed = False
                    for proc in psutil.process_iter(['pid', 'name']):
                        if proc.info['name'] and game['close'].lower() in proc.info['name'].lower():
                            proc.terminate()
                            closed = True
                    
                    if closed:
                        self.speak(f"Закрываю {game_name}")
                    else:
                        self.speak(f"{game_name} не запущена")
                        
                except Exception as e:
                    self.speak(f"Ошибка при закрытии {game_name}: {str(e)}")
            else:
                # Запуск игры
                try:
                    if game_name == 'lunar' and 'open' in game and os.path.exists(game['open']):
                        subprocess.Popen([game['open']])
                    else:
                        webbrowser.open(game['open'])
                    self.speak(f"Запускаю {game_name}")
                except Exception as e:
                    self.speak(f"Ошибка при запуске {game_name}: {str(e)}")
        else:
            self.speak(f"Игра {game_name} не найдена в списке")
    
    def control_app(self, app_name):
        """Управление приложениями"""
        app_paths = {
            'discord': self.settings['discord_path'],
            'telegram': self.settings['telegram_path']
        }
        
        if app_name in app_paths:
            app_path = app_paths[app_name]
            
            # Если путь содержит звездочку (для версий Discord), находим актуальный путь
            if '*' in app_path:
                import glob
                matches = glob.glob(app_path)
                if matches:
                    app_path = matches[0]
            
            if 'закрой' in self.last_command:
                # Закрытие приложения
                try:
                    closed = False
                    for proc in psutil.process_iter(['pid', 'name']):
                        if proc.info['name'] and app_name in proc.info['name'].lower():
                            proc.terminate()
                            closed = True
                    
                    if closed:
                        self.speak(f"Закрываю {app_name}")
                    else:
                        self.speak(f"{app_name} не запущен")
                        
                except Exception as e:
                    self.speak(f"Ошибка при закрытии {app_name}: {str(e)}")
            else:
                # Запуск приложения
                try:
                    if os.path.exists(app_path):
                        subprocess.Popen([app_path])
                        self.speak(f"Запускаю {app_name}")
                    else:
                        self.speak(f"Не удалось найти приложение {app_name}")
                except Exception as e:
                    self.speak(f"Ошибка при запуске {app_name}: {str(e)}")
    
    def open_youtube(self):
        """Открытие YouTube"""
        webbrowser.open("https://www.youtube.com")
        self.speak("Открываю YouTube")
    
    def minimize_windows(self):
        """Сворачивание всех окон"""
        try:
            import win32gui
            import win32con
            
            def callback(hwnd, _):
                if win32gui.IsWindowVisible(hwnd):
                    win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            
            win32gui.EnumWindows(callback, None)
            self.speak("Сворачиваю все окна")
        except ImportError:
            self.speak("Для этой функции требуется установить pywin32")
        except Exception as e:
            self.speak(f"Ошибка при сворачивании окон: {str(e)}")
    
    def close_all_programs(self):
        """Закрытие всех программ"""
        try:
            # Исключаем системные процессы и сам помощник
            excluded_processes = ['system', 'svchost.exe', 'explorer.exe', 'python.exe', 'pythonw.exe']
            
            closed_count = 0
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if (proc.info['name'] and 
                        proc.info['name'].lower() not in excluded_processes and
                        proc.pid != os.getpid()):
                        proc.terminate()
                        closed_count += 1
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            self.speak(f"Закрыл {closed_count} программ")
        except Exception as e:
            self.speak(f"Ошибка при закрытии программ: {str(e)}")
    
    def shutdown_computer(self):
        """Выключение компьютера"""
        try:
            self.speak("Выключаю компьютер через 5 секунд")
            time.sleep(5)
            os.system("shutdown /s /t 1")
        except Exception as e:
            self.speak(f"Ошибка при выключении компьютера: {str(e)}")
    
    def restart_computer(self):
        """Перезагрузка компьютера"""
        try:
            self.speak("Перезагружаю компьютер через 5 секунд")
            time.sleep(5)
            os.system("shutdown /r /t 1")
        except Exception as e:
            self.speak(f"Ошибка при перезагрузке компьютера: {str(e)}")
    
    def run(self):
        """Основной цикл работы помощника"""
        def listen_loop():
            while True:
                try:
                    if not self.is_active:
                        # Пассивное прослушивание для активации
                        command = self.listen()
                        if command and self.settings['activation_phrase'] in command:
                            self.last_command = command
                            self.run_command(command)
                    else:
                        # Активное прослушивание команд
                        command = self.listen()
                        if command:
                            self.last_command = command
                            self.run_command(command)
                            
                except Exception as e:
                    self.update_status(f"❌ Ошибка: {str(e)}", False)
                    time.sleep(1)
        
        # Запускаем цикл прослушивания в отдельном потоке
        Thread(target=listen_loop, daemon=True).start()
        
        # Запускаем GUI
        self.root.mainloop()

# Запуск помощника
if __name__ == "__main__":
    try:
        assistant = VoiceAssistant()
        assistant.run()
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        input("Нажмите Enter для выхода...")