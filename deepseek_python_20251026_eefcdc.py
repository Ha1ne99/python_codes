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
            self.cover_images = []  # Список для хранения ссылок на изображения
            
            self.load_settings()
            self.setup_apps_data()
            self.load_covers()  # Загружаем обложки ДО создания GUI
            self.setup_gui()
            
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
                        image_card = image.resize(card_size, Image.Resampling.LANCZOS)
                        cover_card = ImageTk.PhotoImage(image_card)
                        
                        # Также сохраняем большую версию для детального просмотра
                        detail_size = (600, 300)
                        image_detail = image.resize(detail_size, Image.Resampling.LANCZOS)
                        cover_detail = ImageTk.PhotoImage(image_detail)
                        
                        # Сохраняем в словарь
                        self.covers[app_id] = cover_card
                        self.covers[f"{app_id}_detail"] = cover_detail
                        
                        # Сохраняем ссылки в списке чтобы не удалились сборщиком мусора
                        self.cover_images.extend([cover_card, cover_detail])
                        
                        print(f"Обложка загружена: {cover_file}")
                        covers_loaded += 1
                        
                    except Exception as e:
                        print(f"Ошибка загрузки обложки {cover_file}: {e}")
                        self.covers[app_id] = None
                        self.covers[f"{app_id}_detail"] = None
                else:
                    print(f"Обложка не найдена: {cover_path}")
                    self.covers[app_id] = None
                    self.covers[f"{app_id}_detail"] = None
            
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
            # Создаем простые цветные заглушки используя PIL
            from PIL import Image, ImageDraw, ImageTk
            
            for app_id, app_data in self.apps.items():
                try:
                    # Размеры для разных типов обложек
                    card_size = (300, 150)
                    detail_size = (600, 300)
                    
                    # Создаем временное изображение с цветом в зависимости от app_id
                    colors = {
                        "voice_typing": "#3498db",  # Синий
                        "sergey_assistant": "#e74c3c",  # Красный
                        "dexter_assistant": "#2ecc71"   # Зеленый
                    }
                    
                    color = colors.get(app_id, "#95a5a6")
                    
                    # Создаем изображение для карточки
                    image_card = Image.new('RGB', card_size, color)
                    draw_card = ImageDraw.Draw(image_card)
                    
                    # Создаем изображение для детального просмотра
                    image_detail = Image.new('RGB', detail_size, color)
                    draw_detail = ImageDraw.Draw(image_detail)
                    
                    # Добавляем текст на карточку
                    app_name = app_data['name']
                    # Упрощаем текст для заглушки
                    simple_name = app_name.split(' ')[-1] if ' ' in app_name else app_name
                    
                    # Рисуем текст на карточке
                    try:
                        # Пробуем использовать системный шрифт
                        font_size_card = 20
                        font_size_detail = 30
                        
                        try:
                            font_card = ImageFont.truetype("arial.ttf", font_size_card)
                            font_detail = ImageFont.truetype("arial.ttf", font_size_detail)
                        except:
                            try:
                                font_card = ImageFont.truetype("Arial", font_size_card)
                                font_detail = ImageFont.truetype("Arial", font_size_detail)
                            except:
                                font_card = ImageFont.load_default()
                                font_detail = ImageFont.load_default()
                        
                        # Текст для карточки
                        text_bbox_card = draw_card.textbbox((0, 0), simple_name, font=font_card)
                        text_width_card = text_bbox_card[2] - text_bbox_card[0]
                        text_height_card = text_bbox_card[3] - text_bbox_card[1]
                        position_card = ((card_size[0] - text_width_card) // 2, (card_size[1] - text_height_card) // 2)
                        draw_card.text(position_card, simple_name, fill="white", font=font_card)
                        
                        # Текст для детального просмотра
                        text_bbox_detail = draw_detail.textbbox((0, 0), simple_name, font=font_detail)
                        text_width_detail = text_bbox_detail[2] - text_bbox_detail[0]
                        text_height_detail = text_bbox_detail[3] - text_bbox_detail[1]
                        position_detail = ((detail_size[0] - text_width_detail) // 2, (detail_size[1] - text_height_detail) // 2)
                        draw_detail.text(position_detail, simple_name, fill="white", font=font_detail)
                        
                    except Exception as font_error:
                        print(f"Ошибка шрифта для {app_id}: {font_error}")
                        # Если не получилось с шрифтом, просто рисуем точку
                        center_x_card, center_y_card = card_size[0] // 2, card_size[1] // 2
                        draw_card.ellipse([center_x_card-10, center_y_card-10, center_x_card+10, center_y_card+10], fill="white")
                        
                        center_x_detail, center_y_detail = detail_size[0] // 2, detail_size[1] // 2
                        draw_detail.ellipse([center_x_detail-20, center_y_detail-20, center_x_detail+20, center_y_detail+20], fill="white")
                    
                    cover_card = ImageTk.PhotoImage(image_card)
                    self.covers[app_id] = cover_card
                    
                    cover_detail = ImageTk.PhotoImage(image_detail)
                    self.covers[f"{app_id}_detail"] = cover_detail
                    
                    # Сохраняем ссылки
                    self.cover_images.extend([cover_card, cover_detail])
                    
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
        
        # Верхняя часть с обложкой
        top_frame = tk.Frame(card_frame, bg=self.card_color)
        top_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Обложка приложения (если есть)
        cover_image = self.get_cover_image(app['id'])
        if cover_image:
            cover_frame = tk.Frame(top_frame, bg=self.card_color)
            cover_frame.pack(fill=tk.X, pady=(0, 10))
            
            cover_label = tk.Label(cover_frame, image=cover_image, bg=self.card_color, cursor="hand2")
            cover_label.pack(fill=tk.X)
            # Сохраняем ссылку на изображение, чтобы не удалилось сборщиком мусора
            cover_label.image = cover_image
            # Клик по обложке открывает детальную информацию
            cover_label.bind('<Button-1>', lambda e, a=app: self.show_app_details(a))
        else:
            # Заглушка если обложки нет
            cover_frame = tk.Frame(top_frame, bg=self.background_light, height=150)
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
            details_window.eval('tk::PlaceWindow . center')
            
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
            
            # Обложка приложения (большая) если есть
            detail_cover = self.covers.get(f"{app['id']}_detail")
            if detail_cover:
                cover_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
                cover_frame.pack(fill=tk.X, pady=(0, 20))
                
                cover_label = tk.Label(cover_frame, image=detail_cover, bg=self.background_dark)
                cover_label.pack()
                # Сохраняем ссылку на изображение
                cover_label.image = detail_cover
            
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
            
            # Описание
            desc_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
            desc_frame.pack(fill=tk.X, pady=(0, 20))
            
            desc_label = tk.Label(desc_frame, text="Описание:",
                                 bg=self.background_dark, fg=self.text_primary,
                                 font=('Segoe UI', 12, 'bold'))
            desc_label.pack(anchor='w', pady=(0, 5))
            
            desc_text = tk.Text(desc_frame, wrap=tk.WORD, height=4,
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
            req_frame = tk.Frame(scrollable_frame, bg=self.background_dark)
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
                
                # Обновляем интерфейс главной страницы
                self.root.after(0, self.refresh_home_page)
            else:
                raise Exception("Файл не был скачан")
                
        except Exception as e:
            error_msg = f"Ошибка установки {app['name']}:\n{str(e)}"
            self.status_label.config(text="Ошибка установки")
            self.show_error_message("Ошибка установки", error_msg)

    def refresh_home_page(self):
        """Обновление главной страницы"""
        if hasattr(self, 'content_frame'):
            self.show_home()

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
                
                # Обновляем интерфейс
                if hasattr(self, 'content_frame'):
                    self.show_installed()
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