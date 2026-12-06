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
import re

class VoiceAppsStore:
    def __init__(self):
        try:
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
            
            self.setup_styles()
            self.root.eval('tk::PlaceWindow . center')
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            
            self.create_header()
            self.create_main_container()
            self.create_status_bar()
            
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
                "mega_url": "https://mega.nz/file/CQp1iSpZ#-Mt8KNR0UVZzQvR9WN5cQKvlVjlIfpRb48XlF4OgRz8",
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
                "mega_url": "https://mega.nz/file/XA4gzaRK#P948m6Tik36taloe8UOFOzPlgVDqhUddgdI3OTZBv1I",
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
                "mega_url": "https://mega.nz/file/uIxQ3Rzb#wAWhxfzT4pMXqL7U_n8PMAtRpig2jChCfdW5JSEoVNI",
                "installed": False,
                "update_available": False
            }
        }
        self.filtered_apps = self.apps.copy()
        
    def check_if_installed(self, filename):
        install_path = os.path.join(self.settings["download_path"], filename)
        return os.path.exists(install_path)
        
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
        card_frame = tk.Frame(parent, bg=self.card_color, relief='flat', padx=25, pady=20)
        
        header_frame = tk.Frame(card_frame, bg=self.card_color)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        name_label = tk.Label(header_frame, text=app['name'], 
                            bg=self.card_color, fg=self.text_primary,
                            font=('Segoe UI', 14, 'bold'))
        name_label.pack(side=tk.LEFT)
        
        rating_frame = tk.Frame(header_frame, bg=self.card_color)
        rating_frame.pack(side=tk.RIGHT)
        
        rating_label = tk.Label(rating_frame, text=f"⭐ {app['rating']}", 
                              bg=self.card_color, fg=self.text_primary,
                              font=('Segoe UI', 10))
        rating_label.pack(side=tk.LEFT)
        
        desc_frame = tk.Frame(card_frame, bg=self.card_color)
        desc_frame.pack(fill=tk.X, pady=(0, 15))
        
        desc_text = tk.Text(desc_frame, wrap=tk.WORD, height=4,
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
        
        info_frame = tk.Frame(card_frame, bg=self.card_color)
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        size_label = tk.Label(info_frame, text=f"📦 {app['size']} • 🏷️ v{app['version']} • 👤 {app['developer']}", 
                            bg=self.card_color, fg=self.text_secondary,
                            font=('Segoe UI', 9))
        size_label.pack(anchor='w')
        
        actions_frame = tk.Frame(card_frame, bg=self.card_color)
        actions_frame.pack(fill=tk.X)
        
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
                      
        return card_frame

    def download_method_1_direct_api(self, mega_url, target_path):
        """Метод 1: Прямое скачивание через MEGA API"""
        try:
            self.update_status("Метод 1: Прямое API...")
            
            # Парсим URL MEGA
            if '#' not in mega_url:
                return False
                
            file_id = mega_url.split('/file/')[1].split('#')[0]
            file_key = mega_url.split('#')[1]
            
            # Получаем информацию о файле
            api_url = "https://g.api.mega.co.nz/cs"
            payload = [{"a": "g", "g": 1, "p": file_id}]
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Content-Type': 'application/json'
            }
            
            session = requests.Session()
            response = session.post(api_url, json=payload, headers=headers, timeout=30)
            
            if response.status_code != 200:
                return False
                
            file_data = response.json()[0]
            
            # Пробуем скачать через разные эндпоинты
            download_urls = [
                f"https://mega.nz/#!{file_id}!{file_key}",
                f"https://mega.nz/file/{file_id}#{file_key}",
                f"https://mega.nz/#!{file_id}!{file_key}?download=1"
            ]
            
            for download_url in download_urls:
                try:
                    response = session.get(download_url, stream=True, headers=headers, timeout=60)
                    if response.status_code == 200:
                        total_size = int(response.headers.get('content-length', 0))
                        downloaded = 0
                        
                        with open(target_path, 'wb') as f:
                            for chunk in response.iter_content(chunk_size=8192):
                                if chunk:
                                    f.write(chunk)
                                    downloaded += len(chunk)
                                    if total_size > 0:
                                        progress = (downloaded / total_size) * 100
                                        self.progress_var.set(progress)
                        
                        # Проверяем размер файла
                        if os.path.exists(target_path) and os.path.getsize(target_path) > 1024 * 1024:
                            return True
                except:
                    continue
                    
            return False
            
        except Exception as e:
            print(f"Метод 1 ошибка: {e}")
            return False

    def download_method_2_public_link(self, mega_url, target_path):
        """Метод 2: Скачивание через публичные ссылки с обходом"""
        try:
            self.update_status("Метод 2: Публичная ссылка...")
            
            # Используем альтернативные сервисы для скачивания MEGA
            services = [
                f"https://megadl?url={mega_url}",
                f"https://online-downloader.com/download?url={mega_url}",
            ]
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': '*/*'
            }
            
            session = requests.Session()
            
            for service_url in services:
                try:
                    response = session.get(service_url, headers=headers, stream=True, timeout=60)
                    if response.status_code == 200:
                        total_size = int(response.headers.get('content-length', 0))
                        downloaded = 0
                        
                        with open(target_path, 'wb') as f:
                            for chunk in response.iter_content(chunk_size=8192):
                                if chunk:
                                    f.write(chunk)
                                    downloaded += len(chunk)
                                    if total_size > 0:
                                        progress = (downloaded / total_size) * 100
                                        self.progress_var.set(progress)
                        
                        if os.path.exists(target_path) and os.path.getsize(target_path) > 1024 * 1024:
                            return True
                except:
                    continue
                    
            return False
            
        except Exception as e:
            print(f"Метод 2 ошибка: {e}")
            return False

    def download_method_3_browser_automation(self, mega_url, target_path):
        """Метод 3: Автоматическое скачивание через браузер"""
        try:
            self.update_status("Метод 3: Браузер...")
            
            # Создаем временную папку
            temp_dir = tempfile.mkdtemp()
            
            # Открываем MEGA в браузере
            webbrowser.open(mega_url)
            
            # Ждем немного
            time.sleep(3)
            
            messagebox.showinfo(
                "Скачивание через браузер",
                "1. MEGA открыт в браузере\n"
                "2. Нажмите 'Download' в браузере\n" 
                "3. Дождитесь завершения загрузки\n"
                "4. Нажмите OK и выберите файл\n\n"
                "Файл будет автоматически скопирован"
            )
            
            # Ждем загрузки и находим файл
            download_dirs = [
                os.path.expanduser("~/Downloads"),
                os.path.expanduser("~/Desktop"),
                temp_dir
            ]
            
            max_wait = 120  # 2 минуты максимум
            start_time = time.time()
            
            while time.time() - start_time < max_wait:
                for dir_path in download_dirs:
                    if os.path.exists(dir_path):
                        for filename in os.listdir(dir_path):
                            file_path = os.path.join(dir_path, filename)
                            if os.path.isfile(file_path):
                                file_size = os.path.getsize(file_path)
                                # Ищем большой файл (больше 1MB)
                                if file_size > 1024 * 1024:
                                    shutil.copy2(file_path, target_path)
                                    # Очищаем временную папку
                                    shutil.rmtree(temp_dir, ignore_errors=True)
                                    return True
                
                time.sleep(5)  # Проверяем каждые 5 секунд
            
            # Если автоматически не нашли, просим выбрать вручную
            file_path = filedialog.askopenfilename(
                title="Выберите скачанный файл",
                initialdir=os.path.expanduser("~/Downloads"),
                filetypes=[("EXE files", "*.exe"), ("All files", "*.*")]
            )
            
            if file_path and os.path.exists(file_path):
                shutil.copy2(file_path, target_path)
                shutil.rmtree(temp_dir, ignore_errors=True)
                return True
                
            shutil.rmtree(temp_dir, ignore_errors=True)
            return False
            
        except Exception as e:
            print(f"Метод 3 ошибка: {e}")
            return False

    def install_app(self, app):
        self.update_status(f"Установка {app['name']}...")
        self.progress_bar.pack(side=tk.RIGHT, padx=15, pady=3)
        self.progress_var.set(0)
        
        def install_thread():
            try:
                install_dir = self.settings["download_path"]
                if not os.path.exists(install_dir):
                    os.makedirs(install_dir)
                
                target_path = os.path.join(install_dir, app['file_name'])
                
                # Пробуем все методы по очереди
                methods = [
                    self.download_method_1_direct_api,
                    self.download_method_2_public_link, 
                    self.download_method_3_browser_automation
                ]
                
                success = False
                for i, method in enumerate(methods):
                    self.update_status(f"Попытка {i+1}/3...")
                    success = method(app['mega_url'], target_path)
                    if success:
                        break
                    time.sleep(2)  # Пауза между попытками
                
                if success:
                    # Проверяем размер файла
                    file_size = os.path.getsize(target_path)
                    file_size_mb = file_size / (1024 * 1024)
                    
                    if file_size > 1024 * 1024:  # больше 1MB
                        app['installed'] = True
                        self.root.after(0, lambda: self.update_status(f"{app['name']} установлен! ({file_size_mb:.1f} MB)"))
                        self.root.after(0, lambda: self.progress_bar.pack_forget())
                        self.root.after(0, lambda: messagebox.showinfo("Успех", f"{app['name']} успешно установлен!\nРазмер: {file_size_mb:.1f} MB"))
                        self.root.after(0, self.show_home)
                    else:
                        os.remove(target_path)
                        raise Exception(f"Файл слишком маленький: {file_size} байт")
                else:
                    raise Exception("Все методы скачивания не сработали")
                
            except Exception as e:
                error_msg = f"Ошибка установки: {str(e)}\n{traceback.format_exc()}"
                print(error_msg)
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка установки: {str(e)}"))
                self.root.after(0, lambda: self.progress_bar.pack_forget())
                self.root.after(0, lambda: self.update_status("Ошибка установки"))
            
        threading.Thread(target=install_thread, daemon=True).start()
        
    def uninstall_app(self, app):
        result = messagebox.askyesno("Подтверждение", f"Удалить {app['name']}?")
        if result:
            try:
                install_path = os.path.join(self.settings["download_path"], app['file_name'])
                if os.path.exists(install_path):
                    os.remove(install_path)
                
                app['installed'] = False
                self.update_status(f"{app['name']} удален")
                self.show_home()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка удаления: {str(e)}")
            
    def run_app(self, app):
        self.update_status(f"Запуск {app['name']}...")
        
        try:
            install_path = os.path.join(self.settings["download_path"], app['file_name'])
            if os.path.exists(install_path):
                subprocess.Popen([install_path])
                self.update_status(f"{app['name']} запущен")
            else:
                messagebox.showerror("Ошибка", f"Файл {app['file_name']} не найден!")
                app['installed'] = False
                self.update_status("Файл не найден")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось запустить {app['name']}: {str(e)}")
            self.update_status("Ошибка запуска")
            
    def show_installed(self):
        self.clear_content()
        
        title_label = tk.Label(self.content_frame, text="📥 Установленные приложения", 
                              bg=self.background_dark, fg=self.text_primary,
                              font=('Segoe UI', 18, 'bold'))
        title_label.pack(anchor='w', pady=(0, 25))
        
        for app in self.apps.values():
            app['installed'] = self.check_if_installed(app['file_name'])
        
        installed_apps = [app for app in self.apps.values() if app['installed']]
        
        if installed_apps:
            scroll_container = tk.Frame(self.content_frame, bg=self.background_dark)
            scroll_container.pack(fill=tk.BOTH, expand=True)
            
            for app in installed_apps:
                app_frame = self.create_app_card(scroll_container, app)
                app_frame.pack(fill=tk.X, pady=10)
        else:
            empty_frame = tk.Frame(self.content_frame, bg=self.background_dark)
            empty_frame.pack(expand=True, pady=100)
            
            empty_label = tk.Label(empty_frame, text="Нет установленных приложений\n\nУстановите приложения с главной страницы",
                                 bg=self.background_dark, fg=self.text_secondary,
                                 font=('Segoe UI', 14),
                                 justify='center')
            empty_label.pack(pady=20)
            
    def show_settings(self):
        self.clear_content()
        
        title_label = tk.Label(self.content_frame, text="⚙️ Настройки приложения", 
                              bg=self.background_dark, fg=self.text_primary,
                              font=('Segoe UI', 18, 'bold'))
        title_label.pack(anchor='w', pady=(0, 25))
        
        settings_frame = tk.Frame(self.content_frame, bg=self.card_color, padx=25, pady=20)
        settings_frame.pack(fill=tk.X, pady=15)
        
        path_label = tk.Label(settings_frame, text="Папка для установки приложений:", 
                             bg=self.card_color, fg=self.text_primary,
                             font=('Segoe UI', 11, 'bold'))
        path_label.pack(anchor='w', pady=(0, 12))
        
        path_frame = tk.Frame(settings_frame, bg=self.card_color)
        path_frame.pack(fill=tk.X, pady=8)
        
        self.download_path = tk.StringVar(value=self.settings["download_path"])
        path_entry = tk.Entry(path_frame, textvariable=self.download_path, 
                            font=('Segoe UI', 10),
                            bg=self.background_light, fg=self.text_primary,
                            insertbackground=self.text_primary,
                            relief='flat')
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_btn = tk.Button(path_frame, text="Обзор", 
                             bg=self.primary_color, fg='black',
                             font=('Segoe UI', 10),
                             borderwidth=0,
                             relief='flat',
                             padx=20,
                             pady=6,
                             command=self.browse_download_path)
        browse_btn.pack(side=tk.RIGHT)
        
        save_btn = tk.Button(settings_frame, text="💾 Сохранить настройки",
                           bg=self.primary_color, fg='black',
                           font=('Segoe UI', 11, 'bold'),
                           borderwidth=0,
                           relief='flat',
                           padx=25,
                           pady=10,
                           command=self.save_app_settings)
        save_btn.pack(anchor='w', pady=15)
        
    def browse_download_path(self):
        folder = filedialog.askdirectory(initialdir=self.download_path.get())
        if folder:
            self.download_path.set(folder)
            
    def save_app_settings(self):
        self.settings["download_path"] = self.download_path.get()
        self.save_settings()
        messagebox.showinfo("Успех", "Настройки сохранены!")
            
    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update()
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    try:
        store = VoiceAppsStore()
        store.run()
    except Exception as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Ошибка запуска", f"Не удалось запустить 99SQUAD STUDIO:\n{str(e)}")
        root.destroy()
        print(f"CRITICAL ERROR: {traceback.format_exc()}")