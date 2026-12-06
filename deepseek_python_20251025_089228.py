import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import subprocess
import os
import sys
import threading

class VoiceAppsStore:
    def __init__(self):
        self.apps = {}  # Инициализируем apps до setup_gui
        self.setup_apps_data()  # Сначала настраиваем данные приложений
        self.setup_gui()  # Затем создаем интерфейс
        
    def setup_gui(self):
        """Настройка графического интерфейса в стиле Microsoft Store"""
        self.root = tk.Tk()
        self.root.title("99SQUAD STUDIO")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f3f3f3')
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
        """Настройка стилей в стиле Microsoft Store"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Стиль для заголовка
        style.configure('Header.TFrame', background='#0078d4')
        style.configure('Header.TLabel', background='#0078d4', foreground='white', font=('Segoe UI', 16, 'bold'))
        
        # Стиль для навигации
        style.configure('Nav.TFrame', background='#faf9f8')
        style.configure('Nav.TButton', background='#faf9f8', borderwidth=0, focuscolor='none')
        style.configure('Nav.TLabel', background='#faf9f8', font=('Segoe UI', 11))
        
        # Стиль для карточек приложений
        style.configure('AppCard.TFrame', background='white', relief='raised', borderwidth=1)
        style.configure('AppCard.TLabel', background='white', font=('Segoe UI', 10))
        style.configure('AppTitle.TLabel', background='white', font=('Segoe UI', 12, 'bold'))
        
        # Стиль для кнопок
        style.configure('Primary.TButton', background='#0078d4', foreground='white', 
                       borderwidth=0, focuscolor='none', font=('Segoe UI', 10, 'bold'))
        style.map('Primary.TButton', 
                 background=[('active', '#106ebe'), ('pressed', '#005a9e')])
        
        style.configure('Secondary.TButton', background='#f3f2f1', foreground='#323130',
                       borderwidth=1, focuscolor='none', font=('Segoe UI', 10))
        style.map('Secondary.TButton',
                 background=[('active', '#edebe9'), ('pressed', '#e1dfdd')])
        
    def create_header(self):
        """Создание заголовка"""
        header_frame = ttk.Frame(self.root, style='Header.TFrame', height=60)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Логотип и название
        logo_frame = ttk.Frame(header_frame, style='Header.TFrame')
        logo_frame.pack(side=tk.LEFT, padx=20, pady=15)
        
        ttk.Label(logo_frame, text="🎙️ 99SQUAD STUDIO", style='Header.TLabel').pack(side=tk.LEFT)
        
        # Поиск
        search_frame = ttk.Frame(header_frame, style='Header.TFrame')
        search_frame.pack(side=tk.RIGHT, padx=20, pady=15)
        
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30, font=('Segoe UI', 10))
        search_entry.pack(side=tk.LEFT, padx=(0, 5))
        search_entry.insert(0, "Поиск приложений...")
        
        # Привязываем события для placeholder
        search_entry.bind('<FocusIn>', lambda e: self.clear_placeholder(search_entry))
        search_entry.bind('<FocusOut>', lambda e: self.restore_placeholder(search_entry))
        search_entry.bind('<Return>', lambda e: self.search_apps())
        
        search_btn = ttk.Button(search_frame, text="🔍", width=3, style='Primary.TButton',
                               command=self.search_apps)
        search_btn.pack(side=tk.LEFT)
        
    def clear_placeholder(self, entry):
        """Очистить placeholder"""
        if entry.get() == "Поиск приложений...":
            entry.delete(0, tk.END)
            
    def restore_placeholder(self, entry):
        """Восстановить placeholder"""
        if not entry.get():
            entry.insert(0, "Поиск приложений...")
        
    def create_main_container(self):
        """Создание основного контейнера"""
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Навигационная панель
        self.create_navigation(main_container)
        
        # Область контента
        self.create_content_area(main_container)
        
    def create_navigation(self, parent):
        """Создание навигационной панели"""
        nav_frame = ttk.Frame(parent, style='Nav.TFrame', width=220)
        nav_frame.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        nav_frame.pack_propagate(False)
        
        # Элементы навигации
        nav_items = [
            ("🏠", "Главная", self.show_home),
            ("📥", "Установленные", self.show_installed),
            ("🔄", "Обновления", self.show_updates),
            ("⚙️", "Настройки", self.show_settings)
        ]
        
        for icon, text, command in nav_items:
            btn_frame = ttk.Frame(nav_frame, style='Nav.TFrame')
            btn_frame.pack(fill=tk.X, padx=10, pady=5)
            
            btn = ttk.Button(btn_frame, text=f"{icon}  {text}", style='Nav.TButton',
                            command=command)
            btn.pack(fill=tk.X, anchor='w')
            
        # Разделитель
        separator = ttk.Separator(nav_frame, orient='horizontal')
        separator.pack(fill=tk.X, padx=10, pady=10)
        
        # Категории
        categories_label = ttk.Label(nav_frame, text="Категории", style='Nav.TLabel')
        categories_label.pack(anchor='w', padx=15, pady=(10, 5))
        
        categories = [
            ("🎤", "Голосовые помощники", self.show_voice_assistants),
            ("⌨️", "Голосовой ввод", self.show_voice_typing),
        ]
        
        for icon, text, command in categories:
            btn_frame = ttk.Frame(nav_frame, style='Nav.TFrame')
            btn_frame.pack(fill=tk.X, padx=10, pady=2)
            
            btn = ttk.Button(btn_frame, text=f"{icon}  {text}", style='Nav.TButton',
                            command=command)
            btn.pack(fill=tk.X, anchor='w')
            
    def create_content_area(self, parent):
        """Создание области контента"""
        self.content_frame = ttk.Frame(parent)
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # По умолчанию показываем главную страницу
        self.show_home()
        
    def create_status_bar(self):
        """Создание статус бара"""
        status_frame = ttk.Frame(self.root, relief='sunken', borderwidth=1)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=0, pady=0)
        
        self.status_label = ttk.Label(status_frame, text="Готов к работе", 
                                     font=('Segoe UI', 9))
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
                               font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 10))
        
        subtitle_label = ttk.Label(self.content_frame, 
                                 text="Лучшие голосовые приложения в одном месте",
                                 font=('Segoe UI', 12), foreground='#605e5c')
        subtitle_label.pack(anchor='w', pady=(0, 20))
        
        # Рекомендуемые приложения
        rec_label = ttk.Label(self.content_frame, text="🔥 Рекомендуемые приложения",
                            font=('Segoe UI', 16, 'bold'))
        rec_label.pack(anchor='w', pady=(10, 15))
        
        self.create_apps_grid(self.content_frame, list(self.apps.values()))
        
    def show_voice_assistants(self):
        """Показать голосовые помощники"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="🎤 Голосовые помощники", 
                               font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 20))
        
        assistants = [app for app in self.apps.values() if app['category'] == 'Голосовые помощники']
        self.create_apps_grid(self.content_frame, assistants)
        
    def show_voice_typing(self):
        """Показать голосовой ввод"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="⌨️ Голосовой ввод", 
                               font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 20))
        
        typing_apps = [app for app in self.apps.values() if app['category'] == 'Голосовой ввод']
        self.create_apps_grid(self.content_frame, typing_apps)
        
    def show_installed(self):
        """Показать установленные приложения"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="📥 Установленные приложения", 
                               font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 20))
        
        # Обновляем статус установки перед показом
        for app in self.apps.values():
            app['installed'] = self.check_if_installed(app['file_path'])
        
        installed_apps = [app for app in self.apps.values() if app['installed']]
        
        if installed_apps:
            self.create_apps_grid(self.content_frame, installed_apps)
        else:
            empty_label = ttk.Label(self.content_frame, text="У вас пока нет установленных приложений",
                                  font=('Segoe UI', 14), foreground='#605e5c')
            empty_label.pack(pady=50)
            
            browse_btn = ttk.Button(self.content_frame, text="Найти приложения", 
                                  style='Primary.TButton', command=self.show_home)
            browse_btn.pack(pady=10)
            
    def show_updates(self):
        """Показать обновления"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="🔄 Доступные обновления", 
                               font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 20))
        
        updates = [app for app in self.apps.values() if app['update_available']]
        
        if updates:
            self.create_apps_grid(self.content_frame, updates)
        else:
            empty_label = ttk.Label(self.content_frame, text="Все приложения обновлены!",
                                  font=('Segoe UI', 14), foreground='#605e5c')
            empty_label.pack(pady=50)
            
    def show_settings(self):
        """Показать настройки"""
        self.clear_content()
        
        title_label = ttk.Label(self.content_frame, text="⚙️ Настройки", 
                               font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 20))
        
        # Настройки загрузок
        downloads_frame = ttk.LabelFrame(self.content_frame, text="Настройки загрузок", padding=15)
        downloads_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(downloads_frame, text="Папка для загрузок:").pack(anchor='w')
        
        path_frame = ttk.Frame(downloads_frame)
        path_frame.pack(fill=tk.X, pady=5)
        
        self.download_path = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "VoiceApps"))
        path_entry = ttk.Entry(path_frame, textvariable=self.download_path, width=50)
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        ttk.Button(path_frame, text="Обзор", command=self.browse_download_path).pack(side=tk.RIGHT)
        
        # Автоматические обновления
        auto_update_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(downloads_frame, text="Автоматически проверять обновления", 
                       variable=auto_update_var).pack(anchor='w', pady=5)
        
    def browse_download_path(self):
        """Выбрать папку для загрузок"""
        folder = filedialog.askdirectory(initialdir=self.download_path.get())
        if folder:
            self.download_path.set(folder)
            
    def create_apps_grid(self, parent, apps):
        """Создать сетку приложений"""
        if not apps:
            empty_label = ttk.Label(parent, text="Приложения не найдены",
                                  font=('Segoe UI', 14), foreground='#605e5c')
            empty_label.pack(pady=50)
            return
            
        # Контейнер для сетки
        grid_frame = ttk.Frame(parent)
        grid_frame.pack(fill=tk.BOTH, expand=True)
        
        # Создаем сетку 2x2 или другую в зависимости от количества приложений
        row, col = 0, 0
        max_cols = 2
        
        for app in apps:
            app_frame = self.create_app_card(grid_frame, app)
            app_frame.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
                
        # Настраиваем веса строк и столбцов для правильного растягивания
        for i in range(row + 1):
            grid_frame.grid_rowconfigure(i, weight=1)
        for j in range(max_cols):
            grid_frame.grid_columnconfigure(j, weight=1)
            
    def create_app_card(self, parent, app):
        """Создать карточку приложения"""
        card_frame = ttk.Frame(parent, style='AppCard.TFrame', padding=15)
        
        # Заголовок и рейтинг
        header_frame = ttk.Frame(card_frame, style='AppCard.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(header_frame, text=app['name'], style='AppTitle.TLabel').pack(side=tk.LEFT)
        
        rating_frame = ttk.Frame(header_frame, style='AppCard.TFrame')
        rating_frame.pack(side=tk.RIGHT)
        
        ttk.Label(rating_frame, text=f"⭐ {app['rating']}", style='AppCard.TLabel').pack(side=tk.LEFT)
        ttk.Label(rating_frame, text=f"📥 {app['downloads']}", style='AppCard.TLabel').pack(side=tk.LEFT, padx=(10, 0))
        
        # Описание
        desc_text = scrolledtext.ScrolledText(card_frame, wrap=tk.WORD, height=3, 
                                            font=('Segoe UI', 9), borderwidth=0)
        desc_text.insert('1.0', app['description'])
        desc_text.config(state='disabled')
        desc_text.pack(fill=tk.X, pady=(0, 10))
        
        # Особенности
        features_frame = ttk.Frame(card_frame, style='AppCard.TFrame')
        features_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(features_frame, text="Особенности:", style='AppCard.TLabel', 
                 font=('Segoe UI', 9, 'bold')).pack(anchor='w')
        
        for feature in app['features'][:3]:  # Показываем только первые 3 особенности
            ttk.Label(features_frame, text=f"• {feature}", style='AppCard.TLabel',
                     font=('Segoe UI', 9)).pack(anchor='w')
            
        # Информация
        info_frame = ttk.Frame(card_frame, style='AppCard.TFrame')
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(info_frame, text=f"Разработчик: {app['developer']}", 
                 style='AppCard.TLabel', font=('Segoe UI', 9)).pack(anchor='w')
        ttk.Label(info_frame, text=f"Размер: {app['size']} • Версия: {app['version']}", 
                 style='AppCard.TLabel', font=('Segoe UI', 9)).pack(anchor='w')
        
        # Кнопки действий
        actions_frame = ttk.Frame(card_frame, style='AppCard.TFrame')
        actions_frame.pack(fill=tk.X)
        
        if app['installed']:
            if app['update_available']:
                ttk.Button(actions_frame, text="🔄 Обновить", style='Primary.TButton',
                          command=lambda a=app: self.update_app(a)).pack(side=tk.LEFT, padx=(0, 5))
            else:
                ttk.Button(actions_frame, text="▶️ Запустить", style='Primary.TButton',
                          command=lambda a=app: self.run_app(a)).pack(side=tk.LEFT, padx=(0, 5))
                
            ttk.Button(actions_frame, text="🗑️ Удалить", style='Secondary.TButton',
                      command=lambda a=app: self.uninstall_app(a)).pack(side=tk.LEFT)
        else:
            ttk.Button(actions_frame, text="📥 Установить", style='Primary.TButton',
                      command=lambda a=app: self.install_app(a)).pack(side=tk.LEFT, padx=(0, 5))
            
            ttk.Button(actions_frame, text="👁️ Подробнее", style='Secondary.TButton',
                      command=lambda a=app: self.show_app_details(a)).pack(side=tk.LEFT)
                      
        return card_frame
        
    def show_app_details(self, app):
        """Показать детальную информацию о приложении"""
        # Создаем новое окно с деталями
        details_window = tk.Toplevel(self.root)
        details_window.title(f"99SQUAD STUDIO - {app['name']}")
        details_window.geometry("600x700")
        details_window.configure(bg='white')
        details_window.transient(self.root)
        details_window.grab_set()
        
        # Заголовок
        header_frame = ttk.Frame(details_window, style='Header.TFrame', height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        ttk.Label(header_frame, text=app['name'], style='Header.TLabel', 
                 font=('Segoe UI', 16, 'bold')).pack(side=tk.LEFT, padx=20, pady=20)
        
        # Контент
        content_frame = ttk.Frame(details_window, padding=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Рейтинг и информация
        info_frame = ttk.Frame(content_frame)
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(info_frame, text=f"⭐ {app['rating']} • 📥 {app['downloads']} • 🗂️ {app['size']}", 
                 font=('Segoe UI', 12)).pack(side=tk.LEFT)
        
        ttk.Label(info_frame, text=app['price'], font=('Segoe UI', 12, 'bold'),
                 foreground='#107c10').pack(side=tk.RIGHT)
        
        # Описание
        ttk.Label(content_frame, text="Описание", font=('Segoe UI', 14, 'bold')).pack(anchor='w')
        desc_text = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD, height=4,
                                            font=('Segoe UI', 10), borderwidth=0)
        desc_text.insert('1.0', app['description'])
        desc_text.config(state='disabled')
        desc_text.pack(fill=tk.X, pady=(5, 20))
        
        # Особенности
        ttk.Label(content_frame, text="Особенности", font=('Segoe UI', 14, 'bold')).pack(anchor='w')
        features_frame = ttk.Frame(content_frame)
        features_frame.pack(fill=tk.X, pady=(5, 20))
        
        for feature in app['features']:
            ttk.Label(features_frame, text=f"• {feature}", font=('Segoe UI', 10)).pack(anchor='w')
            
        # Системные требования
        ttk.Label(content_frame, text="Системные требования", font=('Segoe UI', 14, 'bold')).pack(anchor='w')
        requirements_frame = ttk.Frame(content_frame)
        requirements_frame.pack(fill=tk.X, pady=(5, 20))
        
        for req in app['requirements']:
            ttk.Label(requirements_frame, text=f"• {req}", font=('Segoe UI', 10)).pack(anchor='w')
            
        # Кнопки действий
        actions_frame = ttk.Frame(content_frame)
        actions_frame.pack(fill=tk.X, pady=20)
        
        if app['installed']:
            ttk.Button(actions_frame, text="▶️ Запустить приложение", style='Primary.TButton',
                      command=lambda: [self.run_app(app), details_window.destroy()]).pack(side=tk.LEFT, padx=(0, 10))
            ttk.Button(actions_frame, text="🗑️ Удалить", style='Secondary.TButton',
                      command=lambda: [self.uninstall_app(app), details_window.destroy()]).pack(side=tk.LEFT)
        else:
            ttk.Button(actions_frame, text="📥 Установить", style='Primary.TButton',
                      command=lambda: [self.install_app(app), details_window.destroy()]).pack(side=tk.LEFT)
                      
    def install_app(self, app):
        """Установить приложение"""
        self.update_status(f"Установка {app['name']}...")
        
        # Показываем прогресс бар
        self.progress_bar.pack(side=tk.RIGHT, padx=10, pady=2)
        
        # Имитируем установку в отдельном потоке
        def install_thread():
            for i in range(101):
                self.progress_var.set(i)
                self.root.update()
                threading.Event().wait(0.03)  # Имитация загрузки
                
            # Устанавливаем приложение
            app['installed'] = True
            self.update_status(f"{app['name']} успешно установлен!")
            
            # Скрываем прогресс бар
            self.progress_bar.pack_forget()
            
            # Обновляем интерфейс
            self.root.after(0, lambda: messagebox.showinfo("Успех", f"{app['name']} успешно установлен!"))
            self.root.after(0, self.show_installed)
            
        threading.Thread(target=install_thread, daemon=True).start()
        
    def uninstall_app(self, app):
        """Удалить приложение"""
        result = messagebox.askyesno("Подтверждение", 
                                   f"Вы уверены, что хотите удалить {app['name']}?")
        if result:
            app['installed'] = False
            self.update_status(f"{app['name']} удален")
            self.show_installed()
            
    def update_app(self, app):
        """Обновить приложение"""
        self.update_status(f"Обновление {app['name']}...")
        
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
                               font=('Segoe UI', 20, 'bold'))
        title_label.pack(anchor='w', pady=(0, 20))
        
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