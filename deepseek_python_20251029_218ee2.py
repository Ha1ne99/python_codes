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
        
        # Кнопка Telegram
        tg_button = tk.Button(header_frame, text="📢 Наш Telegram", 
                            bg=self.primary_color, fg='black',
                            font=('Segoe UI', 10, 'bold'),
                            borderwidth=0,
                            relief='flat',
                            padx=15,
                            pady=6,
                            command=self.open_telegram)
        tg_button.pack(side=tk.RIGHT, padx=20, pady=18)

    def open_telegram(self):
        webbrowser.open("https://t.me/deveddevedsquad")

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
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, 
                                           mode='determinate', length=200)

    def setup_apps_data(self):
        self.apps = {
            "auto_clicker": {
                "id": "auto_clicker",
                "name": "🖱️ Авто Кликер",
                "version": "1.0.0",
                "description": "Мощный автоматический кликер для автоматизации повторяющихся задач. Программа позволяет настраивать автоматические клики в указанных координатах с заданным интервалом, идеально подходит для игр, тестирования и автоматизации рутинных операций.",
                "category": "Автоматизация",
                "rating": 4.7,
                "downloads": "12K+",
                "size": "45 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "Настраиваемые интервалы кликов",
                    "Горячие клавиши для быстрого управления",
                    "Точное позиционирование курсора",
                    "Несколько режимов кликов (одиночные, множественные)"
                ],
                "requirements": ["Windows 10/11", "2GB RAM"],
                "file_name": "auto_clicker.exe",
                "gdrive_url": "https://drive.google.com/file/d/12sdKr3gYontrw9uPpp1EBlhXi2OiuiMw/view?usp=sharing",
                "gdrive_id": "12sdKr3gYontrw9uPpp1EBlhXi2OiuiMw",
                "installed": False,
                "update_available": False
            },
            "voice_typing": {
                "id": "voice_typing",
                "name": "🎤 Голосовой Ввод",
                "version": "1.2.0",
                "description": "Продвинутая система голосового ввода текста на русском языке с искусственным интеллектом. Приложение использует современные нейросетевые модели для точного распознавания речи, автоматической расстановки пунктуации и форматирования текста.",
                "category": "Голосовой ввод",
                "rating": 4.8,
                "downloads": "15K+",
                "size": "85 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "Распознавание русской речи с точностью 95%+",
                    "Автоматическая пунктуация и форматирование", 
                    "Голосовые команды и горячие клавиши"
                ],
                "requirements": ["Windows 10/11", "Микрофон", "4GB RAM"],
                "file_name": "voice_typing.exe",
                "gdrive_url": "https://drive.google.com/file/d/1WV33LsPVQ6LhqVLRVvuHmb2OiKns2_Sm/view?usp=sharing",
                "gdrive_id": "1WV33LsPVQ6LhqVLRVvuHmb2OiKns2_Sm",
                "installed": False,
                "update_available": False
            },
            "sergey_assistant": {
                "id": "sergey_assistant", 
                "name": "⚡ Помощник Сергей",
                "version": "3.2.0",
                "description": "Умный голосовой помощник премиум-класса с расширенными возможностями управления играми, приложениями и системой.",
                "category": "Голосовые помощники",
                "rating": 4.9,
                "downloads": "25K+", 
                "size": "156 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "Управление 100+ играми и приложениями",
                    "Голосовой поиск и навигация",
                    "Системные команды и автоматизация"
                ],
                "requirements": ["Windows 10/11", "Микрофон", "8GB RAM"],
                "file_name": "sergey_assistant.exe",
                "gdrive_url": "https://drive.google.com/file/d/1TRPQD4QbWOMMRHNTmQ0XsH0fjzhXV4_q/view?usp=sharing",
                "gdrive_id": "1TRPQD4QbWOMMRHNTmQ0XsH0fjzhXV4_q",
                "installed": False,
                "update_available": False
            },
            "dexter_assistant": {
                "id": "dexter_assistant", 
                "name": "🎤 Помощник Декстер",
                "version": "2.5.0",
                "description": "Мощнейший голосовой помощник с искусственным интеллектом для профессионального использования.",
                "category": "Голосовые помощники",
                "rating": 4.9,
                "downloads": "35K+", 
                "size": "289 MB",
                "developer": "99SQUAD STUDIO",
                "price": "Бесплатно",
                "features": [
                    "Управление 500+ играми и приложениями",
                    "Интеграция с умным домом и IoT",
                    "Контекстное понимание команд"
                ],
                "requirements": ["Windows 10/11", "Микрофон", "16GB RAM", "SSD"],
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
        self.clear_content()
        
        title_frame = tk.Frame(self.content_frame, bg=self.background_dark)
        title_frame.pack(fill=tk.X, pady=(0, 25))
        
        title_label = tk.Label(title_frame, text="⚙️ Настройки", 
                              bg=self.background_dark, fg=self.text_primary,
                              font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 8))
        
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
        
        # Описание
        desc_frame = tk.Frame(card_frame, bg=self.card_color)
        desc_frame.pack(fill=tk.X, pady=(0, 15))
        
        desc_text = tk.Text(desc_frame, wrap=tk.WORD, height=3,
                          font=('Segoe UI', 9),
                          bg=self.background_light, fg=self.text_primary,
                          insertbackground=self.text_primary,
                          borderwidth=0,
                          relief='flat',
                          padx=10,
                          pady=8)
        desc_text.insert('1.0', app['description'])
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
            details_window.geometry("800x600")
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
            main_container.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)
            
            canvas = tk.Canvas(main_container, bg=self.background_dark, highlightthickness=0)
            scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg=self.background_dark)
            
            scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Заголовок
            title_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            title_frame.pack(fill=tk.X, pady=(0, 20))
            
            title_label = tk.Label(title_frame, text=app['name'], 
                                 bg=self.background_dark, fg=self.text_primary,
                                 font=('Segoe UI', 22, 'bold'))
            title_label.pack(anchor='w', pady=(0, 8))
            
            # Мета-информация
            meta_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            meta_frame.pack(fill=tk.X, pady=(0, 20))
            
            meta_text = (f"📦 Версия: {app['version']} • Размер: {app['size']} • "
                        f"⭐ Рейтинг: {app['rating']} • 📥 Загрузок: {app['downloads']}")
            meta_label = tk.Label(meta_frame, text=meta_text,
                                bg=self.background_dark, fg=self.text_secondary,
                                font=('Segoe UI', 11))
            meta_label.pack(anchor='w')
            
            # Разработчик и категория
            dev_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            dev_frame.pack(fill=tk.X, pady=(0, 20))
            
            dev_text = f"👤 Разработчик: {app['developer']} • 🏷️ Категория: {app['category']}"
            dev_label = tk.Label(dev_frame, text=dev_text,
                               bg=self.background_dark, fg=self.text_secondary,
                               font=('Segoe UI', 11))
            dev_label.pack(anchor='w')
            
            # Описание
            desc_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            desc_frame.pack(fill=tk.X, pady=(0, 20))
            
            desc_label = tk.Label(desc_frame, text="📝 Описание:", 
                                bg=self.background_dark, fg=self.text_primary,
                                font=('Segoe UI', 14, 'bold'))
            desc_label.pack(anchor='w', pady=(0, 10))
            
            desc_text = tk.Text(desc_frame, wrap=tk.WORD, height=6,
                              font=('Segoe UI', 10),
                              bg=self.background_light, fg=self.text_primary,
                              insertbackground=self.text_primary,
                              borderwidth=0,
                              relief='flat',
                              padx=12,
                              pady=10)
            desc_text.insert('1.0', app['description'])
            desc_text.config(state='disabled')
            desc_text.pack(fill=tk.X)
            
            # Особенности
            features_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            features_frame.pack(fill=tk.X, pady=(0, 20))
            
            features_label = tk.Label(features_frame, text="✨ Особенности:", 
                                    bg=self.background_dark, fg=self.text_primary,
                                    font=('Segoe UI', 14, 'bold'))
            features_label.pack(anchor='w', pady=(0, 10))
            
            for feature in app['features']:
                feature_frame = tk.Frame(features_frame, bg=self.background_dark)
                feature_frame.pack(fill=tk.X, pady=(0, 5))
                
                feature_marker = tk.Label(feature_frame, text="•", 
                                        bg=self.background_dark, fg=self.primary_color,
                                        font=('Segoe UI', 12))
                feature_marker.pack(side=tk.LEFT, padx=(0, 8))
                
                feature_text = tk.Label(feature_frame, text=feature,
                                      bg=self.background_dark, fg=self.text_primary,
                                      font=('Segoe UI', 10),
                                      justify='left')
                feature_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            # Системные требования
            req_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            req_frame.pack(fill=tk.X, pady=(0, 20))
            
            req_label = tk.Label(req_frame, text="⚙️ Системные требования:", 
                               bg=self.background_dark, fg=self.text_primary,
                               font=('Segoe UI', 14, 'bold'))
            req_label.pack(anchor='w', pady=(0, 10))
            
            for requirement in app['requirements']:
                req_item_frame = tk.Frame(req_frame, bg=self.background_dark)
                req_item_frame.pack(fill=tk.X, pady=(0, 5))
                
                req_marker = tk.Label(req_item_frame, text="•", 
                                    bg=self.background_dark, fg=self.text_secondary,
                                    font=('Segoe UI', 12))
                req_marker.pack(side=tk.LEFT, padx=(0, 8))
                
                req_text = tk.Label(req_item_frame, text=requirement,
                                  bg=self.background_dark, fg=self.text_secondary,
                                  font=('Segoe UI', 10))
                req_text.pack(side=tk.LEFT)
            
            # Кнопки действий
            actions_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            actions_frame.pack(fill=tk.X, pady=(20, 0))
            
            if app['installed']:
                run_btn = tk.Button(actions_frame, text="▶ Запустить приложение", 
                                  bg=self.primary_color, fg='black',
                                  font=('Segoe UI', 12, 'bold'),
                                  borderwidth=0,
                                  relief='flat',
                                  padx=25,
                                  pady=12,
                                  command=lambda a=app: [details_window.destroy(), self.run_app(a)])
                run_btn.pack(side=tk.LEFT, padx=(0, 15))
                
                uninstall_btn = tk.Button(actions_frame, text="🗑 Удалить приложение", 
                                        bg=self.background_light, fg=self.text_primary,
                                        font=('Segoe UI', 12),
                                        borderwidth=0,
                                        relief='flat',
                                        padx=20,
                                        pady=12,
                                        command=lambda a=app: [details_window.destroy(), self.uninstall_app(a)])
                uninstall_btn.pack(side=tk.LEFT)
            else:
                install_btn = tk.Button(actions_frame, text="📥 Установить приложение", 
                                      bg=self.primary_color, fg='black',
                                      font=('Segoe UI', 12, 'bold'),
                                      borderwidth=0,
                                      relief='flat',
                                      padx=25,
                                      pady=12,
                                      command=lambda a=app: [details_window.destroy(), self.install_app(a)])
                install_btn.pack(side=tk.LEFT)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            def on_mousewheel(event):
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            canvas.bind("<MouseWheel>", on_mousewheel)
            
        except Exception as e:
            self.show_error_message("Ошибка при показе деталей", str(e))

    def run_app(self, app):
        """Запуск установленного приложения"""
        try:
            app_path = os.path.join(self.settings["download_path"], app['file_name'])
            
            if not os.path.exists(app_path):
                messagebox.showerror("Ошибка", f"Приложение {app['name']} не найдено по пути:\n{app_path}")
                return
            
            self.update_status(f"Запуск {app['name']}...")
            
            def run_in_thread():
                try:
                    subprocess.Popen([app_path], cwd=self.settings["download_path"])
                    self.root.after(0, lambda: self.update_status(f"{app['name']} запущен"))
                except Exception as e:
                    self.root.after(0, lambda: self.show_error_message("Ошибка запуска", str(e)))
                    self.root.after(0, lambda: self.update_status("Ошибка запуска"))
            
            threading.Thread(target=run_in_thread, daemon=True).start()
            
        except Exception as e:
            self.show_error_message("Ошибка запуска", str(e))

    def uninstall_app(self, app):
        """Удаление приложения"""
        try:
            app_path = os.path.join(self.settings["download_path"], app['file_name'])
            
            if not os.path.exists(app_path):
                messagebox.showerror("Ошибка", f"Приложение {app['name']} не найдено")
                return
            
            result = messagebox.askyesno(
                "Подтверждение удаления", 
                f"Вы уверены, что хотите удалить {app['name']}?\n\n"
                f"Файл: {app['file_name']}"
            )
            
            if result:
                self.update_status(f"Удаление {app['name']}...")
                
                def uninstall_in_thread():
                    try:
                        os.remove(app_path)
                        self.root.after(0, lambda: self.update_status(f"{app['name']} удален"))
                        self.root.after(0, lambda: messagebox.showinfo("Успех", f"{app['name']} успешно удален!"))
                        self.root.after(0, self.update_apps_installation_status)
                        self.root.after(0, self.refresh_current_view)
                    except Exception as e:
                        self.root.after(0, lambda: self.show_error_message("Ошибка удаления", str(e)))
                        self.root.after(0, lambda: self.update_status("Ошибка удаления"))
                
                threading.Thread(target=uninstall_in_thread, daemon=True).start()
                
        except Exception as e:
            self.show_error_message("Ошибка удаления", str(e))

    def refresh_current_view(self):
        """Обновление текущего представления"""
        if hasattr(self, 'current_view_method'):
            self.current_view_method()

    def install_app(self, app):
        """Установка приложения"""
        try:
            self.update_status(f"Начало загрузки {app['name']}...")
            self.progress_bar.pack(side=tk.RIGHT, padx=20, pady=3)
            
            def download_in_thread():
                try:
                    # Создаем папку для загрузки если её нет
                    os.makedirs(self.settings["download_path"], exist_ok=True)
                    
                    download_path = os.path.join(self.settings["download_path"], app['file_name'])
                    
                    # Пробуем разные методы скачивания
                    success = False
                    
                    # Метод 1: GDown (если доступен)
                    if self.gdown_available:
                        try:
                            import gdown
                            self.root.after(0, lambda: self.update_status(f"Скачивание через GDown..."))
                            
                            url = f"https://drive.google.com/uc?id={app['gdrive_id']}"
                            gdown.download(url, download_path, quiet=False, fuzzy=True)
                            
                            if os.path.exists(download_path):
                                success = True
                                self.root.after(0, lambda: self.update_status(f"Загрузка завершена!"))
                            else:
                                self.root.after(0, lambda: self.update_status("GDown не удался, пробуем другой метод..."))
                        except Exception as e:
                            print(f"GDown error: {e}")
                            self.root.after(0, lambda: self.update_status("GDown не удался, пробуем другой метод..."))
                    
                    # Метод 2: Резервный метод через requests
                    if not success:
                        try:
                            self.root.after(0, lambda: self.update_status(f"Скачивание через резервный метод..."))
                            
                            # Используем прямой URL для скачивания
                            download_url = f"https://drive.google.com/uc?export=download&id={app['gdrive_id']}"
                            
                            session = requests.Session()
                            response = session.get(download_url, stream=True)
                            
                            # Обрабатываем подтверждение для больших файлов
                            for key, value in response.cookies.items():
                                if key.startswith('download_warning'):
                                    download_url = f"https://drive.google.com/uc?export=download&confirm={value}&id={app['gdrive_id']}"
                                    response = session.get(download_url, stream=True)
                                    break
                            
                            total_size = int(response.headers.get('content-length', 0))
                            downloaded_size = 0
                            
                            with open(download_path, 'wb') as f:
                                for chunk in response.iter_content(chunk_size=8192):
                                    if chunk:
                                        f.write(chunk)
                                        downloaded_size += len(chunk)
                                        
                                        if total_size > 0:
                                            progress = (downloaded_size / total_size) * 100
                                            self.root.after(0, lambda p=progress: self.progress_var.set(p))
                            
                            if os.path.exists(download_path):
                                success = True
                                self.root.after(0, lambda: self.update_status(f"Загрузка завершена!"))
                            else:
                                self.root.after(0, lambda: self.update_status("Резервный метод не удался"))
                                
                        except Exception as e:
                            print(f"Requests download error: {e}")
                            self.root.after(0, lambda: self.update_status("Ошибка загрузки"))
                    
                    # Завершение
                    self.root.after(0, lambda: self.progress_bar.pack_forget())
                    self.root.after(0, lambda: self.progress_var.set(0))
                    
                    if success:
                        self.root.after(0, lambda: messagebox.showinfo("Успех", f"{app['name']} успешно установлен!"))
                        self.root.after(0, lambda: self.update_apps_installation_status())
                        self.root.after(0, self.refresh_current_view)
                    else:
                        self.root.after(0, lambda: messagebox.showerror("Ошибка", 
                                                                      f"Не удалось скачать {app['name']}.\n"
                                                                      f"Попробуйте позже или проверьте подключение к интернету."))
                        
                except Exception as e:
                    self.root.after(0, lambda: self.progress_bar.pack_forget())
                    self.root.after(0, lambda: self.progress_var.set(0))
                    self.root.after(0, lambda: self.show_error_message("Ошибка загрузки", str(e)))
                    self.root.after(0, lambda: self.update_status("Ошибка загрузки"))
            
            threading.Thread(target=download_in_thread, daemon=True).start()
            
        except Exception as e:
            self.show_error_message("Ошибка установки", str(e))
            self.progress_bar.pack_forget()
            self.progress_var.set(0)

    def update_status(self, message):
        """Обновление статусной строки"""
        try:
            self.status_label.config(text=message)
            self.root.update_idletasks()
        except:
            pass

    def run(self):
        """Запуск приложения"""
        try:
            self.root.mainloop()
        except Exception as e:
            self.show_error_message("Критическая ошибка", str(e))

if __name__ == "__main__":
    try:
        app = VoiceAppsStore()
        app.run()
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        traceback.print_exc()
        input("Нажмите Enter для выхода...")