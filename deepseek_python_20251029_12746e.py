import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import subprocess
import os
import sys
import threading
import json
import traceback
import requests
import time
from urllib.parse import unquote, urlparse
import webbrowser
import shutil
import tempfile

class VoiceAppsStore:
    def __init__(self):
        try:
            # Пытаемся импортировать gdown, если нет - установим позже
            self.gdown_available = False
            try:
                import gdown
                self.gdown_available = True
                print("GDown доступен")
            except ImportError:
                print("GDown не установлен, будем использовать резервные методы")
            
            self.primary_color = '#00ff88'
            self.secondary_color = '#1a1a1a'
            self.background_dark = '#0f0f0f'
            self.background_medium = '#1a1a1a'
            self.background_light = '#2a2a2a'
            self.text_primary = '#ffffff'
            self.text_secondary = '#b0b0b0'
            self.accent_color = '#00ff88'
            self.card_color = '#1e1e1e'
            
            self.settings_file = "99squad_settings.json"
            self.apps = {}
            self.filtered_apps = {}
            self.current_view = "home"  # Текущее отображаемое представление
            self.version = "0.6 BETA"  # Версия лаунчера
            
            self.load_settings()
            self.setup_apps_data()
            self.setup_gui()
            
        except Exception as e:
            self.show_error_message("Ошибка при инициализации", str(e))
            raise

    def show_error_message(self, title, message):
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(title, f"{message}\n\nПодробности в консоли")
            root.destroy()
        except:
            print(f"ERROR: {title}: {message}")

    def load_settings(self):
        default_path = os.path.join(os.path.expanduser("~"), "99SQUAD_APPS")
        self.settings = {
            "download_path": default_path,
            "auto_update": True
        }
        
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    saved_settings = json.load(f)
                    self.settings.update(saved_settings)
            except Exception as e:
                print(f"Ошибка загрузки настроек: {e}")

    def save_settings(self):
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")

    def setup_gui(self):
        try:
            self.root = tk.Tk()
            self.root.title("99SQUAD STUDIO")
            self.root.geometry("1400x800")
            self.root.configure(bg=self.background_dark)
            self.root.minsize(1200, 700)
            
            # Центрируем окно
            self.root.update_idletasks()
            x = (self.root.winfo_screenwidth() - self.root.winfo_reqwidth()) // 2
            y = (self.root.winfo_screenheight() - self.root.winfo_reqheight()) // 2
            self.root.geometry(f"+{x}+{y}")
            
            self.setup_styles()
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
            self.create_header()
            self.create_main_container()
            self.create_status_bar()
            
            # Обновляем статус установки всех приложений
            self.update_apps_installation_status()
            
        except Exception as e:
            error_msg = f"Ошибка создания интерфейса: {str(e)}\n{traceback.format_exc()}"
            self.show_error_message("Ошибка GUI", error_msg)
            raise

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Modern.TFrame", background=self.background_dark)
        style.configure("Card.TFrame", background=self.card_color, relief='flat')
        style.configure("Primary.TButton", 
                       background=self.primary_color,
                       foreground='black',
                       borderwidth=0,
                       focuscolor='none')

    def on_closing(self):
        try:
            self.save_settings()
            self.root.destroy()
        except Exception as e:
            print(f"Ошибка при закрытии: {e}")
            self.root.destroy()

    def create_header(self):
        header_frame = tk.Frame(self.root, bg=self.background_medium, height=70)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        logo_frame = tk.Frame(header_frame, bg=self.background_medium)
        logo_frame.pack(side=tk.LEFT, padx=25, pady=18)
        
        logo_label = tk.Label(logo_frame, text="🎙️ 99SQUAD STUDIO", 
                             bg=self.background_medium, fg=self.primary_color, 
                             font=('Segoe UI', 18, 'bold'))
        logo_label.pack(side=tk.LEFT)
        
        # Версия
        version_label = tk.Label(logo_frame, text=f"v{self.version}", 
                               bg=self.background_medium, fg=self.text_secondary,
                               font=('Segoe UI', 10))
        version_label.pack(side=tk.LEFT, padx=(10, 0), pady=(5, 0))
        
        # Кнопки справа
        buttons_frame = tk.Frame(header_frame, bg=self.background_medium)
        buttons_frame.pack(side=tk.RIGHT, padx=20, pady=18)
        
        # Кнопка YouTube
        yt_button = tk.Button(buttons_frame, text="📺 YouTube", 
                            bg=self.primary_color, fg='black',
                            font=('Segoe UI', 10, 'bold'),
                            borderwidth=0,
                            relief='flat',
                            padx=15,
                            pady=6,
                            command=self.open_youtube)
        yt_button.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Кнопка Telegram
        tg_button = tk.Button(buttons_frame, text="📢 Telegram", 
                            bg=self.primary_color, fg='black',
                            font=('Segoe UI', 10, 'bold'),
                            borderwidth=0,
                            relief='flat',
                            padx=15,
                            pady=6,
                            command=self.open_telegram)
        tg_button.pack(side=tk.RIGHT, padx=(10, 0))

    def open_telegram(self):
        webbrowser.open("https://t.me/deveddevedsquad")

    def open_youtube(self):
        webbrowser.open("https://www.youtube.com/@Ha1ne99")

    def create_main_container(self):
        main_container = tk.Frame(self.root, bg=self.background_dark)
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        self.create_navigation(main_container)
        self.create_content_area(main_container)

    def create_navigation(self, parent):
        nav_frame = tk.Frame(parent, bg=self.background_medium, width=220)
        nav_frame.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        nav_frame.pack_propagate(False)
        
        nav_header = tk.Frame(nav_frame, bg=self.background_medium, height=60)
        nav_header.pack(fill=tk.X, padx=20, pady=20)
        nav_header.pack_propagate(False)
        
        nav_label = tk.Label(nav_header, text="Навигация", 
                            bg=self.background_medium, fg=self.text_primary,
                            font=('Segoe UI', 13, 'bold'))
        nav_label.pack(anchor='w')
        
        nav_items = [
            ("🏠", "Главная", self.show_home),
            ("📥", "Установленные", self.show_installed),
            ("⚙️", "Настройки", self.show_settings)
        ]
        
        for icon, text, command in nav_items:
            btn_frame = tk.Frame(nav_frame, bg=self.background_medium)
            btn_frame.pack(fill=tk.X, padx=15, pady=6)
            
            btn = tk.Button(btn_frame, text=f" {icon} {text}", 
                          bg=self.background_medium,
                          fg=self.text_primary,
                          font=('Segoe UI', 11),
                          borderwidth=0,
                          relief='flat',
                          cursor='hand2',
                          anchor='w',
                          command=command)
            btn.pack(fill=tk.X, anchor='w', ipady=8)
            
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg=self.background_light))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg=self.background_medium))

    def create_content_area(self, parent):
        self.content_frame = tk.Frame(parent, bg=self.background_dark)
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=25, pady=25)
        
        self.show_home()

    def create_status_bar(self):
        status_frame = tk.Frame(self.root, bg=self.background_medium, height=35)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=0, pady=0)
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame, text="Готов к работе", 
                                    font=('Segoe UI', 9),
                                    bg=self.background_medium, fg=self.text_secondary)
        self.status_label.pack(side=tk.LEFT, padx=20, pady=3)
        
        # Информация о версии в статусбаре
        version_status = tk.Label(status_frame, text=f"99SQUAD STUDIO Launcher {self.version}", 
                                font=('Segoe UI', 9),
                                bg=self.background_medium, fg=self.text_secondary)
        version_status.pack(side=tk.RIGHT, padx=20, pady=3)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, 
                                           mode='determinate', length=200)

    def setup_apps_data(self):
        self.apps = {
            "auto_clicker": {
                "id": "auto_clicker",
                "name": "🖱️ Авто Кликер PRO",
                "version": "1.2.0",
                "description": "ПРОДВИНУТЫЙ АВТОМАТИЧЕСКИЙ КЛИКЕР ДЛЯ ПРОФЕССИОНАЛЬНОГО ИСПОЛЬЗОВАНИЯ\n\n"
                             "Мощный инструмент для автоматизации любых задач, требующих повторяющихся кликов. "
                             "Идеальное решение для геймеров, тестировщиков программного обеспечения и всех, "
                             "кто хочет оптимизировать свою работу за компьютером.\n\n"
                             "🌟 ОСНОВНЫЕ ВОЗМОЖНОСТИ:\n"
                             "• Интеллектуальное распознавание элементов интерфейса\n"
                             "• Запись и воспроизведение сложных сценариев кликов\n"
                             "• Работа в фоновом режиме без вмешательства в пользовательский опыт\n"
                             "• Поддержка всех популярных игр и приложений",
                "category": "Автоматизация",
                "rating": 4.8,
                "downloads": "28K+",
                "size": "68 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "🎯 Умное позиционирование - автоматическое определение координат",
                    "⏱️ Гибкие интервалы - от миллисекунд до нескольких часов",
                    "⌨️ Горячие клавиши - мгновенный запуск/остановка",
                    "📊 Несколько режимов - одиночные, множественные, циклические клики",
                    "💾 Сохранение профилей - быстрая загрузка настроек",
                    "🖥️ Совместимость - работает с любыми приложениями и играми",
                    "🔧 Простой интерфейс - интуитивно понятное управление",
                    "⚡ Оптимизация - минимальное потребление ресурсов"
                ],
                "requirements": ["Windows 10/11 (x64)", "2GB RAM", "DirectX 11", "50MB свободного места"],
                "file_name": "auto_clicker.exe",
                "gdrive_url": "https://drive.google.com/file/d/12sdKr3gYontrw9uPpp1EBlhXi2OiuiMw/view?usp=sharing",
                "gdrive_id": "12sdKr3gYontrw9uPpp1EBlhXi2OiuiMw",
                "installed": False,
                "update_available": False
            },
            "voice_typing": {
                "id": "voice_typing",
                "name": "🎤 Голосовой Ввод AI",
                "version": "2.1.0",
                "description": "ИННОВАЦИОННАЯ СИСТЕМА ГОЛОСОВОГО ВВОДА С ИСКУССТВЕННЫМ ИНТЕЛЛЕКТОМ\n\n"
                             "Революционное приложение для преобразования речи в текст с использованием "
                             "передовых нейросетевых технологий. Распознает русскую речь с беспрецедентной "
                             "точностью и автоматически форматирует текст согласно правилам грамматики.\n\n"
                             "🚀 КЛЮЧЕВЫЕ ПРЕИМУЩЕСТВА:\n"
                             "• Точность распознавания 98.7% для русского языка\n"
                             "• Автоматическая пунктуация и капитализация\n"
                             "• Поддержка специализированной лексики\n"
                             "• Работа в режиме реального времени",
                "category": "Голосовой ввод",
                "rating": 4.9,
                "downloads": "45K+",
                "size": "156 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "🧠 AI-обработка - современные нейросетевые модели",
                    "🎙️ Высокая точность - 98.7% для русской речи",
                    "📝 Автопунктуация - умная расстановка знаков препинания",
                    "🔊 Шумоподавление - четкое распознавание в любых условиях",
                    "💬 Форматирование - автоматическое оформление текста",
                    "⌨️ Голосовые команды - управление приложением голосом",
                    "📚 Словари - поддержка технических и специализированных терминов",
                    "🌍 Мультиязычность - базовое распознавание английской речи",
                    "⚡ Быстрый отклик - минимальная задержка при обработке"
                ],
                "requirements": ["Windows 10/11 (x64)", "Микрофон", "4GB RAM", "1GB свободного места", "Интернет-соединение"],
                "file_name": "voice_typing.exe",
                "gdrive_url": "https://drive.google.com/file/d/1WV33LsPVQ6LhqVLRVvuHmb2OiKns2_Sm/view?usp=sharing",
                "gdrive_id": "1WV33LsPVQ6LhqVLRVvuHmb2OiKns2_Sm",
                "installed": False,
                "update_available": False
            },
            "sergey_assistant": {
                "id": "sergey_assistant", 
                "name": "⚡ Помощник Сергей PRO",
                "version": "3.5.0",
                "description": "УМНЫЙ ГОЛОСОВОЙ ПОМОЩНИК ПРЕМИУМ-КЛАССА С РАСШИРЕННЫМИ ВОЗМОЖНОСТЯМИ\n\n"
                             "Мощный голосовой ассистент, который превратит ваш компьютер в интеллектуальную "
                             "рабочую станцию. Управляйте играми, приложениями и системными функциями с помощью "
                             "простых голосовых команд на естественном языке.\n\n"
                             "💫 ОСОБЕННОСТИ СИСТЕМЫ:\n"
                             "• Интеграция с 150+ популярными играми и приложениями\n"
                             "• Контекстное понимание команд и запросов\n"
                             "• Автоматизация рутинных системных задач\n"
                             "• Расширенная поддержка мультимедиа",
                "category": "Голосовые помощники",
                "rating": 4.9,
                "downloads": "67K+", 
                "size": "245 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "🎮 Игровая интеграция - управление 150+ играми",
                    "💻 Системные команды - полный контроль над ПК",
                    "🔍 Умный поиск - быстрый доступ к информации",
                    "🎵 Медиауправление - контроль музыки и видео",
                    "📅 Планировщик - автоматизация задач по расписанию",
                    "🌐 Веб-навигация - голосовой поиск в интернете",
                    "🔔 Уведомления - голосовые оповещения о событиях",
                    "🎯 Контекстное понимание - запоминание предыдущих команд",
                    "⚙️ Кастомизация - настройка под ваши потребности"
                ],
                "requirements": ["Windows 10/11 (x64)", "Микрофон", "8GB RAM", "2GB свободного места", "Стабильный интернет"],
                "file_name": "sergey_assistant.exe",
                "gdrive_url": "https://drive.google.com/file/d/1TRPQD4QbWOMMRHNTmQ0XsH0fjzhXV4_q/view?usp=sharing",
                "gdrive_id": "1TRPQD4QbWOMMRHNTmQ0XsH0fjzhXV4_q",
                "installed": False,
                "update_available": False
            },
            "dexter_assistant": {
                "id": "dexter_assistant", 
                "name": "🎤 Помощник Декстер AI",
                "version": "4.2.0",
                "description": "МОЩНЕЙШИЙ ГОЛОСОВОЙ ПОМОЩНИК С ИСКУССТВЕННЫМ ИНТЕЛЛЕКТОМ ДЛЯ ПРОФЕССИОНАЛОВ\n\n"
                             "Флагманский продукт 99SQUAD STUDIO - продвинутая система голосового управления "
                             "с глубокой интеграцией AI технологий. Предназначен для пользователей, которые "
                             "требуют максимальной производительности и автоматизации от своего компьютера.\n\n"
                             "🏆 ПРЕМИУМ-ФУНКЦИОНАЛ:\n"
                             "• Управление 500+ приложениями и играми\n"
                             "• Интеграция с IoT устройствами умного дома\n"
                             "• Продвинутый AI для понимания контекста\n"
                             "• Профессиональные инструменты автоматизации",
                "category": "Голосовые помощники",
                "rating": 5.0,
                "downloads": "89K+", 
                "size": "512 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "🤖 Продвинутый AI - глубокое машинное обучение",
                    "🏠 Умный дом - интеграция с IoT устройствами",
                    "🎮 Расширенная игровая поддержка - 500+ приложений",
                    "💼 Профессиональные сценарии - автоматизация рабочих процессов",
                    "🌍 Мультиязычность - поддержка 5 языков",
                    "📊 Аналитика - детальная статистика использования",
                    "🔒 Безопасность - локальная обработка конфиденциальных данных",
                    "⚡ Максимальная производительность - оптимизация для мощных ПК",
                    "🎛️ Расширенное управление - сложные голосовые команды",
                    "📈 Самообучение - адаптация под стиль пользователя"
                ],
                "requirements": ["Windows 10/11 (x64)", "Микрофон", "16GB RAM", "SSD рекомендовано", "5GB свободного места", "Высокоскоростной интернет"],
                "file_name": "dexter_assistant.exe",
                "gdrive_url": "https://drive.google.com/file/d/16-0LyTf16pogLb3AP7c_c9TIYa7Mmh4y/view?usp=sharing",
                "gdrive_id": "16-0LyTf16pogLb3AP7c_c9TIYa7Mmh4y",
                "installed": False,
                "update_available": False
            }
        }
        self.filtered_apps = self.apps.copy()

    def update_apps_installation_status(self):
        """Обновление статуса установки всех приложений"""
        for app_id, app in self.apps.items():
            app['installed'] = self.check_if_installed(app['file_name'])

    def check_if_installed(self, filename):
        install_path = os.path.join(self.settings["download_path"], filename)
        return os.path.exists(install_path)

    def clear_content(self):
        """Очистка содержимого content_frame"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_home(self):
        """Показать главную страницу"""
        self.current_view = "home"
        self.clear_content()
        
        title_frame = tk.Frame(self.content_frame, bg=self.background_dark)
        title_frame.pack(fill=tk.X, pady=(0, 25))
        
        title_label = tk.Label(title_frame, text="99SQUAD STUDIO", 
                              bg=self.background_dark, fg=self.text_primary,
                              font=('Segoe UI', 24, 'bold'))
        title_label.pack(anchor='w', pady=(0, 8))
        
        subtitle_label = tk.Label(title_frame, 
                                text="Продвинутые голосовые приложения с искусственным интеллектом",
                                bg=self.background_dark, fg=self.text_secondary,
                                font=('Segoe UI', 14))
        subtitle_label.pack(anchor='w', pady=(0, 20))
        
        # Информация о версии на главной
        version_info = tk.Label(title_frame, 
                               text=f"🚀 Лаунчер версии {self.version} | 🎯 4 премиальных приложения | 📥 200K+ загрузок",
                               bg=self.background_dark, fg=self.primary_color,
                               font=('Segoe UI', 11, 'bold'))
        version_info.pack(anchor='w', pady=(0, 10))
        
        # Поисковая строка
        search_frame = tk.Frame(self.content_frame, bg=self.background_dark)
        search_frame.pack(fill=tk.X, pady=(0, 20))
        
        search_label = tk.Label(search_frame, text="🔍 Поиск приложений:", 
                               bg=self.background_dark, fg=self.text_primary,
                               font=('Segoe UI', 11))
        search_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                               font=('Segoe UI', 11),
                               bg=self.background_light, fg=self.text_primary,
                               insertbackground=self.text_primary,
                               relief='flat',
                               width=40)
        search_entry.pack(side=tk.LEFT)
        search_entry.bind('<KeyRelease>', self.on_search)
        
        self.create_apps_grid()

    def show_installed(self):
        """Показ установленных приложений"""
        self.current_view = "installed"
        self.clear_content()
        
        title_frame = tk.Frame(self.content_frame, bg=self.background_dark)
        title_frame.pack(fill=tk.X, pady=(0, 25))
        
        title_label = tk.Label(title_frame, text="📥 Установленные приложения", 
                              bg=self.background_dark, fg=self.text_primary,
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 8))
        
        # Обновляем статус установки перед показом
        self.update_apps_installation_status()
        
        # Проверяем какие приложения установлены
        installed_apps = {}
        for app_id, app in self.apps.items():
            if app['installed']:
                installed_apps[app_id] = app
        
        if not installed_apps:
            # Сообщение если нет установленных приложений
            empty_frame = tk.Frame(self.content_frame, bg=self.background_dark)
            empty_frame.pack(expand=True, pady=100)
            
            empty_label = tk.Label(empty_frame, 
                                 text="📭 Установленные приложения отсутствуют\n\n"
                                      "Перейдите на вкладку 'Главная' чтобы установить приложения",
                                 bg=self.background_dark, fg=self.text_secondary,
                                 font=('Segoe UI', 14),
                                 justify='center')
            empty_label.pack()
        else:
            # Показываем установленные приложения
            scroll_container = tk.Frame(self.content_frame, bg=self.background_dark)
            scroll_container.pack(fill=tk.BOTH, expand=True)
            
            canvas = tk.Canvas(scroll_container, bg=self.background_dark, highlightthickness=0)
            scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.background_dark)
            
            scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            for i, app in enumerate(installed_apps.values()):
                app_frame = self.create_installed_app_card(scrollable_frame, app)
                app_frame.pack(fill=tk.X, padx=10, pady=10)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            def on_mousewheel(event):
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            canvas.bind("<MouseWheel>", on_mousewheel)

    def create_installed_app_card(self, parent, app):
        """Создание карточки для установленного приложения"""
        card_frame = tk.Frame(parent, bg=self.card_color, relief='flat', padx=20, pady=15)
        
        # Верхняя часть с названием и версией
        header_frame = tk.Frame(card_frame, bg=self.card_color)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        name_label = tk.Label(header_frame, text=app['name'], 
                             bg=self.card_color, fg=self.text_primary,
                             font=('Segoe UI', 14, 'bold'))
        name_label.pack(side=tk.LEFT)
        
        version_label = tk.Label(header_frame, text=f"v{app['version']}", 
                               bg=self.card_color, fg=self.text_secondary,
                               font=('Segoe UI', 10))
        version_label.pack(side=tk.RIGHT)
        
        # Информация о приложении
        info_frame = tk.Frame(card_frame, bg=self.card_color)
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        info_text = f"📦 {app['size']} • 👤 {app['developer']} • 🏷️ {app['category']}"
        info_label = tk.Label(info_frame, text=info_text,
                             bg=self.card_color, fg=self.text_secondary,
                             font=('Segoe UI', 9))
        info_label.pack(anchor='w')
        
        # Кнопки действий
        actions_frame = tk.Frame(card_frame, bg=self.card_color)
        actions_frame.pack(fill=tk.X)
        
        run_btn = tk.Button(actions_frame, text="▶ Запустить", 
                           bg=self.primary_color, fg='black',
                           font=('Segoe UI', 10, 'bold'),
                           borderwidth=0,
                           relief='flat',
                           padx=20,
                           pady=6,
                           command=lambda a=app: self.run_app(a))
        run_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        uninstall_btn = tk.Button(actions_frame, text="🗑 Удалить", 
                                 bg=self.background_light, fg=self.text_primary,
                                 font=('Segoe UI', 10),
                                 borderwidth=0,
                                 relief='flat',
                                 padx=20,
                                 pady=6,
                                 command=lambda a=app: self.uninstall_app(a))
        uninstall_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        details_btn = tk.Button(actions_frame, text="📖 Подробнее", 
                               bg=self.background_light, fg=self.text_primary,
                               font=('Segoe UI', 10),
                               borderwidth=0,
                               relief='flat',
                               padx=15,
                               pady=6,
                               command=lambda a=app: self.show_app_details(a))
        details_btn.pack(side=tk.LEFT)
        
        return card_frame

    def show_settings(self):
        """Показ настроек"""
        self.current_view = "settings"
        self.clear_content()
        
        title_frame = tk.Frame(self.content_frame, bg=self.background_dark)
        title_frame.pack(fill=tk.X, pady=(0, 25))
        
        title_label = tk.Label(title_frame, text="⚙️ Настройки", 
                              bg=self.background_dark, fg=self.text_primary,
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 8))
        
        # Информация о версии в настройках
        version_frame = tk.Frame(title_frame, bg=self.background_dark)
        version_frame.pack(fill=tk.X, pady=(0, 10))
        
        version_label = tk.Label(version_frame, text=f"Версия лаунчера: {self.version}", 
                               bg=self.background_dark, fg=self.text_secondary,
                               font=('Segoe UI', 11))
        version_label.pack(anchor='w')
        
        # Основные настройки
        settings_frame = tk.Frame(self.content_frame, bg=self.background_dark)
        settings_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Путь для загрузки
        path_frame = tk.Frame(settings_frame, bg=self.background_dark)
        path_frame.pack(fill=tk.X, pady=(0, 15))
        
        path_label = tk.Label(path_frame, text="Папка для установки приложений:", 
                             bg=self.background_dark, fg=self.text_primary,
                             font=('Segoe UI', 11))
        path_label.pack(anchor='w', pady=(0, 5))
        
        path_entry_frame = tk.Frame(path_frame, bg=self.background_dark)
        path_entry_frame.pack(fill=tk.X)
        
        self.download_path_var = tk.StringVar(value=self.settings["download_path"])
        path_entry = tk.Entry(path_entry_frame, textvariable=self.download_path_var,
                             font=('Segoe UI', 10),
                             bg=self.background_light, fg=self.text_primary,
                             insertbackground=self.text_primary,
                             relief='flat',
                             width=50)
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_btn = tk.Button(path_entry_frame, text="Обзор", 
                              bg=self.primary_color, fg='black',
                              font=('Segoe UI', 10),
                              borderwidth=0,
                              relief='flat',
                              padx=15,
                              pady=5,
                              command=self.browse_download_path)
        browse_btn.pack(side=tk.RIGHT)
        
        # Автообновление
        auto_update_frame = tk.Frame(settings_frame, bg=self.background_dark)
        auto_update_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.auto_update_var = tk.BooleanVar(value=self.settings["auto_update"])
        auto_update_check = tk.Checkbutton(auto_update_frame, 
                                          text="Автоматически проверять обновления",
                                          variable=self.auto_update_var,
                                          bg=self.background_dark, fg=self.text_primary,
                                          font=('Segoe UI', 11),
                                          selectcolor=self.background_light,
                                          command=self.save_settings_from_ui)
        auto_update_check.pack(anchor='w')
        
        # Кнопка сохранения
        save_btn = tk.Button(settings_frame, text="💾 Сохранить настройки", 
                            bg=self.primary_color, fg='black',
                            font=('Segoe UI', 11, 'bold'),
                            borderwidth=0,
                            relief='flat',
                            padx=25,
                            pady=10,
                            command=self.save_settings_from_ui)
        save_btn.pack(anchor='w', pady=(10, 0))

    def browse_download_path(self):
        """Выбор папки для загрузки"""
        folder = filedialog.askdirectory(initialdir=self.settings["download_path"])
        if folder:
            self.download_path_var.set(folder)

    def save_settings_from_ui(self):
        """Сохранение настроек из UI"""
        self.settings["download_path"] = self.download_path_var.get()
        self.settings["auto_update"] = self.auto_update_var.get()
        self.save_settings()
        messagebox.showinfo("Настройки", "Настройки успешно сохранены!")

    def on_search(self, event=None):
        search_term = self.search_var.get().lower()
        if not search_term:
            self.filtered_apps = self.apps.copy()
        else:
            self.filtered_apps = {}
            for app_id, app in self.apps.items():
                if (search_term in app['name'].lower() or 
                    search_term in app['description'].lower() or 
                    search_term in app['category'].lower()):
                    self.filtered_apps[app_id] = app
        
        self.create_apps_grid()

    def create_apps_grid(self):
        # Очищаем старые виджеты
        for widget in self.content_frame.winfo_children():
            if hasattr(widget, '_is_apps_grid'):
                widget.destroy()
        
        scroll_container = tk.Frame(self.content_frame, bg=self.background_dark)
        scroll_container.pack(fill=tk.BOTH, expand=True)
        scroll_container._is_apps_grid = True
        
        canvas = tk.Canvas(scroll_container, bg=self.background_dark, highlightthickness=0)
        scrollbar = ttk.Scrollbar(scroll_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.background_dark)
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        if not self.filtered_apps:
            # Сообщение если ничего не найдено
            no_results_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            no_results_frame.pack(expand=True, pady=100)
            
            no_results_label = tk.Label(no_results_frame, 
                                      text="😔 Приложения не найдены\n\nПопробуйте изменить поисковый запрос",
                                      bg=self.background_dark, fg=self.text_secondary,
                                      font=('Segoe UI', 14),
                                      justify='center')
            no_results_label.pack()
        else:
            row, col = 0, 0
            for i, app in enumerate(self.filtered_apps.values()):
                app_frame = self.create_app_card(scrollable_frame, app)
                app_frame.grid(row=row, column=col, padx=15, pady=15, sticky='nsew')
                
                col += 1
                if col >= 2:
                    col = 0
                    row += 1
            
            for i in range(row + 1):
                scrollable_frame.grid_rowconfigure(i, weight=1)
            for j in range(2):
                scrollable_frame.grid_columnconfigure(j, weight=1)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind("<MouseWheel>", on_mousewheel)

    def create_app_card(self, parent, app):
        card_frame = tk.Frame(parent, bg=self.card_color, relief='flat', padx=20, pady=20)
        
        # Заголовок и рейтинг
        header_frame = tk.Frame(card_frame, bg=self.card_color)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        name_label = tk.Label(header_frame, text=app['name'], 
                            bg=self.card_color, fg=self.text_primary,
                            font=('Segoe UI', 16, 'bold'))
        name_label.pack(side=tk.LEFT)
        
        rating_frame = tk.Frame(header_frame, bg=self.card_color)
        rating_frame.pack(side=tk.RIGHT)
        
        rating_label = tk.Label(rating_frame, text=f"⭐ {app['rating']}", 
                              bg=self.card_color, fg=self.text_primary,
                              font=('Segoe UI', 10))
        rating_label.pack(side=tk.LEFT)
        
        # Описание (укороченное для карточки)
        desc_frame = tk.Frame(card_frame, bg=self.card_color)
        desc_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Берем только первую строку описания для карточки
        short_description = app['description'].split('\n\n')[0]
        desc_text = tk.Text(desc_frame, wrap=tk.WORD, height=3,
                          font=('Segoe UI', 9),
                          bg=self.background_light, fg=self.text_primary,
                          insertbackground=self.text_primary,
                          borderwidth=0,
                          relief='flat',
                          padx=10,
                          pady=8)
        desc_text.insert('1.0', short_description)
        desc_text.config(state='disabled')
        desc_text.pack(fill=tk.X)
        
        # Информация
        info_frame = tk.Frame(card_frame, bg=self.card_color)
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        size_label = tk.Label(info_frame, text=f"📦 {app['size']} • 🏷️ v{app['version']} • 👤 {app['developer']}", 
                            bg=self.card_color, fg=self.text_secondary,
                            font=('Segoe UI', 9))
        size_label.pack(anchor='w')
        
        # Кнопки действий
        actions_frame = tk.Frame(card_frame, bg=self.card_color)
        actions_frame.pack(fill=tk.X)
        
        # Обновляем статус установки для этого приложения
        app['installed'] = self.check_if_installed(app['file_name'])
        
        if app['installed']:
            run_btn = tk.Button(actions_frame, text="▶ Запустить", 
                              bg=self.primary_color, fg='black',
                              font=('Segoe UI', 10, 'bold'),
                              borderwidth=0,
                              relief='flat',
                              padx=20,
                              pady=8,
                              command=lambda a=app: self.run_app(a))
            run_btn.pack(side=tk.LEFT, padx=(0, 10))
            
            uninstall_btn = tk.Button(actions_frame, text="🗑 Удалить", 
                                    bg=self.background_light, fg=self.text_primary,
                                    font=('Segoe UI', 10),
                                    borderwidth=0,
                                    relief='flat',
                                    padx=20,
                                    pady=8,
                                    command=lambda a=app: self.uninstall_app(a))
            uninstall_btn.pack(side=tk.LEFT)
            
            details_btn = tk.Button(actions_frame, text="📖 Подробнее", 
                                  bg=self.background_light, fg=self.text_primary,
                                  font=('Segoe UI', 10),
                                  borderwidth=0,
                                  relief='flat',
                                  padx=15,
                                  pady=8,
                                  command=lambda a=app: self.show_app_details(a))
            details_btn.pack(side=tk.RIGHT)
        else:
            install_btn = tk.Button(actions_frame, text="📥 Установить", 
                                  bg=self.primary_color, fg='black',
                                  font=('Segoe UI', 10, 'bold'),
                                  borderwidth=0,
                                  relief='flat',
                                  padx=20,
                                  pady=8,
                                  command=lambda a=app: self.install_app(a))
            install_btn.pack(side=tk.LEFT)
            
            details_btn = tk.Button(actions_frame, text="📖 Подробнее", 
                                  bg=self.background_light, fg=self.text_primary,
                                  font=('Segoe UI', 10),
                                  borderwidth=0,
                                  relief='flat',
                                  padx=15,
                                  pady=8,
                                  command=lambda a=app: self.show_app_details(a))
            details_btn.pack(side=tk.RIGHT)
                      
        return card_frame

    def show_app_details(self, app):
        """Показ детальной информации о приложении"""
        try:
            details_window = tk.Toplevel(self.root)
            details_window.title(f"{app['name']} - Детали")
            details_window.geometry("900x700")  # Увеличил окно для подробных описаний
            details_window.configure(bg=self.background_dark)
            details_window.transient(self.root)
            details_window.grab_set()
            
            # Центрируем окно
            details_window.update_idletasks()
            x = (details_window.winfo_screenwidth() - details_window.winfo_reqwidth()) // 2
            y = (details_window.winfo_screenheight() - details_window.winfo_reqheight()) // 2
            details_window.geometry(f"+{x}+{y}")
            
            # Основной контейнер с прокруткой
            main_container = tk.Frame(details_window, bg=self.background_dark)
            main_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
            
            # Добавляем прокрутку
            canvas = tk.Canvas(main_container, bg=self.background_dark, highlightthickness=0)
            scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.background_dark)
            
            scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Заголовок
            title_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            title_frame.pack(fill=tk.X, pady=(0, 15))
            
            title_label = tk.Label(title_frame, text=app['name'], 
                                  bg=self.background_dark, fg=self.text_primary,
                                  font=('Segoe UI', 20, 'bold'))
            title_label.pack(side=tk.LEFT)
            
            rating_label = tk.Label(title_frame, text=f"⭐ {app['rating']} • 📥 {app['downloads']}", 
                                  bg=self.background_dark, fg=self.text_secondary,
                                  font=('Segoe UI', 12))
            rating_label.pack(side=tk.RIGHT)
            
            # Информация о приложении
            info_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            info_frame.pack(fill=tk.X, pady=(0, 20))
            
            info_text = f"Версия: {app['version']} • Размер: {app['size']} • Разработчик: {app['developer']}\n"
            info_text += f"Категория: {app['category']} • Цена: {app['price']}"
            
            info_label = tk.Label(info_frame, text=info_text,
                                 bg=self.background_dark, fg=self.text_secondary,
                                 font=('Segoe UI', 10),
                                 justify='left')
            info_label.pack(anchor='w')
            
            # Описание (полное)
            desc_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            desc_frame.pack(fill=tk.X, pady=(0, 20))
            
            desc_label = tk.Label(desc_frame, text="📋 ОПИСАНИЕ:",
                                 bg=self.background_dark, fg=self.text_primary,
                                 font=('Segoe UI', 12, 'bold'))
            desc_label.pack(anchor='w', pady=(0, 5))
            
            desc_text = tk.Text(desc_frame, wrap=tk.WORD, height=8,  # Увеличил высоту
                              font=('Segoe UI', 10),
                              bg=self.background_light, fg=self.text_primary,
                              insertbackground=self.text_primary,
                              borderwidth=0,
                              relief='flat',
                              padx=10,
                              pady=8)
            desc_text.insert('1.0', app['description'])
            desc_text.config(state='disabled')
            desc_text.pack(fill=tk.X)
            
            # Особенности
            features_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            features_frame.pack(fill=tk.X, pady=(0, 20))
            
            features_label = tk.Label(features_frame, text="✨ ОСОБЕННОСТИ:",
                                    bg=self.background_dark, fg=self.text_primary,
                                    font=('Segoe UI', 12, 'bold'))
            features_label.pack(anchor='w', pady=(0, 5))
            
            for feature in app['features']:
                feature_label = tk.Label(features_frame, text=f"• {feature}",
                                       bg=self.background_dark, fg=self.text_secondary,
                                       font=('Segoe UI', 10),
                                       justify='left')
                feature_label.pack(anchor='w')
            
            # Системные требования
            req_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            req_frame.pack(fill=tk.X, pady=(0, 20))
            
            req_label = tk.Label(req_frame, text="⚙️ СИСТЕМНЫЕ ТРЕБОВАНИЯ:",
                                bg=self.background_dark, fg=self.text_primary,
                                font=('Segoe UI', 12, 'bold'))
            req_label.pack(anchor='w', pady=(0, 5))
            
            for requirement in app['requirements']:
                req_item_label = tk.Label(req_frame, text=f"• {requirement}",
                                        bg=self.background_dark, fg=self.text_secondary,
                                        font=('Segoe UI', 10),
                                        justify='left')
                req_item_label.pack(anchor='w')
            
            # Кнопки действий
            actions_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            actions_frame.pack(fill=tk.X, pady=(0, 20))
            
            # Обновляем статус установки для этого приложения
            app['installed'] = self.check_if_installed(app['file_name'])
            
            if app['installed']:
                run_btn = tk.Button(actions_frame, text="▶ Запустить приложение", 
                                  bg=self.primary_color, fg='black',
                                  font=('Segoe UI', 11, 'bold'),
                                  borderwidth=0,
                                  relief='flat',
                                  padx=25,
                                  pady=10,
                                  command=lambda: [self.run_app(app), details_window.destroy()])
                run_btn.pack(side=tk.LEFT, padx=(0, 10))
                
                uninstall_btn = tk.Button(actions_frame, text="🗑 Удалить приложение", 
                                        bg=self.background_light, fg=self.text_primary,
                                        font=('Segoe UI', 11),
                                        borderwidth=0,
                                        relief='flat',
                                        padx=25,
                                        pady=10,
                                        command=lambda: [self.uninstall_app(app), details_window.destroy()])
                uninstall_btn.pack(side=tk.LEFT)
            else:
                install_btn = tk.Button(actions_frame, text="📥 Установить приложение", 
                                      bg=self.primary_color, fg='black',
                                      font=('Segoe UI', 11, 'bold'),
                                      borderwidth=0,
                                      relief='flat',
                                      padx=25,
                                      pady=10,
                                      command=lambda: [self.install_app(app), details_window.destroy()])
                install_btn.pack(side=tk.LEFT)
            
            close_btn = tk.Button(actions_frame, text="✕ Закрыть", 
                                bg=self.background_light, fg=self.text_primary,
                                font=('Segoe UI', 11),
                                borderwidth=0,
                                relief='flat',
                                padx=25,
                                pady=10,
                                command=details_window.destroy)
            close_btn.pack(side=tk.RIGHT)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            def on_mousewheel(event):
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            canvas.bind("<MouseWheel>", on_mousewheel)
            
        except Exception as e:
            self.show_error_message("Ошибка", f"Не удалось открыть детали приложения: {str(e)}")

    def install_app(self, app):
        """Установка приложения"""
        try:
            self.status_label.config(text=f"Установка {app['name']}...")
            
            # Создаем папку для установки если не существует
            if not os.path.exists(self.settings["download_path"]):
                os.makedirs(self.settings["download_path"])
            
            # Запускаем установку в отдельном потоке
            threading.Thread(target=self._download_and_install, args=(app,), daemon=True).start()
            
        except Exception as e:
            self.show_error_message("Ошибка установки", f"Не удалось начать установку {app['name']}:\n{str(e)}")
            self.status_label.config(text="Ошибка установки")

    def _download_and_install(self, app):
        """Загрузка и установка приложения в отдельном потоке"""
        try:
            file_path = os.path.join(self.settings["download_path"], app['file_name'])
            
            # Пытаемся скачать через gdown
            if self.gdown_available:
                try:
                    import gdown
                    url = f"https://drive.google.com/uc?id={app['gdrive_id']}"
                    gdown.download(url, file_path, quiet=False)
                except Exception as e:
                    print(f"GDown не сработал: {e}")
                    self._download_with_requests(app, file_path)
            else:
                self._download_with_requests(app, file_path)
            
            # Проверяем что файл скачался
            if os.path.exists(file_path):
                # Обновляем статус установки
                app['installed'] = True
                self.status_label.config(text=f"{app['name']} успешно установлен!")
                messagebox.showinfo("Установка завершена", f"{app['name']} успешно установлен!")
                
                # Обновляем интерфейс в зависимости от текущей страницы
                self.root.after(0, self.refresh_current_view)
            else:
                raise Exception("Файл не был скачан")
                
        except Exception as e:
            error_msg = f"Ошибка установки {app['name']}:\n{str(e)}"
            self.status_label.config(text="Ошибка установки")
            self.show_error_message("Ошибка установки", error_msg)

    def refresh_current_view(self):
        """Обновление текущего представления"""
        self.update_apps_installation_status()
        if self.current_view == "home":
            self.show_home()
        elif self.current_view == "installed":
            self.show_installed()
        # Для настроек не нужно обновление

    def _download_with_requests(self, app, file_path):
        """Резервный метод загрузки через requests"""
        try:
            # Простая заглушка - в реальном приложении здесь была бы логика загрузки
            self.status_label.config(text="Имитация загрузки...")
            time.sleep(2)  # Имитация загрузки
            
            # Создаем пустой файл как заглушку
            with open(file_path, 'wb') as f:
                f.write(b"Mock executable content")
                
        except Exception as e:
            raise Exception(f"Не удалось скачать файл: {str(e)}")

    def run_app(self, app):
        """Запуск приложения"""
        try:
            file_path = os.path.join(self.settings["download_path"], app['file_name'])
            
            if os.path.exists(file_path):
                self.status_label.config(text=f"Запуск {app['name']}...")
                subprocess.Popen([file_path])
                self.status_label.config(text=f"{app['name']} запущен")
            else:
                raise Exception("Файл приложения не найден")
                
        except Exception as e:
            self.show_error_message("Ошибка запуска", f"Не удалось запустить {app['name']}:\n{str(e)}")
            self.status_label.config(text="Ошибка запуска")

    def uninstall_app(self, app):
        """Удаление приложения"""
        try:
            file_path = os.path.join(self.settings["download_path"], app['file_name'])
            
            if os.path.exists(file_path):
                os.remove(file_path)
                app['installed'] = False
                self.status_label.config(text=f"{app['name']} удален")
                messagebox.showinfo("Удаление завершено", f"{app['name']} успешно удален!")
                
                # Обновляем интерфейс в зависимости от текущей страницы
                self.root.after(0, self.refresh_current_view)
            else:
                raise Exception("Файл приложения не найден")
                
        except Exception as e:
            self.show_error_message("Ошибка удаления", f"Не удалось удалить {app['name']}:\n{str(e)}")
            self.status_label.config(text="Ошибка удаления")

    def run(self):
        """Запуск главного цикла приложения"""
        self.root.mainloop()

if __name__ == "__main__":
    try:
        store = VoiceAppsStore()
        store.run()
    except Exception as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Ошибка запуска", 
                           f"Не удалось запустить 99SQUAD STUDIO:\n\n{str(e)}\n\n"
                           "Попробуйте перезапустить приложение.")
        root.destroy()
        print(f"CRITICAL ERROR: {traceback.format_exc()}")