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
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root = tk.Tk()
        self.root.title("Голосовой помощник Декстер v2.0")
        self.root.geometry("1100x750")
        self.root.configure(bg='#0a0a0a')
        self.root.resizable(True, True)
        
        # Центрируем окно
        self.root.eval('tk::PlaceWindow . center')
        
        # Стиль для виджетов
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background='#0a0a0a', foreground='#e6e6e6', font=('Segoe UI', 10))
        style.configure('Title.TLabel', background='#0a0a0a', foreground='#ff3333', font=('Segoe UI', 18, 'bold'))
        style.configure('Subtitle.TLabel', background='#0a0a0a', foreground='#ff6666', font=('Segoe UI', 12, 'bold'))
        style.configure('Command.TLabel', background='#0a0a0a', foreground='#e0e0e0', font=('Segoe UI', 10))
        style.configure('Status.TLabel', background='#0a0a0a', foreground='#ff4444', font=('Segoe UI', 11, 'bold'))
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
        
        title_canvas.create_text(550, 30, text="🎙️ Голосовой помощник ДЕКСТЕР v2.0", 
                               fill='#ff3333', font=('Segoe UI', 20, 'bold'))
        
        # Индикатор статуса с анимацией
        status_indicator_frame = ttk.Frame(header_frame)
        status_indicator_frame.pack(side=tk.RIGHT, padx=10)
        
        ttk.Label(status_indicator_frame, text="Статус:", style='TLabel').pack(side=tk.LEFT, padx=(0, 5))
        
        self.status_indicator = tk.Canvas(status_indicator_frame, width=24, height=24, bg='#0a0a0a', highlightthickness=0)
        self.status_indicator.pack(side=tk.RIGHT)
        self.indicator_circle = self.status_indicator.create_oval(4, 4, 20, 20, fill='#ff3333', outline='#ff6666', width=2)
        
        # Кнопка настроек
        settings_btn = tk.Button(header_frame, text="⚙️", bg='#ff3333', fg='white',
                               font=('Arial', 12, 'bold'), command=self.show_settings,
                               width=3, height=1, relief='flat')
        settings_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Основной контейнер
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Левая панель - лог диалога
        left_panel = tk.Frame(main_container, bg='#1a1a1a', relief=tk.RAISED, bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        # Заголовок лога
        log_header = tk.Frame(left_panel, bg='#2a0a0a', height=30)
        log_header.pack(fill=tk.X)
        log_header.pack_propagate(False)
        
        tk.Label(log_header, text="💬 Диалог с Декстером", bg='#2a0a0a', fg='#ff6666',
                font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, pady=5)
        
        # Текстовое поле для лога
        self.log_text = scrolledtext.ScrolledText(
            left_panel, 
            wrap=tk.WORD, 
            width=50, 
            height=25,
            bg='#2a2a2a',
            fg='#e6e6e6',
            insertbackground='#ff3333',
            font=('Consolas', 10),
            relief=tk.FLAT,
            padx=15,
            pady=15,
            selectbackground='#ff3333'
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.log_text.config(state=tk.DISABLED)
        
        # Правая панель - команды
        right_panel = tk.Frame(main_container, bg='#1a1a1a', relief=tk.RAISED, bd=2, width=320)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(15, 0))
        right_panel.pack_propagate(False)
        
        # Заголовок команд
        commands_header = tk.Frame(right_panel, bg='#2a0a0a', height=30)
        commands_header.pack(fill=tk.X)
        commands_header.pack_propagate(False)
        
        tk.Label(commands_header, text="🎯 Доступные команды", bg='#2a0a0a', fg='#ff6666',
                font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, pady=5)
        
        # Контейнер для прокрутки команд
        commands_container = tk.Frame(right_panel, bg='#2a2a2a')
        commands_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Canvas и Scrollbar
        canvas = tk.Canvas(commands_container, bg='#2a2a2a', highlightthickness=0)
        scrollbar = ttk.Scrollbar(commands_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#2a2a2a')
        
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
                    f"'{self.get_setting('Hotkeys', 'activation_phrase', 'декс тер здорово')}' - активировать помощника",
                    "'Декстер привет' - приветствие и активация",
                    "'Декстер хватит' - режим ожидания", 
                    f"'{self.get_setting('Hotkeys', 'exit_phrase', 'выход')}' - завершить работу"
                ]
            },
            {
                "title": "🌐 БРАУЗЕР И ПОИСК",
                "commands": [
                    "'Открой/Включи/Запусти браузер' - запустить браузер",
                    "'Закрой браузер' - закрыть браузер",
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
                    "'Спасибо' - поблагодарить",
                    "'Настройки' - открыть настройки"
                ]
            }
        ]
        
        # Заполняем команды
        for i, section in enumerate(sections):
            # Заголовок секции
            section_frame = tk.Frame(scrollable_frame, bg='#2a2a2a')
            section_frame.pack(fill=tk.X, pady=(15 if i > 0 else 5))
            
            title_label = tk.Label(
                section_frame, 
                text=section["title"], 
                bg='#2a2a2a', 
                fg='#ff3333',
                font=('Segoe UI', 11, 'bold'),
                anchor='w'
            )
            title_label.pack(fill=tk.X, padx=10, pady=(5, 10))
            
            # Команды секции
            for cmd in section["commands"]:
                cmd_frame = tk.Frame(scrollable_frame, bg='#2a2a2a')
                cmd_frame.pack(fill=tk.X, pady=3, padx=10)
                
                # Декоративная точка
                dot_label = tk.Label(cmd_frame, text="▪", bg='#2a2a2a', fg='#ff6666', font=('Arial', 14))
                dot_label.pack(side=tk.LEFT, padx=(0, 8))
                
                cmd_label = tk.Label(
                    cmd_frame, 
                    text=cmd, 
                    bg='#2a2a2a', 
                    fg='#e6e6e6', 
                    font=('Segoe UI', 9),
                    wraplength=280,
                    justify=tk.LEFT,
                    anchor='w'
                )
                cmd_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Статус бар
        status_frame = tk.Frame(self.root, bg='#2a0a0a', relief=tk.SUNKEN, bd=1)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=5)
        
        self.status_label = tk.Label(
            status_frame, 
            text="🔴 Ожидание активации...", 
            bg='#2a0a0a',
            fg='#ff6666',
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
    
    def setup_tts(self):
        """Настройка русского голоса с учетом настроек"""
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
        
        # Применяем настройки из конфига
        self.apply_settings()
    
    def setup_stt(self):
        """Настройка распознавания речи с учетом настроек"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Применяем настройки из конфига
        self.apply_settings()
        
        print("Калибровка микрофона для улучшенного распознавания...")
        with self.microphone as source:
            # Более длительная калибровка для лучшего качества
            self.recognizer.adjust_for_ambient_noise(source, duration=2)
        print("Калибровка завершена!")

    def update_status(self, message, is_active=False):
        """Обновление статуса в интерфейсе"""
        self.status_label.config(text=message)
        color = '#ff3333' if is_active else '#666666'
        self.status_indicator.itemconfig(self.indicator_circle, fill=color)
        
        # Анимация индикатора
        if is_active:
            self.status_indicator.itemconfig(self.indicator_circle, outline='#ff6666')
        else:
            self.status_indicator.itemconfig(self.indicator_circle, outline='#0a0a0a')
            
        self.root.update()
    
    def add_to_log(self, speaker, text):
        """Добавление сообщения в лог"""
        self.log_text.config(state=tk.NORMAL)
        
        # Текущее время
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Определяем цвет в зависимости от говорящего
        if speaker == "Декстер":
            tag_color = "#ff3333"
            prefix = f"[{timestamp}] Декстер: "
        else:
            tag_color = "#ff6666"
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
        self.speak(farewell)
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
    
    def show_exit_confirmation(self):
        """Показать диалоговое окно подтверждения выхода"""
        result = messagebox.askokcancel(
            "Выход",
            "Вы уверены, что хотите выйти?",
            parent=self.root,
            icon='question'
        )
        return result

    def shutdown_computer(self, timer=60):
        """Выключение компьютера"""
        try:
            self.speak(f"Выключаю компьютер через {timer} секунд. Для отмены скажите 'отмена'")
            
            start_time = time.time()
            while time.time() - start_time < 10:
                command = self.listen_command()
                if command and any(word in command for word in ['отмена', 'стоп', 'отмени', 'не надо']):
                    self.speak("Выключение отменено!")
                    return "Выключение отменено"
            
            os.system(f"shutdown /s /t {timer}")
            return f"Компьютер будет выключен через {timer} секунд"
            
        except Exception as e:
            print(f"Ошибка выключения: {e}")
            return "Не удалось выключить компьютер"

    def restart_computer(self, timer=60):
        """Перезагрузка компьютера"""
        try:
            self.speak(f"Перезагружаю компьютер через {timer} секунд. Для отмены скажите 'отмена'")
            
            start_time = time.time()
            while time.time() - start_time < 10:
                command = self.listen_command()
                if command and any(word in command for word in ['отмена', 'стоп', 'отмени', 'не надо']):
                    self.speak("Перезагрузка отменена!")
                    return "Перезагрузка отменена"
            
            os.system(f"shutdown /r /t {timer}")
            return f"Компьютер будет перезагружен через {timer} секунд"
            
        except Exception as e:
            print(f"Ошибка перезагрузки: {e}")
            return "Не удалось перезагрузить компьютер"

    def open_spotify(self):
        """Запуск Spotify с учетом настроек"""
        try:
            # Проверяем пользовательский путь из настроек
            custom_path = self.get_setting('Applications', 'spotify_path', '')
            if custom_path and os.path.exists(custom_path):
                subprocess.Popen([custom_path])
                return "Открываю Spotify"
            
            # Стандартные пути если пользовательский не задан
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
            
            return "Spotify не найден. Проверьте путь в настройках."
                
        except Exception as e:
            print(f"Ошибка запуска Spotify: {e}")
            return "Не удалось открыть Spotify"
    
    def close_spotify(self):
        """Закрытие Spotify"""
        try:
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
        """Закрытие YouTube"""
        try:
            browser_processes = ['chrome.exe', 'firefox.exe', 'msedge.exe', 'opera.exe', 'yandex.exe']
            
            closed = False
            for proc in psutil.process_iter(['name']):
                try:
                    if any(browser_proc.lower() in proc.info['name'].lower() for browser_proc in browser_processes):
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
        """Запуск Discord с учетом настроек"""
        try:
            # Проверяем пользовательский путь из настроек
            custom_path = self.get_setting('Applications', 'discord_path', '')
            if custom_path and os.path.exists(custom_path):
                subprocess.Popen([custom_path])
                return "Открываю Discord"
            
            # Стандартная логика
            possible_paths = [
                r"C:\Users\{}\AppData\Local\Discord\app-*\Discord.exe".format(os.getenv('USERNAME')),
                r"C:\Users\{}\AppData\Local\Discord\Discord.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Discord\Discord.exe",
                r"C:\Program Files (x86)\Discord\Discord.exe",
                r"Discord.exe"
            ]
            
            for path_pattern in possible_paths:
                if '*' in path_pattern:
                    import glob
                    matches = glob.glob(path_pattern)
                    if matches:
                        path = matches[0]
                        subprocess.Popen([path])
                        return "Открываю Discord"
                else:
                    if os.path.exists(path_pattern):
                        subprocess.Popen([path_pattern])
                        return "Открываю Discord"
            
            try:
                os.system('start discord:')
                return "Запускаю Discord"
            except:
                webbrowser.open("https://discord.com/app")
                return "Приложение не найдено. Открываю Discord в браузере"
            
        except Exception as e:
            print(f"Ошибка запуска Discord: {e}")
            return "Не удалось открыть Discord"
    
    def close_discord(self):
        """Закрытие Discord"""
        try:
            discord_processes = ['Discord.exe', 'Update.exe']
            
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
        """Запуск Telegram с учетом настроек"""
        try:
            # Проверяем пользовательский путь из настроек
            custom_path = self.get_setting('Applications', 'telegram_path', '')
            if custom_path and os.path.exists(custom_path):
                subprocess.Popen([custom_path])
                return "Открываю Telegram"
            
            # Стандартная логика
            possible_paths = [
                r"C:\Users\{}\AppData\Roaming\Telegram Desktop\Telegram.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Telegram Desktop\Telegram.exe",
                r"C:\Program Files (x86)\Telegram Desktop\Telegram.exe",
                r"Telegram.exe"
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Telegram"
            
            try:
                os.system('start telegram:')
                return "Запускаю Telegram"
            except:
                webbrowser.open("https://web.telegram.org")
                return "Приложение не найдено. Открываю Telegram в браузере"
            
        except Exception as e:
            print(f"Ошибка запуска Telegram: {e}")
            return "Не удалось открыть Telegram"
    
    def close_telegram(self):
        """Закрытие Telegram"""
        try:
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
        """Открытие браузера с учетом настроек"""
        if query:
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(url)
            return f"Ищу в Google: {query}"
        else:
            # Проверяем пользовательский путь из настроек
            custom_path = self.get_setting('Applications', 'browser_path', '')
            if custom_path and os.path.exists(custom_path):
                subprocess.Popen([custom_path])
                return "Открываю браузер"
            
            try:
                chrome_paths = [
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                    r"chrome.exe"
                ]
                
                for path in chrome_paths:
                    if os.path.exists(path):
                        subprocess.Popen([path])
                        return "Открываю Chrome"
                
                webbrowser.open("https://www.google.com")
                return "Открываю Google в браузере"
            except Exception as e:
                print(f"Ошибка открытия браузера: {e}")
                webbrowser.open("https://www.google.com")
                return "Открываю Google в браузере"
    
    def close_browser(self):
        """Закрытие браузера Chrome"""
        try:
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

    # МЕТОДЫ ДЛЯ ИГР
    def open_cs2(self):
        """Запуск Counter-Strike 2"""
        try:
            cs2_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\cs2.exe",
                r"D:\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\cs2.exe",
                r"cs2.exe"
            ]
            
            for path in cs2_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Counter-Strike 2"
            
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
            among_us_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Among Us\Among Us.exe",
                r"D:\Steam\steamapps\common\Among Us\Among Us.exe",
                r"Among Us.exe"
            ]
            
            for path in among_us_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Among Us"
            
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
            terraria_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Terraria\Terraria.exe",
                r"D:\Steam\steamapps\common\Terraria\Terraria.exe",
                r"Terraria.exe"
            ]
            
            for path in terraria_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Terraria"
            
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
            beamng_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\BeamNG.drive\BeamNG.drive.exe",
                r"D:\Steam\steamapps\common\BeamNG.drive\BeamNG.drive.exe",
                r"BeamNG.drive.exe"
            ]
            
            for path in beamng_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю BeamNG.drive"
            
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
            buckshot_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Buckshot Roulette\Buckshot Roulette.exe",
                r"D:\Steam\steamapps\common\Buckshot Roulette\Buckshot Roulette.exe",
                r"Buckshot Roulette.exe"
            ]
            
            for path in buckshot_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Buckshot Roulette"
            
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
            forest_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\TheForest\TheForest.exe",
                r"D:\Steam\steamapps\common\TheForest\TheForest.exe",
                r"TheForest.exe"
            ]
            
            for path in forest_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю The Forest"
            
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
            gd_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Geometry Dash\GeometryDash.exe",
                r"D:\Steam\steamapps\common\Geometry Dash\GeometryDash.exe",
                r"GeometryDash.exe"
            ]
            
            for path in gd_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Geometry Dash"
            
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
            hff_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Human Fall Flat\Human.exe",
                r"D:\Steam\steamapps\common\Human Fall Flat\Human.exe",
                r"Human.exe"
            ]
            
            for path in hff_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Human Fall Flat"
            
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
            panicore_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\PANICORE\PANICORE.exe",
                r"D:\Steam\steamapps\common\PANICORE\PANICORE.exe",
                r"PANICORE.exe"
            ]
            
            for path in panicore_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю PANICORE"
            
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
            portal2_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Portal 2\portal2.exe",
                r"D:\Steam\steamapps\common\Portal 2\portal2.exe",
                r"portal2.exe"
            ]
            
            for path in portal2_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Portal 2"
            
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
            raft_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\Raft\Raft.exe",
                r"D:\Steam\steamapps\common\Raft\Raft.exe",
                r"Raft.exe"
            ]
            
            for path in raft_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Raft"
            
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
            repo_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\REPO\REPO.exe",
                r"D:\Steam\steamapps\common\REPO\REPO.exe",
                r"REPO.exe"
            ]
            
            for path in repo_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю R.E.P.O."
            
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
            sons_paths = [
                r"C:\Program Files (x86)\Steam\steamapps\common\SonsOfTheForest\SonsOfTheForest.exe",
                r"D:\Steam\steamapps\common\SonsOfTheForest\SonsOfTheForest.exe",
                r"SonsOfTheForest.exe"
            ]
            
            for path in sons_paths:
                if os.path.exists(path):
                    subprocess.Popen([path])
                    return "Открываю Sons Of The Forest"
            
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
            import pyautogui
            pyautogui.hotkey('win', 'd')
            return "Все окна свернуты"
        except Exception as e:
            print(f"Ошибка сворачивания окон: {e}")
            return "Не удалось свернуть окна"

    def close_all_programs(self):
        """Закрытие всех программ"""
        try:
            system_processes = [
                'System', 'System Idle Process', 'svchost.exe', 'winlogon.exe',
                'csrss.exe', 'services.exe', 'lsass.exe', 'explorer.exe',
                'taskhost.exe', 'dwm.exe', 'python.exe', 'pythonw.exe'
            ]
            
            closed_count = 0
            for proc in psutil.process_iter(['name']):
                try:
                    process_name = proc.info['name'].lower()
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
                
                audio = self.recognizer.listen(
                    source, 
                    timeout=int(self.get_setting('Recognition', 'timeout', '5')), 
                    phrase_time_limit=10
                )
            
            self.update_status("🔍 Распознаю речь...", True)
            print("Распознаю...")
            
            command = self.recognizer.recognize_google(audio, language="ru-RU").lower()
            print(f"Распознано: {command}")
            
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
        """Обработка голосовой команды с учетом настроек"""
        if not command:
            return
        
        print(f"Обрабатываю команду: {command}")
        
        # Получаем настройки фраз активации
        activation_phrase = self.get_setting('Hotkeys', 'activation_phrase', 'декс тер здорово')
        exit_phrase = self.get_setting('Hotkeys', 'exit_phrase', 'выход')
        
        # Команды активации
        if activation_phrase in command or any(word in command for word in ['декс', 'декстер', 'дэкстер']):
            if any(word in command for word in ['здорово', 'привет', 'хей', 'слушай']):
                self.is_active = True
                response = self.get_random_greeting()
                self.speak(response)
                return response
            
            elif any(word in command for word in ['хватит', 'стоп', 'отстань', 'молчи']):
                self.is_active = False
                response = f"Перехожу в режим ожидания. Скажите '{activation_phrase}' для активации."
                self.speak(response)
                return response
        
        # Если помощник не активирован, игнорируем команды
        if not self.is_active:
            return
        
        # Команды выхода
        if exit_phrase in command or any(word in command for word in ['выход', 'заверши', 'закрой программу']):
            if self.show_exit_confirmation():
                self.speak("До свидания!")
                self.root.quit()
                return "Завершение работы"
            else:
                return "Выход отменен"
        
        # Команда открытия настроек
        if any(word in command for word in ['настройки', 'параметры', 'конфигурация']):
            self.show_settings()
            return "Открываю настройки"
        
        # Команды браузера и поиска
        if any(word in command for word in ['открой браузер', 'включи браузер', 'запусти браузер']):
            return self.open_browser()
        
        elif any(word in command for word in ['закрой браузер']):
            return self.close_browser()
        
        elif 'найди' in command or 'поиск' in command:
            query = re.sub(r'.*(найди|поиск)\s+', '', command).strip()
            if query:
                response_func = self.get_random_search_response()
                response_text = response_func(query)
                self.speak(response_text.split(':')[0] + " " + query)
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
        """Запуск помощника с учетом настроек"""
        # Применяем настройки при запуске
        self.apply_settings()
        
        # Проверяем настройку автозапуска свёрнутым
        if self.get_setting('General', 'start_minimized', 'False') == 'True':
            self.root.withdraw()
        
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