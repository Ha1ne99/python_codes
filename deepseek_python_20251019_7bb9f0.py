import tkinter as tk
from tkinter import scrolledtext
import threading
import time
from datetime import datetime

class SimpleVoiceAssistant:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_gui()
        self.is_listening = False
        self.commands_count = 0
        
    def setup_gui(self):
        self.root.title("Декстер v2.0")
        self.root.geometry("800x600")
        self.root.configure(bg='#1a1a1a')
        
        # Заголовок
        title = tk.Label(self.root, text="🎤 Декстер v2.0", 
                        font=('Arial', 20, 'bold'), 
                        fg='#ff4444', bg='#1a1a1a')
        title.pack(pady=10)
        
        # Статус
        self.status_label = tk.Label(self.root, text="✅ СИСТЕМА АКТИВНА", 
                                   font=('Arial', 12, 'bold'),
                                   fg='#44ff44', bg='#1a1a1a')
        self.status_label.pack()
        
        # Быстрые команды
        commands_frame = tk.Frame(self.root, bg='#1a1a1a')
        commands_frame.pack(pady=10)
        
        commands = [
            ("🌐 Браузер", self.open_browser),
            ("📺 YouTube", self.open_youtube),
            ("🎮 Игры", self.show_games),
            ("⏰ Время", self.get_time),
            ("📅 Дата", self.get_date),
            ("❌ Выход", self.safe_exit)
        ]
        
        for text, command in commands:
            btn = tk.Button(commands_frame, text=text, 
                          command=command,
                          bg='#333333', fg='white',
                          font=('Arial', 10), padx=10, pady=5)
            btn.pack(side=tk.LEFT, padx=2)
        
        # Лог
        log_label = tk.Label(self.root, text="Журнал активности:", 
                           fg='white', bg='#1a1a1a', font=('Arial', 11))
        log_label.pack(pady=(20,5))
        
        self.log_text = scrolledtext.ScrolledText(self.root, 
                                                 height=15,
                                                 bg='#2d2d2d', fg='white',
                                                 font=('Consolas', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        # Инфо
        info_frame = tk.Frame(self.root, bg='#1a1a1a')
        info_frame.pack(fill=tk.X, pady=10)
        
        self.counter_label = tk.Label(info_frame, text="Команд: 0", 
                                     fg='#cccccc', bg='#1a1a1a')
        self.counter_label.pack(side=tk.LEFT, padx=20)
        
        # Запускаем симуляцию голосового управления
        self.start_voice_simulation()
        
    def log_message(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        print(f"[{timestamp}] {message}")
        
    def open_browser(self):
        self.log_message("Открываю браузер")
        self.commands_count += 1
        self.counter_label.config(text=f"Команд: {self.commands_count}")
        
    def open_youtube(self):
        self.log_message("Открываю YouTube")
        self.commands_count += 1
        self.counter_label.config(text=f"Команд: {self.commands_count}")
        
    def show_games(self):
        self.log_message("Показываю список игр")
        games = ["CS2", "Rust", "Dota 2", "Minecraft", "GTA V", "Apex Legends"]
        self.log_message(f"Доступные игры: {', '.join(games)}")
        self.commands_count += 1
        self.counter_label.config(text=f"Команд: {self.commands_count}")
        
    def get_time(self):
        current_time = datetime.now().strftime("%H:%M:%S")
        self.log_message(f"Текущее время: {current_time}")
        self.commands_count += 1
        self.counter_label.config(text=f"Команд: {self.commands_count}")
        
    def get_date(self):
        current_date = datetime.now().strftime("%d.%m.%Y")
        self.log_message(f"Сегодня: {current_date}")
        self.commands_count += 1
        self.counter_label.config(text=f"Команд: {self.commands_count}")
        
    def safe_exit(self):
        self.log_message("Завершение работы...")
        self.root.quit()
        
    def start_voice_simulation(self):
        def simulate_voice():
            time.sleep(2)
            self.log_message("СИСТЕМА: Декстер версия 2.0 готов к работе!")
            time.sleep(1)
            self.log_message("СИСТЕМА: Используйте кнопки для управления")
            
        thread = threading.Thread(target=simulate_voice, daemon=True)
        thread.start()

if __name__ == "__main__":
    try:
        app = SimpleVoiceAssistant()
        app.log_message("Запуск системы...")
        app.root.mainloop()
    except Exception as e:
        print(f"Ошибка: {e}")
        input("Нажмите Enter...")