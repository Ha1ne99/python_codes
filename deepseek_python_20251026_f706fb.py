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
            
            # Инициализируем covers до setup_gui
            self.covers = {}
            self.default_cover = None
            
            self.load_settings()
            self.setup_apps_data()
            self.setup_gui()
            self.load_covers()  # Загружаем обложки ПОСЛЕ создания GUI
            
        except Exception as e:
            self.show_error_message("Ошибка при инициализации", str(e))
            raise

    def load_covers(self):
        """Загрузка обложек приложений"""
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            if not base_dir:
                base_dir = os.getcwd()
            
            print(f"Ищем обложки в папке: {base_dir}")
            
            # Список доступных обложек
            cover_files = {
                "voice_typing": "Logo1.png",
                "sergey_assistant": "Logo2.png", 
                "dexter_assistant": "Logo3.png"
            }
            
            # Проверяем наличие PIL
            try:
                from PIL import Image, ImageTk, ImageDraw, ImageFont
                self.pil_available = True
                print("PIL доступен для загрузки изображений")
            except ImportError:
                self.pil_available = False
                print("PIL не установлен, создаем заглушки")
                self.create_default_covers()
                return
            
            covers_loaded = 0
            for app_id, cover_file in cover_files.items():
                cover_path = os.path.join(base_dir, cover_file)
                print(f"Проверяем обложку: {cover_path}")
                
                if os.path.exists(cover_path):
                    try:
                        # Загружаем и изменяем размер обложки
                        image = Image.open(cover_path)
                        # Размер для карточки приложения
                        card_size = (300, 150)
                        image = image.resize(card_size, Image.Resampling.LANCZOS)
                        self.covers[app_id] = ImageTk.PhotoImage(image)
                        
                        # Также сохраняем маленькую версию для детального просмотра
                        detail_size = (600, 300)
                        detail_image = image.resize(detail_size, Image.Resampling.LANCZOS)
                        self.covers[f"{app_id}_detail"] = ImageTk.PhotoImage(detail_image)
                        
                        print(f"Обложка загружена: {cover_file}")
                        covers_loaded += 1
                        
                    except Exception as e:
                        print(f"Ошибка загрузки обложки {cover_file}: {e}")
                        self.covers[app_id] = None
                else:
                    print(f"Обложка не найдена: {cover_path}")
                    self.covers[app_id] = None
            
            # Создаем заглушку если не создали обложки
            if covers_loaded == 0:
                print("Не найдено ни одной обложки, создаем заглушки")
                self.create_default_covers()
            else:
                print(f"Успешно загружено {covers_loaded} обложек")
                
        except Exception as e:
            print(f"Общая ошибка загрузки обложек: {e}")
            self.create_default_covers()

    def create_default_covers(self):
        """Создание заглушек для отсутствующих обложек"""
        try:
            # Создаем простые цветные заглушки используя tkinter
            for app_id, app_data in self.apps.items():
                try:
                    # Пробуем создать изображение через PIL
                    from PIL import Image, ImageDraw, ImageTk
                    
                    width, height = 300, 150
                    
                    # Создаем временное изображение с цветом в зависимости от app_id
                    colors = {
                        "voice_typing": "#3498db",  # Синий
                        "sergey_assistant": "#e74c3c",  # Красный
                        "dexter_assistant": "#2ecc71"   # Зеленый
                    }
                    
                    color = colors.get(app_id, "#95a5a6")
                    
                    # Создаем изображение
                    image = Image.new('RGB', (width, height), color)
                    draw = ImageDraw.Draw(image)
                    
                    # Добавляем текст
                    app_name = app_data['name']
                    # Упрощаем текст для заглушки
                    simple_name = app_name.split(' ')[-1] if ' ' in app_name else app_name
                    
                    # Рисуем простой текст
                    try:
                        # Пробуем использовать системный шрифт
                        font_size = 20
                        try:
                            font = ImageFont.truetype("arial.ttf", font_size)
                        except:
                            try:
                                font = ImageFont.truetype("Arial", font_size)
                            except:
                                font = ImageFont.load_default()
                        
                        text_bbox = draw.textbbox((0, 0), simple_name, font=font)
                        text_width = text_bbox[2] - text_bbox[0]
                        text_height = text_bbox[3] - text_bbox[1]
                        position = ((width - text_width) // 2, (height - text_height) // 2)
                        draw.text(position, simple_name, fill="white", font=font)
                        
                    except Exception as font_error:
                        print(f"Ошибка шрифта для {app_id}: {font_error}")
                        # Если не получилось с шрифтом, просто рисуем точку
                        center_x, center_y = width // 2, height // 2
                        draw.ellipse([center_x-10, center_y-10, center_x+10, center_y+10], fill="white")
                    
                    self.covers[app_id] = ImageTk.PhotoImage(image)
                    
                    # Создаем большую версию для детального просмотра
                    detail_image = image.resize((600, 300), Image.Resampling.LANCZOS)
                    self.covers[f"{app_id}_detail"] = ImageTk.PhotoImage(detail_image)
                    
                    print(f"Создана заглушка для {app_id}")
                    
                except Exception as e:
                    print(f"Не удалось создать заглушку для {app_id}: {e}")
                    self.covers[app_id] = None
                    self.covers[f"{app_id}_detail"] = None
            
            print("Созданы заглушки для обложек")
            
        except Exception as e:
            print(f"Ошибка создания заглушек: {e}")
            # Создаем простейшие заглушки
            for app_id in self.apps.keys():
                self.covers[app_id] = None
                self.covers[f"{app_id}_detail"] = None

    def get_cover_image(self, app_id):
        """Безопасное получение обложки"""
        return self.covers.get(app_id)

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
                "update_available": False,
                "cover_file": "Logo1.png"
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
                "update_available": False,
                "cover_file": "Logo2.png"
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
                "update_available": False,
                "cover_file": "Logo3.png"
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
        card_frame = tk.Frame(parent, bg=self.card_color, relief='flat', padx=20, pady=20)
        
        # Верхняя часть с обложкой
        top_frame = tk.Frame(card_frame, bg=self.card_color)
        top_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Обложка приложения (если есть)
        cover_image = self.get_cover_image(app['id'])
        if cover_image:
            cover_frame = tk.Frame(top_frame, bg=self.card_color, width=300, height=150)
            cover_frame.pack(fill=tk.X, pady=(0, 10))
            cover_frame.pack_propagate(False)
            
            cover_label = tk.Label(cover_frame, image=cover_image, bg=self.card_color, cursor="hand2")
            cover_label.pack(fill=tk.BOTH, expand=True)
            # Сохраняем ссылку на изображение, чтобы не удалилось сборщиком мусора
            cover_label.image = cover_image
            # Клик по обложке открывает детальную информацию
            cover_label.bind('<Button-1>', lambda e, a=app: self.show_app_details(a))
        else:
            # Заглушка если обложки нет
            cover_frame = tk.Frame(top_frame, bg=self.background_light, width=300, height=150)
            cover_frame.pack(fill=tk.X, pady=(0, 10))
            cover_frame.pack_propagate(False)
            
            cover_label = tk.Label(cover_frame, text=f"🖼️\n{app['name']}", 
                                 bg=self.background_light, fg=self.text_secondary,
                                 font=('Segoe UI', 10),
                                 cursor="hand2",
                                 justify='center')
            cover_label.pack(fill=tk.BOTH, expand=True)
            cover_label.bind('<Button-1>', lambda e, a=app: self.show_app_details(a))
        
        # Заголовок и рейтинг
        header_frame = tk.Frame(top_frame, bg=self.card_color)
        header_frame.pack(fill=tk.X)
        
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
        details_window = tk.Toplevel(self.root)
        details_window.title(f"{app['name']} - Детали")
        details_window.geometry("800x600")
        details_window.configure(bg=self.background_dark)
        details_window.transient(self.root)
        details_window.grab_set()
        
        # Центрируем окно
        details_window.eval('tk::PlaceWindow . center')
        
        # Основной контейнер
        main_container = tk.Frame(details_window, bg=self.background_dark, padx=30, pady=30)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Обложка приложения (большая) если есть
        detail_cover = self.covers.get(f"{app['id']}_detail")
        if detail_cover:
            cover_frame = tk.Frame(main_container, bg=self.background_dark)
            cover_frame.pack(fill=tk.X, pady=(0, 20))
            
            cover_label = tk.Label(cover_frame, image=detail_cover, bg=self.background_dark)
            cover_label.pack()
            # Сохраняем ссылку на изображение
            cover_label.image = detail_cover
        
        # Заголовок
        title_frame = tk.Frame(main_container, bg=self.background_dark)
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
        info_frame = tk.Frame(main_container, bg=self.background_dark)
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        info_text = f"Версия: {app['version']} • Размер: {app['size']} • Разработчик: {app['developer']}\n"
        info_text += f"Категория: {app['category']} • Цена: {app['price']}"
        
        info_label = tk.Label(info_frame, text=info_text,
                             bg=self.background_dark, fg=self.text_secondary,
                             font=('Segoe UI', 10),
                             justify='left')
        info_label.pack(anchor='w')
        
        # Описание
        desc_frame = tk.Frame(main_container, bg=self.background_dark)
        desc_frame.pack(fill=tk.X, pady=(0, 20))
        
        desc_label = tk.Label(desc_frame, text="Описание:",
                             bg=self.background_dark, fg=self.text_primary,
                             font=('Segoe UI', 12, 'bold'))
        desc_label.pack(anchor='w', pady=(0, 5))
        
        desc_text = tk.Text(desc_frame, wrap=tk.WORD, height=6,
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
        features_frame = tk.Frame(main_container, bg=self.background_dark)
        features_frame.pack(fill=tk.X, pady=(0, 20))
        
        features_label = tk.Label(features_frame, text="Особенности:",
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
        req_frame = tk.Frame(main_container, bg=self.background_dark)
        req_frame.pack(fill=tk.X, pady=(0, 20))
        
        req_label = tk.Label(req_frame, text="Системные требования:",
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
        actions_frame = tk.Frame(main_container, bg=self.background_dark)
        actions_frame.pack(fill=tk.X)
        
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

    def install_gdown(self):
        """Пытается установить gdown"""
        try:
            self.update_status("Устанавливаем gdown...")
            import subprocess
            import sys
            subprocess.check_call([sys.executable, "-m", "pip", "install", "gdown"])
            import gdown
            self.gdown_available = True
            self.update_status("GDown успешно установлен!")
            return True
        except Exception as e:
            self.update_status(f"Не удалось установить gdown: {e}")
            return False

    def download_with_gdown(self, file_id, target_path):
        """Скачивание через GDown"""
        if not self.gdown_available:
            if not self.install_gdown():
                return False
        
        try:
            import gdown
            
            # Создаем временный файл
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, f"gdown_{file_id}_{int(time.time())}.tmp")
            
            # URL для скачивания
            url = f'https://drive.google.com/uc?id={file_id}'
            
            self.update_status("Скачивание через GDown...")
            
            # Скачиваем файл
            gdown.download(url, temp_path, quiet=True)
            
            # Проверяем результат
            if os.path.exists(temp_path):
                file_size = os.path.getsize(temp_path)
                if file_size > 5 * 1024 * 1024:  # больше 5MB
                    # Перемещаем файл в целевую папку
                    shutil.move(temp_path, target_path)
                    self.update_status(f"GDown: файл скачан ({file_size // (1024*1024)} MB)")
                    return True
                else:
                    # Удаляем слишком маленький файл
                    os.remove(temp_path)
                    self.update_status(f"GDown: файл слишком маленький ({file_size} байт)")
                    return False
            else:
                self.update_status("GDown: файл не был скачан")
                return False
                
        except Exception as e:
            # Очищаем временные файлы при ошибке
            if 'temp_path' in locals() and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass
            self.update_status(f"Ошибка GDown: {str(e)}")
            return False

    def download_with_requests(self, file_id, target_path):
        """Резервный метод скачивания через requests"""
        try:
            session = requests.Session()
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            # Создаем временный файл
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, f"requests_{file_id}_{int(time.time())}.tmp")
            
            # Основной URL
            download_url = f"https://drive.google.com/uc?export=download&id={file_id}"
            
            self.update_status("Скачивание через requests...")
            
            # Первый запрос для получения cookies
            response = session.get(download_url, headers=headers, stream=True, timeout=30)
            
            # Проверяем наличие подтверждения
            confirm_token = None
            for key, value in response.cookies.items():
                if key.startswith('download_warning'):
                    confirm_token = value
                    break
            
            if confirm_token:
                # Если требуется подтверждение, добавляем токен
                download_url = f"https://drive.google.com/uc?export=download&id={file_id}&confirm={confirm_token}"
                response = session.get(download_url, headers=headers, stream=True, timeout=30)
            
            # Получаем общий размер файла
            total_size = int(response.headers.get('content-length', 0))
            
            if total_size == 0:
                self.update_status("Requests: не удалось определить размер файла")
                return False
            
            # Скачиваем файл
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
            
            # Проверяем результат
            if os.path.exists(temp_path):
                file_size = os.path.getsize(temp_path)
                if file_size > 5 * 1024 * 1024:
                    shutil.move(temp_path, target_path)
                    self.update_status(f"Requests: файл скачан ({file_size // (1024*1024)} MB)")
                    return True
                else:
                    os.remove(temp_path)
                    return False
            return False
                
        except Exception as e:
            if 'temp_path' in locals() and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass
            self.update_status(f"Ошибка requests: {str(e)}")
            return False

    def install_app(self, app):
        """Установка приложения с несколькими методами скачивания"""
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
                
                # Проверяем, не установлено ли уже приложение
                if os.path.exists(target_path):
                    file_size = os.path.getsize(target_path)
                    if file_size > 5 * 1024 * 1024:
                        app['installed'] = True
                        self.root.after(0, lambda: self.finalize_installation(app, target_path, file_size))
                        return
                
                # Пробуем разные методы скачивания
                download_methods = [
                    ("GDown", lambda: self.download_with_gdown(app['gdrive_id'], target_path)),
                    ("Requests", lambda: self.download_with_requests(app['gdrive_id'], target_path)),
                ]
                
                success = False
                for method_name, method in download_methods:
                    self.root.after(0, lambda: self.update_status(f"Пробуем {method_name}..."))
                    if method():
                        success = True
                        break
                    time.sleep(2)  # Пауза между попытками
                
                if success:
                    file_size = os.path.getsize(target_path)
                    self.root.after(0, lambda: self.finalize_installation(app, target_path, file_size))
                else:
                    raise Exception(
                        "Не удалось скачать файл.\n\n"
                        "Попробуйте:\n"
                        "• Проверить подключение к интернету\n"
                        "• Временно отключить антивирус\n"
                        "• Скачать приложение вручную из Telegram-канала\n"
                        "• Установить gdown вручную: pip install gdown"
                    )
                
            except Exception as e:
                error_msg = f"Ошибка установки: {str(e)}"
                print(f"{error_msg}\n{traceback.format_exc()}")
                self.root.after(0, lambda: self.handle_installation_error(app, error_msg))
            
        threading.Thread(target=install_thread, daemon=True).start()
    
    def finalize_installation(self, app, target_path, file_size):
        """Завершение установки"""
        file_size_mb = file_size / (1024 * 1024)
        app['installed'] = True
        
        self.progress_bar.pack_forget()
        self.update_status(f"{app['name']} успешно установлен!")
        
        messagebox.showinfo(
            "Установка завершена", 
            f"{app['name']} успешно установлен!\n\n"
            f"Размер: {file_size_mb:.1f} MB\n"
            f"Расположение: {target_path}\n\n"
            f"Приложение готово к использованию!"
        )
        
        self.show_home()
    
    def handle_installation_error(self, app, error_msg):
        """Обработка ошибок установки"""
        self.progress_bar.pack_forget()
        self.update_status("Ошибка установки")
        
        messagebox.showerror(
            "Ошибка установки", 
            f"Не удалось установить {app['name']}:\n\n{error_msg}"
        )
        
    def uninstall_app(self, app):
        result = messagebox.askyesno(
            "Подтверждение удаления", 
            f"Вы уверены, что хотите удалить {app['name']}?\n\n"
            "Приложение будет удалено с вашего компьютера."
        )
        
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
                messagebox.showerror(
                    "Ошибка", 
                    f"Файл {app['file_name']} не найден!\n\n"
                    "Приложение будет помечено как не установленное."
                )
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
        
        # Информация о методах скачивания
        methods_label = tk.Label(info_frame, text=f"Доступные методы скачивания: {'GDown, ' if self.gdown_available else ''}Requests", 
                               bg=self.card_color, fg=self.text_secondary,
                               font=('Segoe UI', 10))
        methods_label.pack(anchor='w', pady=2)
        
        # Информация об обложках
        covers_loaded = sum(1 for cover in self.covers.values() if cover is not None)
        covers_label = tk.Label(info_frame, text=f"Загружено обложек: {covers_loaded}/{len(self.apps) * 2}", 
                              bg=self.card_color, fg=self.text_secondary,
                              font=('Segoe UI', 10))
        covers_label.pack(anchor='w', pady=2)
        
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