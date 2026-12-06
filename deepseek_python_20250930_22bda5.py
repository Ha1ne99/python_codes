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
import math

class VoiceAssistant:
    def __init__(self):
        self.setup_gui()  # Сначала создаем GUI
        self.setup_tts()
        self.setup_stt()
        self.is_active = False
        self.is_listening = False
        
        # Запускаем приветствие в отдельном потоке после инициализации GUI
        self.root.after(1000, lambda: self.speak("Голосовой помощник Декстер готов. Скажите 'Декстер здорово' для активации."))
        
    def setup_gui(self):
        """Настройка улучшенного графического интерфейса"""
        self.root = tk.Tk()
        self.root.title("🎙️ Голосовой помощник Декстер v2.0")
        self.root.geometry("1200x800")
        self.root.configure(bg='#0f0f23')
        self.root.resizable(True, True)
        
        # Центрируем окно
        self.root.eval('tk::PlaceWindow . center')
        
        # Устанавливаем иконку (если есть)
        try:
            self.root.iconbitmap("dex.ico")  # Можно добавить иконку
        except:
            pass
        
        # Стиль для виджетов
        style = ttk.Style()
        style.theme_use('clam')
        
        # Настраиваем стили
        style.configure('Modern.TFrame', background='#0f0f23')
        style.configure('Title.TLabel', background='#0f0f23', foreground='#00ff9d', 
                       font=('Segoe UI', 24, 'bold'))
        style.configure('Subtitle.TLabel', background='#0f0f23', foreground='#00d4ff', 
                       font=('Segoe UI', 12, 'bold'))
        style.configure('Status.TLabel', background='#1a1a2e', foreground='#ffd166', 
                       font=('Segoe UI', 11, 'bold'))
        
        # Создаем анимированный фон
        self.create_animated_background()
        
        # Основной контейнер
        main_container = ttk.Frame(self.root, style='Modern.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Верхняя панель с заголовком и статусом
        header_frame = ttk.Frame(main_container, style='Modern.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Заголовок с анимацией
        title_frame = tk.Frame(header_frame, bg='#0f0f23', height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        # Анимированный заголовок
        self.title_canvas = tk.Canvas(title_frame, bg='#0f0f23', height=80, highlightthickness=0)
        self.title_canvas.pack(fill=tk.X, padx=20)
        
        # Текст заголовка с эффектом неона
        self.title_text = self.title_canvas.create_text(600, 40, text="🎙️ ДЕКСТЕР v2.0", 
                                                       fill='#00ff9d', font=('Segoe UI', 28, 'bold'),
                                                       anchor=tk.CENTER)
        
        # Подзаголовок
        subtitle_label = ttk.Label(header_frame, text="Ваш интеллектуальный голосовой помощник", 
                                 style='Subtitle.TLabel')
        subtitle_label.pack(pady=(0, 10))
        
        # Панель статуса с анимацией
        status_header = tk.Frame(header_frame, bg='#1a1a2e', height=40, relief=tk.RAISED, bd=1)
        status_header.pack(fill=tk.X, pady=(10, 0))
        status_header.pack_propagate(False)
        
        status_content = tk.Frame(status_header, bg='#1a1a2e')
        status_content.pack(fill=tk.BOTH, expand=True, padx=15)
        
        ttk.Label(status_content, text="Статус:", style='Status.TLabel').pack(side=tk.LEFT)
        
        # Анимированный индикатор статуса
        self.status_indicator = tk.Canvas(status_content, width=120, height=24, bg='#1a1a2e', highlightthickness=0)
        self.status_indicator.pack(side=tk.RIGHT)
        
        self.indicator_bg = self.status_indicator.create_rectangle(2, 2, 118, 22, fill='#2d2d4d', outline='#00d4ff', width=1)
        self.indicator_circle = self.status_indicator.create_oval(4, 4, 20, 20, fill='#ef476f', outline='#ffd166', width=2)
        self.indicator_text = self.status_indicator.create_text(70, 12, text="ОЖИДАНИЕ", fill='#ffd166', 
                                                              font=('Segoe UI', 9, 'bold'))
        
        # Основное содержимое
        content_frame = ttk.Frame(main_container, style='Modern.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Левая панель - лог диалога
        left_panel = tk.Frame(content_frame, bg='#16213e', relief=tk.RAISED, bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Заголовок лога с градиентом
        log_header = tk.Frame(left_panel, bg='#0f3460', height=40)
        log_header.pack(fill=tk.X)
        log_header.pack_propagate(False)
        
        log_title_canvas = tk.Canvas(log_header, bg='#0f3460', height=40, highlightthickness=0)
        log_title_canvas.pack(fill=tk.X)
        
        # Градиент для заголовка лога
        for i in range(40):
            color = f'#{int(15 + (10/40)*i):02x}{int(52 + (30/40)*i):02x}{int(96 + (40/40)*i):02x}'
            log_title_canvas.create_line(0, i, 1200, i, fill=color)
        
        log_title_canvas.create_text(300, 20, text="💬 ДИАЛОГ С ДЕКСТЕРОМ", 
                                   fill='#72efdd', font=('Segoe UI', 14, 'bold'))
        
        # Кнопки управления логом
        btn_frame = tk.Frame(log_header, bg='#0f3460')
        btn_frame.place(relx=0.85, rely=0.5, anchor=tk.CENTER)
        
        tk.Button(btn_frame, text="🗑️", bg='#ff6b6b', fg='white', font=('Arial', 10),
                 command=self.clear_log, relief=tk.FLAT, width=3).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="📋", bg='#4ecdc4', fg='white', font=('Arial', 10),
                 command=self.copy_log, relief=tk.FLAT, width=3).pack(side=tk.LEFT, padx=2)
        
        # Текстовое поле для лога с улучшенным стилем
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
            padx=20,
            pady=20,
            selectbackground='#4cc9f0',
            cursor='xterm'
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.log_text.config(state=tk.DISABLED)
        
        # Правая панель - команды и визуализация
        right_panel = tk.Frame(content_frame, bg='#16213e', relief=tk.RAISED, bd=2, width=350)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_panel.pack_propagate(False)
        
        # Визуализация голоса
        viz_frame = tk.Frame(right_panel, bg='#0f3460', height=150)
        viz_frame.pack(fill=tk.X, pady=(0, 10))
        viz_frame.pack_propagate(False)
        
        viz_canvas = tk.Canvas(viz_frame, bg='#0f3460', highlightthickness=0)
        viz_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        viz_canvas.create_text(175, 20, text="🎤 ВИЗУАЛИЗАЦИЯ ГОЛОСА", 
                             fill='#72efdd', font=('Segoe UI', 12, 'bold'))
        
        # Анимированные волны для визуализации
        self.viz_waves = []
        for i in range(5):
            wave = viz_canvas.create_line(20, 60 + i*15, 330, 60 + i*15, fill='#4cc9f0', width=2)
            self.viz_waves.append(wave)
        
        # Заголовок команд
        commands_header = tk.Frame(right_panel, bg='#0f3460', height=40)
        commands_header.pack(fill=tk.X)
        commands_header.pack_propagate(False)
        
        tk.Label(commands_header, text="🎯 ДОСТУПНЫЕ КОМАНДЫ", bg='#0f3460', fg='#72efdd', 
                font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, pady=10)
        
        # Контейнер для прокрутки команд с улучшенным стилем
        commands_container = tk.Frame(right_panel, bg='#1f4068')
        commands_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Создаем современный скроллинг
        canvas = tk.Canvas(commands_container, bg='#1f4068', highlightthickness=0)
        scrollbar = ttk.Scrollbar(commands_container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg='#1f4068')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Заполняем команды
        self.create_command_sections()
        
        # Нижняя панель с кнопками управления
        bottom_frame = tk.Frame(main_container, bg='#0f0f23', height=60)
        bottom_frame.pack(fill=tk.X, pady=(20, 0))
        bottom_frame.pack_propagate(False)
        
        # Центральная панель кнопок
        button_container = tk.Frame(bottom_frame, bg='#0f0f23')
        button_container.pack(expand=True)
        
        # Стилизованные кнопки
        button_style = {'bg': '#4cc9f0', 'fg': 'white', 'font': ('Segoe UI', 10, 'bold'), 
                       'relief': tk.FLAT, 'width': 12, 'height': 2}
        
        tk.Button(button_container, text="🎤 Активировать", 
                 command=self.manual_activate, **button_style).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_container, text="🔇 Выключить звук", 
                 command=self.toggle_voice, **button_style).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_container, text="⚙️ Настройки", 
                 command=self.show_settings, **button_style).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_container, text="🚪 Выход", 
                 command=self.safe_exit, **button_style).pack(side=tk.LEFT, padx=10)
        
        # Статус бар внизу
        status_bar = tk.Frame(bottom_frame, bg='#1a1a2e', height=30)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(
            status_bar, 
            text="🔴 Ожидание активации...", 
            bg='#1a1a2e',
            fg='#ffd166',
            font=('Segoe UI', 10, 'bold'),
            anchor=tk.W,
            padx=15
        )
        self.status_label.pack(fill=tk.X, side=tk.LEFT)
        
        # Информация о системе
        sys_info = tk.Label(
            status_bar,
            text=f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} | Tkinter",
            bg='#1a1a2e',
            fg='#72efdd',
            font=('Segoe UI', 9),
            padx=15
        )
        sys_info.pack(side=tk.RIGHT)
        
        # Настраиваем прокрутку колесиком мыши
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Запускаем анимации
        self.animate_title()
        self.animate_visualization()
        
    def create_animated_background(self):
        """Создает анимированный фон с частицами"""
        self.bg_canvas = tk.Canvas(self.root, bg='#0f0f23', highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Создаем частицы для фона
        self.particles = []
        for _ in range(50):
            x = random.randint(0, 1200)
            y = random.randint(0, 800)
            size = random.randint(1, 3)
            particle = self.bg_canvas.create_oval(x, y, x+size, y+size, 
                                                fill='#1a1a2e', outline='')
            self.particles.append(particle)
        
        # Запускаем анимацию частиц
        self.animate_particles()
    
    def animate_particles(self):
        """Анимация частиц фона"""
        for particle in self.particles:
            # Случайное движение
            dx = random.randint(-2, 2)
            dy = random.randint(-2, 2)
            self.bg_canvas.move(particle, dx, dy)
            
            # Если частица ушла за границы, возвращаем ее
            coords = self.bg_canvas.coords(particle)
            if coords[0] > 1200 or coords[1] > 800 or coords[0] < 0 or coords[1] < 0:
                self.bg_canvas.moveto(particle, random.randint(0, 1200), random.randint(0, 800))
        
        self.root.after(100, self.animate_particles)
    
    def animate_title(self):
        """Анимация заголовка с эффектом пульсации"""
        current_color = self.title_canvas.itemcget(self.title_text, 'fill')
        if current_color == '#00ff9d':
            new_color = '#00d4ff'
        else:
            new_color = '#00ff9d'
        
        self.title_canvas.itemconfig(self.title_text, fill=new_color)
        self.root.after(1000, self.animate_title)
    
    def animate_visualization(self):
        """Анимация визуализации голоса"""
        if self.is_listening:
            # Анимируем волны когда слушаем
            for i, wave in enumerate(self.viz_waves):
                offset = math.sin(time.time() * 3 + i) * 10
                self.root.focus_get().tk.call('canvas', wave, 'coords', wave, 
                                            20, 60 + i*15 + offset, 330, 60 + i*15 + offset)
        self.root.after(50, self.animate_visualization)
    
    def create_command_sections(self):
        """Создает секции команд с улучшенным дизайном"""
        sections = [
            {
                "title": "🔮 АКТИВАЦИЯ",
                "commands": [
                    "'Декстер здорово' - активировать помощника",
                    "'Декстер привет' - приветствие и активация", 
                    "'Декстер хватит' - режим ожидания",
                    "'Выход' - завершить работу"
                ],
                "color": "#ff6b6b"
            },
            {
                "title": "🌐 БРАУЗЕР И ПОИСК",
                "commands": [
                    "'Открой браузер' - запустить Chrome",
                    "'Закрой браузер' - закрыть Chrome", 
                    "'Найди [запрос]' - поиск в Google",
                    "'Поиск [запрос]' - поиск в Google"
                ],
                "color": "#4ecdc4"
            },
            {
                "title": "🎵 МУЗЫКА",
                "commands": [
                    "'Включи музыку' - запустить Spotify",
                    "'Выключи музыку' - закрыть Spotify"
                ],
                "color": "#45b7d1"
            },
            {
                "title": "🎮 ИГРЫ",
                "commands": [
                    "'Открой/Закрой CS' - Counter-Strike 2",
                    "'Открой/Закрой Roblox' - Roblox",
                    "'Открой/Закрой Among Us' - Among Us",
                    "'Открой/Закрой Terraria' - Terraria"
                ],
                "color": "#96ceb4"
            },
            {
                "title": "💬 СОЦСЕТИ",
                "commands": [
                    "'Открой/Закрой Discord' - Discord",
                    "'Открой/Закрой Telegram' - Telegram", 
                    "'Открой/Закрой YouTube' - YouTube"
                ],
                "color": "#feca57"
            },
            {
                "title": "⚙️ СИСТЕМА", 
                "commands": [
                    "'Сверни все окна' - минимизировать окна",
                    "'Закрой все программы' - закрыть приложения",
                    "'Выключи компьютер' - завершение работы ПК",
                    "'Перезагрузи компьютер' - перезагрузка ПК"
                ],
                "color": "#ff9ff3"
            }
        ]
        
        for i, section in enumerate(sections):
            # Секция с закругленными углами
            section_frame = tk.Frame(self.scrollable_frame, bg='#1f4068', relief=tk.RAISED, bd=1)
            section_frame.pack(fill=tk.X, pady=8, padx=5)
            
            # Заголовок секции с цветным акцентом
            title_frame = tk.Frame(section_frame, bg=section['color'], height=30)
            title_frame.pack(fill=tk.X)
            title_frame.pack_propagate(False)
            
            title_label = tk.Label(
                title_frame, 
                text=section["title"], 
                bg=section['color'], 
                fg='white', 
                font=('Segoe UI', 11, 'bold'),
                anchor='w',
                padx=15
            )
            title_label.pack(fill=tk.X, side=tk.LEFT)
            
            # Команды секции
            commands_frame = tk.Frame(section_frame, bg='#2d2d4d')
            commands_frame.pack(fill=tk.X, padx=2, pady=2)
            
            for j, cmd in enumerate(section["commands"]):
                cmd_frame = tk.Frame(commands_frame, bg='#2d2d4d')
                cmd_frame.pack(fill=tk.X, pady=2, padx=5)
                
                # Нумерация команд
                num_label = tk.Label(
                    cmd_frame, 
                    text=f"{j+1}", 
                    bg=section['color'], 
                    fg='white',
                    font=('Arial', 8, 'bold'),
                    width=3,
                    height=1
                )
                num_label.pack(side=tk.LEFT, padx=(0, 10))
                
                cmd_label = tk.Label(
                    cmd_frame, 
                    text=cmd, 
                    bg='#2d2d4d', 
                    fg='#e6e6e6', 
                    font=('Segoe UI', 9),
                    wraplength=300,
                    justify=tk.LEFT,
                    anchor='w'
                )
                cmd_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
    
    def clear_log(self):
        """Очистка лога диалога"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.add_to_log("Система", "Лог диалога очищен")
    
    def copy_log(self):
        """Копирование лога в буфер обмена"""
        self.log_text.config(state=tk.NORMAL)
        text = self.log_text.get(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.add_to_log("Система", "Лог скопирован в буфер обмена")
    
    def manual_activate(self):
        """Ручная активация помощника"""
        self.is_active = True
        self.update_status("🟢 Активен - Готов к работе", True)
        self.speak("Ручная активация. Готов к работе!")
    
    def toggle_voice(self):
        """Включение/выключение голоса"""
        if self.tts_engine.getProperty('volume') > 0:
            self.tts_engine.setProperty('volume', 0)
            self.add_to_log("Система", "Звук отключен")
        else:
            self.tts_engine.setProperty('volume', 1.0)
            self.add_to_log("Система", "Звук включен")
    
    def show_settings(self):
        """Показать окно настроек"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Настройки Декстера")
        settings_window.geometry("400x300")
        settings_window.configure(bg='#1a1a2e')
        settings_window.resizable(False, False)
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Центрируем окно настроек
        settings_window.eval(f'tk::PlaceWindow {str(settings_window)} center')
        
        tk.Label(settings_window, text="⚙️ Настройки помощника", 
                bg='#1a1a2e', fg='#00ff9d', font=('Segoe UI', 16, 'bold')).pack(pady=20)
        
        # Настройки голоса
        voice_frame = tk.Frame(settings_window, bg='#1a1a2e')
        voice_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(voice_frame, text="Скорость речи:", bg='#1a1a2e', fg='white').pack(anchor=tk.W)
        speed_var = tk.IntVar(value=self.tts_engine.getProperty('rate'))
        speed_scale = tk.Scale(voice_frame, from_=100, to=300, variable=speed_var,
                              orient=tk.HORIZONTAL, bg='#1a1a2e', fg='white',
                              command=lambda v: self.tts_engine.setProperty('rate', int(v)))
        speed_scale.pack(fill=tk.X)
        
        # Кнопки управления
        btn_frame = tk.Frame(settings_window, bg='#1a1a2e')
        btn_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Button(btn_frame, text="Сохранить", bg='#4cc9f0', fg='white',
                 command=settings_window.destroy).pack(side=tk.RIGHT, padx=5)
        tk.Button(btn_frame, text="Сброс", bg='#ff6b6b', fg='white',
                 command=settings_window.destroy).pack(side=tk.RIGHT, padx=5)
    
    def safe_exit(self):
        """Безопасный выход из программы"""
        if self.show_exit_confirmation():
            self.speak("Завершаю работу. До свидания!")
            self.root.quit()
    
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
        
        # Анимация индикатора
        if is_active:
            color = '#06d6a0'
            text = "АКТИВЕН"
            self.status_indicator.itemconfig(self.indicator_text, text=text)
        else:
            color = '#ef476f' 
            text = "ОЖИДАНИЕ"
            self.status_indicator.itemconfig(self.indicator_text, text=text)
        
        self.status_indicator.itemconfig(self.indicator_circle, fill=color)
        
        # Пульсация индикатора
        if is_active:
            self.status_indicator.itemconfig(self.indicator_circle, outline='#ffd166')
        else:
            self.status_indicator.itemconfig(self.indicator_circle, outline='#1a1a2e')
            
        self.root.update()
    
    def add_to_log(self, speaker, text):
        """Добавление сообщения в лог с улучшенным форматированием"""
        self.log_text.config(state=tk.NORMAL)
        
        # Текущее время
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Определяем цвет и иконку в зависимости от говорящего
        if speaker == "Декстер":
            tag_color = "#00ff9d"
            icon = "🤖"
            prefix = f"[{timestamp}] {icon} Декстер: "
        elif speaker == "Система":
            tag_color = "#00d4ff" 
            icon = "⚙️"
            prefix = f"[{timestamp}] {icon} Система: "
        else:
            tag_color = "#72efdd"
            icon = "👤"
            prefix = f"[{timestamp}] {icon} Вы: "
        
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
        """Настройка распознавания речи"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Улучшенные настройки для лучшего распознавания
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.pause_threshold = 0.8
        self.recognizer.operation_timeout = None
        self.recognizer.phrase_threshold = 0.3
        self.recognizer.non_speaking_duration = 0.5
        
        print("Калибровка микрофона...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=2)
        print("Калибровка завершена!")
    
    def speak(self, text, wait=True):
        """Озвучивание текста с обновлением интерфейса"""
        self.add_to_log("Декстер", text)
        self.update_status(f"🎤 Декстер: {text}", self.is_active)
        
        try:
            self.tts_engine.say(text)
            if wait:
                self.tts_engine.runAndWait()
        except Exception as e:
            print(f"Ошибка озвучивания: {e}")
    
    # ... остальные методы (get_random_greeting, open_browser, process_command и т.д.) 
    # остаются без изменений из предыдущей версии ...

    def listen_command(self):
        """Прослушивание команд с улучшенной визуализацией"""
        self.is_listening = True
        self.update_status("🎤 Слушаю...", True)
        
        try:
            with self.microphone as source:
                print("Говорите...")
                audio = self.recognizer.listen(
                    source, 
                    timeout=5, 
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
            return None
        except sr.RequestError as e:
            print(f"Ошибка сервиса распознавания: {e}")
            return None
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            return None
        finally:
            self.is_listening = False

    def run(self):
        """Запуск помощника"""
        def listen_loop():
            while True:
                try:
                    command = self.listen_command()
                    if command:
                        self.process_command(command)
                except Exception as e:
                    print(f"Ошибка в основном цикле: {e}")
                    time.sleep(1)
        
        # Запускаем прослушивание в отдельном потоке
        listen_thread = Thread(target=listen_loop, daemon=True)
        listen_thread.start()
        
        # Запускаем GUI в основном потоке
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("\nЗавершение работы...")
        except Exception as e:
            print(f"Ошибка GUI: {e}")
        finally:
            self.tts_engine.stop()

# Запуск помощника
if __name__ == "__main__":
    try:
        assistant = VoiceAssistant()
        assistant.run()
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        input("Нажмите Enter для выхода...")