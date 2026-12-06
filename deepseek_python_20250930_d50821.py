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
        self.setup_gui()
        self.setup_tts()
        self.setup_stt()
        self.is_active = False
        
        # Запускаем приветствие в отдельном потоке после инициализации GUI
        self.root.after(1000, lambda: self.speak("Голосовой помощник Декстер готов. Скажите 'Декстер здорово' для активации."))
    
    def load_settings(self):
        """Загрузка настроек из файла"""
        self.config = configparser.ConfigParser()
        
        # Настройки по умолчанию
        self.default_settings = {
            'General': {
                'auto_start': 'False',
                'start_minimized': 'False',
                'language': 'ru',
                'theme': 'dark_red'
            },
            'Voice': {
                'voice_rate': '150',
                'voice_volume': '1.0',
                'voice_gender': 'female'
            },
            'Recognition': {
                'energy_threshold': '300',
                'pause_threshold': '0.8',
                'dynamic_energy': 'True',
                'timeout': '5'
            },
            'Applications': {
                'browser_path': '',
                'spotify_path': '',
                'discord_path': '',
                'telegram_path': ''
            },
            'Hotkeys': {
                'activation_phrase': 'декс тер здорово',
                'exit_phrase': 'выход'
            }
        }
        
        # Создаем файл настроек если его нет
        if not os.path.exists(self.settings_file):
            self.create_default_settings()
        
        self.config.read(self.settings_file, encoding='utf-8')
    
    def create_default_settings(self):
        """Создание файла настроек по умолчанию"""
        for section, settings in self.default_settings.items():
            self.config[section] = settings
        self.save_settings()
    
    def save_settings(self):
        """Сохранение настроек в файл"""
        with open(self.settings_file, 'w', encoding='utf-8') as configfile:
            self.config.write(configfile)
    
    def get_setting(self, section, key, default=None):
        """Получение значения настройки"""
        try:
            return self.config.get(section, key)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return default
    
    def set_setting(self, section, key, value):
        """Установка значения настройки"""
        if not self.config.has_section(section):
            self.config.add_section(section)
        self.config.set(section, key, str(value))
        self.save_settings()
    
    def setup_settings_gui(self):
        """Настройка интерфейса настроек"""
        self.settings_window = None
        
    def show_settings(self):
        """Показать окно настроек"""
        if self.settings_window and self.settings_window.winfo_exists():
            self.settings_window.lift()
            return
        
        self.settings_window = tk.Toplevel(self.root)
        self.settings_window.title("Настройки Декстера")
        self.settings_window.geometry("800x600")
        self.settings_window.configure(bg='#0a0a0a')
        self.settings_window.resizable(True, True)
        self.settings_window.transient(self.root)
        self.settings_window.grab_set()
        
        # Центрируем окно настроек
        self.settings_window.eval(f'tk::PlaceWindow {str(self.settings_window)} center')
        
        # Создаем Notebook для вкладок
        notebook = ttk.Notebook(self.settings_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Стиль для вкладок
        style = ttk.Style()
        style.configure('Red.TNotebook', background='#0a0a0a')
        style.configure('Red.TNotebook.Tab', background='#1a1a1a', foreground='#ff3333')
        
        # Вкладка Общие настройки
        general_frame = ttk.Frame(notebook, style='Red.TFrame')
        notebook.add(general_frame, text="🔧 Общие")
        
        self.setup_general_tab(general_frame)
        
        # Вкладка Голос
        voice_frame = ttk.Frame(notebook)
        notebook.add(voice_frame, text="🎤 Голос")
        
        self.setup_voice_tab(voice_frame)
        
        # Вкладка Распознавание
        recognition_frame = ttk.Frame(notebook)
        notebook.add(recognition_frame, text="🎙️ Распознавание")
        
        self.setup_recognition_tab(recognition_frame)
        
        # Вкладка Приложения
        apps_frame = ttk.Frame(notebook)
        notebook.add(apps_frame, text="📱 Приложения")
        
        self.setup_apps_tab(apps_frame)
        
        # Вкладка Голосовые команды
        commands_frame = ttk.Frame(notebook)
        notebook.add(commands_frame, text="🎯 Команды")
        
        self.setup_commands_tab(commands_frame)
        
        # Кнопки сохранения/отмены
        button_frame = tk.Frame(self.settings_window, bg='#0a0a0a')
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(button_frame, text="Сохранить", bg='#ff3333', fg='white',
                 font=('Segoe UI', 10, 'bold'), command=self.save_all_settings,
                 width=15, height=2).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(button_frame, text="Сбросить", bg='#666666', fg='white',
                 font=('Segoe UI', 10), command=self.reset_settings,
                 width=15, height=2).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(button_frame, text="Отмена", bg='#333333', fg='white',
                 font=('Segoe UI', 10), command=self.settings_window.destroy,
                 width=15, height=2).pack(side=tk.RIGHT, padx=5)
        
        # Кнопка настроек в основном интерфейсе
        settings_btn = tk.Button(self.root, text="⚙️", bg='#ff3333', fg='white',
                               font=('Arial', 12, 'bold'), command=self.show_settings,
                               width=3, height=1, relief='flat')
        settings_btn.place(relx=0.98, rely=0.02, anchor='ne')
    
    def setup_general_tab(self, parent):
        """Настройка вкладки общих настроек"""
        # Автозапуск
        self.auto_start_var = tk.BooleanVar(value=self.get_setting('General', 'auto_start', 'False') == 'True')
        tk.Checkbutton(parent, text="Запускать помощника при старте системы", 
                      variable=self.auto_start_var, bg='#0a0a0a', fg='#e6e6e6',
                      selectcolor='#333333', font=('Segoe UI', 10)).pack(anchor='w', pady=5, padx=10)
        
        # Сворачивание при запуске
        self.start_minimized_var = tk.BooleanVar(value=self.get_setting('General', 'start_minimized', 'False') == 'True')
        tk.Checkbutton(parent, text="Запускать свёрнутым", 
                      variable=self.start_minimized_var, bg='#0a0a0a', fg='#e6e6e6',
                      selectcolor='#333333', font=('Segoe UI', 10)).pack(anchor='w', pady=5, padx=10)
        
        # Язык
        tk.Label(parent, text="Язык:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        self.language_var = tk.StringVar(value=self.get_setting('General', 'language', 'ru'))
        lang_frame = tk.Frame(parent, bg='#0a0a0a')
        lang_frame.pack(fill=tk.X, padx=10)
        
        tk.Radiobutton(lang_frame, text="Русский", variable=self.language_var, 
                      value='ru', bg='#0a0a0a', fg='#e6e6e6', font=('Segoe UI', 10)).pack(side=tk.LEFT)
        tk.Radiobutton(lang_frame, text="Английский", variable=self.language_var, 
                      value='en', bg='#0a0a0a', fg='#e6e6e6', font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=20)
        
        # Тема
        tk.Label(parent, text="Тема интерфейса:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        self.theme_var = tk.StringVar(value=self.get_setting('General', 'theme', 'dark_red'))
        theme_frame = tk.Frame(parent, bg='#0a0a0a')
        theme_frame.pack(fill=tk.X, padx=10)
        
        themes = [
            ('Красно-чёрная', 'dark_red'),
            ('Синяя', 'dark_blue'),
            ('Зелёная', 'dark_green'),
            ('Классическая', 'classic')
        ]
        
        for text, value in themes:
            tk.Radiobutton(theme_frame, text=text, variable=self.theme_var, 
                          value=value, bg='#0a0a0a', fg='#e6e6e6', font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=10)
    
    def setup_voice_tab(self, parent):
        """Настройка вкладки голоса"""
        # Скорость речи
        tk.Label(parent, text="Скорость речи:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(10, 5), padx=10)
        
        self.voice_rate_var = tk.IntVar(value=int(self.get_setting('Voice', 'voice_rate', '150')))
        rate_scale = tk.Scale(parent, from_=50, to=300, variable=self.voice_rate_var, 
                             orient=tk.HORIZONTAL, length=400, bg='#0a0a0a', fg='#e6e6e6',
                             troughcolor='#333333', highlightbackground='#0a0a0a')
        rate_scale.pack(fill=tk.X, padx=10, pady=5)
        
        # Громкость
        tk.Label(parent, text="Громкость:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        self.voice_volume_var = tk.DoubleVar(value=float(self.get_setting('Voice', 'voice_volume', '1.0')))
        volume_scale = tk.Scale(parent, from_=0.1, to=1.0, resolution=0.1, 
                               variable=self.voice_volume_var, orient=tk.HORIZONTAL, 
                               length=400, bg='#0a0a0a', fg='#e6e6e6',
                               troughcolor='#333333', highlightbackground='#0a0a0a')
        volume_scale.pack(fill=tk.X, padx=10, pady=5)
        
        # Пол голоса
        tk.Label(parent, text="Пол голоса:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        self.voice_gender_var = tk.StringVar(value=self.get_setting('Voice', 'voice_gender', 'female'))
        gender_frame = tk.Frame(parent, bg='#0a0a0a')
        gender_frame.pack(fill=tk.X, padx=10)
        
        tk.Radiobutton(gender_frame, text="Женский", variable=self.voice_gender_var, 
                      value='female', bg='#0a0a0a', fg='#e6e6e6', font=('Segoe UI', 10)).pack(side=tk.LEFT)
        tk.Radiobutton(gender_frame, text="Мужской", variable=self.voice_gender_var, 
                      value='male', bg='#0a0a0a', fg='#e6e6e6', font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=20)
        
        # Кнопка тестирования голоса
        tk.Button(parent, text="Тест голоса", bg='#ff3333', fg='white',
                 font=('Segoe UI', 10), command=self.test_voice,
                 width=15, height=2).pack(pady=20)
    
    def setup_recognition_tab(self, parent):
        """Настройка вкладки распознавания"""
        # Чувствительность микрофона
        tk.Label(parent, text="Чувствительность микрофона:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(10, 5), padx=10)
        
        self.energy_threshold_var = tk.IntVar(value=int(self.get_setting('Recognition', 'energy_threshold', '300')))
        energy_scale = tk.Scale(parent, from_=100, to=1000, variable=self.energy_threshold_var, 
                               orient=tk.HORIZONTAL, length=400, bg='#0a0a0a', fg='#e6e6e6',
                               troughcolor='#333333', highlightbackground='#0a0a0a')
        energy_scale.pack(fill=tk.X, padx=10, pady=5)
        
        # Пауза для окончания фразы
        tk.Label(parent, text="Пауза для окончания фразы (сек):", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        self.pause_threshold_var = tk.DoubleVar(value=float(self.get_setting('Recognition', 'pause_threshold', '0.8')))
        pause_scale = tk.Scale(parent, from_=0.3, to=2.0, resolution=0.1, 
                              variable=self.pause_threshold_var, orient=tk.HORIZONTAL, 
                              length=400, bg='#0a0a0a', fg='#e6e6e6',
                              troughcolor='#333333', highlightbackground='#0a0a0a')
        pause_scale.pack(fill=tk.X, padx=10, pady=5)
        
        # Таймаут прослушивания
        tk.Label(parent, text="Таймаут прослушивания (сек):", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        self.timeout_var = tk.IntVar(value=int(self.get_setting('Recognition', 'timeout', '5')))
        timeout_scale = tk.Scale(parent, from_=1, to=30, variable=self.timeout_var, 
                                orient=tk.HORIZONTAL, length=400, bg='#0a0a0a', fg='#e6e6e6',
                                troughcolor='#333333', highlightbackground='#0a0a0a')
        timeout_scale.pack(fill=tk.X, padx=10, pady=5)
        
        # Динамическая чувствительность
        self.dynamic_energy_var = tk.BooleanVar(value=self.get_setting('Recognition', 'dynamic_energy', 'True') == 'True')
        tk.Checkbutton(parent, text="Динамическая регулировка чувствительности", 
                      variable=self.dynamic_energy_var, bg='#0a0a0a', fg='#e6e6e6',
                      selectcolor='#333333', font=('Segoe UI', 10)).pack(anchor='w', pady=10, padx=10)
        
        # Кнопка калибровки микрофона
        tk.Button(parent, text="Калибровать микрофон", bg='#ff3333', fg='white',
                 font=('Segoe UI', 10), command=self.calibrate_microphone,
                 width=20, height=2).pack(pady=20)
    
    def setup_apps_tab(self, parent):
        """Настройка вкладки приложений"""
        # Браузер
        tk.Label(parent, text="Путь к браузеру:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(10, 5), padx=10)
        
        browser_frame = tk.Frame(parent, bg='#0a0a0a')
        browser_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.browser_path_var = tk.StringVar(value=self.get_setting('Applications', 'browser_path', ''))
        tk.Entry(browser_frame, textvariable=self.browser_path_var, width=50, 
                bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333').pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(browser_frame, text="Обзор", bg='#666666', fg='white',
                 command=lambda: self.browse_file(self.browser_path_var)).pack(side=tk.RIGHT, padx=(5, 0))
        
        # Spotify
        tk.Label(parent, text="Путь к Spotify:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        spotify_frame = tk.Frame(parent, bg='#0a0a0a')
        spotify_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.spotify_path_var = tk.StringVar(value=self.get_setting('Applications', 'spotify_path', ''))
        tk.Entry(spotify_frame, textvariable=self.spotify_path_var, width=50, 
                bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333').pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(spotify_frame, text="Обзор", bg='#666666', fg='white',
                 command=lambda: self.browse_file(self.spotify_path_var)).pack(side=tk.RIGHT, padx=(5, 0))
        
        # Discord
        tk.Label(parent, text="Путь к Discord:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        discord_frame = tk.Frame(parent, bg='#0a0a0a')
        discord_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.discord_path_var = tk.StringVar(value=self.get_setting('Applications', 'discord_path', ''))
        tk.Entry(discord_frame, textvariable=self.discord_path_var, width=50, 
                bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333').pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(discord_frame, text="Обзор", bg='#666666', fg='white',
                 command=lambda: self.browse_file(self.discord_path_var)).pack(side=tk.RIGHT, padx=(5, 0))
        
        # Telegram
        tk.Label(parent, text="Путь к Telegram:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        telegram_frame = tk.Frame(parent, bg='#0a0a0a')
        telegram_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.telegram_path_var = tk.StringVar(value=self.get_setting('Applications', 'telegram_path', ''))
        tk.Entry(telegram_frame, textvariable=self.telegram_path_var, width=50, 
                bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333').pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(telegram_frame, text="Обзор", bg='#666666', fg='white',
                 command=lambda: self.browse_file(self.telegram_path_var)).pack(side=tk.RIGHT, padx=(5, 0))
    
    def setup_commands_tab(self, parent):
        """Настройка вкладки голосовых команд"""
        # Фраза активации
        tk.Label(parent, text="Фраза активации:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(10, 5), padx=10)
        
        self.activation_phrase_var = tk.StringVar(value=self.get_setting('Hotkeys', 'activation_phrase', 'декс тер здорово'))
        tk.Entry(parent, textvariable=self.activation_phrase_var, width=50, 
                bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333',
                font=('Segoe UI', 10)).pack(fill=tk.X, padx=10, pady=5)
        
        # Фраза выхода
        tk.Label(parent, text="Фраза выхода:", bg='#0a0a0a', fg='#ff3333', 
                font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(15, 5), padx=10)
        
        self.exit_phrase_var = tk.StringVar(value=self.get_setting('Hotkeys', 'exit_phrase', 'выход'))
        tk.Entry(parent, textvariable=self.exit_phrase_var, width=50, 
                bg='#2a2a2a', fg='#e6e6e6', insertbackground='#ff3333',
                font=('Segoe UI', 10)).pack(fill=tk.X, padx=10, pady=5)
        
        # Информация о командах
        info_text = """
        Доступные команды:
        • "Фраза активации" - активировать помощника
        • "Фраза выхода" - завершить работу
        • "Открой браузер" - запустить браузер
        • "Включи музыку" - запустить Spotify
        • "Открой Discord" - запустить Discord
        • И многие другие команды...
        """
        
        info_label = tk.Label(parent, text=info_text, bg='#0a0a0a', fg='#e6e6e6',
                             font=('Segoe UI', 9), justify=tk.LEFT)
        info_label.pack(anchor='w', pady=20, padx=10)
    
    def browse_file(self, path_var):
        """Открыть диалог выбора файла"""
        filename = filedialog.askopenfilename(
            title="Выберите исполняемый файл",
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")]
        )
        if filename:
            path_var.set(filename)
    
    def test_voice(self):
        """Тестирование голосовых настроек"""
        try:
            # Временно применяем настройки голоса
            rate = self.voice_rate_var.get()
            volume = self.voice_volume_var.get()
            
            test_engine = pyttsx3.init()
            
            # Устанавливаем русский голос если доступен
            voices = test_engine.getProperty('voices')
            russian_voices = []
            for voice in voices:
                if 'russian' in voice.name.lower() or 'ru-' in voice.id.lower():
                    russian_voices.append(voice)
            
            if russian_voices:
                test_engine.setProperty('voice', russian_voices[0].id)
            
            test_engine.setProperty('rate', rate)
            test_engine.setProperty('volume', volume)
            
            test_engine.say("Тестирование голосовых настроек. Всё работает отлично!")
            test_engine.runAndWait()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка тестирования голоса: {e}")
    
    def calibrate_microphone(self):
        """Калибровка микрофона"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
            messagebox.showinfo("Калибровка", "Микрофон успешно откалиброван!")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка калибровки микрофона: {e}")
    
    def save_all_settings(self):
        """Сохранение всех настроек"""
        try:
            # Сохраняем все настройки
            self.set_setting('General', 'auto_start', str(self.auto_start_var.get()))
            self.set_setting('General', 'start_minimized', str(self.start_minimized_var.get()))
            self.set_setting('General', 'language', self.language_var.get())
            self.set_setting('General', 'theme', self.theme_var.get())
            
            self.set_setting('Voice', 'voice_rate', str(self.voice_rate_var.get()))
            self.set_setting('Voice', 'voice_volume', str(self.voice_volume_var.get()))
            self.set_setting('Voice', 'voice_gender', self.voice_gender_var.get())
            
            self.set_setting('Recognition', 'energy_threshold', str(self.energy_threshold_var.get()))
            self.set_setting('Recognition', 'pause_threshold', str(self.pause_threshold_var.get()))
            self.set_setting('Recognition', 'dynamic_energy', str(self.dynamic_energy_var.get()))
            self.set_setting('Recognition', 'timeout', str(self.timeout_var.get()))
            
            self.set_setting('Applications', 'browser_path', self.browser_path_var.get())
            self.set_setting('Applications', 'spotify_path', self.spotify_path_var.get())
            self.set_setting('Applications', 'discord_path', self.discord_path_var.get())
            self.set_setting('Applications', 'telegram_path', self.telegram_path_var.get())
            
            self.set_setting('Hotkeys', 'activation_phrase', self.activation_phrase_var.get())
            self.set_setting('Hotkeys', 'exit_phrase', self.exit_phrase_var.get())
            
            # Применяем настройки к текущей сессии
            self.apply_settings()
            
            messagebox.showinfo("Настройки", "Настройки успешно сохранены!")
            self.settings_window.destroy()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка сохранения настроек: {e}")
    
    def reset_settings(self):
        """Сброс настроек к значениям по умолчанию"""
        if messagebox.askyesno("Сброс", "Вы уверены, что хотите сбросить все настройки к значениям по умолчанию?"):
            self.create_default_settings()
            self.load_settings()
            messagebox.showinfo("Сброс", "Настройки сброшены к значениям по умолчанию!")
            if self.settings_window:
                self.settings_window.destroy()
    
    def apply_settings(self):
        """Применение настроек к текущей сессии"""
        # Применяем настройки голоса
        self.tts_engine.setProperty('rate', int(self.get_setting('Voice', 'voice_rate', '150')))
        self.tts_engine.setProperty('volume', float(self.get_setting('Voice', 'voice_volume', '1.0')))
        
        # Применяем настройки распознавания
        self.recognizer.energy_threshold = int(self.get_setting('Recognition', 'energy_threshold', '300'))
        self.recognizer.dynamic_energy_threshold = self.get_setting('Recognition', 'dynamic_energy', 'True') == 'True'
        self.recognizer.pause_threshold = float(self.get_setting('Recognition', 'pause_threshold', '0.8'))
    
    # Остальные методы класса остаются без изменений, но нужно обновить:
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        # ... существующий код GUI ...
        
        # Добавляем кнопку настроек в основной интерфейс
        self.setup_settings_gui()
    
    def open_spotify(self):
        """Запуск Spotify с учетом настроек"""
        try:
            # Проверяем пользовательский путь из настроек
            custom_path = self.get_setting('Applications', 'spotify_path', '')
            if custom_path and os.path.exists(custom_path):
                subprocess.Popen([custom_path])
                return "Открываю Spotify"
            
            # ... остальной код метода open_spotify ...
    
    # Аналогично обновляем другие методы открытия приложений