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

    def download_from_gdrive(self, file_id, target_path):
        """Улучшенное скачивание с Google Drive"""
        try:
            self.update_status("Подготовка к скачиванию...")
            
            session = requests.Session()
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            # Создаем временный файл для загрузки
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, f"temp_download_{file_id}.tmp")
            
            # URL для скачивания
            download_url = f"https://drive.google.com/uc?export=download&id={file_id}"
            
            # Первый запрос для получения cookies и подтверждения
            response = session.get(download_url, headers=headers, stream=True, timeout=60)
            response.raise_for_status()
            
            # Проверяем наличие подтверждения
            confirm_token = None
            for key, value in response.cookies.items():
                if key.startswith('download_warning'):
                    confirm_token = value
                    break
            
            if confirm_token:
                # Если требуется подтверждение, добавляем токен
                download_url = f"https://drive.google.com/uc?export=download&id={file_id}&confirm={confirm_token}"
                response = session.get(download_url, headers=headers, stream=True, timeout=60)
                response.raise_for_status()
            
            # Получаем общий размер файла
            total_size = int(response.headers.get('content-length', 0))
            
            if total_size == 0:
                self.update_status("Ошибка: не удалось определить размер файла")
                return False
            
            self.update_status(f"Начинаем загрузку ({total_size // (1024*1024)} MB)...")
            
            # Скачиваем во временный файл
            downloaded = 0
            with open(temp_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        # Обновляем прогресс
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            self.progress_var.set(progress)
                            
                            # Обновляем статус каждые 5%
                            if int(progress) % 5 == 0:
                                mb_downloaded = downloaded // (1024 * 1024)
                                mb_total = total_size // (1024 * 1024)
                                self.update_status(f"Загрузка: {mb_downloaded}/{mb_total} MB ({progress:.1f}%)")
            
            # Проверяем размер скачанного файла
            final_size = os.path.getsize(temp_path)
            if final_size < 1024 * 1024:  # меньше 1MB
                self.update_status("Ошибка: файл слишком маленький")
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                return False
            
            # Перемещаем временный файл в целевую папку
            shutil.move(temp_path, target_path)
            
            self.update_status(f"Файл успешно скачан: {final_size // (1024*1024)} MB")
            return True
                
        except requests.exceptions.RequestException as e:
            self.update_status(f"Ошибка сети: {str(e)}")
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return False
        except Exception as e:
            self.update_status(f"Ошибка скачивания: {str(e)}")
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return False

    def install_app(self, app):
        self.update_status(f"Начинаем установку {app['name']}...")
        self.progress_bar.pack(side=tk.RIGHT, padx=15, pady=3)
        self.progress_var.set(0)
        
        def install_thread():
            try:
                # Создаем папку для установки
                install_dir = self.settings["download_path"]
                if not os.path.exists(install_dir):
                    os.makedirs(install_dir)
                
                target_path = os.path.join(install_dir, app['file_name'])
                
                # Проверяем, не скачан ли уже файл
                if os.path.exists(target_path):
                    file_size = os.path.getsize(target_path)
                    if file_size > 5 * 1024 * 1024:  # больше 5MB
                        app['installed'] = True
                        self.root.after(0, lambda: self.update_status(f"{app['name']} уже установлен!"))
                        self.root.after(0, lambda: self.progress_bar.pack_forget())
                        self.root.after(0, lambda: messagebox.showinfo("Успех", f"{app['name']} уже установлен!"))
                        self.root.after(0, self.show_home)
                        return
                
                # Скачиваем файл
                self.root.after(0, lambda: self.update_status(f"Скачивание {app['name']}..."))
                success = self.download_from_gdrive(app['gdrive_id'], target_path)
                
                if success:
                    # Проверяем размер файла
                    file_size = os.path.getsize(target_path)
                    file_size_mb = file_size / (1024 * 1024)
                    
                    if file_size > 5 * 1024 * 1024:  # больше 5MB
                        app['installed'] = True
                        self.root.after(0, lambda: self.update_status(f"{app['name']} успешно установлен!"))
                        self.root.after(0, lambda: self.progress_bar.pack_forget())
                        self.root.after(0, lambda: messagebox.showinfo("Успех", 
                            f"{app['name']} успешно установлен!\n\n"
                            f"Размер: {file_size_mb:.1f} MB\n"
                            f"Расположение: {target_path}"))
                        self.root.after(0, self.show_home)
                    else:
                        if os.path.exists(target_path):
                            os.remove(target_path)
                        raise Exception(f"Скачанный файл слишком маленький: {file_size_mb:.1f} MB")
                else:
                    raise Exception("Не удалось скачать файл. Проверьте:\n"
                                  "• Интернет-соединение\n"
                                  "• Доступ к Google Drive\n"
                                  "• Антивирусное ПО")
                
            except Exception as e:
                error_msg = f"Ошибка установки: {str(e)}"
                print(f"{error_msg}\n{traceback.format_exc()}")
                self.root.after(0, lambda: messagebox.showerror("Ошибка установки", 
                    f"Не удалось установить {app['name']}:\n\n{str(e)}"))
                self.root.after(0, lambda: self.progress_bar.pack_forget())
                self.root.after(0, lambda: self.update_status("Ошибка установки"))
            
        threading.Thread(target=install_thread, daemon=True).start()
        
    def uninstall_app(self, app):
        result = messagebox.askyesno("Подтверждение удаления", 
                                   f"Вы уверены, что хотите удалить {app['name']}?\n\n"
                                   "Приложение будет удалено с вашего компьютера.")
        if result:
            try:
                install_path = os.path.join(self.settings["download_path"], app['file_name'])
                if os.path.exists(install_path):
                    os.remove(install_path)
                
                app['installed'] = False
                self.update_status(f"{app['name']} удален")
                self.show_home()
                messagebox.showinfo("Успех", f"{app['name']} успешно удален!")
            except Exception as e:
                messagebox.showerror("Ошибка удаления", f"Не удалось удалить {app['name']}:\n{str(e)}")
            
    def run_app(self, app):
        self.update_status(f"Запуск {app['name']}...")
        
        try:
            install_path = os.path.join(self.settings["download_path"], app['file_name'])
            if os.path.exists(install_path):
                # Запускаем приложение
                if sys.platform == "win32":
                    subprocess.Popen([install_path], shell=True)
                else:
                    subprocess.Popen([install_path])
                
                self.update_status(f"{app['name']} запущен")
                messagebox.showinfo("Успех", f"{app['name']} запускается...")
            else:
                messagebox.showerror("Ошибка", f"Файл {app['file_name']} не найден!\n\nПриложение будет помечено как не установленное.")
                app['installed'] = False
                self.update_status("Файл не найден")
                self.show_home()
                
        except Exception as e:
            messagebox.showerror("Ошибка запуска", f"Не удалось запустить {app['name']}:\n{str(e)}")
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
            
            empty_label = tk.Label(empty_frame, 
                                 text="📭 Нет установленных приложений\n\n"
                                      "Перейдите на главную страницу, чтобы установить приложения",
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
        
        # Информация о приложении
        info_frame = tk.Frame(self.content_frame, bg=self.card_color, padx=25, pady=20)
        info_frame.pack(fill=tk.X, pady=15)
        
        info_label = tk.Label(info_frame, text="ℹ️ Информация о приложении", 
                             bg=self.card_color, fg=self.text_primary,
                             font=('Segoe UI', 11, 'bold'))
        info_label.pack(anchor='w', pady=(0, 12))
        
        version_label = tk.Label(info_frame, text=f"Версия магазина: 1.0.0", 
                               bg=self.card_color, fg=self.text_secondary,
                               font=('Segoe UI', 10))
        version_label.pack(anchor='w', pady=2)
        
        apps_count_label = tk.Label(info_frame, text=f"Доступно приложений: {len(self.apps)}", 
                                  bg=self.card_color, fg=self.text_secondary,
                                  font=('Segoe UI', 10))
        apps_count_label.pack(anchor='w', pady=2)
        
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
        self.update_status("Настройки обновлены")
            
    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
            
    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update_idletasks()
        
    def run(self):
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