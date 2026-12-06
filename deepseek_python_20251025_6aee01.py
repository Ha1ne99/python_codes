import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import subprocess
import os
import sys
import threading
import json

class VoiceAppsStore:
    def __init__(self):
        self.settings_file = "99squad_settings.json"
        self.apps = {}  # Инициализируем apps до setup_gui
        self.load_settings()  # Загружаем настройки
        self.setup_apps_data()  # Сначала настраиваем данные приложений
        self.setup_gui()  # Затем создаем интерфейс
        
    def load_settings(self):
        """Загрузка настроек из файла"""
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
        """Сохранение настроек в файл"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")
        
    def setup_gui(self):
        """Настройка графического интерфейса в стиле Microsoft Store"""
        self.root = tk.Tk()
        self.root.title("99SQUAD STUDIO")
        self.root.geometry("1200x800")
        self.root.configure(bg='#ffffff')
        self.root.minsize(1000, 700)
        
        # Центрируем окно
        self.root.eval('tk::PlaceWindow . center')
        
        # Создаем стиль
        self.setup_styles()
        
        # Заголовок
        self.create_header()
        
        # Основной контейнер
        self.create_main_container()
        
        # Статус бар
        self.create_status_bar()
        
    def setup_styles(self):
        """Настройка стилей в зеленой цветовой гамме"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Основные цвета зеленой гаммы
        self.primary_green = '#2e7d32'
        self.dark_green = '#1b5e20'
        self.light_green = '#4caf50'
        self.background_green = '#e8f5e8'
        self.card_white = '#ffffff'
        
        # Стиль для заголовка
        style.configure('Header.TFrame', background=self.primary_green)
        style.configure('Header.TLabel', background=self.primary_green, foreground='white', font=('Segoe UI', 16, 'bold'))
        
        # Стиль для навигации
        style.configure('Nav.TFrame', background=self.background_green)
        style.configure('Nav.TButton', background=self.background_green, borderwidth=0, focuscolor='none')
        style.configure('Nav.TLabel', background=self.background_green, font=('Segoe UI', 11))
        
        # Стиль для карточек приложений
        style.configure('AppCard.TFrame', background=self.card_white, relief='solid', borderwidth=1)
        style.configure('AppCard.TLabel', background=self.card_white, font=('Segoe UI', 10))
        style.configure('AppTitle.TLabel', background=self.card_white, font=('Segoe UI', 12, 'bold'), foreground=self.primary_green)
        
        # Стиль для кнопок
        style.configure('Primary.TButton', background=self.primary_green, foreground='white', 
                       borderwidth=0, focuscolor='none', font=('Segoe UI', 10, 'bold'))
        style.map('Primary.TButton', 
                 background=[('active', self.dark_green), ('pressed', self.dark_green)])
        
        style.configure('Secondary.TButton', background='#f5f5f5', foreground='#323130',
                       borderwidth=1, focuscolor='none', font=('Segoe UI', 10))
        style.map('Secondary.TButton',
                 background=[('active', '#e0e0e0'), ('pressed', '#bdbdbd')])
        
        # Стиль для рамок
        style.configure('Green.TLabelframe', background=self.card_white, bordercolor=self.light_green)
        style.configure('Green.TLabelframe.Label', background=self.card_white, foreground=self.primary_green)
        
    def create_header(self):
        """Создание заголовка"""
        header_frame = ttk.Frame(self.root, style='Header.TFrame', height=70)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Логотип и название
        logo_frame = ttk.Frame(header_frame, style='Header.TFrame')
        logo_frame.pack(side=tk.LEFT, padx=25, pady=20)
        
        ttk.Label(logo_frame, text="🎙️ 99SQUAD STUDIO", style='Header.TLabel', 
                 font=('Segoe UI', 18, 'bold')).pack(side=tk.LEFT)
        
        # Поиск
        search_frame = ttk.Frame(header_frame, style='Header.TFrame')
        search_frame.pack(side=tk.RIGHT, padx=25, pady=20)
        
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30, 
                               font=('Segoe UI', 10), foreground='#666666')
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        search_entry.insert(0, "Поиск приложений...")
        
        # Привязываем события для placeholder
        search_entry.bind('<FocusIn>', lambda e: self.clear_placeholder(search_entry))
        search_entry.bind('<FocusOut>', lambda e: self.restore_placeholder(search_entry))
        search_entry.bind('<Return>', lambda e: self.search_apps())
        
        search_btn = ttk.Button(search_frame, text="🔍 Поиск", style='Primary.TButton',
                               command=self.search_apps)
        search_btn.pack(side=tk.LEFT)
        
    def clear_placeholder(self, entry):
        """Очистить placeholder"""
        if entry.get() == "Поиск приложений...":
            entry.delete(0, tk.END)
            entry.config(foreground='#000000')
            
    def restore_placeholder(self, entry):
        """Восстановить placeholder"""
        if not entry.get():
            entry.insert(0, "Поиск приложений...")
            entry.config(foreground='#666666')
        
    def create_main_container(self):
        """Создание основного контейнера"""
        main_container = ttk.Frame(self.root, style='Nav.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Навигационная панель
        self.create_navigation(main_container)
        
        # Область контента
        self.create_content_area(main_container)
        
    def create_navigation(self, parent):
        """Создание навигационной панели"""
        nav_frame = ttk.Frame(parent, style='Nav.TFrame', width=250)
        nav_frame.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        nav_frame.pack_propagate(False)
        
        # Заголовок навигации
        nav_header = ttk.Frame(nav_frame, style='Nav.TFrame', height=50)
        nav_header.pack(fill=tk.X, padx=15, pady=15)
        nav_header.pack_propagate(False)
        
        ttk.Label(nav_header, text="Меню", style='Nav.TLabel', 
                 font=('Segoe UI', 14, 'bold'), foreground=self.primary_green).pack(anchor='w')
        
        # Элементы навигации
        nav_items = [
            ("🏠", "Главная", self.show_home),
            ("📥", "Установленные", self.show_installed),
            ("🔄", "Обновления", self.show_updates),
            ("⚙️", "Настройки", self.show_settings)
        ]
        
        for icon, text, command in nav_items:
            btn_frame = ttk.Frame(nav_frame, style='Nav.TFrame')
            btn_frame.pack(fill=tk.X, padx=15, pady=8)
            
            btn = ttk.Button(btn_frame, text=f"{icon}  {text}", style='Nav.TButton',
                            command=command)
            btn.pack(fill=tk.X, anchor='w')
            btn.config(foreground=self.primary_green, font=('Segoe UI', 11))
            
        # Разделитель
        separator = ttk.Separator(nav_frame, orient='horizontal')
        separator.pack(fill=tk.X, padx=15, pady=15)
        
        # Категории
        categories_label = ttk.Label(nav_frame, text="Категории", style='Nav.TLabel',
                                   font=('Segoe UI', 12, 'bold'), foreground=self.primary_green)
        categories_label.pack(anchor='w', padx=15, pady=(10, 5))
        
        categories = [
            ("🎤", "Голосовые помощники", self.show_voice_assistants),
            ("⌨️", "Голосовой ввод", self.show_voice_typing),
        ]
        
        for icon, text, command in categories:
            btn_frame = ttk.Frame(nav_frame, style='Nav.TFrame')
            btn_frame.pack(fill=tk.X, padx=15, pady=5)
            
            btn = ttk.Button(btn_frame, text=f"{icon}  {text}", style='Nav.TButton',
                            command=command)
            btn.pack(fill=tk.X, anchor='w')
            btn.config(foreground='#666666', font=('Segoe UI', 10))
            
    def create_content_area(self, parent):
        """Создание области контента"""
        self.content_frame = ttk.Frame(parent, style='Nav.TFrame')
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=25, pady=25)
        
        # По умолчанию показываем главную страницу
        self.show_home()
        
    def create_status_bar(self):
        """Создание статус бара"""
        status_frame = ttk.Frame(self.root, relief='sunken', borderwidth=1, height=25)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=0, pady=0)
        status_frame.pack_propagate(False)
        
        self.status_label = ttk.Label(status_frame, text="Готов к работе", 
                                     font=('Segoe UI', 9), foreground='#666666')
        self.status_label.pack(side=tk.LEFT, padx=10, pady=2)
        
        # Прогресс бар для загрузок
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, 
                                           mode='determinate', length=200)
        
    def setup_apps_data(self):
        """Настройка данных приложений"""
        self.apps = {
            "voice_typing": {
                "id": "voice_typing",
                "name": "🎤 Русский Голосовой Ввод",
                "version": "1.0.0",
                "description": "Продвинутая система голосового ввода текста на русском языке с автоматической пунктуацией. Превращает речь в текст с интеллектуальной расстановкой знаков препинания.",
                "category": "Голосовой ввод",
                "rating": 4.8,
                "downloads": "10K+",
                "size": "2.3 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "Распознавание русской речи",
                    "Автоматическая пунктуация", 
                    "Горячие клавиши",
                    "Ввод в любое приложение",
                    "Поддержка Windows"
                ],
                "requirements": ["Python 3.8+", "Микрофон", "Интернет"],
                "screenshots": [],
                "download_url": None,
                "installed": self.check_if_installed("Гсввод.py"),
                "update_available": False,
                "file_path": "Гсввод.py"
            },
            "sergey_assistant": {
                "id": "sergey_assistant", 
                "name": "⚡ Голосовой помощник Сергей",
                "version": "3.0.0",
                "description": "Умный голосовой помощник с поддержкой игр, приложений и системных команд. Управляйте компьютером голосом!",
                "category": "Голосовые помощники",
                "rating": 4.9,
                "downloads": "15K+", 
                "size": "3.1 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "Управление играми и приложениями",
                    "Системные команды",
                    "Поиск в интернете",
                    "Красивый интерфейс",
                    "Настройка голоса"
                ],
                "requirements": ["Python 3.8+", "Микрофон", "Интернет"],
                "screenshots": [],
                "download_url": None,
                "installed": self.check_if_installed("Сергей3.0.py"),
                "update_available": False,
                "file_path": "Сергей3.0.py"
            }
        }
        
    def check_if_installed(self, filename):
        """Проверить, установлено ли приложение (существует ли файл)"""
        return os.path.exists(filename)
        
    def show_home(self):
        """Показать главную страницу"""
        self.clear_content()
        
        # Заголовок
        title_label = ttk.Label(self.content_frame, text="Добро пожаловать в 99SQUAD STUDIO", 
                               font=('Segoe UI', 24, 'bold'), foreground=self.primary_green)
        title_label.pack(anchor='w', pady=(0, 10))
        
        subtitle_label = ttk.Label(self.content_frame, 
                                 text="Лучшие голосовые приложения в одном месте",
                                 font=('Segoe UI', 14), foreground='#666666')
        subtitle_label.pack(anchor='w', pady=(0, 30))
        
        # Рекомендуемые приложения
        rec_frame = ttk.Frame(self.content_frame)
        rec_frame.pack(fill=tk.X, pady=(10, 15))
        
        ttk.Label(rec_frame, text="🔥 Рекомендуемые приложения",
                font=('Segoe UI', 18, 'bold'), foreground=self.primary_green).pack(side=tk.LEFT)
        
        # Кнопка обновления
        ttk.Button(rec_frame, text="🔄 Обновить список", style='Secondary.TButton',
                  command=self.refresh_apps).pack(side=tk.RIGHT)
        
        self.create_apps_grid(self.content_frame, list(self.apps.values()))
        
    def refresh_apps(self):
        """Обновить список приложений"""
        for app in self.apps.values():
            app['installed'] = self.check_if_installed(app['file_path'])
        self.show_home()
        
    def show_voice_assistants(self):
        """Показать голосовые помощники"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="🎤 Голосовые помощники", 
                               font=('Segoe UI', 24, 'bold'), foreground=self.primary_green)
        title_label.pack(anchor='w', pady=(0, 30))
        
        assistants = [app for app in self.apps.values() if app['category'] == 'Голосовые помощники']
        self.create_apps_grid(self.content_frame, assistants)
        
    def show_voice_typing(self):
        """Показать голосовой ввод"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="⌨️ Голосовой ввод", 
                               font=('Segoe UI', 24, 'bold'), foreground=self.primary_green)
        title_label.pack(anchor='w', pady=(0, 30))
        
        typing_apps = [app for app in self.apps.values() if app['category'] == 'Голосовой ввод']
        self.create_apps_grid(self.content_frame, typing_apps)
        
    def show_installed(self):
        """Показать установленные приложения"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="📥 Установленные приложения", 
                               font=('Segoe UI', 24, 'bold'), foreground=self.primary_green)
        title_label.pack(anchor='w', pady=(0, 30))
        
        # Обновляем статус установки перед показом
        for app in self.apps.values():
            app['installed'] = self.check_if_installed(app['file_path'])
        
        installed_apps = [app for app in self.apps.values() if app['installed']]
        
        if installed_apps:
            self.create_apps_grid(self.content_frame, installed_apps)
        else:
            empty_frame = ttk.Frame(self.content_frame)
            empty_frame.pack(expand=True, pady=100)
            
            empty_label = ttk.Label(empty_frame, text="У вас пока нет установленных приложений",
                                  font=('Segoe UI', 16), foreground='#666666')
            empty_label.pack(pady=20)
            
            browse_btn = ttk.Button(empty_frame, text="Найти приложения", 
                                  style='Primary.TButton', command=self.show_home)
            browse_btn.pack(pady=10)
            
    def show_updates(self):
        """Показать обновления"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="🔄 Доступные обновления", 
                               font=('Segoe UI', 24, 'bold'), foreground=self.primary_green)
        title_label.pack(anchor='w', pady=(0, 30))
        
        updates = [app for app in self.apps.values() if app['update_available']]
        
        if updates:
            self.create_apps_grid(self.content_frame, updates)
        else:
            empty_frame = ttk.Frame(self.content_frame)
            empty_frame.pack(expand=True, pady=100)
            
            empty_label = ttk.Label(empty_frame, text="Все приложения обновлены! 🎉",
                                  font=('Segoe UI', 16), foreground='#666666')
            empty_label.pack(pady=20)
            
    def show_settings(self):
        """Показать настройки"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="⚙️ Настройки", 
                               font=('Segoe UI', 24, 'bold'), foreground=self.primary_green)
        title_label.pack(anchor='w', pady=(0, 30))
        
        # Настройки загрузок
        downloads_frame = ttk.LabelFrame(self.content_frame, text="Настройки загрузок", 
                                       style='Green.TLabelframe', padding=20)
        downloads_frame.pack(fill=tk.X, pady=15)
        
        ttk.Label(downloads_frame, text="Папка для установки приложений:", 
                 font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 10))
        
        path_frame = ttk.Frame(downloads_frame)
        path_frame.pack(fill=tk.X, pady=10)
        
        self.download_path = tk.StringVar(value=self.settings["download_path"])
        path_entry = ttk.Entry(path_frame, textvariable=self.download_path, 
                             font=('Segoe UI', 10))
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        ttk.Button(path_frame, text="Обзор", style='Primary.TButton', 
                  command=self.browse_download_path).pack(side=tk.RIGHT)
        
        # Информация о папке
        ttk.Label(downloads_frame, text=f"Приложения будут устанавливаться в эту папку",
                 font=('Segoe UI', 9), foreground='#666666').pack(anchor='w')
        
        # Автоматические обновления
        self.auto_update_var = tk.BooleanVar(value=self.settings["auto_update"])
        ttk.Checkbutton(downloads_frame, text="Автоматически проверять обновления", 
                       variable=self.auto_update_var, font=('Segoe UI', 10)).pack(anchor='w', pady=15)
        
        # Кнопка сохранения
        ttk.Button(downloads_frame, text="💾 Сохранить настройки", style='Primary.TButton',
                  command=self.save_app_settings).pack(anchor='w', pady=10)
        
    def browse_download_path(self):
        """Выбрать папку для загрузок"""
        folder = filedialog.askdirectory(initialdir=self.download_path.get())
        if folder:
            self.download_path.set(folder)
            
    def save_app_settings(self):
        """Сохранить настройки приложения"""
        self.settings["download_path"] = self.download_path.get()
        self.settings["auto_update"] = self.auto_update_var.get()
        self.save_settings()
        messagebox.showinfo("Успех", "Настройки сохранены!")
            
    def create_apps_grid(self, parent, apps):
        """Создать сетку приложений"""
        if not apps:
            empty_label = ttk.Label(parent, text="Приложения не найдены",
                                  font=('Segoe UI', 14), foreground='#666666')
            empty_label.pack(pady=50)
            return
            
        # Контейнер для сетки с прокруткой
        container = ttk.Frame(parent)
        container.pack(fill=tk.BOTH, expand=True)
        
        # Создаем canvas и scrollbar
        canvas = tk.Canvas(container, bg=self.background_green, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas, style='Nav.TFrame')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Создаем сетку 2x2 или другую в зависимости от количества приложений
        row, col = 0, 0
        max_cols = 2
        
        for app in apps:
            app_frame = self.create_app_card(scrollable_frame, app)
            app_frame.grid(row=row, column=col, padx=15, pady=15, sticky='nsew')
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
                
        # Настраиваем веса строк и столбцов для правильного растягивания
        for i in range(row + 1):
            scrollable_frame.grid_rowconfigure(i, weight=1)
        for j in range(max_cols):
            scrollable_frame.grid_columnconfigure(j, weight=1)
            
        # Упаковываем canvas и scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
            
    def create_app_card(self, parent, app):
        """Создать карточку приложения"""
        card_frame = ttk.Frame(parent, style='AppCard.TFrame', padding=20)
        
        # Заголовок и рейтинг
        header_frame = ttk.Frame(card_frame, style='AppCard.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(header_frame, text=app['name'], style='AppTitle.TLabel').pack(side=tk.LEFT)
        
        rating_frame = ttk.Frame(header_frame, style='AppCard.TFrame')
        rating_frame.pack(side=tk.RIGHT)
        
        ttk.Label(rating_frame, text=f"⭐ {app['rating']}", style='AppCard.TLabel',
                 font=('Segoe UI', 9)).pack(side=tk.LEFT)
        ttk.Label(rating_frame, text=f"📥 {app['downloads']}", style='AppCard.TLabel',
                 font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=(10, 0))
        
        # Описание
        desc_text = scrolledtext.ScrolledText(card_frame, wrap=tk.WORD, height=3, 
                                            font=('Segoe UI', 9), borderwidth=1,
                                            relief='solid', background='#fafafa')
        desc_text.insert('1.0', app['description'])
        desc_text.config(state='disabled')
        desc_text.pack(fill=tk.X, pady=(0, 15))
        
        # Особенности
        features_frame = ttk.Frame(card_frame, style='AppCard.TFrame')
        features_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(features_frame, text="Основные возможности:", style='AppCard.TLabel', 
                 font=('Segoe UI', 10, 'bold'), foreground=self.primary_green).pack(anchor='w')
        
        for feature in app['features'][:3]:  # Показываем только первые 3 особенности
            feature_frame = ttk.Frame(features_frame, style='AppCard.TFrame')
            feature_frame.pack(fill=tk.X, pady=2)
            ttk.Label(feature_frame, text="•", style='AppCard.TLabel',
                     font=('Segoe UI', 9), foreground=self.primary_green).pack(side=tk.LEFT)
            ttk.Label(feature_frame, text=feature, style='AppCard.TLabel',
                     font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=5)
            
        # Информация
        info_frame = ttk.Frame(card_frame, style='AppCard.TFrame')
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(info_frame, text=f"👨‍💻 Разработчик: {app['developer']}", 
                 style='AppCard.TLabel', font=('Segoe UI', 9)).pack(anchor='w', pady=2)
        ttk.Label(info_frame, text=f"📦 Размер: {app['size']} • 🏷️ Версия: {app['version']}", 
                 style='AppCard.TLabel', font=('Segoe UI', 9)).pack(anchor='w', pady=2)
        
        # Кнопки действий
        actions_frame = ttk.Frame(card_frame, style='AppCard.TFrame')
        actions_frame.pack(fill=tk.X)
        
        if app['installed']:
            if app['update_available']:
                ttk.Button(actions_frame, text="🔄 Обновить", style='Primary.TButton',
                          command=lambda a=app: self.update_app(a)).pack(side=tk.LEFT, padx=(0, 10))
            else:
                ttk.Button(actions_frame, text="▶️ Запустить", style='Primary.TButton',
                          command=lambda a=app: self.run_app(a)).pack(side=tk.LEFT, padx=(0, 10))
                
            ttk.Button(actions_frame, text="🗑️ Удалить", style='Secondary.TButton',
                      command=lambda a=app: self.uninstall_app(a)).pack(side=tk.LEFT)
        else:
            ttk.Button(actions_frame, text="📥 Установить", style='Primary.TButton',
                      command=lambda a=app: self.install_app(a)).pack(side=tk.LEFT, padx=(0, 10))
            
            ttk.Button(actions_frame, text="👁️ Подробнее", style='Secondary.TButton',
                      command=lambda a=app: self.show_app_details(a)).pack(side=tk.LEFT)
                      
        return card_frame
        
    def show_app_details(self, app):
        """Показать детальную информацию о приложении"""
        # Создаем новое окно с деталями
        details_window = tk.Toplevel(self.root)
        details_window.title(f"99SQUAD STUDIO - {app['name']}")
        details_window.geometry("650x750")
        details_window.configure(bg='white')
        details_window.transient(self.root)
        details_window.grab_set()
        
        # Заголовок
        header_frame = ttk.Frame(details_window, style='Header.TFrame', height=90)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        ttk.Label(header_frame, text=app['name'], style='Header.TLabel', 
                 font=('Segoe UI', 18, 'bold')).pack(side=tk.LEFT, padx=25, pady=25)
        
        # Контент
        content_frame = ttk.Frame(details_window, padding=25)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Рейтинг и информация
        info_frame = ttk.Frame(content_frame)
        info_frame.pack(fill=tk.X, pady=(0, 25))
        
        ttk.Label(info_frame, text=f"⭐ {app['rating']} • 📥 {app['downloads']} • 🗂️ {app['size']}", 
                 font=('Segoe UI', 12)).pack(side=tk.LEFT)
        
        ttk.Label(info_frame, text=app['price'], font=('Segoe UI', 14, 'bold'),
                 foreground=self.primary_green).pack(side=tk.RIGHT)
        
        # Описание
        ttk.Label(content_frame, text="Описание", font=('Segoe UI', 16, 'bold'),
                foreground=self.primary_green).pack(anchor='w', pady=(0, 10))
        desc_text = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD, height=4,
                                            font=('Segoe UI', 10), borderwidth=1,
                                            relief='solid')
        desc_text.insert('1.0', app['description'])
        desc_text.config(state='disabled')
        desc_text.pack(fill=tk.X, pady=(0, 25))
        
        # Особенности
        ttk.Label(content_frame, text="Особенности", font=('Segoe UI', 16, 'bold'),
                foreground=self.primary_green).pack(anchor='w', pady=(0, 10))
        features_frame = ttk.Frame(content_frame)
        features_frame.pack(fill=tk.X, pady=(0, 25))
        
        for feature in app['features']:
            feature_frame = ttk.Frame(features_frame)
            feature_frame.pack(fill=tk.X, pady=3)
            ttk.Label(feature_frame, text="•", font=('Segoe UI', 10),
                     foreground=self.primary_green).pack(side=tk.LEFT)
            ttk.Label(feature_frame, text=feature, font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
            
        # Системные требования
        ttk.Label(content_frame, text="Системные требования", font=('Segoe UI', 16, 'bold'),
                foreground=self.primary_green).pack(anchor='w', pady=(0, 10))
        requirements_frame = ttk.Frame(content_frame)
        requirements_frame.pack(fill=tk.X, pady=(0, 25))
        
        for req in app['requirements']:
            req_frame = ttk.Frame(requirements_frame)
            req_frame.pack(fill=tk.X, pady=3)
            ttk.Label(req_frame, text="•", font=('Segoe UI', 10),
                     foreground=self.primary_green).pack(side=tk.LEFT)
            ttk.Label(req_frame, text=req, font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
            
        # Кнопки действий
        actions_frame = ttk.Frame(content_frame)
        actions_frame.pack(fill=tk.X, pady=20)
        
        if app['installed']:
            ttk.Button(actions_frame, text="▶️ Запустить приложение", style='Primary.TButton',
                      command=lambda: [self.run_app(app), details_window.destroy()]).pack(side=tk.LEFT, padx=(0, 15))
            ttk.Button(actions_frame, text="🗑️ Удалить", style='Secondary.TButton',
                      command=lambda: [self.uninstall_app(app), details_window.destroy()]).pack(side=tk.LEFT)
        else:
            ttk.Button(actions_frame, text="📥 Установить приложение", style='Primary.TButton',
                      command=lambda: [self.install_app(app), details_window.destroy()]).pack(side=tk.LEFT)
                      
    def install_app(self, app):
        """Установить приложение"""
        self.update_status(f"Установка {app['name']}...")
        
        # Показываем прогресс бар
        self.progress_bar.pack(side=tk.RIGHT, padx=10, pady=2)
        self.progress_var.set(0)
        
        # Имитируем установку в отдельном потоке
        def install_thread():
            try:
                # Создаем папку для установки, если её нет
                install_dir = self.settings["download_path"]
                if not os.path.exists(install_dir):
                    os.makedirs(install_dir)
                
                # Имитация процесса установки
                for i in range(101):
                    self.progress_var.set(i)
                    self.root.update()
                    threading.Event().wait(0.02)  # Имитация загрузки
                
                # Создаем файл приложения в папке установки
                target_path = os.path.join(install_dir, app['file_path'])
                
                # Если исходный файл существует, копируем его
                if os.path.exists(app['file_path']):
                    import shutil
                    shutil.copy2(app['file_path'], target_path)
                else:
                    # Создаем заглушку файла
                    with open(target_path, 'w', encoding='utf-8') as f:
                        f.write(f"# {app['name']}\n# Установлено через 99SQUAD STUDIO\nprint('Приложение {app['name']} запущено!')\n")
                
                # Устанавливаем приложение
                app['installed'] = True
                app['file_path'] = target_path  # Обновляем путь к файлу
                
                self.update_status(f"{app['name']} успешно установлен в {install_dir}!")
                
                # Скрываем прогресс бар
                self.progress_bar.pack_forget()
                
                # Обновляем интерфейс
                self.root.after(0, lambda: messagebox.showinfo("Успех", 
                    f"{app['name']} успешно установлен!\nПапка: {install_dir}"))
                self.root.after(0, self.show_installed)
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Ошибка", 
                    f"Ошибка установки: {str(e)}"))
                self.progress_bar.pack_forget()
                self.update_status("Ошибка установки")
            
        threading.Thread(target=install_thread, daemon=True).start()
        
    def uninstall_app(self, app):
        """Удалить приложение"""
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите удалить {app['name']}?")
        if result:
            try:
                # Удаляем файл приложения
                if os.path.exists(app['file_path']):
                    os.remove(app['file_path'])
                
                app['installed'] = False
                self.update_status(f"{app['name']} удален")
                self.show_installed()
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка удаления: {str(e)}")
            
    def update_app(self, app):
        """Обновить приложение"""
        self.update_status(f"Обновление {app['name']}...")
        
        # Показываем прогресс бар
        self.progress_bar.pack(side=tk.RIGHT, padx=10, pady=2)
        self.progress_var.set(0)
        
        # Имитируем обновление
        def update_thread():
            for i in range(101):
                self.progress_var.set(i)
                self.root.update()
                threading.Event().wait(0.02)
                
            app['update_available'] = False
            app['version'] = f"{float(app['version'].split('.')[0]) + 0.1:.1f}.0"
            
            self.update_status(f"{app['name']} обновлен до версии {app['version']}!")
            self.progress_bar.pack_forget()
            
            self.root.after(0, lambda: messagebox.showinfo("Обновление", 
                                                         f"{app['name']} успешно обновлен!"))
            self.root.after(0, self.show_installed)
            
        threading.Thread(target=update_thread, daemon=True).start()
        
    def run_app(self, app):
        """Запустить приложение"""
        self.update_status(f"Запуск {app['name']}...")
        
        try:
            if os.path.exists(app['file_path']):
                subprocess.Popen([sys.executable, app['file_path']])
                self.update_status(f"{app['name']} запущен")
            else:
                messagebox.showerror("Ошибка", f"Файл {app['file_path']} не найден!")
                app['installed'] = False
                self.update_status("Файл приложения не найден")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось запустить {app['name']}: {str(e)}")
            self.update_status("Ошибка запуска приложения")
            
    def search_apps(self):
        """Поиск приложений"""
        query = self.search_var.get().lower()
        if not query or query == "поиск приложений...":
            self.show_home()
            return
            
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text=f"Результаты поиска: '{query}'", 
                               font=('Segoe UI', 24, 'bold'), foreground=self.primary_green)
        title_label.pack(anchor='w', pady=(0, 30))
        
        # Фильтруем приложения по запросу
        filtered_apps = []
        for app in self.apps.values():
            if (query in app['name'].lower() or 
                query in app['description'].lower() or 
                query in app['category'].lower()):
                filtered_apps.append(app)
                
        self.create_apps_grid(self.content_frame, filtered_apps)
        
    def clear_content(self):
        """Очистить область контента"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
    def update_status(self, message):
        """Обновить статус бар"""
        self.status_label.config(text=message)
        self.root.update()
        
    def run(self):
        """Запустить лаунчер"""
        self.root.mainloop()

# Запуск лаунчера
if __name__ == "__main__":
    store = VoiceAppsStore()
    store.run()