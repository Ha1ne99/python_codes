import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import time
from datetime import datetime
import webbrowser
import subprocess
import speech_recognition as sr
import pyttsx3

class ModernVoiceAssistant:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_gui()
        self.is_listening = True
        self.commands_count = 0
        self.is_active = True
        
        # Современная цветовая схема
        self.colors = {
            'primary': '#6366f1',
            'primary_dark': '#4338ca',
            'secondary': '#f1f5f9',
            'dark': '#0f172a',
            'darker': '#020617',
            'light': '#64748b',
            'success': '#10b981',
            'warning': '#f59e0b',
            'error': '#ef4444',
            'card_bg': '#1e293b',
            'text_primary': '#f8fafc',
            'text_secondary': '#cbd5e1'
        }
        
        # Инициализация голосового движка
        self.setup_voice()
        
        # Запуск прослушивания
        self.start_listening()
        
        self.speak("Декстер версия 2.0 готов к работе!")
        
    def setup_voice(self):
        """Настройка голосового движка"""
        try:
            self.tts_engine = pyttsx3.init()
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Калибровка микрофона
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
                
        except Exception as e:
            self.log_message(f"Ошибка инициализации голоса: {e}")
    
    def setup_gui(self):
        self.root.title("Dexter AI Assistant v2.0")
        self.root.geometry("1200x800")
        self.root.configure(bg=self.colors['darker'])
        
        # Создаем современный интерфейс
        self.create_modern_interface()
        
    def create_modern_interface(self):
        # Основной контейнер
        main_container = tk.Frame(self.root, bg=self.colors['darker'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Верхняя панель
        self.create_header(main_container)
        
        # Основной контент (две колонки)
        content_frame = tk.Frame(main_container, bg=self.colors['darker'])
        content_frame.pack(fill=tk.BOTH, expand=True, pady=20)
        
        # Левая колонка - быстрые команды
        left_column = tk.Frame(content_frame, bg=self.colors['darker'])
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Правая колонка - лог и управление
        right_column = tk.Frame(content_frame, bg=self.colors['darker'])
        right_column.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Заполняем левую колонку
        self.create_quick_actions(left_column)
        self.create_games_section(left_column)
        
        # Заполняем правую колонку
        self.create_voice_status(right_column)
        self.create_log_section(right_column)
        self.create_control_panel(right_column)
    
    def create_header(self, parent):
        """Создание верхней панели"""
        header_frame = tk.Frame(parent, bg=self.colors['dark'], height=80)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # Логотип и название
        logo_frame = tk.Frame(header_frame, bg=self.colors['dark'])
        logo_frame.pack(side=tk.LEFT, padx=30, pady=20)
        
        logo_label = tk.Label(logo_frame, text="🤖", font=('Arial', 24), 
                             bg=self.colors['dark'], fg=self.colors['primary'])
        logo_label.pack(side=tk.LEFT)
        
        title_frame = tk.Frame(logo_frame, bg=self.colors['dark'])
        title_frame.pack(side=tk.LEFT, padx=10)
        
        title_label = tk.Label(title_frame, text="Dexter AI", 
                              font=('Arial', 20, 'bold'), 
                              bg=self.colors['dark'], fg=self.colors['text_primary'])
        title_label.pack(anchor=tk.W)
        
        subtitle_label = tk.Label(title_frame, text="Голосовой помощник", 
                                font=('Arial', 12), 
                                bg=self.colors['dark'], fg=self.colors['text_secondary'])
        subtitle_label.pack(anchor=tk.W)
        
        # Статистика
        stats_frame = tk.Frame(header_frame, bg=self.colors['dark'])
        stats_frame.pack(side=tk.RIGHT, padx=30, pady=20)
        
        self.stats_label = tk.Label(stats_frame, text="🔴 Ожидание", 
                                   font=('Arial', 11), 
                                   bg=self.colors['dark'], fg=self.colors['warning'])
        self.stats_label.pack(side=tk.RIGHT, padx=10)
        
        self.commands_label = tk.Label(stats_frame, text="Команд: 0", 
                                      font=('Arial', 11), 
                                      bg=self.colors['dark'], fg=self.colors['text_secondary'])
        self.commands_label.pack(side=tk.RIGHT, padx=10)
    
    def create_quick_actions(self, parent):
        """Быстрые действия"""
        section_frame = tk.Frame(parent, bg=self.colors['darker'])
        section_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Заголовок секции
        section_header = tk.Frame(section_frame, bg=self.colors['darker'])
        section_header.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(section_header, text="🚀 Быстрые действия", 
                font=('Arial', 16, 'bold'),
                bg=self.colors['darker'], fg=self.colors['text_primary']).pack(anchor=tk.W)
        
        # Сетка кнопок
        actions_grid = tk.Frame(section_frame, bg=self.colors['darker'])
        actions_grid.pack(fill=tk.X)
        
        actions = [
            ("🌐", "Браузер", self.open_browser),
            ("📺", "YouTube", self.open_youtube),
            ("💬", "Discord", self.open_discord),
            ("📱", "Telegram", self.open_telegram),
            ("🎵", "Spotify", self.open_spotify),
            ("🎮", "Steam", self.open_steam),
            ("⏰", "Время", self.get_time),
            ("📅", "Дата", self.get_date)
        ]
        
        row_frame = None
        for i, (emoji, text, command) in enumerate(actions):
            if i % 4 == 0:
                row_frame = tk.Frame(actions_grid, bg=self.colors['darker'])
                row_frame.pack(fill=tk.X, pady=5)
            
            self.create_modern_button(row_frame, emoji, text, command)
    
    def create_games_section(self, parent):
        """Секция игр"""
        section_frame = tk.Frame(parent, bg=self.colors['darker'])
        section_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок секции
        section_header = tk.Frame(section_frame, bg=self.colors['darker'])
        section_header.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(section_header, text="🎮 Популярные игры", 
                font=('Arial', 16, 'bold'),
                bg=self.colors['darker'], fg=self.colors['text_primary']).pack(anchor=tk.W)
        
        # Сетка игр
        games_frame = tk.Frame(section_frame, bg=self.colors['darker'])
        games_frame.pack(fill=tk.BOTH, expand=True)
        
        games = [
            ("🎯", "CS2", "Запустить Counter-Strike 2", lambda: self.launch_steam_game(730)),
            ("🦀", "Rust", "Запустить Rust", lambda: self.launch_steam_game(252490)),
            ("⚔️", "Dota 2", "Запустить Dota 2", lambda: self.launch_steam_game(570)),
            ("🧩", "GMod", "Запустить Garry's Mod", lambda: self.launch_steam_game(4000)),
            ("🔫", "Apex", "Запустить Apex Legends", lambda: self.launch_steam_game(1172470)),
            ("🏆", "PUBG", "Запустить PUBG", lambda: self.launch_steam_game(578080)),
            ("⛏️", "Minecraft", "Открыть Minecraft", self.open_minecraft),
            ("🐉", "Skyrim", "Запустить Skyrim", lambda: self.launch_steam_game(489830))
        ]
        
        for i, (emoji, title, subtitle, command) in enumerate(games):
            if i % 2 == 0:
                row_frame = tk.Frame(games_frame, bg=self.colors['darker'])
                row_frame.pack(fill=tk.X, pady=5)
            
            self.create_game_card(row_frame, emoji, title, subtitle, command)
    
    def create_voice_status(self, parent):
        """Статус голосового управления"""
        status_frame = tk.Frame(parent, bg=self.colors['card_bg'], relief='flat', bd=0)
        status_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Индикатор статуса
        status_content = tk.Frame(status_frame, bg=self.colors['card_bg'], padx=20, pady=20)
        status_content.pack(fill=tk.X)
        
        self.status_indicator = tk.Label(status_content, text="●", 
                                        font=('Arial', 24),
                                        fg=self.colors['success'], 
                                        bg=self.colors['card_bg'])
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 15))
        
        status_text_frame = tk.Frame(status_content, bg=self.colors['card_bg'])
        status_text_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.status_label = tk.Label(status_text_frame, text="СИСТЕМА АКТИВНА", 
                                    font=('Arial', 14, 'bold'),
                                    fg=self.colors['text_primary'], 
                                    bg=self.colors['card_bg'])
        self.status_label.pack(anchor=tk.W)
        
        self.status_subtitle = tk.Label(status_text_frame, 
                                       text="Скажите 'Декстер' для активации",
                                       font=('Arial', 11),
                                       fg=self.colors['text_secondary'], 
                                       bg=self.colors['card_bg'])
        self.status_subtitle.pack(anchor=tk.W)
        
        # Кнопка активации
        self.voice_btn = tk.Button(status_content, text="🎤 Активировать голос", 
                                  command=self.toggle_voice,
                                  bg=self.colors['primary'], fg='white',
                                  font=('Arial', 11, 'bold'), 
                                  relief='flat', padx=20, pady=8,
                                  bd=0)
        self.voice_btn.pack(side=tk.RIGHT)
    
    def create_log_section(self, parent):
        """Секция лога"""
        section_frame = tk.Frame(parent, bg=self.colors['darker'])
        section_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Заголовок секции
        section_header = tk.Frame(section_frame, bg=self.colors['darker'])
        section_header.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(section_header, text="📋 Журнал активности", 
                font=('Arial', 16, 'bold'),
                bg=self.colors['darker'], fg=self.colors['text_primary']).pack(anchor=tk.W)
        
        # Лог
        log_container = tk.Frame(section_frame, bg=self.colors['card_bg'], relief='flat', bd=0)
        log_container.pack(fill=tk.BOTH, expand=True)
        
        self.log_text = scrolledtext.ScrolledText(log_container, 
                                                 bg=self.colors['dark'],
                                                 fg=self.colors['text_primary'],
                                                 font=('Consolas', 10),
                                                 padx=15, pady=15,
                                                 wrap=tk.WORD,
                                                 relief='flat', bd=0)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
    
    def create_control_panel(self, parent):
        """Панель управления"""
        control_frame = tk.Frame(parent, bg=self.colors['darker'])
        control_frame.pack(fill=tk.X)
        
        # Основные кнопки управления
        buttons_frame = tk.Frame(control_frame, bg=self.colors['darker'])
        buttons_frame.pack(fill=tk.X)
        
        control_buttons = [
            ("⚙️", "Настройки", self.show_settings),
            ("📖", "Команды", self.show_commands),
            ("🔄", "Перезапуск", self.restart_listening),
            ("🚪", "Выход", self.safe_exit)
        ]
        
        for emoji, text, command in control_buttons:
            btn = tk.Button(buttons_frame, text=f"{emoji} {text}", 
                          command=command,
                          bg=self.colors['light'], fg=self.colors['text_primary'],
                          font=('Arial', 10), 
                          relief='flat', padx=15, pady=8,
                          bd=0)
            btn.pack(side=tk.LEFT, padx=5)
    
    def create_modern_button(self, parent, emoji, text, command):
        """Создание современной кнопки"""
        btn = tk.Button(parent, text=f"{emoji} {text}", 
                      command=command,
                      bg=self.colors['card_bg'], fg=self.colors['text_primary'],
                      font=('Arial', 11), 
                      relief='flat', padx=20, pady=12,
                      bd=0, cursor='hand2')
        btn.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
        
        # Эффект при наведении
        def on_enter(e):
            btn.configure(bg=self.colors['primary'])
        def on_leave(e):
            btn.configure(bg=self.colors['card_bg'])
            
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
    
    def create_game_card(self, parent, emoji, title, subtitle, command):
        """Создание карточки игры"""
        card = tk.Frame(parent, bg=self.colors['card_bg'], relief='flat', bd=0)
        card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
        
        card_content = tk.Frame(card, bg=self.colors['card_bg'], padx=15, pady=12)
        card_content.pack(fill=tk.BOTH, expand=True)
        
        # Эмодзи и заголовок
        emoji_label = tk.Label(card_content, text=emoji, font=('Arial', 16),
                              bg=self.colors['card_bg'], fg=self.colors['text_primary'])
        emoji_label.pack(anchor=tk.W)
        
        title_label = tk.Label(card_content, text=title, 
                              font=('Arial', 12, 'bold'),
                              bg=self.colors['card_bg'], fg=self.colors['text_primary'])
        title_label.pack(anchor=tk.W)
        
        subtitle_label = tk.Label(card_content, text=subtitle,
                                font=('Arial', 9),
                                bg=self.colors['card_bg'], fg=self.colors['text_secondary'])
        subtitle_label.pack(anchor=tk.W)
        
        # Кнопка запуска
        launch_btn = tk.Button(card_content, text="Запустить", 
                              command=command,
                              bg=self.colors['primary'], fg='white',
                              font=('Arial', 9), 
                              relief='flat', padx=10, pady=4,
                              bd=0, cursor='hand2')
        launch_btn.pack(anchor=tk.W, pady=(8, 0))
        
        # Эффекты при наведении
        def on_enter(e):
            card.configure(bg=self.colors['primary'])
            card_content.configure(bg=self.colors['primary'])
            emoji_label.configure(bg=self.colors['primary'])
            title_label.configure(bg=self.colors['primary'])
            subtitle_label.configure(bg=self.colors['primary'])
            
        def on_leave(e):
            card.configure(bg=self.colors['card_bg'])
            card_content.configure(bg=self.colors['card_bg'])
            emoji_label.configure(bg=self.colors['card_bg'])
            title_label.configure(bg=self.colors['card_bg'])
            subtitle_label.configure(bg=self.colors['card_bg'])
            
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        card_content.bind("<Enter>", on_enter)
        card_content.bind("<Leave>", on_leave)
    
    def log_message(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted = f"[{timestamp}] {message}"
        self.log_text.insert(tk.END, formatted + "\n")
        self.log_text.see(tk.END)
        print(formatted)
        
    def speak(self, text):
        """Озвучивание текста"""
        try:
            self.log_message(f"Озвучка: {text}")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.log_message(f"Ошибка озвучки: {e}")
    
    def listen(self):
        """Прослушивание команд"""
        try:
            with self.microphone as source:
                self.log_message("Слушаю...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                
            text = self.recognizer.recognize_google(audio, language="ru-RU").lower()
            self.log_message(f"Распознано: {text}")
            return text
            
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            self.log_message("Не удалось распознать речь")
            return None
        except Exception as e:
            self.log_message(f"Ошибка прослушивания: {e}")
            return None
    
    def start_listening(self):
        """Запуск прослушивания"""
        def listen_loop():
            while self.is_listening:
                try:
                    command = self.listen()
                    if command:
                        self.process_voice_command(command)
                    time.sleep(0.1)
                except Exception as e:
                    self.log_message(f"Ошибка в цикле прослушивания: {e}")
                    time.sleep(1)
        
        thread = threading.Thread(target=listen_loop, daemon=True)
        thread.start()
        self.log_message("Прослушивание запущено")
    
    def process_voice_command(self, command):
        """Обработка голосовой команды"""
        self.commands_count += 1
        self.commands_label.config(text=f"Команд: {self.commands_count}")
        
        cmd = command.lower()
        
        # Активационные команды
        if any(word in cmd for word in ["декстер", "декстр"]):
            self.activate()
            return
            
        if any(word in cmd for word in ["стоп", "хватит", "молчи"]):
            self.deactivate()
            return
        
        if not self.is_active:
            return
        
        # Обработка команд
        if any(word in cmd for word in ["браузер", "интернет"]):
            self.open_browser()
            self.speak("Открываю браузер")
            
        elif "ютуб" in cmd:
            self.open_youtube()
            self.speak("Открываю YouTube")
            
        elif "время" in cmd:
            self.get_time()
            
        elif "дата" in cmd:
            self.get_date()
            
        elif any(word in cmd for word in ["дискорд", "discord"]):
            self.open_discord()
            self.speak("Запускаю дискорд")
            
        elif any(word in cmd for word in ["телеграм", "telegram"]):
            self.open_telegram()
            self.speak("Запускаю телеграм")
            
        elif "кс" in cmd or "counter" in cmd:
            self.launch_steam_game(730)
            self.speak("Запускаю кс")
            
        elif "раст" in cmd:
            self.launch_steam_game(252490)
            self.speak("Запускаю раст")
            
        elif "доту" in cmd:
            self.launch_steam_game(570)
            self.speak("Запускаю доту")
            
        elif any(word in cmd for word in ["выход", "выключись"]):
            self.safe_exit()
    
    def open_browser(self):
        webbrowser.open("https://www.google.com")
        self.log_message("Открыт браузер")
    
    def open_youtube(self):
        webbrowser.open("https://www.youtube.com")
        self.log_message("Открыт YouTube")
    
    def open_discord(self):
        try:
            subprocess.Popen("discord", shell=True)
            self.log_message("Запущен Discord")
        except:
            self.log_message("Ошибка запуска Discord")
    
    def open_telegram(self):
        try:
            subprocess.Popen("telegram", shell=True)
            self.log_message("Запущен Telegram")
        except:
            self.log_message("Ошибка запуска Telegram")
    
    def open_spotify(self):
        try:
            subprocess.Popen("spotify", shell=True)
            self.log_message("Запущен Spotify")
        except:
            self.log_message("Ошибка запуска Spotify")
    
    def open_steam(self):
        try:
            subprocess.Popen("steam", shell=True)
            self.log_message("Запущен Steam")
        except:
            self.log_message("Ошибка запуска Steam")
    
    def open_minecraft(self):
        webbrowser.open("https://www.minecraft.net")
        self.log_message("Открыт Minecraft")
        self.speak("Открываю майнкрафт")
    
    def launch_steam_game(self, app_id):
        webbrowser.open(f"steam://rungameid/{app_id}")
        self.log_message(f"Запуск игры через Steam (AppID: {app_id})")
    
    def get_time(self):
        current_time = datetime.now().strftime("%H:%M")
        self.log_message(f"Текущее время: {current_time}")
        self.speak(f"Сейчас {current_time}")
    
    def get_date(self):
        current_date = datetime.now().strftime("%d.%m.%Y")
        self.log_message(f"Сегодня: {current_date}")
        self.speak(f"Сегодня {current_date}")
    
    def toggle_voice(self):
        """Переключение голосового управления"""
        if self.is_active:
            self.deactivate()
        else:
            self.activate()
    
    def activate(self):
        self.is_active = True
        self.status_indicator.config(fg=self.colors['success'])
        self.status_label.config(text="СИСТЕМА АКТИВНА")
        self.status_subtitle.config(text="Голосовое управление включено")
        self.stats_label.config(text="✅ Активен", fg=self.colors['success'])
        self.voice_btn.config(text="🎤 Голос активен", bg=self.colors['success'])
        self.log_message("Система активирована")
        self.speak("Голосовое управление активировано")
    
    def deactivate(self):
        self.is_active = False
        self.status_indicator.config(fg=self.colors['error'])
        self.status_label.config(text="СИСТЕМА НЕАКТИВНА")
        self.status_subtitle.config(text="Скажите 'Декстер' для активации")
        self.stats_label.config(text="🔴 Ожидание", fg=self.colors['warning'])
        self.voice_btn.config(text="🎤 Активировать голос", bg=self.colors['primary'])
        self.log_message("Система деактивирована")
        self.speak("Голосовое управление отключено")
    
    def show_settings(self):
        messagebox.showinfo("Настройки", "Раздел настроек в разработке")
        self.log_message("Открыты настройки")
    
    def show_commands(self):
        commands = """
Доступные голосовые команды:

🎯 Активация:
• "Декстер" - активировать
• "Стоп" - деактивировать

🌐 Приложения:
• "Браузер" - открыть браузер
• "Ютуб" - открыть YouTube
• "Дискорд" - запустить Discord
• "Телеграм" - запустить Telegram

🎮 Игры:
• "Кс" - запустить CS2
• "Раст" - запустить Rust
• "Доту" - запустить Dota 2

📅 Система:
• "Время" - узнать время
• "Дата" - узнать дату
• "Выход" - завершить работу
        """
        messagebox.showinfo("📖 Список команд", commands)
        self.log_message("Показан список команд")
    
    def restart_listening(self):
        self.log_message("Перезапуск системы прослушивания...")
        self.speak("Перезапускаю систему")
    
    def safe_exit(self):
        self.log_message("Завершение работы...")
        self.speak("До свидания!")
        self.is_listening = False
        self.root.quit()

if __name__ == "__main__":
    try:
        app = ModernVoiceAssistant()
        app.root.mainloop()
    except Exception as e:
        print(f"Ошибка: {e}")
        input("Нажмите Enter...")