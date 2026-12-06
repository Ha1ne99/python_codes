import speech_recognition as sr
import pyttsx3
import webbrowser
import re
from datetime import datetime
import os
import subprocess
import random
import time
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import sys
import psutil
import json
import configparser

class VoiceAssistant:
    def __init__(self, root=None):
        self.root = root
        self.is_active = True
        self.is_listening = False
        self.log_text = None
        self.tts_enabled = True
        self.commands_history = []
        self.current_volume = 1.0
        self.current_rate = 150
        self.commands_executed = 0
        self.start_time = time.time()
        self.need_activation = False  # Нужна активация по имени
        
        # Загрузка конфигурации
        self.config_file = "config.cfg"
        self.load_config()
        
        # Словарь игр и их AppID в Steam
        self.steam_games = {
            'кс': 730,           # CS:GO/CS2
            'cs': 730,           # CS:GO/CS2
            'контр страйк': 730, # CS:GO/CS2
            'counter strike': 730, # CS:GO/CS2
            # ... остальные игры остаются без изменений
        }
        
        # ... остальной код инициализации без изменений ...
        
    def get_natural_time(self):
        """Получить время в естественном формате для озвучки"""
        now = datetime.now()
        hour = now.hour
        minute = now.minute
        
        # Преобразуем часы в текстовый формат
        if hour == 0:
            hour_text = "полночь"
        elif hour == 12:
            hour_text = "полдень"
        else:
            hour_text = f"{hour} часов"
        
        # Обработка минут
        if minute == 0:
            minute_text = "ровно"
        elif minute == 1:
            minute_text = "одна минута"
        elif minute == 2:
            minute_text = "две минуты"
        elif minute == 21:
            minute_text = "двадцать одна минута"
        elif minute == 31:
            minute_text = "тридцать одна минута"
        elif minute == 41:
            minute_text = "сорок одна минута"
        elif minute == 51:
            minute_text = "пятьдесят одна минута"
        elif minute < 10:
            minute_text = f"ноль {minute} минут"
        elif minute < 20:
            minutes_special = {
                11: "одиннадцать минут",
                12: "двенадцать минут", 
                13: "тринадцать минут",
                14: "четырнадцать минут",
                15: "пятнадцать минут",
                16: "шестнадцать минут",
                17: "семнадцать минут",
                18: "восемнадцать минут",
                19: "девятнадцать минут"
            }
            minute_text = minutes_special.get(minute, f"{minute} минут")
        else:
            tens = minute // 10
            ones = minute % 10
            
            tens_text = {
                2: "двадцать",
                3: "тридцать", 
                4: "сорок",
                5: "пятьдесят"
            }.get(tens, "")
            
            ones_text = {
                0: "",
                1: "одна",
                2: "две",
                3: "три",
                4: "четыре", 
                5: "пять",
                6: "шесть",
                7: "семь",
                8: "восемь",
                9: "девять"
            }.get(ones, "")
            
            if ones == 0:
                minute_text = f"{tens_text} минут"
            elif ones == 1:
                minute_text = f"{tens_text} {ones_text} минута"
            elif ones in [2, 3, 4]:
                minute_text = f"{tens_text} {ones_text} минуты"
            else:
                minute_text = f"{tens_text} {ones_text} минут"
        
        return f"Сейчас {hour_text} {minute_text}"

    def get_natural_date(self):
        """Получить дату в естественном формате для озвучки"""
        now = datetime.now()
        day = now.day
        month = now.month
        year = now.year
        
        # Преобразуем день
        if day == 1:
            day_text = "первое"
        elif day == 2:
            day_text = "второе"
        elif day == 3:
            day_text = "третье"
        elif day == 4:
            day_text = "четвертое"
        elif day == 5:
            day_text = "пятое"
        elif day == 6:
            day_text = "шестое"
        elif day == 7:
            day_text = "седьмое"
        elif day == 8:
            day_text = "восьмое"
        elif day == 9:
            day_text = "девятое"
        elif day == 10:
            day_text = "десятое"
        elif day == 11:
            day_text = "одиннадцатое"
        elif day == 12:
            day_text = "двенадцатое"
        elif day == 13:
            day_text = "тринадцатое"
        elif day == 14:
            day_text = "четырнадцатое"
        elif day == 15:
            day_text = "пятнадцатое"
        elif day == 16:
            day_text = "шестнадцатое"
        elif day == 17:
            day_text = "семнадцатое"
        elif day == 18:
            day_text = "восемнадцатое"
        elif day == 19:
            day_text = "девятнадцатое"
        elif day == 20:
            day_text = "двадцатое"
        elif day == 21:
            day_text = "двадцать первое"
        elif day == 22:
            day_text = "двадцать второе"
        elif day == 23:
            day_text = "двадцать третье"
        elif day == 24:
            day_text = "двадцать четвертое"
        elif day == 25:
            day_text = "двадцать пятое"
        elif day == 26:
            day_text = "двадцать шестое"
        elif day == 27:
            day_text = "двадцать седьмое"
        elif day == 28:
            day_text = "двадцать восьмое"
        elif day == 29:
            day_text = "двадцать девятое"
        elif day == 30:
            day_text = "тридцатое"
        elif day == 31:
            day_text = "тридцать первое"
        else:
            day_text = str(day)
        
        # Преобразуем месяц
        month_text = {
            1: "января",
            2: "февраля", 
            3: "марта",
            4: "апреля",
            5: "мая",
            6: "июня",
            7: "июля",
            8: "августа",
            9: "сентября",
            10: "октября",
            11: "ноября",
            12: "декабря"
        }.get(month, "")
        
        # Преобразуем год
        year_text = f"{year} года"
        
        return f"Сегодня {day_text} {month_text} {year_text}"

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
        
        # Время - ИСПРАВЛЕННАЯ ЧАСТЬ
        elif any(word in command_lower for word in ["время", "час", "времени", "сколько времени", "который час"]):
            natural_time = self.get_natural_time()
            # Также показываем точное время в логе
            current_time = datetime.now().strftime("%H:%M")
            self.log_message(f"Текущее время: {current_time}", "Система")
            return natural_time
        
        # Дата - ИСПРАВЛЕННАЯ ЧАСТЬ  
        elif any(word in command_lower for word in ["дата", "число", "числа", "какое число", "какое сегодня число"]):
            natural_date = self.get_natural_date()
            # Также показываем точную дату в логе
            current_date = datetime.now().strftime("%d.%m.%Y")
            self.log_message(f"Текущая дата: {current_date}", "Система")
            return natural_date
        
        # Музыка
        elif any(word in command_lower for word in ["музыка", "музыку"]):
            webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            return "Включаю музыку"
        
        # Discord
        elif any(word in command_lower for word in ["дискорд", "discord"]):
            return self.open_application("discord", "Discord")
        
        # ... остальные команды без изменений ...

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

    # ... остальные методы без изменений ...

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
        input("Нажмите Enter для выхода...")
        sys.exit(1)

if __name__ == "__main__":
    main()