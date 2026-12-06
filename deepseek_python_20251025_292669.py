import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import subprocess
import os
import sys
import threading
import json
import traceback
import shutil

class VoiceAppsStore:
    def __init__(self):
        try:
            self.settings_file = "99squad_settings.json"
            self.apps = {}
            self.load_settings()
            self.setup_apps_data()
            self.setup_gui()
        except Exception as e:
            self.show_error_message("Ошибка при инициализации", str(e))
            raise
        
    def show_error_message(self, title, message):
        """Показать сообщение об ошибке"""
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(title, f"{message}\n\nПодробности в консоли")
            root.destroy()
        except:
            print(f"ERROR: {title}: {message}")
        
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
        """Настройка графического интерфейса"""
        try:
            self.root = tk.Tk()
            self.root.title("99SQUAD STUDIO")
            self.root.geometry("1200x800")
            self.root.configure(bg='#ffffff')
            self.root.minsize(1000, 700)
            
            # Центрируем окно
            self.root.eval('tk::PlaceWindow . center')
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
            # Основные цвета
            self.primary_green = '#2e7d32'
            self.dark_green = '#1b5e20'
            self.light_green = '#4caf50'
            self.background_green = '#e8f5e8'
            self.card_white = '#ffffff'
            
            self.create_header()
            self.create_main_container()
            self.create_status_bar()
            
            print("GUI успешно инициализирован")
            
        except Exception as e:
            error_msg = f"Ошибка создания интерфейса: {str(e)}\n{traceback.format_exc()}"
            self.show_error_message("Ошибка GUI", error_msg)
            raise
    
    def on_closing(self):
        """Обработка закрытия приложения"""
        try:
            self.save_settings()
            self.root.destroy()
        except Exception as e:
            print(f"Ошибка при закрытии: {e}")
            self.root.destroy()
        
    def create_header(self):
        """Создание заголовка"""
        header_frame = tk.Frame(self.root, bg=self.primary_green, height=70)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Логотип и название
        logo_frame = tk.Frame(header_frame, bg=self.primary_green)
        logo_frame.pack(side=tk.LEFT, padx=25, pady=20)
        
        logo_label = tk.Label(logo_frame, text="🎙️ 99SQUAD STUDIO", 
                             bg=self.primary_green, fg='white', 
                             font=('Segoe UI', 18, 'bold'))
        logo_label.pack(side=tk.LEFT)
        
        # Поиск
        search_frame = tk.Frame(header_frame, bg=self.primary_green)
        search_frame.pack(side=tk.RIGHT, padx=25, pady=20)
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, width=30, 
                               font=('Segoe UI', 10), fg='#666666')
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        search_entry.insert(0, "Поиск приложений...")
        
        # Привязываем события для placeholder
        search_entry.bind('<FocusIn>', lambda e: self.clear_placeholder(search_entry))
        search_entry.bind('<FocusOut>', lambda e: self.restore_placeholder(search_entry))
        search_entry.bind('<Return>', lambda e: self.search_apps())
        
        search_btn = tk.Button(search_frame, text="🔍 Поиск", 
                              bg=self.dark_green, fg='white',
                              font=('Segoe UI', 10, 'bold'),
                              borderwidth=0,
                              command=self.search_apps)
        search_btn.pack(side=tk.LEFT)
        
    def clear_placeholder(self, entry):
        """Очистить placeholder"""
        if entry.get() == "Поиск приложений...":
            entry.delete(0, tk.END)
            entry.config(fg='#000000')
            
    def restore_placeholder(self, entry):
        """Восстановить placeholder"""
        if not entry.get():
            entry.insert(0, "Поиск приложений...")
            entry.config(fg='#666666')
        
    def create_main_container(self):
        """Создание основного контейнера"""
        main_container = tk.Frame(self.root, bg=self.background_green)
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Навигационная панель
        self.create_navigation(main_container)
        
        # Область контента с прокруткой
        self.create_scrollable_content_area(main_container)
        
    def create_scrollable_content_area(self, parent):
        """Создание области контента с прокруткой"""
        # Создаем фрейм для контента с прокруткой
        content_container = tk.Frame(parent, bg=self.background_green)
        content_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=25, pady=25)
        
        # Создаем Canvas и Scrollbar
        self.canvas = tk.Canvas(content_container, bg=self.background_green, highlightthickness=0)
        scrollbar = ttk.Scrollbar(content_container, orient="vertical", command=self.canvas.yview)
        
        # Создаем скроллируемый фрейм
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.background_green)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        
        # Упаковываем canvas и scrollbar
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Привязываем колесо мыши к прокрутке
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.scrollable_frame.bind("<MouseWheel>", self._on_mousewheel)
        
        # Сохраняем ссылку на scrollable_frame как content_frame для совместимости
        self.content_frame = self.scrollable_frame
        
        # По умолчанию показываем главную страницу
        self.show_home()
    
    def _on_mousewheel(self, event):
        """Обработка прокрутки колесиком мыши"""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
    def create_navigation(self, parent):
        """Создание навигационной панели"""
        nav_frame = tk.Frame(parent, bg=self.background_green, width=250)
        nav_frame.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        nav_frame.pack_propagate(False)
        
        # Заголовок навигации
        nav_header = tk.Frame(nav_frame, bg=self.background_green, height=50)
        nav_header.pack(fill=tk.X, padx=15, pady=15)
        nav_header.pack_propagate(False)
        
        nav_label = tk.Label(nav_header, text="Меню", 
                            bg=self.background_green, fg=self.primary_green,
                            font=('Segoe UI', 14, 'bold'))
        nav_label.pack(anchor='w')
        
        # Элементы навигации
        nav_items = [
            ("🏠", "Главная", self.show_home),
            ("📥", "Установленные", self.show_installed),
            ("🔄", "Обновления", self.show_updates),
            ("⚙️", "Настройки", self.show_settings)
        ]
        
        for icon, text, command in nav_items:
            btn_frame = tk.Frame(nav_frame, bg=self.background_green)
            btn_frame.pack(fill=tk.X, padx=15, pady=8)
            
            btn = tk.Button(btn_frame, text=f"{icon}  {text}", 
                          bg=self.background_green,
                          fg=self.primary_green,
                          font=('Segoe UI', 11),
                          borderwidth=0,
                          relief='flat',
                          cursor='hand2',
                          anchor='w',
                          command=command)
            btn.pack(fill=tk.X, anchor='w')
            
            # Добавляем эффекты при наведении
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg='#dcedc8'))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg=self.background_green))
                
        # Разделитель
        separator = tk.Frame(nav_frame, bg='#cccccc', height=1)
        separator.pack(fill=tk.X, padx=15, pady=15)
        
        # Категории
        categories_label = tk.Label(nav_frame, text="Категории",
                                   bg=self.background_green, fg=self.primary_green,
                                   font=('Segoe UI', 12, 'bold'))
        categories_label.pack(anchor='w', padx=15, pady=(10, 5))
        
        categories = [
            ("🎤", "Голосовые помощники", self.show_voice_assistants),
            ("⌨️", "Голосовой ввод", self.show_voice_typing),
        ]
        
        for icon, text, command in categories:
            btn_frame = tk.Frame(nav_frame, bg=self.background_green)
            btn_frame.pack(fill=tk.X, padx=15, pady=5)
            
            btn = tk.Button(btn_frame, text=f"{icon}  {text}", 
                          bg=self.background_green,
                          fg='#666666',
                          font=('Segoe UI', 10),
                          borderwidth=0,
                          relief='flat',
                          cursor='hand2',
                          anchor='w',
                          command=command)
            btn.pack(fill=tk.X, anchor='w')
            
            # Добавляем эффекты при наведении
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg='#dcedc8'))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg=self.background_green))
            
    def create_status_bar(self):
        """Создание статус бара"""
        status_frame = tk.Frame(self.root, relief='sunken', borderwidth=1, height=25)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=0, pady=0)
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame, text="Готов к работе", 
                                    font=('Segoe UI', 9), fg='#666666')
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
                "file_path": "Гсввод.py",
                "original_path": "Гсввод.py"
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
                "file_path": "Сергей3.0.py",
                "original_path": "Сергей3.0.py"
            },
            "dexter_assistant": {
                "id": "dexter_assistant", 
                "name": "🎤 Голосовой помощник Декстер 5.0",
                "version": "5.0.0",
                "description": "Мощный голосовой помощник с поддержкой игр, приложений и системных команд. Управляйте компьютером голосом с красочным интерфейсом!",
                "category": "Голосовые помощники",
                "rating": 5.0,
                "downloads": "25K+", 
                "size": "15.2 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "🎮 Запуск 40+ игр через Steam",
                    "📱 Управление приложениями",
                    "🔊 Голосовое управление",
                    "🎨 Красочный интерфейс",
                    "⚡ Быстрые команды"
                ],
                "requirements": ["Python 3.8+", "Микрофон", "Интернет", "Windows 10/11"],
                "screenshots": [],
                "download_url": None,
                "installed": self.check_if_installed("Dexter5.0.py"),
                "update_available": False,
                "file_path": "Dexter5.0.py",
                "original_path": "Dexter5.0.py"
            }
        }
        
    def check_if_installed(self, filename):
        """Проверить, установлено ли приложение (существует ли файл)"""
        # Сначала проверяем в папке установки
        install_path = os.path.join(self.settings["download_path"], filename)
        if os.path.exists(install_path):
            return True
        
        # Затем проверяем в текущей директории
        if os.path.exists(filename):
            return True
            
        return False
        
    def show_home(self):
        """Показать главную страницу"""
        self.clear_content()
        
        # Заголовок
        title_label = tk.Label(self.content_frame, text="Добро пожаловать в 99SQUAD STUDIO", 
                              bg=self.background_green, fg=self.primary_green,
                              font=('Segoe UI', 24, 'bold'))
        title_label.pack(anchor='w', pady=(0, 10))
        
        subtitle_label = tk.Label(self.content_frame, 
                                text="Лучшие голосовые приложения в одном месте",
                                bg=self.background_green, fg='#666666',
                                font=('Segoe UI', 14))
        subtitle_label.pack(anchor='w', pady=(0, 30))
        
        # Рекомендуемые приложения
        rec_frame = tk.Frame(self.content_frame, bg=self.background_green)
        rec_frame.pack(fill=tk.X, pady=(10, 15))
        
        rec_label = tk.Label(rec_frame, text="🔥 Рекомендуемые приложения",
                           bg=self.background_green, fg=self.primary_green,
                           font=('Segoe UI', 18, 'bold'))
        rec_label.pack(side=tk.LEFT)
        
        # Кнопка обновления
        refresh_btn = tk.Button(rec_frame, text="🔄 Обновить список", 
                              bg='#f5f5f5', fg='#323130',
                              font=('Segoe UI', 10),
                              borderwidth=1,
                              command=self.refresh_apps)
        refresh_btn.pack(side=tk.RIGHT)
        
        # Создаем контейнер для сетки приложений с фиксированной высотой
        apps_container = tk.Frame(self.content_frame, bg=self.background_green)
        apps_container.pack(fill=tk.BOTH, expand=True)
        
        self.create_apps_grid(apps_container, list(self.apps.values()))
        
    def refresh_apps(self):
        """Обновить список приложений"""
        for app in self.apps.values():
            app['installed'] = self.check_if_installed(app['original_path'])
        self.show_home()
        
    def show_voice_assistants(self):
        """Показать голосовые помощники"""
        self.clear_content()
        
        title_label = tk.Label(self.content_frame, text="🎤 Голосовые помощники", 
                              bg=self.background_green, fg=self.primary_green,
                              font=('Segoe UI', 24, 'bold'))
        title_label.pack(anchor='w', pady=(0, 30))
        
        assistants = [app for app in self.apps.values() if app['category'] == 'Голосовые помощники']
        
        # Создаем контейнер для сетки приложений
        apps_container = tk.Frame(self.content_frame, bg=self.background_green)
        apps_container.pack(fill=tk.BOTH, expand=True)
        
        self.create_apps_grid(apps_container, assistants)
        
    def show_voice_typing(self):
        """Показать голосовой ввод"""
        self.clear_content()
        
        title_label = tk.Label(self.content_frame, text="⌨️ Голосовой ввод", 
                              bg=self.background_green, fg=self.primary_green,
                              font=('Segoe UI', 24, 'bold'))
        title_label.pack(anchor='w', pady=(0, 30))
        
        typing_apps = [app for app in self.apps.values() if app['category'] == 'Голосовой ввод']
        
        # Создаем контейнер для сетки приложений
        apps_container = tk.Frame(self.content_frame, bg=self.background_green)
        apps_container.pack(fill=tk.BOTH, expand=True)
        
        self.create_apps_grid(apps_container, typing_apps)
        
    def show_installed(self):
        """Показать установленные приложения"""
        self.clear_content()
        
        title_label = tk.Label(self.content_frame, text="📥 Установленные приложения", 
                              bg=self.background_green, fg=self.primary_green,
                              font=('Segoe UI', 24, 'bold'))
        title_label.pack(anchor='w', pady=(0, 30))
        
        # Обновляем статус установки перед показом
        for app in self.apps.values():
            app['installed'] = self.check_if_installed(app['original_path'])
        
        installed_apps = [app for app in self.apps.values() if app['installed']]
        
        if installed_apps:
            # Создаем контейнер для сетки приложений
            apps_container = tk.Frame(self.content_frame, bg=self.background_green)
            apps_container.pack(fill=tk.BOTH, expand=True)
            self.create_apps_grid(apps_container, installed_apps)
        else:
            empty_frame = tk.Frame(self.content_frame, bg=self.background_green)
            empty_frame.pack(expand=True, pady=100)
            
            empty_label = tk.Label(empty_frame, text="У вас пока нет установленных приложений",
                                 bg=self.background_green, fg='#666666',
                                 font=('Segoe UI', 16))
            empty_label.pack(pady=20)
            
            browse_btn = tk.Button(empty_frame, text="Найти приложения", 
                                 bg=self.primary_green, fg='white',
                                 font=('Segoe UI', 10, 'bold'),
                                 borderwidth=0,
                                 command=self.show_home)
            browse_btn.pack(pady=10)
            
    def show_updates(self):
        """Показать обновления"""
        self.clear_content()
        
        title_label = tk.Label(self.content_frame, text="🔄 Доступные обновления", 
                              bg=self.background_green, fg=self.primary_green,
                              font=('Segoe UI', 24, 'bold'))
        title_label.pack(anchor='w', pady=(0, 30))
        
        updates = [app for app in self.apps.values() if app['update_available']]
        
        if updates:
            # Создаем контейнер для сетки приложений
            apps_container = tk.Frame(self.content_frame, bg=self.background_green)
            apps_container.pack(fill=tk.BOTH, expand=True)
            self.create_apps_grid(apps_container, updates)
        else:
            empty_frame = tk.Frame(self.content_frame, bg=self.background_green)
            empty_frame.pack(expand=True, pady=100)
            
            empty_label = tk.Label(empty_frame, text="Все приложения обновлены! 🎉",
                                 bg=self.background_green, fg='#666666',
                                 font=('Segoe UI', 16))
            empty_label.pack(pady=20)
            
    def show_settings(self):
        """Показать настройки"""
        self.clear_content()
        
        title_label = tk.Label(self.content_frame, text="⚙️ Настройки", 
                              bg=self.background_green, fg=self.primary_green,
                              font=('Segoe UI', 24, 'bold'))
        title_label.pack(anchor='w', pady=(0, 30))
        
        # Настройки загрузок
        downloads_frame = tk.LabelFrame(self.content_frame, text="Настройки загрузок", 
                                      bg=self.card_white, fg=self.primary_green,
                                      font=('Segoe UI', 11, 'bold'),
                                      padx=20, pady=20)
        downloads_frame.pack(fill=tk.X, pady=15)
        
        path_label = tk.Label(downloads_frame, text="Папка для установки приложений:", 
                             bg=self.card_white, fg='#000000',
                             font=('Segoe UI', 11, 'bold'))
        path_label.pack(anchor='w', pady=(0, 10))
        
        path_frame = tk.Frame(downloads_frame, bg=self.card_white)
        path_frame.pack(fill=tk.X, pady=10)
        
        self.download_path = tk.StringVar(value=self.settings["download_path"])
        path_entry = tk.Entry(path_frame, textvariable=self.download_path, 
                            font=('Segoe UI', 10))
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_btn = tk.Button(path_frame, text="Обзор", 
                             bg=self.primary_green, fg='white',
                             font=('Segoe UI', 10, 'bold'),
                             borderwidth=0,
                             command=self.browse_download_path)
        browse_btn.pack(side=tk.RIGHT)
        
        # Информация о папке
        info_label = tk.Label(downloads_frame, text="Приложения будут устанавливаться в эту папку",
                            bg=self.card_white, fg='#666666',
                            font=('Segoe UI', 9))
        info_label.pack(anchor='w')
        
        # Автоматические обновления
        self.auto_update_var = tk.BooleanVar(value=self.settings["auto_update"])
        update_check = tk.Checkbutton(downloads_frame, text="Автоматически проверять обновления", 
                                    variable=self.auto_update_var,
                                    bg=self.card_white, fg='#000000',
                                    font=('Segoe UI', 10))
        update_check.pack(anchor='w', pady=15)
        
        # Кнопка сохранения
        save_btn = tk.Button(downloads_frame, text="💾 Сохранить настройки",
                           bg=self.primary_green, fg='white',
                           font=('Segoe UI', 10, 'bold'),
                           borderwidth=0,
                           command=self.save_app_settings)
        save_btn.pack(anchor='w', pady=10)
        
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
            empty_label = tk.Label(parent, text="Приложения не найдены",
                                 bg=self.background_green, fg='#666666',
                                 font=('Segoe UI', 14))
            empty_label.pack(pady=50)
            return
            
        # Контейнер для сетки
        grid_frame = tk.Frame(parent, bg=self.background_green)
        grid_frame.pack(fill=tk.BOTH, expand=True)
        
        # Создаем сетку 2x2
        row, col = 0, 0
        max_cols = 2
        
        for app in apps:
            app_frame = self.create_app_card(grid_frame, app)
            app_frame.grid(row=row, column=col, padx=15, pady=15, sticky='nsew')
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
                
        # Настраиваем веса строк и столбцов
        for i in range(row + 1):
            grid_frame.grid_rowconfigure(i, weight=1)
        for j in range(max_cols):
            grid_frame.grid_columnconfigure(j, weight=1)
            
    def create_app_card(self, parent, app):
        """Создать карточку приложения с фиксированной высотой"""
        card_frame = tk.Frame(parent, bg=self.card_white, relief='solid', borderwidth=1)
        card_frame.grid_propagate(False)  # Запрещаем изменение размера
        card_frame.config(width=400, height=500)  # Фиксированный размер
        
        # Внутренний фрейм для содержимого
        content_frame = tk.Frame(card_frame, bg=self.card_white, padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок и рейтинг
        header_frame = tk.Frame(content_frame, bg=self.card_white)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        name_label = tk.Label(header_frame, text=app['name'], 
                            bg=self.card_white, fg=self.primary_green,
                            font=('Segoe UI', 12, 'bold'),
                            wraplength=300)  # Перенос текста
        name_label.pack(side=tk.LEFT)
        
        rating_frame = tk.Frame(header_frame, bg=self.card_white)
        rating_frame.pack(side=tk.RIGHT)
        
        rating_label = tk.Label(rating_frame, text=f"⭐ {app['rating']}", 
                              bg=self.card_white, fg='#000000',
                              font=('Segoe UI', 9))
        rating_label.pack(side=tk.LEFT)
        
        downloads_label = tk.Label(rating_frame, text=f"📥 {app['downloads']}", 
                                 bg=self.card_white, fg='#000000',
                                 font=('Segoe UI', 9))
        downloads_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Описание с фиксированной высотой
        desc_frame = tk.Frame(content_frame, bg=self.card_white)
        desc_frame.pack(fill=tk.X, pady=(0, 15))
        
        desc_text = scrolledtext.ScrolledText(desc_frame, wrap=tk.WORD, height=3, 
                                            font=('Segoe UI', 9), borderwidth=1,
                                            relief='solid', bg='#fafafa')
        desc_text.insert('1.0', app['description'])
        desc_text.config(state='disabled')
        desc_text.pack(fill=tk.X)
        
        # Особенности с фиксированной высотой
        features_frame = tk.Frame(content_frame, bg=self.card_white)
        features_frame.pack(fill=tk.X, pady=(0, 15))
        
        features_label = tk.Label(features_frame, text="Основные возможности:", 
                                bg=self.card_white, fg=self.primary_green,
                                font=('Segoe UI', 10, 'bold'))
        features_label.pack(anchor='w')
        
        # Показываем только 2-3 особенности чтобы сохранить место
        for feature in app['features'][:2]:
            feature_frame = tk.Frame(features_frame, bg=self.card_white)
            feature_frame.pack(fill=tk.X, pady=2)
            
            bullet_label = tk.Label(feature_frame, text="•", 
                                  bg=self.card_white, fg=self.primary_green,
                                  font=('Segoe UI', 9))
            bullet_label.pack(side=tk.LEFT)
            
            feature_label = tk.Label(feature_frame, text=feature, 
                                   bg=self.card_white, fg='#000000',
                                   font=('Segoe UI', 9),
                                   wraplength=300)  # Перенос текста
            feature_label.pack(side=tk.LEFT, padx=5)
            
        # Информация
        info_frame = tk.Frame(content_frame, bg=self.card_white)
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        dev_label = tk.Label(info_frame, text=f"👨‍💻 Разработчик: {app['developer']}", 
                           bg=self.card_white, fg='#000000',
                           font=('Segoe UI', 9))
        dev_label.pack(anchor='w', pady=2)
        
        size_label = tk.Label(info_frame, text=f"📦 Размер: {app['size']} • 🏷️ Версия: {app['version']}", 
                            bg=self.card_white, fg='#000000',
                            font=('Segoe UI', 9))
        size_label.pack(anchor='w', pady=2)
        
        # Кнопки действий - ВСЕГДА ВИДИМЫЕ
        actions_frame = tk.Frame(content_frame, bg=self.card_white)
        actions_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        if app['installed']:
            if app['update_available']:
                update_btn = tk.Button(actions_frame, text="🔄 Обновить", 
                                     bg=self.primary_green, fg='white',
                                     font=('Segoe UI', 10, 'bold'),
                                     borderwidth=0,
                                     command=lambda a=app: self.update_app(a))
                update_btn.pack(side=tk.LEFT, padx=(0, 10))
            else:
                run_btn = tk.Button(actions_frame, text="▶️ Запустить", 
                                  bg=self.primary_green, fg='white',
                                  font=('Segoe UI', 10, 'bold'),
                                  borderwidth=0,
                                  command=lambda a=app: self.run_app(a))
                run_btn.pack(side=tk.LEFT, padx=(0, 10))
                
            uninstall_btn = tk.Button(actions_frame, text="🗑️ Удалить", 
                                    bg='#f5f5f5', fg='#323130',
                                    font=('Segoe UI', 10),
                                    borderwidth=1,
                                    command=lambda a=app: self.uninstall_app(a))
            uninstall_btn.pack(side=tk.LEFT)
        else:
            install_btn = tk.Button(actions_frame, text="📥 Установить", 
                                  bg=self.primary_green, fg='white',
                                  font=('Segoe UI', 10, 'bold'),
                                  borderwidth=0,
                                  command=lambda a=app: self.install_app(a))
            install_btn.pack(side=tk.LEFT, padx=(0, 10))
            
            details_btn = tk.Button(actions_frame, text="👁️ Подробнее", 
                                  bg='#f5f5f5', fg='#323130',
                                  font=('Segoe UI', 10),
                                  borderwidth=1,
                                  command=lambda a=app: self.show_app_details(a))
            details_btn.pack(side=tk.LEFT)
                      
        return card_frame

    # Остальные методы остаются без изменений...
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
        header_frame = tk.Frame(details_window, bg=self.primary_green, height=90)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, text=app['name'], 
                             bg=self.primary_green, fg='white',
                             font=('Segoe UI', 18, 'bold'))
        title_label.pack(side=tk.LEFT, padx=25, pady=25)
        
        # Контент
        content_frame = tk.Frame(details_window, bg='white', padx=25, pady=25)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Рейтинг и информация
        info_frame = tk.Frame(content_frame, bg='white')
        info_frame.pack(fill=tk.X, pady=(0, 25))
        
        stats_label = tk.Label(info_frame, text=f"⭐ {app['rating']} • 📥 {app['downloads']} • 🗂️ {app['size']}", 
                             bg='white', fg='#000000',
                             font=('Segoe UI', 12))
        stats_label.pack(side=tk.LEFT)
        
        price_label = tk.Label(info_frame, text=app['price'], 
                             bg='white', fg=self.primary_green,
                             font=('Segoe UI', 14, 'bold'))
        price_label.pack(side=tk.RIGHT)
        
        # Описание
        desc_label = tk.Label(content_frame, text="Описание", 
                            bg='white', fg=self.primary_green,
                            font=('Segoe UI', 16, 'bold'))
        desc_label.pack(anchor='w', pady=(0, 10))
        
        desc_text = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD, height=4,
                                            font=('Segoe UI', 10), borderwidth=1,
                                            relief='solid')
        desc_text.insert('1.0', app['description'])
        desc_text.config(state='disabled')
        desc_text.pack(fill=tk.X, pady=(0, 25))
        
        # Особенности
        features_label = tk.Label(content_frame, text="Особенности", 
                                bg='white', fg=self.primary_green,
                                font=('Segoe UI', 16, 'bold'))
        features_label.pack(anchor='w', pady=(0, 10))
        
        features_frame = tk.Frame(content_frame, bg='white')
        features_frame.pack(fill=tk.X, pady=(0, 25))
        
        for feature in app['features']:
            feature_frame = tk.Frame(features_frame, bg='white')
            feature_frame.pack(fill=tk.X, pady=3)
            
            bullet_label = tk.Label(feature_frame, text="•", 
                                  bg='white', fg=self.primary_green,
                                  font=('Segoe UI', 10))
            bullet_label.pack(side=tk.LEFT)
            
            feature_text = tk.Label(feature_frame, text=feature, 
                                  bg='white', fg='#000000',
                                  font=('Segoe UI', 10))
            feature_text.pack(side=tk.LEFT, padx=5)
            
        # Системные требования
        req_label = tk.Label(content_frame, text="Системные требования", 
                           bg='white', fg=self.primary_green,
                           font=('Segoe UI', 16, 'bold'))
        req_label.pack(anchor='w', pady=(0, 10))
        
        req_frame = tk.Frame(content_frame, bg='white')
        req_frame.pack(fill=tk.X, pady=(0, 25))
        
        for requirement in app['requirements']:
            req_item_frame = tk.Frame(req_frame, bg='white')
            req_item_frame.pack(fill=tk.X, pady=3)
            
            req_bullet = tk.Label(req_item_frame, text="•", 
                                bg='white', fg=self.primary_green,
                                font=('Segoe UI', 10))
            req_bullet.pack(side=tk.LEFT)
            
            req_text = tk.Label(req_item_frame, text=requirement, 
                              bg='white', fg='#000000',
                              font=('Segoe UI', 10))
            req_text.pack(side=tk.LEFT, padx=5)
            
        # Кнопки действий
        actions_frame = tk.Frame(content_frame, bg='white')
        actions_frame.pack(fill=tk.X, pady=20)
        
        if app['installed']:
            run_btn = tk.Button(actions_frame, text="▶️ Запустить приложение", 
                              bg=self.primary_green, fg='white',
                              font=('Segoe UI', 10, 'bold'),
                              borderwidth=0,
                              command=lambda: [self.run_app(app), details_window.destroy()])
            run_btn.pack(side=tk.LEFT, padx=(0, 15))
            
            uninstall_btn = tk.Button(actions_frame, text="🗑️ Удалить", 
                                    bg='#f5f5f5', fg='#323130',
                                    font=('Segoe UI', 10),
                                    borderwidth=1,
                                    command=lambda: [self.uninstall_app(app), details_window.destroy()])
            uninstall_btn.pack(side=tk.LEFT)
        else:
            install_btn = tk.Button(actions_frame, text="📥 Установить приложение", 
                                  bg=self.primary_green, fg='white',
                                  font=('Segoe UI', 10, 'bold'),
                                  borderwidth=0,
                                  command=lambda: [self.install_app(app), details_window.destroy()])
            install_btn.pack(side=tk.LEFT)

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
                    threading.Event().wait(0.02)
                
                # Создаем файл приложения в папке установки
                target_path = os.path.join(install_dir, app['original_path'])
                
                # Если исходный файл существует, копируем его
                if os.path.exists(app['original_path']):
                    shutil.copy2(app['original_path'], target_path)
                    print(f"Файл скопирован из {app['original_path']} в {target_path}")
                else:
                    # Создаем рабочий файл приложения
                    if app['id'] == 'dexter_assistant':
                        # Создаем упрощенную версию Декстера
                        dexter_code = '''import tkinter as tk
from tkinter import messagebox
import sys
import os

class SimpleDexter:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Декстер 5.0 - Упрощенная версия")
        self.root.geometry("400x300")
        self.root.configure(bg='#2d2d2d')
        
        # Заголовок
        title_label = tk.Label(self.root, text="🎤 Декстер 5.0", 
                              font=('Arial', 20, 'bold'),
                              fg='#ff4444', bg='#2d2d2d')
        title_label.pack(pady=20)
        
        # Сообщение
        msg_label = tk.Label(self.root, 
                            text="Это упрощенная версия голосового помощника.\\nПолная версия требует установки дополнительных библиотек.",
                            font=('Arial', 12),
                            fg='white', bg='#2d2d2d',
                            justify=tk.CENTER)
        msg_label.pack(pady=20)
        
        # Кнопки
        btn_frame = tk.Frame(self.root, bg='#2d2d2d')
        btn_frame.pack(pady=30)
        
        tk.Button(btn_frame, text="🎮 Запустить игру", 
                 command=self.launch_game,
                 bg='#ff4444', fg='white',
                 font=('Arial', 12),
                 padx=20, pady=10).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="❌ Выход", 
                 command=self.root.quit,
                 bg='#666666', fg='white',
                 font=('Arial', 12),
                 padx=20, pady=10).pack(side=tk.LEFT, padx=10)
    
    def launch_game(self):
        """Запуск игры"""
        messagebox.showinfo("Запуск", "Функция запуска игр будет доступна в полной версии!")
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = SimpleDexter()
    app.run()
'''
                        with open(target_path, 'w', encoding='utf-8') as f:
                            f.write(dexter_code)
                    elif app['id'] == 'sergey_assistant':
                        # Создаем упрощенную версию Сергея
                        sergey_code = '''import tkinter as tk
from tkinter import messagebox

class SimpleSergey:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Сергей 3.0 - Упрощенная версия")
        self.root.geometry("400x250")
        self.root.configure(bg='#1a1a1a')
        
        title_label = tk.Label(self.root, text="⚡ Голосовой помощник Сергей", 
                              font=('Arial', 16, 'bold'),
                              fg='#4CAF50', bg='#1a1a1a')
        title_label.pack(pady=30)
        
        msg_label = tk.Label(self.root, 
                            text="Упрощенная версия помощника.\\nУстановите полную версию для всех функций.",
                            font=('Arial', 12),
                            fg='white', bg='#1a1a1a')
        msg_label.pack(pady=20)
        
        tk.Button(self.root, text="Запустить", 
                 command=self.start,
                 bg='#4CAF50', fg='white',
                 font=('Arial', 12),
                 padx=30, pady=10).pack(pady=20)
    
    def start(self):
        messagebox.showinfo("Сергей", "Помощник Сергей активирован! (Упрощенная версия)")
    
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = SimpleSergey()
    app.run()
'''
                        with open(target_path, 'w', encoding='utf-8') as f:
                            f.write(sergey_code)
                    else:
                        # Создаем заглушку для других приложений
                        with open(target_path, 'w', encoding='utf-8') as f:
                            f.write(f'''import tkinter as tk
from tkinter import messagebox

root = tk.Tk()
root.title("{app['name']}")
root.geometry("300x200")
root.configure(bg='#f0f0f0')

label = tk.Label(root, text="{app['name']}\\\\nУспешно установлен!", 
                font=('Arial', 14), bg='#f0f0f0')
label.pack(expand=True)

messagebox.showinfo("Успех", "{app['name']} успешно установлен и готов к работе!")

root.mainloop()
''')
                    print(f"Создан новый файл: {target_path}")
                
                # Устанавливаем приложение
                app['installed'] = True
                app['file_path'] = target_path
                
                self.update_status(f"{app['name']} успешно установлен в {install_dir}!")
                self.progress_bar.pack_forget()
                
                self.root.after(0, lambda: messagebox.showinfo("Успех", 
                    f"{app['name']} успешно установлен!\\nПапка: {install_dir}"))
                self.root.after(0, self.show_installed)
                
            except Exception as e:
                error_msg = f"Ошибка установки: {str(e)}\n{traceback.format_exc()}"
                print(error_msg)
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
                # Удаляем файл приложения из папки установки
                install_path = os.path.join(self.settings["download_path"], app['original_path'])
                if os.path.exists(install_path):
                    os.remove(install_path)
                    print(f"Файл удален: {install_path}")
                
                app['installed'] = False
                app['file_path'] = app['original_path']
                
                self.update_status(f"{app['name']} удален")
                self.show_installed()
            except Exception as e:
                error_msg = f"Ошибка удаления: {str(e)}\n{traceback.format_exc()}"
                print(error_msg)
                messagebox.showerror("Ошибка", f"Ошибка удаления: {str(e)}")
            
    def update_app(self, app):
        """Обновить приложение"""
        self.update_status(f"Обновление {app['name']}...")
        self.progress_bar.pack(side=tk.RIGHT, padx=10, pady=2)
        self.progress_var.set(0)
        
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
            # Определяем путь к файлу для запуска
            file_to_run = None
            
            # Сначала проверяем установленную версию
            install_path = os.path.join(self.settings["download_path"], app['original_path'])
            if os.path.exists(install_path):
                file_to_run = install_path
                print(f"Запуск установленной версии: {file_to_run}")
            # Затем проверяем оригинальный файл
            elif os.path.exists(app['original_path']):
                file_to_run = app['original_path']
                print(f"Запуск оригинальной версии: {file_to_run}")
            else:
                messagebox.showerror("Ошибка", f"Файл приложения не найден!")
                app['installed'] = False
                self.update_status("Файл приложения не найден")
                return
            
            # Запускаем приложение
            print(f"Запуск: {sys.executable} {file_to_run}")
            process = subprocess.Popen([sys.executable, file_to_run])
            self.update_status(f"{app['name']} запущен (PID: {process.pid})")
            
        except Exception as e:
            error_msg = f"Ошибка запуска: {str(e)}\n{traceback.format_exc()}"
            print(error_msg)
            messagebox.showerror("Ошибка", f"Не удалось запустить {app['name']}: {str(e)}")
            self.update_status("Ошибка запуска приложения")
            
    def search_apps(self):
        """Поиск приложений"""
        query = self.search_var.get().lower()
        if not query or query == "поиск приложений...":
            self.show_home()
            return
            
        self.clear_content()
        
        title_label = tk.Label(self.content_frame, text=f"Результаты поиска: '{query}'", 
                              bg=self.background_green, fg=self.primary_green,
                              font=('Segoe UI', 24, 'bold'))
        title_label.pack(anchor='w', pady=(0, 30))
        
        # Фильтруем приложения по запросу
        filtered_apps = []
        for app in self.apps.values():
            if (query in app['name'].lower() or 
                query in app['description'].lower() or 
                query in app['category'].lower()):
                filtered_apps.append(app)
        
        # Создаем контейнер для сетки приложений
        apps_container = tk.Frame(self.content_frame, bg=self.background_green)
        apps_container.pack(fill=tk.BOTH, expand=True)
        
        self.create_apps_grid(apps_container, filtered_apps)
        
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
    try:
        store = VoiceAppsStore()
        store.run()
    except Exception as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Критическая ошибка запуска", 
                           f"Не удалось запустить 99SQUAD STUDIO:\n{str(e)}")
        root.destroy()
        print(f"CRITICAL ERROR: {traceback.format_exc()}")