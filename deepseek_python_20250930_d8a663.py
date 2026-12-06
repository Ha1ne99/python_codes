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
        """Настройка улучшенного графического интерфейса с серо-красной цветовой схемой"""
        self.root = tk.Tk()
        self.root.title("🎙️ Голосовой помощник Декстер v2.0")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2b2b2b')  # Темно-серый фон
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
        
        # Настраиваем стили для серо-красной темы
        style.configure('Modern.TFrame', background='#2b2b2b')
        style.configure('Title.TLabel', background='#2b2b2b', foreground='#ff4444', 
                       font=('Segoe UI', 24, 'bold'))
        style.configure('Subtitle.TLabel', background='#2b2b2b', foreground='#ff6666', 
                       font=('Segoe UI', 12, 'bold'))
        style.configure('Status.TLabel', background='#3d3d3d', foreground='#ffffff', 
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
        title_frame = tk.Frame(header_frame, bg='#2b2b2b', height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        # Анимированный заголовок
        self.title_canvas = tk.Canvas(title_frame, bg='#2b2b2b', height=80, highlightthickness=0)
        self.title_canvas.pack(fill=tk.X, padx=20)
        
        # Текст заголовка с эффектом неона
        self.title_text = self.title_canvas.create_text(600, 40, text="🎙️ ДЕКСТЕР v2.0", 
                                                       fill='#ff4444', font=('Segoe UI', 28, 'bold'),
                                                       anchor=tk.CENTER)
        
        # Подзаголовок
        subtitle_label = ttk.Label(header_frame, text="Ваш интеллектуальный голосовой помощник", 
                                 style='Subtitle.TLabel')
        subtitle_label.pack(pady=(0, 10))
        
        # Большая панель статуса активности
        activity_frame = tk.Frame(header_frame, bg='#3d3d3d', height=60, relief=tk.RAISED, bd=2)
        activity_frame.pack(fill=tk.X, pady=(10, 0))
        activity_frame.pack_propagate(False)
        
        activity_content = tk.Frame(activity_frame, bg='#3d3d3d')
        activity_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Большой индикатор активности
        self.activity_label = tk.Label(
            activity_content,
            text="🔴 ОЖИДАНИЕ АКТИВАЦИИ",
            bg='#ff4444',  # Красный для ожидания
            fg='white',
            font=('Segoe UI', 16, 'bold'),
            width=30,
            height=2,
            relief=tk.RAISED,
            bd=3
        )
        self.activity_label.pack(expand=True)
        
        # Основное содержимое
        content_frame = ttk.Frame(main_container, style='Modern.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Левая панель - лог диалога
        left_panel = tk.Frame(content_frame, bg='#3d3d3d', relief=tk.RAISED, bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Заголовок лога с градиентом
        log_header = tk.Frame(left_panel, bg='#5d5d5d', height=50)
        log_header.pack(fill=tk.X)
        log_header.pack_propagate(False)
        
        log_title_canvas = tk.Canvas(log_header, bg='#5d5d5d', height=50, highlightthickness=0)
        log_title_canvas.pack(fill=tk.X)
        
        # Градиент для заголовка лога
        for i in range(50):
            color = f'#{int(93 + (20/50)*i):02x}{int(93 + (10/50)*i):02x}{int(93 + (10/50)*i):02x}'
            log_title_canvas.create_line(0, i, 1200, i, fill=color)
        
        log_title_canvas.create_text(300, 25, text="💬 ДИАЛОГ С ДЕКСТЕРОМ", 
                                   fill='#ffffff', font=('Segoe UI', 14, 'bold'))
        
        # Кнопки управления логом (большие и округлые)
        btn_frame = tk.Frame(log_header, bg='#5d5d5d')
        btn_frame.place(relx=0.85, rely=0.5, anchor=tk.CENTER)
        
        self.create_rounded_button(btn_frame, "🗑️", self.clear_log, "#ff6b6b", width=4, height=1).pack(side=tk.LEFT, padx=3)
        self.create_rounded_button(btn_frame, "📋", self.copy_log, "#ff4444", width=4, height=1).pack(side=tk.LEFT, padx=3)
        
        # Текстовое поле для лога с улучшенным стилем
        self.log_text = scrolledtext.ScrolledText(
            left_panel, 
            wrap=tk.WORD, 
            width=50, 
            height=25,
            bg='#4d4d4d',
            fg='#ffffff',
            insertbackground='#ff4444',
            font=('Consolas', 10),
            relief=tk.FLAT,
            padx=20,
            pady=20,
            selectbackground='#ff4444',
            cursor='xterm'
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.log_text.config(state=tk.DISABLED)
        
        # Правая панель - команды и визуализация
        right_panel = tk.Frame(content_frame, bg='#3d3d3d', relief=tk.RAISED, bd=2, width=350)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_panel.pack_propagate(False)
        
        # Визуализация голоса
        viz_frame = tk.Frame(right_panel, bg='#5d5d5d', height=150)
        viz_frame.pack(fill=tk.X, pady=(0, 10))
        viz_frame.pack_propagate(False)
        
        viz_canvas = tk.Canvas(viz_frame, bg='#5d5d5d', highlightthickness=0)
        viz_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        viz_canvas.create_text(175, 20, text="🎤 ВИЗУАЛИЗАЦИЯ ГОЛОСА", 
                             fill='#ffffff', font=('Segoe UI', 12, 'bold'))
        
        # Анимированные волны для визуализации
        self.viz_waves = []
        for i in range(5):
            wave = viz_canvas.create_line(20, 60 + i*15, 330, 60 + i*15, fill='#ff4444', width=2)
            self.viz_waves.append(wave)
        
        # Заголовок команд
        commands_header = tk.Frame(right_panel, bg='#5d5d5d', height=50)
        commands_header.pack(fill=tk.X)
        commands_header.pack_propagate(False)
        
        tk.Label(commands_header, text="🎯 ДОСТУПНЫЕ КОМАНДЫ", bg='#5d5d5d', fg='#ffffff', 
                font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, pady=15)
        
        # Контейнер для прокрутки команд с улучшенным стилем
        commands_container = tk.Frame(right_panel, bg='#4d4d4d')
        commands_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Создаем современный скроллинг
        canvas = tk.Canvas(commands_container, bg='#4d4d4d', highlightthickness=0)
        scrollbar = ttk.Scrollbar(commands_container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg='#4d4d4d')
        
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
        
        # Нижняя панель с БОЛЬШИМИ округлыми кнопками управления
        bottom_frame = tk.Frame(main_container, bg='#2b2b2b', height=80)
        bottom_frame.pack(fill=tk.X, pady=(20, 0))
        bottom_frame.pack_propagate(False)
        
        # Центральная панель кнопок
        button_container = tk.Frame(bottom_frame, bg='#2b2b2b')
        button_container.pack(expand=True, fill=tk.BOTH, padx=20, pady=10)
        
        # БОЛЬШИЕ округлые кнопки в серо-красной теме
        self.create_rounded_button(button_container, "🎤 АКТИВИРОВАТЬ", 
                                 self.manual_activate, "#ff4444", width=20, height=2, 
                                 font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, expand=True)
        
        self.create_rounded_button(button_container, "🔇 ВЫКЛ. ЗВУК", 
                                 self.toggle_voice, "#666666", width=20, height=2,
                                 font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, expand=True)
        
        self.create_rounded_button(button_container, "⚙️ НАСТРОЙКИ", 
                                 self.show_settings, "#888888", width=20, height=2,
                                 font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, expand=True)
        
        self.create_rounded_button(button_container, "🚪 ВЫХОД", 
                                 self.safe_exit, "#ff6b6b", width=20, height=2,
                                 font=('Segoe UI', 12, 'bold')).pack(side=tk.LEFT, padx=15, expand=True)
        
        # Статус бар внизу
        status_bar = tk.Frame(bottom_frame, bg='#3d3d3d', height=30)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(
            status_bar, 
            text="🔴 Ожидание активации...", 
            bg='#3d3d3d',
            fg='#ffffff',
            font=('Segoe UI', 10, 'bold'),
            anchor=tk.W,
            padx=15
        )
        self.status_label.pack(fill=tk.X, side=tk.LEFT)
        
        # Информация о системе
        sys_info = tk.Label(
            status_bar,
            text=f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} | Tkinter",
            bg='#3d3d3d',
            fg='#cccccc',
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
    
    def create_rounded_button(self, parent, text, command, bg_color, width=15, height=2, font=('Segoe UI', 10, 'bold')):
        """Создает округлую кнопку с заданными параметрами"""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg_color,
            fg='white',
            font=font,
            relief=tk.FLAT,
            bd=0,
            width=width,
            height=height,
            cursor='hand2'
        )
        
        # Создаем эффект округления через конфигурацию
        btn.configure(
            activebackground=self.darken_color(bg_color),
            activeforeground='white'
        )
        
        return btn
    
    def darken_color(self, color):
        """Затемняет цвет для эффекта наведения"""
        if color.startswith('#'):
            color = color[1:]
        r, g, b = int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)
        r = max(0, r - 30)
        g = max(0, g - 30)
        b = max(0, b - 30)
        return f'#{r:02x}{g:02x}{b:02x}'

    def create_animated_background(self):
        """Создает анимированный фон с частицами в серо-красной теме"""
        self.bg_canvas = tk.Canvas(self.root, bg='#2b2b2b', highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Создаем частицы для фона
        self.particles = []
        for _ in range(50):
            x = random.randint(0, 1200)
            y = random.randint(0, 800)
            size = random.randint(1, 3)
            color = random.choice(['#5d5d5d', '#6d6d6d', '#ff4444', '#ff6666'])
            particle = self.bg_canvas.create_oval(x, y, x+size, y+size, 
                                                fill=color, outline='')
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
        """Анимация заголовка с эффектом пульсации в красных тонах"""
        current_color = self.title_canvas.itemcget(self.title_text, 'fill')
        if current_color == '#ff4444':
            new_color = '#ff6666'
        else:
            new_color = '#ff4444'
        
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
        """Создает секции команд с серо-красным дизайном"""
        sections = [
            {
                "title": "🔮 АКТИВАЦИЯ",
                "commands": [
                    "'Декстер здорово' - активировать помощника",
                    "'Декстер привет' - приветствие и активация", 
                    "'Декстер хватит' - режим ожидания",
                    "'Выход' - завершить работу"
                ],
                "color": "#ff4444"
            },
            {
                "title": "🌐 БРАУЗЕР И ПОИСК",
                "commands": [
                    "'Открой браузер' - запустить Chrome",
                    "'Закрой браузер' - закрыть Chrome", 
                    "'Найди [запрос]' - поиск в Google",
                    "'Поиск [запрос]' - поиск в Google"
                ],
                "color": "#ff6666"
            },
            {
                "title": "🎵 МУЗЫКА",
                "commands": [
                    "'Включи музыку' - запустить Spotify",
                    "'Выключи музыку' - закрыть Spotify"
                ],
                "color": "#ff8888"
            },
            {
                "title": "🎮 ИГРЫ",
                "commands": [
                    "'Открой/Закрой CS' - Counter-Strike 2",
                    "'Открой/Закрой Roblox' - Roblox",
                    "'Открой/Закрой Among Us' - Among Us",
                    "'Открой/Закрой Terraria' - Terraria"
                ],
                "color": "#cc4444"
            },
            {
                "title": "💬 СОЦСЕТИ",
                "commands": [
                    "'Открой/Закрой Discord' - Discord",
                    "'Открой/Закрой Telegram' - Telegram", 
                    "'Открой/Закрой YouTube' - YouTube"
                ],
                "color": "#aa4444"
            },
            {
                "title": "⚙️ СИСТЕМА", 
                "commands": [
                    "'Сверни все окна' - минимизировать окна",
                    "'Закрой все программы' - закрыть приложения",
                    "'Выключи компьютер' - завершение работы ПК",
                    "'Перезагрузи компьютер' - перезагрузка ПК"
                ],
                "color": "#884444"
            }
        ]
        
        for i, section in enumerate(sections):
            # Секция с закругленными углами
            section_frame = tk.Frame(self.scrollable_frame, bg='#4d4d4d', relief=tk.RAISED, bd=1)
            section_frame.pack(fill=tk.X, pady=8, padx=5)
            
            # Заголовок секции с цветным акцентом
            title_frame = tk.Frame(section_frame, bg=section['color'], height=35)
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
            commands_frame = tk.Frame(section_frame, bg='#5d5d5d')
            commands_frame.pack(fill=tk.X, padx=2, pady=2)
            
            for j, cmd in enumerate(section["commands"]):
                cmd_frame = tk.Frame(commands_frame, bg='#5d5d5d')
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
                    bg='#5d5d5d', 
                    fg='#ffffff', 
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
        self.update_activity_status("🟢 АКТИВЕН - ГОТОВ К РАБОТЕ", True)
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
        settings_window.configure(bg='#3d3d3d')
        settings_window.resizable(False, False)
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Центрируем окно настроек
        settings_window.eval(f'tk::PlaceWindow {str(settings_window)} center')
        
        tk.Label(settings_window, text="⚙️ Настройки помощника", 
                bg='#3d3d3d', fg='#ff4444', font=('Segoe UI', 16, 'bold')).pack(pady=20)
        
        # Настройки голоса
        voice_frame = tk.Frame(settings_window, bg='#3d3d3d')
        voice_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(voice_frame, text="Скорость речи:", bg='#3d3d3d', fg='white').pack(anchor=tk.W)
        speed_var = tk.IntVar(value=self.tts_engine.getProperty('rate'))
        speed_scale = tk.Scale(voice_frame, from_=100, to=300, variable=speed_var,
                              orient=tk.HORIZONTAL, bg='#3d3d3d', fg='white',
                              command=lambda v: self.tts_engine.setProperty('rate', int(v)))
        speed_scale.pack(fill=tk.X)
        
        # Кнопки управления
        btn_frame = tk.Frame(settings_window, bg='#3d3d3d')
        btn_frame.pack(fill=tk.X, padx=20, pady=20)
        
        self.create_rounded_button(btn_frame, "Сохранить", settings_window.destroy, "#ff4444", width=15).pack(side=tk.RIGHT, padx=5)
        self.create_rounded_button(btn_frame, "Сброс", settings_window.destroy, "#666666", width=15).pack(side=tk.RIGHT, padx=5)
    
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
    
    def update_activity_status(self, message, is_active=False):
        """Обновление БОЛЬШОГО статуса активности"""
        if is_active:
            # Зеленый для активного состояния
            bg_color = '#00ff00'
            text_color = '#000000'
            self.activity_label.config(
                text=message,
                bg=bg_color,
                fg=text_color
            )
        else:
            # Красный для неактивного состояния
            bg_color = '#ff4444'
            text_color = '#ffffff'
            self.activity_label.config(
                text=message,
                bg=bg_color,
                fg=text_color
            )
        
        self.status_label.config(text=message)
        self.root.update()
    
    def add_to_log(self, speaker, text):
        """Добавление сообщения в лог с улучшенным форматированием"""
        self.log_text.config(state=tk.NORMAL)
        
        # Текущее время
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Определяем цвет и иконку в зависимости от говорящего
        if speaker == "Декстер":
            tag_color = "#ff4444"  # Красный для Декстера
            icon = "🤖"
            prefix = f"[{timestamp}] {icon} Декстер: "
        elif speaker == "Система":
            tag_color = "#ff6666"  # Светло-красный для системы
            icon = "⚙️"
            prefix = f"[{timestamp}] {icon} Система: "
        else:
            tag_color = "#ffffff"  # Белый для пользователя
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
        self.update_activity_status("🟢 ДЕКСТЕР ГОВОРИТ", True)
        
        try:
            self.tts_engine.say(text)
            if wait:
                self.tts_engine.runAndWait()
        except Exception as e:
            print(f"Ошибка озвучивания: {e}")
        
        # Возвращаем статус после озвучки
        if self.is_active:
            self.update_activity_status("🟢 АКТИВЕН - ГОТОВ К РАБОТЕ", True)
        else:
            self.update_activity_status("🔴 ОЖИДАНИЕ АКТИВАЦИИ", False)

    def listen_command(self):
        """Прослушивание команд с улучшенной визуализацией"""
        self.is_listening = True
        self.update_activity_status("🎤 СЛУШАЮ...", True)
        
        try:
            with self.microphone as source:
                print("Говорите...")
                audio = self.recognizer.listen(
                    source, 
                    timeout=5, 
                    phrase_time_limit=10
                )
            
            self.update_activity_status("🔍 РАСПОЗНАЮ РЕЧЬ...", True)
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
            if self.is_active:
                self.update_activity_status("🟢 АКТИВЕН - ГОТОВ К РАБОТЕ", True)
            else:
                self.update_activity_status("🔴 ОЖИДАНИЕ АКТИВАЦИИ", False)

    # ... остальные методы (get_random_greeting, open_browser, process_command и т.д.) 
    # остаются без изменений из предыдущей версии ...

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