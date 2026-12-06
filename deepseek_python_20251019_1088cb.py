import speech_recognition as sr
import pyttsx3
import webbrowser
from datetime import datetime
import os
import subprocess
import time
import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import sys
import psutil
import configparser

class VoiceAssistant:
    def __init__(self, root=None):
        self.root = root
        self.is_active = True
        self.is_listening = False
        self.tts_enabled = True
        self.commands_executed = 0
        self.start_time = time.time()
        
        # Базовая конфигурация
        self.config_file = "config.cfg"
        self.load_config()
        
        # Основные команды
        self.steam_games = {
            'кс': 730, 'раст': 252490, 'доту': 570, 'гаррис': 4000,
            'апекс': 1172470, 'пабг': 578080, 'майнкрафт': None,
            'скайрим': 489830, 'фоллаут': 377160, 'витчер': 292030
        }
        
        # Цветовая схема
        self.colors = {
            'bg_dark': '#1a1a1a', 'bg_medium': '#2d2d2d', 'bg_light': '#404040',
            'accent': '#ff4444', 'success': '#44ff44', 'warning': '#ffaa44',
            'error': '#ff4444', 'text_primary': '#ffffff', 'text_secondary': '#cccccc',
            'button_bg': '#333333', 'button_hover': '#444444'
        }
        
        # Инициализация компонентов
        self.setup_tts()
        self.setup_stt()
        
        if self.root:
            self.setup_gui()
            self.start_listening()
        
        self.speak("Декстер версия 2.0 готов к работе!")
        self.log_message("Система запущена", "Система")
    
    def load_config(self):
        """Загрузка конфигурации"""
        self.config = configparser.ConfigParser()
        try:
            if os.path.exists(self.config_file):
                self.config.read(self.config_file)
        except:
            pass
    
    def save_config(self):
        """Сохранение конфигурации"""
        try:
            with open(self.config_file, 'w') as f:
                self.config.write(f)
        except:
            pass
    
    def setup_tts(self):
        """Настройка синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
        except Exception as e:
            print(f"Ошибка TTS: {e}")
    
    def setup_stt(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
        except Exception as e:
            print(f"Ошибка STT: {e}")
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("🎤 Декстер - Голосовой помощник v2.0")
        self.root.geometry("1000x700")
        self.root.configure(bg=self.colors['bg_dark'])
        
        # Главный контейнер
        main_frame = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок
        header_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(header_frame, text="🎤 Декстер v2.0", 
                              font=('Arial', 20, 'bold'), 
                              fg=self.colors['accent'], bg=self.colors['bg_dark'])
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = tk.Label(header_frame, text="Голосовой помощник", 
                                 font=('Arial', 12), 
                                 fg=self.colors['text_secondary'], bg=self.colors['bg_dark'])
        subtitle_label.pack(side=tk.LEFT, padx=10)
        
        self.stats_label = tk.Label(header_frame, text="🔴 Ожидание", 
                                   font=('Arial', 10), 
                                   fg=self.colors['warning'], bg=self.colors['bg_dark'])
        self.stats_label.pack(side=tk.RIGHT)
        
        # Статус панель
        status_frame = tk.Frame(main_frame, bg=self.colors['bg_medium'], 
                               relief='flat', bd=1, padx=15, pady=10)
        status_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.status_indicator = tk.Label(status_frame, text="●", 
                                        font=('Arial', 16),
                                        fg=self.colors['success'], 
                                        bg=self.colors['bg_medium'])
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 10))
        
        status_text_frame = tk.Frame(status_frame, bg=self.colors['bg_medium'])
        status_text_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.status_label = tk.Label(status_text_frame, text="СИСТЕМА АКТИВНА", 
                                    font=('Arial', 12, 'bold'),
                                    fg=self.colors['text_primary'], 
                                    bg=self.colors['bg_medium'])
        self.status_label.pack(anchor=tk.W)
        
        self.status_subtitle = tk.Label(status_text_frame, 
                                       text="Скажите 'Декстер привет' для активации",
                                       font=('Arial', 9),
                                       fg=self.colors['text_secondary'], 
                                       bg=self.colors['bg_medium'])
        self.status_subtitle.pack(anchor=tk.W)
        
        # Быстрые команды
        quick_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        quick_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(quick_frame, text="🚀 Быстрые команды", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        # Первый ряд кнопок
        buttons_frame1 = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame1.pack(fill=tk.X, pady=5)
        
        commands1 = [
            ("🌐 Браузер", "браузер"), ("📺 YouTube", "ютуб"), ("🎮 CS2", "кс"),
            ("🎮 Rust", "раст"), ("🎮 Dota 2", "доту"), ("⏰ Время", "время")
        ]
        
        for text, cmd in commands1:
            btn = tk.Button(buttons_frame1, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                          font=('Arial', 9), relief='flat', padx=10, pady=5)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Второй ряд кнопок
        buttons_frame2 = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame2.pack(fill=tk.X, pady=5)
        
        commands2 = [
            ("💬 Discord", "дискорд"), ("📱 Telegram", "телеграм"), ("🎵 Spotify", "спотифай"),
            ("🎮 Steam", "стим"), ("📅 Дата", "дата"), ("❌ Выход", "выход")
        ]
        
        for text, cmd in commands2:
            btn = tk.Button(buttons_frame2, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                          font=('Arial', 9), relief='flat', padx=10, pady=5)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Лог сообщений
        log_container = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        log_container.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        tk.Label(log_container, text="📋 Журнал активности", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        log_frame = tk.Frame(log_container, bg=self.colors['bg_medium'], 
                            relief='flat', bd=1)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                 bg=self.colors['bg_light'],
                                                 fg=self.colors['text_primary'],
                                                 font=('Consolas', 9),
                                                 padx=10, pady=10,
                                                 wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # Панель управления
        control_frame = tk.Frame(main_frame, bg=self.colors['bg_medium'],
                               relief='flat', bd=1, padx=15, pady=15)
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        main_controls = tk.Frame(control_frame, bg=self.colors['bg_medium'])
        main_controls.pack(fill=tk.X)
        
        self.activate_btn = tk.Button(main_controls, text="✅ Активировать", 
                                     command=self.activate,
                                     bg=self.colors['success'], fg='black',
                                     font=('Arial', 10, 'bold'), padx=15)
        self.activate_btn.pack(side=tk.LEFT, padx=5)
        
        self.deactivate_btn = tk.Button(main_controls, text="⏸️ Пауза", 
                                      command=self.deactivate,
                                      bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                                      font=('Arial', 10), padx=15)
        self.deactivate_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="🎮 Игры", 
                 command=self.show_games_list,
                 bg=self.colors['accent'], fg='white',
                 font=('Arial', 10), padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="📋 Команды", 
                 command=self.show_commands_list,
                 bg=self.colors['warning'], fg='white',
                 font=('Arial', 10), padx=15).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="❌ Выход", 
                 command=self.safe_exit,
                 bg=self.colors['error'], fg='white',
                 font=('Arial', 10, 'bold'), padx=15).pack(side=tk.RIGHT, padx=5)
        
        # Информационная панель
        info_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'])
        info_frame.pack(fill=tk.X)
        
        self.commands_count = tk.Label(info_frame, text="Команд выполнено: 0", 
                                      font=('Arial', 9),
                                      fg=self.colors['text_secondary'], 
                                      bg=self.colors['bg_dark'])
        self.commands_count.pack(side=tk.LEFT)
        
        self.uptime_label = tk.Label(info_frame, text="Время работы: 00:00:00", 
                                    font=('Arial', 9),
                                    fg=self.colors['text_secondary'], 
                                    bg=self.colors['bg_dark'])
        self.uptime_label.pack(side=tk.LEFT, padx=20)
        
        version_label = tk.Label(info_frame, text="Версия 2.0", 
                                font=('Arial', 9, 'bold'),
                                fg=self.colors['accent'], 
                                bg=self.colors['bg_dark'])
        version_label.pack(side=tk.RIGHT)
        
        self.update_gui_status()
    
    def log_message(self, message, category="Инфо"):
        """Логирование сообщений"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] [{category}] {message}"
        
        print(formatted_message)
        if hasattr(self, 'log_text') and self.log_text:
            self.log_text.insert(tk.END, formatted_message + "\n")
            self.log_text.see(tk.END)
    
    def speak(self, text):
        """Озвучивание текста"""
        if not self.tts_enabled:
            return
        try:
            self.log_message(f"Озвучка: {text}", "TTS")
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.log_message(f"Ошибка озвучки: {e}", "Ошибка")
    
    def listen(self):
        """Прослушивание команд"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                self.log_message("Слушаю...", "Распознавание")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                
            text = self.recognizer.recognize_google(audio, language="ru-RU").lower()
            self.log_message(f"Распознано: {text}", "Распознавание")
            return text
            
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            self.log_message("Не удалось распознать речь", "Распознавание")
            return None
        except Exception as e:
            self.log_message(f"Ошибка прослушивания: {e}", "Ошибка")
            return None
    
    def start_listening(self):
        """Запуск прослушивания в отдельном потоке"""
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                try:
                    command = self.listen()
                    if command:
                        self.process_command(command)
                    time.sleep(0.1)
                except Exception as e:
                    self.log_message(f"Ошибка в цикле прослушивания: {e}", "Ошибка")
                    time.sleep(1)
        
        self.listen_thread = threading.Thread(target=listen_loop, daemon=True)
        self.listen_thread.start()
        self.log_message("Прослушивание запущено", "Система")
    
    def process_direct_command(self, command):
        """Обработка прямой команды (из кнопки)"""
        self.log_message(f"Прямая команда: {command}", "Система")
        self.process_command(command)
    
    def process_command(self, command):
        """Обработка голосовой команды"""
        if not command:
            return
            
        self.commands_executed += 1
        
        # Проверка команд активации/деактивации (работают всегда)
        if any(phrase in command for phrase in ["декстер хватит", "декстер стоп", "декстер молчи"]):
            self.deactivate()
            return
            
        if any(phrase in command for phrase in ["декстер здарова", "декстер привет", "декстер слушай"]):
            self.activate()
            return
        
        # Если система не активна - игнорируем обычные команды
        if not self.is_active:
            self.log_message(f"Игнорирую команду '{command}' - система неактивна", "Система")
            return
        
        # Обработка команд (только если система активна)
        response = self.execute_command(command)
        if response:
            self.speak(response)
    
    def execute_command(self, command):
        """Выполнение конкретной команды"""
        command_lower = command.lower()
        
        # Браузер
        if any(word in command_lower for word in ["браузер", "интернет"]):
            webbrowser.open("https://www.google.com")
            return "Открываю браузер"
        
        # YouTube
        elif any(word in command_lower for word in ["ютуб", "youtube"]):
            webbrowser.open("https://www.youtube.com")
            return "Открываю YouTube"
        
        # Поиск
        elif any(word in command_lower for word in ["найди", "поиск"]):
            query = command_lower.replace("найди", "").replace("поиск", "").strip()
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"Ищу {query}"
            else:
                return "Что искать?"
        
        # Время
        elif any(word in command_lower for word in ["время", "час", "времени", "сколько времени"]):
            current_time = datetime.now().strftime("%H:%M")
            return f"Сейчас {current_time}"
        
        # Дата
        elif any(word in command_lower for word in ["дата", "число", "числа", "какое число"]):
            current_date = datetime.now().strftime("%d.%m.%Y")
            return f"Сегодня {current_date}"
        
        # Музыка
        elif any(word in command_lower for word in ["музыка", "музыку"]):
            webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            return "Включаю музыку"
        
        # Приложения
        elif any(word in command_lower for word in ["дискорд", "discord"]):
            try:
                subprocess.Popen("discord", shell=True)
                return "Запускаю Discord"
            except:
                return "Не удалось запустить Discord"
        
        elif any(word in command_lower for word in ["телеграм", "telegram", "тг"]):
            try:
                subprocess.Popen("telegram", shell=True)
                return "Запускаю Telegram"
            except:
                return "Не удалось запустить Telegram"
        
        elif any(word in command_lower for word in ["спотифай", "spotify"]):
            try:
                subprocess.Popen("spotify", shell=True)
                return "Запускаю Spotify"
            except:
                return "Не удалось запустить Spotify"
        
        elif any(word in command_lower for word in ["стим", "steam"]):
            try:
                subprocess.Popen("steam", shell=True)
                return "Запускаю Steam"
            except:
                return "Не удалось запустить Steam"
        
        # Запуск игр через Steam
        for game_name, game_id in self.steam_games.items():
            if game_name in command_lower:
                return self.launch_steam_game(game_name, game_id)
        
        # Выключение
        elif any(word in command_lower for word in ["выход", "выключись", "пока"]):
            self.safe_exit()
            return "До свидания!"
        
        else:
            return "Не понял команду. Попробуйте еще раз."
    
    def launch_steam_game(self, game_name, app_id):
        """Запуск игры через Steam"""
        try:
            if app_id:
                steam_url = f"steam://rungameid/{app_id}"
                webbrowser.open(steam_url)
                self.log_message(f"Запускаю {game_name} (AppID: {app_id})", "Игры")
                return f"Запускаю {game_name}"
            else:
                # Для игр не из Steam
                if game_name == "майнкрафт":
                    webbrowser.open("https://www.minecraft.net")
                    return "Открываю Minecraft в браузере"
                else:
                    return f"Запускаю {game_name}"
        except Exception as e:
            error_msg = f"Не удалось запустить {game_name}: {e}"
            self.log_message(error_msg, "Ошибка")
            return error_msg
    
    def activate(self):
        """Активация помощника"""
        self.is_active = True
        self.log_message("Система активирована", "Система")
        self.speak("Декстер активирован! Слушаю ваши команды")
        self.update_gui_status()
    
    def deactivate(self):
        """Деактивация помощника"""
        self.is_active = False
        self.log_message("Система деактивирована", "Система")
        self.speak("Декстер переходит в режим ожидания")
        self.update_gui_status()
    
    def update_gui_status(self):
        """Обновление статуса в GUI"""
        if self.is_active:
            self.status_indicator.config(fg=self.colors['success'])
            self.status_label.config(text="СИСТЕМА АКТИВНА")
            self.status_subtitle.config(text="Скажите 'Декстер стоп' для паузы")
            self.stats_label.config(text="✅ Активен", fg=self.colors['success'])
            self.activate_btn.config(bg=self.colors['success'], fg='black')
            self.deactivate_btn.config(bg=self.colors['button_bg'], fg=self.colors['text_primary'])
        else:
            self.status_indicator.config(fg=self.colors['error'])
            self.status_label.config(text="СИСТЕМА НЕАКТИВНА")
            self.status_subtitle.config(text="Скажите 'Декстер привет' для активации")
            self.stats_label.config(text="🔴 Ожидание", fg=self.colors['warning'])
            self.activate_btn.config(bg=self.colors['accent'], fg='white')
            self.deactivate_btn.config(bg=self.colors['error'], fg='white')
        
        self.commands_count.config(text=f"Команд выполнено: {self.commands_executed}")
        
        # Обновление времени работы
        uptime = int(time.time() - self.start_time)
        hours = uptime // 3600
        minutes = (uptime % 3600) // 60
        seconds = uptime % 60
        self.uptime_label.config(text=f"Время работы: {hours:02d}:{minutes:02d}:{seconds:02d}")
        
        # Планируем следующее обновление
        if hasattr(self, 'root'):
            self.root.after(1000, self.update_gui_status)
    
    def safe_exit(self):
        """Безопасный выход из программы"""
        self.log_message("Завершение работы...", "Система")
        self.speak("Декстер завершает работу! До свидания!")
        self.is_listening = False
        self.save_config()
        if self.root:
            self.root.quit()
        else:
            sys.exit(0)

    def show_games_list(self):
        """Показать список игр"""
        games_window = tk.Toplevel(self.root)
        games_window.title("🎮 Доступные игры")
        games_window.geometry("400x300")
        games_window.configure(bg=self.colors['bg_dark'])
        
        # Заголовок
        title_frame = tk.Frame(games_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(title_frame, text="🎮 Доступные игры", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()
        
        # Список игр в текстовом поле
        games_text = scrolledtext.ScrolledText(games_window, 
                                              bg=self.colors['bg_medium'],
                                              fg=self.colors['text_primary'],
                                              font=('Arial', 10))
        games_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Формируем список игр
        games_list = ""
        for game_name, app_id in self.steam_games.items():
            games_list += f"• {game_name}"
            if app_id:
                games_list += f" (Steam)"
            games_list += "\n"
        
        games_text.insert(tk.END, games_list)
        games_text.config(state=tk.DISABLED)
        
        # Кнопка закрытия
        close_btn = tk.Button(games_window, text="Закрыть", 
                             command=games_window.destroy,
                             bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                             font=('Arial', 10), padx=20, pady=5)
        close_btn.pack(pady=10)

    def show_commands_list(self):
        """Показать список команд"""
        commands_window = tk.Toplevel(self.root)
        commands_window.title("📋 Все команды")
        commands_window.geometry("500x400")
        commands_window.configure(bg=self.colors['bg_dark'])
        
        # Заголовок
        title_frame = tk.Frame(commands_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(title_frame, text="📋 Все команды", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()
        
        # Текстовое поле с командами
        commands_text = scrolledtext.ScrolledText(commands_window, 
                                                bg=self.colors['bg_medium'],
                                                fg=self.colors['text_primary'],
                                                font=('Arial', 10))
        commands_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Формируем список команд
        commands_info = """
🌐 Браузер и приложения:
• Браузер, интернет
• Ютуб, youtube  
• Найди [запрос], поиск
• Дискорд, discord
• Телеграм, telegram
• Стим, steam

🎮 Игры:
• Кс, cs (CS2)
• Раст, rust
• Доту, dota
• Гаррис, gmod
• Апекс, apex
• Майнкрафт, minecraft
• Скайрим, skyrim
• Фоллаут, fallout
• Витчер, witcher

📅 Система:
• Время, который час
• Дата, какое число
• Музыка, включи музыку
• Выход, выключись

🎯 Активация:
• Декстер привет, Декстер слушай
• Декстер стоп, Декстер хватит
        """
        commands_text.insert(tk.END, commands_info)
        commands_text.config(state=tk.DISABLED)
        
        # Кнопка закрытия
        close_btn = tk.Button(commands_window, text="Закрыть", 
                             command=commands_window.destroy,
                             bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                             font=('Arial', 10), padx=20, pady=5)
        close_btn.pack(pady=10)

def main():
    """Главная функция"""
    try:
        root = tk.Tk()
        assistant = VoiceAssistant(root)
        
        # Обработка закрытия окна
        root.protocol("WM_DELETE_WINDOW", assistant.safe_exit)
        
        root.mainloop()
        
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
        input("Нажмите Enter для выхода...")

if __name__ == "__main__":
    main()