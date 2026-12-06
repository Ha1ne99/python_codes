import tkinter as tk
from tkinter import ttk, messagebox
import speech_recognition as sr
import pyttsx3
import json
import os

class VoiceAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("Голосовой ассистент")
        self.root.geometry("600x500")
        
        # Инициализация распознавания речи
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Инициализация синтеза речи
        self.tts_engine = pyttsx3.init()
        
        # Настройки по умолчанию
        self.settings_file = "settings.json"
        self.default_settings = {
            "voice_speed": 150,
            "voice_volume": 0.8,
            "language": "ru-RU"
        }
        
        # Загрузка настроек
        self.settings = self.load_settings()
        
        # Инициализация переменных для окон
        self.settings_window = None
        
        self.create_main_interface()
        
    def create_main_interface(self):
        # Основная рамка
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок
        title_label = ttk.Label(main_frame, text="Голосовой ассистент", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Кнопка активации
        self.activate_btn = ttk.Button(main_frame, text="Активировать ассистента", 
                                      command=self.activate_assistant)
        self.activate_btn.pack(pady=10)
        
        # Область для вывода текста
        self.text_output = tk.Text(main_frame, height=15, width=60, 
                                  font=("Arial", 10), wrap=tk.WORD)
        self.text_output.pack(pady=10, fill=tk.BOTH, expand=True)
        
        # Полоса прокрутки для текстовой области
        scrollbar = ttk.Scrollbar(self.text_output)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_output.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.text_output.yview)
        
        # Кнопка настроек
        settings_btn = ttk.Button(main_frame, text="Настройки", 
                                 command=self.show_settings)
        settings_btn.pack(pady=5)
        
        # Статусная строка
        self.status_var = tk.StringVar(value="Готов к работе")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, 
                                relief=tk.SUNKEN, anchor=tk.W)
        status_label.pack(fill=tk.X, pady=5)
        
    def activate_assistant(self):
        self.update_status("Слушаю...")
        self.add_message("Ассистент: Слушаю...")
        
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source)
                audio = self.recognizer.listen(source, timeout=5)
                
            text = self.recognizer.recognize_google(audio, language=self.settings["language"])
            self.add_message(f"Вы: {text}")
            self.process_command(text)
            
        except sr.WaitTimeoutError:
            self.add_message("Ассистент: Время ожидания истекло")
            self.update_status("Таймаут")
        except sr.UnknownValueError:
            self.add_message("Ассистент: Не удалось распознать речь")
            self.update_status("Ошибка распознавания")
        except sr.RequestError as e:
            self.add_message(f"Ассистент: Ошибка сервиса распознавания: {e}")
            self.update_status("Ошибка сервиса")
        except Exception as e:
            self.add_message(f"Ассистент: Произошла ошибка: {e}")
            self.update_status("Ошибка")
    
    def process_command(self, command):
        command = command.lower()
        response = ""
        
        if "привет" in command or "здравствуй" in command:
            response = "Привет! Чем могу помочь?"
        elif "время" in command:
            from datetime import datetime
            current_time = datetime.now().strftime("%H:%M")
            response = f"Сейчас {current_time}"
        elif "погода" in command:
            response = "К сожалению, информация о погоде временно недоступна"
        elif "спасибо" in command:
            response = "Пожалуйста! Обращайтесь еще!"
        elif "пока" in command or "до свидания" in command:
            response = "До свидания! Хорошего дня!"
        else:
            response = "Извините, я не понял команду. Попробуйте еще раз."
        
        self.add_message(f"Ассистент: {response}")
        self.speak(response)
        self.update_status("Обработка завершена")
    
    def speak(self, text):
        try:
            # Установка скорости и громкости
            self.tts_engine.setProperty('rate', self.settings["voice_speed"])
            self.tts_engine.setProperty('volume', self.settings["voice_volume"])
            
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.add_message(f"Ошибка синтеза речи: {e}")
    
    def add_message(self, message):
        self.text_output.insert(tk.END, message + "\n")
        self.text_output.see(tk.END)
        self.root.update()
    
    def update_status(self, status):
        self.status_var.set(status)
        self.root.update()
    
    def show_settings(self):
        # Проверяем, существует ли уже окно настроек
        if self.settings_window and self.settings_window.winfo_exists():
            self.settings_window.lift()
            return
        
        # Создаем новое окно
        self.settings_window = tk.Toplevel(self.root)
        self.settings_window.title("Настройки")
        self.settings_window.geometry("400x300")
        self.settings_window.resizable(False, False)
        
        # Создаем интерфейс настроек
        self.create_settings_interface()
    
    def create_settings_interface(self):
        settings_frame = ttk.Frame(self.settings_window, padding="20")
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        # Скорость речи
        ttk.Label(settings_frame, text="Скорость речи:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.speed_var = tk.IntVar(value=self.settings["voice_speed"])
        speed_scale = ttk.Scale(settings_frame, from_=100, to=300, 
                               variable=self.speed_var, orient=tk.HORIZONTAL)
        speed_scale.grid(row=0, column=1, sticky=tk.EW, pady=5)
        
        # Громкость
        ttk.Label(settings_frame, text="Громкость:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.volume_var = tk.DoubleVar(value=self.settings["voice_volume"])
        volume_scale = ttk.Scale(settings_frame, from_=0.0, to=1.0, 
                                variable=self.volume_var, orient=tk.HORIZONTAL)
        volume_scale.grid(row=1, column=1, sticky=tk.EW, pady=5)
        
        # Язык
        ttk.Label(settings_frame, text="Язык:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.language_var = tk.StringVar(value=self.settings["language"])
        language_combo = ttk.Combobox(settings_frame, textvariable=self.language_var,
                                     values=["ru-RU", "en-US"])
        language_combo.grid(row=2, column=1, sticky=tk.EW, pady=5)
        
        # Кнопки сохранения и отмены
        button_frame = ttk.Frame(settings_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Сохранить", 
                  command=self.save_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Отмена", 
                  command=self.settings_window.destroy).pack(side=tk.LEFT, padx=5)
        
        # Настройка веса колонок для правильного растягивания
        settings_frame.columnconfigure(1, weight=1)
    
    def save_settings(self):
        try:
            self.settings = {
                "voice_speed": self.speed_var.get(),
                "voice_volume": self.volume_var.get(),
                "language": self.language_var.get()
            }
            
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
            
            messagebox.showinfo("Успех", "Настройки сохранены!")
            self.settings_window.destroy()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить настройки: {e}")
    
    def load_settings(self):
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # Сохраняем настройки по умолчанию
                with open(self.settings_file, 'w', encoding='utf-8') as f:
                    json.dump(self.default_settings, f, ensure_ascii=False, indent=2)
                return self.default_settings.copy()
        except Exception as e:
            print(f"Ошибка загрузки настроек: {e}")
            return self.default_settings.copy()

def main():
    root = tk.Tk()
    app = VoiceAssistant(root)
    root.mainloop()

if __name__ == "__main__":
    main()