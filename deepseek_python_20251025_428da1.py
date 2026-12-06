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
import pyautogui
import pygame
import pyjokes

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
        
        # Инициализация pygame для звуковых эффектов
        try:
            pygame.mixer.init()
            self.sound_enabled = True
        except:
            self.sound_enabled = False
        
        # Загрузка конфигурации
        self.config_file = "config.cfg"
        self.load_config()
        
        # Словарь игр и их AppID в Steam
        self.steam_games = {
            'кс': 730,           # CS:GO/CS2
            'cs': 730,           # CS:GO/CS2
            'контр страйк': 730, # CS:GO/CS2
            'counter strike': 730, # CS:GO/CS2
            'раст': 252490,      # Rust
            'rust': 252490,      # Rust
            'доту': 570,         # Dota 2
            'dota': 570,         # Dota 2
            'dota 2': 570,       # Dota 2
            'гаррис': 4000,      # GMod
            'gmod': 4000,        # GMod
            'garrys mod': 4000,  # GMod
            'апекс': 1172470,    # Apex Legends
            'apex': 1172470,     # Apex Legends
            'apex legends': 1172470, # Apex Legends
            'пабг': 578080,      # PUBG
            'pubg': 578080,      # PUBG
            'playerunknowns battlegrounds': 578080, # PUBG
            'гта': 271590,       # GTA V
            'gta': 271590,       # GTA V
            'gta 5': 271590,     # GTA V
            'grand theft auto': 271590, # GTA V
            'скайрим': 489830,   # Skyrim
            'skyrim': 489830,    # Skyrim
            'фоллаут': 377160,   # Fallout 4
            'fallout': 377160,   # Fallout 4
            'fallout 4': 377160, # Fallout 4
            'витчер': 292030,    # Witcher 3
            'witcher': 292030,   # Witcher 3
            'witcher 3': 292030, # Witcher 3
            'майнкрафт': None,   # Не в Steam
            'minecraft': None,   # Не в Steam
            'слайм ранчер': 433340,  # Slime Rancher
            'slime rancher': 433340, # Slime Rancher
            'муд ранер': 608800,     # MudRunner
            'mudrunner': 608800,     # MudRunner
            'терария': 105600,       # Terraria
            'terraria': 105600,      # Terraria
            'андертейл': 391540,     # Undertale
            'undertale': 391540,     # Undertale
            'фар край 4': 298110,    # Far Cry 4
            'far cry 4': 298110,     # Far Cry 4
            'фростпанк': 323190,     # Frostpunk
            'frostpunk': 323190,     # Frostpunk
            'бакшот рулет': 1782210, # Buckshot Roulette
            'buckshot roulette': 1782210, # Buckshot Roulette
            'обс студио': 1281930,   # OBS Studio
            'obs studio': 1281930,   # OBS Studio
            'пайдей 2': 218620,      # Payday 2
            'payday 2': 218620,      # Payday 2
            'рафт': 648800,          # Raft
            'raft': 648800,          # Raft
            'волпепер енджин': 1621690, # Wallpaper Engine
            'wallpaper engine': 1621690, # Wallpaper Engine
            'миндастри': 555160,     # Mindustry
            'mindustry': 555160,     # Mindustry
            'амонг ас': 945360,      # Among Us
            'among us': 945360,       # Among Us
            'ассасин крид': 341800,   # Assassin's Creed Unity
            'assassin creed': 341800, # Assassin's Creed
            'бехолдер': 475550,      # Beholder
            'beholder': 475550,       # Beholder
            'блэк меса': 362890,     # Black Mesa
            'black mesa': 362890,     # Black Mesa
            'бордерлендс': 49520,    # Borderlands 2
            'borderlands': 49520,     # Borderlands 2
            'бридж конструктор': 684410, # Bridge Constructor Portal
            'bridge constructor': 684410, # Bridge Constructor Portal
            'констрактор портал': 684410, # Bridge Constructor Portal
            'контр страйк сорс': 240, # Counter-Strike: Source
            'counter strike source': 240, # Counter-Strike: Source
            'крю': 646910,           # The Crew 2
            'the crew': 646910,       # The Crew 2
            'дейз': 221100,          # DayZ
            'dayz': 221100,           # DayZ
            'девил мэй кри': 601150,  # Devil May Cry 5
            'devil may cry': 601150,  # Devil May Cry 5
            'дум': 379720,           # DOOM Eternal
            'doom': 379720,           # DOOM Eternal
            'дайинг лайт': 239140,    # Dying Light
            'dying light': 239140,    # Dying Light
            'евро трак': 227300,     # Euro Truck Simulator 2
            'euro truck': 227300,     # Euro Truck Simulator 2
            'фар край 3': 220240,    # Far Cry® 3
            'far cry 3': 220240,      # Far Cry® 3
            'форест': 242760,        # The Forest
            'the forest': 242760,     # The Forest
            'форза': 1293830,        # Forza Horizon 4
            'forza': 1293830,         # Forza Horizon 4
            'хеллдайверс': 394510,   # HELLDIVERS™
            'helldivers': 394510,     # HELLDIVERS™
            'хотлайн майами': 219150, # Hotline Miami
            'hotline miami': 219150,  # Hotline Miami
            'хотлайн майами 2': 274170, # Hotline Miami 2
            'hotline miami 2': 274170, # Hotline Miami 2
        }
        
        # Словарь процессов для закрытия
        self.process_names = {
            'браузер': ['chrome', 'firefox', 'msedge', 'opera', 'browser', 'iexplore', 'safari', 'vivaldi', 'brave'],
            'browser': ['chrome', 'firefox', 'msedge', 'opera', 'browser', 'iexplore', 'safari', 'vivaldi', 'brave'],
            'стим': ['steam'],
            'steam': ['steam'],
            'дискорд': ['discord'],
            'discord': ['discord'],
            'телеграм': ['telegram'],
            'telegram': ['telegram'],
            'спотифай': ['spotify'],
            'spotify': ['spotify'],
            'обс': ['obs', 'obs64'],
            'obs': ['obs', 'obs64'],
            'юнити': ['unity'],
            'unity': ['unity'],
            'кс': ['cs2', 'csgo', 'counter-strike'],
            'cs': ['cs2', 'csgo', 'counter-strike'],
            'counter strike': ['cs2', 'csgo', 'counter-strike'],
            'раст': ['rust'],
            'rust': ['rust'],
            'доту': ['dota2'],
            'dota': ['dota2'],
            'гаррис': ['gmod'],
            'gmod': ['gmod'],
            'garrys mod': ['gmod'],
            'апекс': ['r5apex'],
            'apex': ['r5apex'],
            'пабг': ['pubg'],
            'pubg': ['pubg'],
            'гта': ['gta5', 'gtav'],
            'gta': ['gta5', 'gtav'],
            'роблокс': ['roblox'],
            'roblox': ['roblox'],
            'слайм ранчер': ['slimerancher'],
            'slime rancher': ['slimerancher'],
            'терария': ['terraria'],
            'terraria': ['terraria'],
            'андертейл': ['undertale'],
            'undertale': ['undertale'],
            'фар край': ['farcry'],
            'far cry': ['farcry'],
            'фростпанк': ['frostpunk'],
            'frostpunk': ['frostpunk'],
            'бакшот рулет': ['buckshot'],
            'buckshot roulette': ['buckshot'],
            'пайдей': ['payday2'],
            'payday': ['payday2'],
            'рафт': ['raft'],
            'raft': ['raft'],
            'миндастри': ['mindustry'],
            'mindustry': ['mindustry'],
            'скайрим': ['skyrim'],
            'skyrim': ['skyrim'],
            'фоллаут': ['fallout'],
            'fallout': ['fallout'],
            'витчер': ['witcher'],
            'witcher': ['witcher'],
            'майнкрафт': ['minecraft', 'javaw'],
            'minecraft': ['minecraft', 'javaw'],
            'амонг ас': ['among us'],
            'among us': ['among us'],
            'ассасин крид': ['acunity', 'assassin'],
            'assassin creed': ['acunity', 'assassin'],
            'бехолдер': ['beholder'],
            'beholder': ['beholder'],
            'блэк меса': ['blackmesa'],
            'black mesa': ['blackmesa'],
            'бордерлендс': ['borderlands2'],
            'borderlands': ['borderlands2'],
            'бридж конструктор': ['bridge'],
            'bridge constructor': ['bridge'],
            'констрактор портал': ['bridge'],
            'контр страйк сорс': ['hl2', 'source'],
            'counter strike source': ['hl2', 'source'],
            'крю': ['thecrew2'],
            'the crew': ['thecrew2'],
            'дейз': ['dayz'],
            'dayz': ['dayz'],
            'девил мэй кри': ['devilmaycry5'],
            'devil may cry': ['devilmaycry5'],
            'дум': ['doometernal'],
            'doom': ['doometernal'],
            'дайинг лайт': ['dyinglight'],
            'dying light': ['dyinglight'],
            'евро трак': ['eurotruck2'],
            'euro truck': ['eurotruck2'],
            'фар край 3': ['farcry3'],
            'far cry 3': ['farcry3'],
            'форест': ['theforest'],
            'the forest': ['theforest'],
            'форза': ['forza'],
            'forza': ['forza'],
            'хеллдайверс': ['helldivers'],
            'helldivers': ['helldivers'],
            'хотлайн майами': ['hotlinemiami'],
            'hotline miami': ['hotlinemiami'],
            'хотлайн майами 2': ['hotlinemiami2'],
            'hotline miami 2': ['hotlinemiami2'],
            'все игры': ['cs2', 'csgo', 'counter-strike', 'rust', 'dota2', 'gmod', 'r5apex', 'pubg', 'gta5', 'gtav', 'roblox', 
                        'slimerancher', 'terraria', 'undertale', 'farcry', 'frostpunk', 'buckshot', 'payday2', 
                        'raft', 'mindustry', 'skyrim', 'fallout', 'witcher', 'minecraft', 'javaw', 'among us',
                        'acunity', 'assassin', 'beholder', 'blackmesa', 'borderlands2', 'bridge', 'hl2', 'source',
                        'thecrew2', 'dayz', 'devilmaycry5', 'doometernal', 'dyinglight', 'eurotruck2', 'farcry3',
                        'theforest', 'forza', 'helldivers', 'hotlinemiami', 'hotlinemiami2'],
            'all games': ['cs2', 'csgo', 'counter-strike', 'rust', 'dota2', 'gmod', 'r5apex', 'pubg', 'gta5', 'gtav', 'roblox', 
                         'slimerancher', 'terraria', 'undertale', 'farcry', 'frostpunk', 'buckshot', 'payday2', 
                         'raft', 'mindustry', 'skyrim', 'fallout', 'witcher', 'minecraft', 'javaw', 'among us',
                         'acunity', 'assassin', 'beholder', 'blackmesa', 'borderlands2', 'bridge', 'hl2', 'source',
                         'thecrew2', 'dayz', 'devilmaycry5', 'doometernal', 'dyinglight', 'eurotruck2', 'farcry3',
                         'theforest', 'forza', 'helldivers', 'hotlinemiami', 'hotlinemiami2']
        }
        
        # Пути к приложениям (для корректного открытия)
        self.app_paths = {
            'discord': [
                r"C:\Users\{}\AppData\Local\Discord\app-*\Discord.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Discord\Discord.exe",
                r"C:\Users\{}\AppData\Local\Discord\Update.exe --processStart Discord.exe".format(os.getenv('USERNAME')),
                "discord"
            ],
            'telegram': [
                r"C:\Users\{}\AppData\Roaming\Telegram Desktop\Telegram.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\Telegram Desktop\Telegram.exe",
                "telegram"
            ],
            'spotify': [
                r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe".format(os.getenv('USERNAME')),
                r"C:\Program Files\WindowsApps\SpotifyAB.SpotifyMusic_*\Spotify.exe",
                r"%APPDATA%\Spotify\Spotify.exe",
                "spotify"
            ],
            'steam': [
                r"C:\Program Files (x86)\Steam\steam.exe",
                r"C:\Program Files\Steam\steam.exe",
                r"D:\Steam\steam.exe",
                "steam"
            ],
            'obs': [
                r"C:\Program Files\obs-studio\bin\64bit\obs64.exe",
                r"C:\Program Files (x86)\obs-studio\bin\64bit\obs64.exe",
                r"C:\Program Files\OBS Studio\obs64.exe",
                "obs64"
            ],
            'unity': [
                r"C:\Program Files\Unity Hub\Unity Hub.exe",
                r"C:\Program Files\Unity\Editor\Unity.exe",
                r"C:\Program Files (x86)\Unity\Editor\Unity.exe",
                "unityhub"
            ]
        }
        
        # Полный список команд (ДОБАВЛЕНЫ НОВЫЕ КОМАНДЫ)
        self.all_commands = {
            "Браузер": ["браузер", "интернет", "открой браузер"],
            "YouTube": ["ютуб", "youtube", "включи ютуб"],
            "Поиск": ["найди", "поиск", "найди в интернете"],
            "Время": ["время", "который час", "сколько времени"],
            "Дата": ["дата", "какое число", "какое сегодня число"],
            "Музыка": ["музыка", "включи музыку", "включи музыку в ютубе"],
            "Discord": ["дискорд", "discord", "открой дискорд", "запусти дискорд"],
            "Telegram": ["телеграм", "telegram", "тг", "включи телеграм"],
            "Spotify": ["спотифай", "spotify", "включи спотифай", "запусти спотифай"],
            "Steam": ["стим", "steam", "открой стим", "запусти стим"],
            "OBS Studio": ["обс студио", "obs studio", "включи обс", "запусти обс"],
            "Unity": ["юнити", "unity", "открой юнити", "запусти юнити"],
            
            # НОВЫЕ КОМАНДЫ
            "Скриншот": ["сделай скриншот", "скриншот", "сохрани экран"],
            "Шутка": ["расскажи шутку", "пошути", "рассмеши меня"],
            "Калькулятор": ["посчитай", "калькулятор", "вычисли", "сколько будет"],
            "Системная информация": ["системная информация", "информация о системе", "статус системы"],
            "Таймер": ["таймер", "засеки время", "поставь таймер"],
            
            # Игры (оригинальные)
            "Counter-Strike 2": ["кс", "cs", "контр страйк", "counter strike", "включи кс", "запусти кс", "вруби кс", "кс2", "cs2"],
            "Rust": ["раст", "rust", "включи раст", "запусти раст"],
            "Dota 2": ["доту", "dota", "dota 2", "дота", "включи доту"],
            "Garry's Mod": ["гаррис", "gmod", "garrys mod", "включи гаррис"],
            "Apex Legends": ["апекс", "apex", "apex legends", "включи апекс"],
            "PUBG": ["пабг", "pubg", "playerunknowns battlegrounds", "включи пабг"],
            "Roblox": ["роблокс", "roblox", "включи роблокс", "запусти роблокс"],
            "Slime Rancher": ["слайм ранчер", "slime rancher", "включи слайм ранчер"],
            "MudRunner": ["муд ранер", "mudrunner", "включи муд ранер"],
            "Terraria": ["терария", "terraria", "включи терарию"],
            "Undertale": ["андертейл", "undertale", "включи андертейл"],
            "Far Cry 4": ["фар край 4", "far cry 4", "включи фар край 4"],
            "Frostpunk": ["фростпанк", "frostpunk", "включи фростпанк"],
            "Buckshot Roulette": ["бакшот рулет", "buckshot roulette", "включи бакшот рулет"],
            "OBS Studio": ["обс студио", "obs studio", "включи обс студио"],
            "Payday 2": ["пайдей 2", "payday 2", "включи пайдей 2"],
            "Raft": ["рафт", "raft", "включи рафт"],
            "Wallpaper Engine": ["волпепер енджин", "wallpaper engine", "включи волпепер"],
            "Mindustry": ["миндастри", "mindustry", "включи миндастри"],
            "Minecraft": ["майнкрафт", "minecraft", "включи майнкрафт"],
            "Skyrim": ["скайрим", "skyrim", "включи скайрим"],
            "Fallout 4": ["фоллаут", "fallout", "fallout 4", "включи фоллаут"],
            "Witcher 3": ["витчер", "witcher", "witcher 3", "включи витчер"],
            
            # НОВЫЕ ИГРЫ ИЗ СПИСКА
            "Among Us": ["амонг ас", "among us", "включи амонг ас", "запусти амонг ас"],
            "Assassin's Creed": ["ассасин крид", "assassin creed", "включи ассасин крид", "запусти ассасин крид"],
            "Beholder": ["бехолдер", "beholder", "включи бехолдер", "запусти бехолдер"],
            "Black Mesa": ["блэк меса", "black mesa", "включи блэк меса", "запусти блэк меса"],
            "Borderlands 2": ["бордерлендс", "borderlands", "включи бордерлендс", "запусти бордерлендс"],
            "Bridge Constructor Portal": ["бридж конструктор", "bridge constructor", "констрактор портал", "включи бридж конструктор"],
            "Counter-Strike: Source": ["контр страйк сорс", "counter strike source", "включи контр страйк сорс"],
            "The Crew 2": ["крю", "the crew", "включи крю", "запусти крю"],
            "DayZ": ["дейз", "dayz", "включи дейз", "запусти дейз"],
            "Devil May Cry 5": ["девил мэй кри", "devil may cry", "включи девил мэй кри", "запусти девил мэй кри"],
            "DOOM Eternal": ["дум", "doom", "включи дум", "запусти дум"],
            "Dying Light": ["дайинг лайт", "dying light", "включи дайинг лайт", "запусти дайинг лайт"],
            "Euro Truck Simulator 2": ["евро трак", "euro truck", "включи евро трак", "запусти евро трак"],
            "Far Cry 3": ["фар край 3", "far cry 3", "включи фар край 3"],
            "The Forest": ["форест", "the forest", "включи форест", "запусти форест"],
            "Forza Horizon 4": ["форза", "forza", "включи форзу", "запусти форзу"],
            "HELLDIVERS": ["хеллдайверс", "helldivers", "включи хеллдайверс", "запусти хеллдайверс"],
            "Hotline Miami": ["хотлайн майами", "hotline miami", "включи хотлайн майами", "запусти хотлайн майами"],
            "Hotline Miami 2": ["хотлайн майами 2", "hotline miami 2", "включи хотлайн майами 2", "запусти хотлайн майами 2"],
            
            # Системные
            "Выключение": ["выход", "выключись", "пока", "заверши работу"],
            "Активация": ["декстер здарова", "декстер привет", "декстер слушай", "декстер начни"],
            "Деактивация": ["декстер хватит", "декстер стоп", "декстер молчи", "декстер остановись"],
            
            # Команды закрытия программ
            "Закрыть браузер": ["закрой браузер", "заверши браузер", "выключи браузер", "закрой хром", "закрой firefox", "закрой edge", "закрой оперу"],
            "Закрыть Steam": ["закрой стим", "заверши стим", "выключи стим"],
            "Закрыть Discord": ["закрой дискорд", "заверши дискорд", "выключи дискорд"],
            "Закрыть Telegram": ["закрой телеграм", "заверши телеграм", "выключи телеграм"],
            "Закрыть Spotify": ["закрой спотифай", "заверши спотифай", "выключи спотифай"],
            "Закрыть OBS": ["закрой обс", "заверши обс", "выключи обс"],
            "Закрыть Unity": ["закрой юнити", "заверши юнити", "выключи юнити"],
            
            # Закрытие игр
            "Закрыть CS": ["закрой кс", "заверши кс", "выключи кс", "закрой кс2", "заверши кс2", "выключи кс2"],
            "Закрыть Rust": ["закрой раст", "заверши раст", "выключи раст"],
            "Закрыть Dota 2": ["закрой доту", "заверши доту", "выключи доту"],
            "Закрыть GMod": ["закрой гаррис", "заверши гаррис", "выключи гаррис"],
            "Закрыть Apex": ["закрой апекс", "заверши апекс", "выключи апекс"],
            "Закрыть PUBG": ["закрой пабг", "заверши пабг", "выключи пабг"],
            "Закрыть GTA": ["закрой гта", "заверши гта", "выключи гта"],
            "Закрыть Roblox": ["закрой роблокс", "заверши роблокс", "выключи роблокс"],
            "Закрыть Slime Rancher": ["закрой слайм ранчер", "заверши слайм ранчер", "выключи слайм ранчер"],
            "Закрыть Terraria": ["закрой терарию", "заверши терарию", "выключи терарию"],
            "Закрыть Undertale": ["закрой андертейл", "заверши андертейл", "выключи андертейл"],
            "Закрыть Far Cry 4": ["закрой фар край", "заверши фар край", "выключи фар край"],
            "Закрыть Frostpunk": ["закрой фростпанк", "заверши фростпанк", "выключи фростпанк"],
            "Закрыть Buckshot Roulette": ["закрой бакшот рулет", "заверши бакшот рулет", "выключи бакшот рулет"],
            "Закрыть Payday 2": ["закрой пайдей", "заверши пайдей", "выключи пайдей"],
            "Закрыть Raft": ["закрой рафт", "заверши рафт", "выключи рафт"],
            "Закрыть Mindustry": ["закрой миндастри", "заверши миндастри", "выключи миндастри"],
            "Закрыть Minecraft": ["закрой майнкрафт", "заверши майнкрафт", "выключи майнкрафт"],
            "Закрыть Skyrim": ["закрой скайрим", "заверши скайрим", "выключи скайрим"],
            "Закрыть Fallout 4": ["закрой фоллаут", "заверши фоллаут", "выключи фоллаут"],
            "Закрыть Witcher 3": ["закрой витчер", "заверши витчер", "выключи витчер"],
            
            # НОВЫЕ КОМАНДЫ ЗАКРЫТИЯ
            "Закрыть Among Us": ["закрой амонг ас", "заверши амонг ас", "выключи амонг ас"],
            "Закрыть Assassin's Creed": ["закрой ассасин крид", "заверши ассасин крид", "выключи ассасин крид"],
            "Закрыть Beholder": ["закрой бехолдер", "заверши бехолдер", "выключи бехолдер"],
            "Закрыть Black Mesa": ["закрой блэк меса", "заверши блэк меса", "выключи блэк меса"],
            "Закрыть Borderlands 2": ["закрой бордерлендс", "заверши бордерлендс", "выключи бордерлендс"],
            "Закрыть Bridge Constructor": ["закрой бридж конструктор", "заверши бридж конструктор", "выключи бридж конструктор"],
            "Закрыть Counter-Strike Source": ["закрой контр страйк сорс", "заверши контр страйк сорс", "выключи контр страйк сорс"],
            "Закрыть The Crew 2": ["закрой крю", "заверши крю", "выключи крю"],
            "Закрыть DayZ": ["закрой дейз", "заверши дейз", "выключи дейз"],
            "Закрыть Devil May Cry": ["закрой девил мэй кри", "заверши девил мэй кри", "выключи девил мэй кри"],
            "Закрыть DOOM": ["закрой дум", "заверши дум", "выключи дум"],
            "Закрыть Dying Light": ["закрой дайинг лайт", "заверши дайинг лайт", "выключи дайинг лайт"],
            "Закрыть Euro Truck": ["закрой евро трак", "заверши евро трак", "выключи евро трак"],
            "Закрыть Far Cry 3": ["закрой фар край 3", "заверши фар край 3", "выключи фар край 3"],
            "Закрыть The Forest": ["закрой форест", "заверши форест", "выключи форест"],
            "Закрыть Forza": ["закрой форзу", "заверши форзу", "выключи форзу"],
            "Закрыть HELLDIVERS": ["закрой хеллдайверс", "заверши хеллдайверс", "выключи хеллдайверс"],
            "Закрыть Hotline Miami": ["закрой хотлайн майами", "заверши хотлайн майами", "выключи хотлайн майами"],
            "Закрыть Hotline Miami 2": ["закрой хотлайн майами 2", "заверши хотлайн майами 2", "выключи хотлайн майами 2"],
            
            "Закрыть все игры": ["закрой все игры", "заверши все игры", "выключи все игры"],
            
            # Команды сворачивания окон - ДОБАВЛЕНЫ ВАРИАНТЫ
            "Свернуть все окна": ["сверни все", "сверни все окна", "минимизируй все", "спрячь все окна", "скрой все окна", "сверни окна", "сверни всё"],
            
            "Свернуть браузер": ["сверни браузер", "минимизируй браузер", "спрячь браузер"],
            
            # Шуточные команды
            "Про Олега": ["знаешь ли ты кто такой олег", "кто такой олег", "расскажи про олега"],
        }
        
        # КРАСНО-СЕРАЯ ЦВЕТОВАЯ СХЕМА
        self.colors = {
            'bg_dark': '#1a1a1a',
            'bg_medium': '#2d2d2d',
            'bg_light': '#404040',
            'accent': '#ff4444',
            'accent_hover': '#cc3333',
            'success': '#44ff44',
            'warning': '#ffaa44',
            'error': '#ff4444',
            'text_primary': '#ffffff',
            'text_secondary': '#cccccc',
            'button_bg': '#333333',
            'button_hover': '#444444'
        }
        
        if self.root:
            self.setup_gui()
        
        self.setup_tts()
        self.setup_stt()
        
        # ЗАПУСКАЕМ ПРОСЛУШИВАНИЕ СРАЗУ
        self.start_listening()
        
        self.speak("Голосовой помощник Декстер версия 2.0 готов к работе! Говорите команды.")
        self.log_message("Система запущена и готова к работе", "Система")
        
    # НОВЫЕ ФУНКЦИИ (добавлены в конец класса)

    def take_screenshot(self):
        """Сделать скриншот"""
        try:
            screenshot_dir = "screenshots"
            if not os.path.exists(screenshot_dir):
                os.makedirs(screenshot_dir)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{screenshot_dir}/screenshot_{timestamp}.png"
            
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            
            self.log_message(f"Скриншот сохранен: {filename}", "Система")
            return f"Скриншот сохранен как {filename}"
        except Exception as e:
            return f"Ошибка при создании скриншота: {e}"

    def tell_joke(self):
        """Рассказать шутку"""
        try:
            joke = pyjokes.get_joke(language='ru')
            return joke
        except:
            jokes = [
                "Почему программисты путают Хэллоуин и Рождество? Потому что Oct 31 == Dec 25!",
                "Сколько программистов нужно, чтобы вкрутить лампочку? Ни одного, это hardware проблема!",
                "Почему Python не смог переплыть реку? Потому что у него не было __float__!"
            ]
            return random.choice(jokes)

    def calculate_expression(self, expression):
        """Вычисление математических выражений"""
        try:
            # Безопасное вычисление
            allowed_chars = set('0123456789+-*/.() ')
            if all(c in allowed_chars for c in expression):
                result = eval(expression)
                return f"Результат: {result}"
            else:
                return "Недопустимое выражение"
        except:
            return "Не удалось вычислить выражение"

    def get_system_info(self):
        """Получить информацию о системе"""
        try:
            cpu_percent = psutil.cpu_percent()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            info = f"CPU: {cpu_percent}% | RAM: {memory.percent}% | Диск: {disk.percent}%"
            return info
        except Exception as e:
            return f"Ошибка получения информации о системе: {e}"

    def set_timer(self, minutes):
        """Установка таймера"""
        try:
            seconds = int(minutes) * 60
            def timer_thread():
                time.sleep(seconds)
                self.speak("Время вышло! Таймер завершен.")
                self.play_sound("alarm")
            
            threading.Thread(target=timer_thread, daemon=True).start()
            return f"Таймер установлен на {minutes} минут"
        except:
            return "Ошибка установки таймера"

    def play_sound(self, sound_type):
        """Воспроизведение звуковых эффектов"""
        if not self.tts_enabled or not self.sound_enabled:
            return
            
        # Здесь можно добавить звуковые файлы
        # try:
        #     if sound_type == "alarm":
        #         alarm_sound = pygame.mixer.Sound("alarm.wav")
        #         alarm_sound.play()
        # except:
        #     pass

    # ОБНОВЛЕННЫЙ МЕТОД execute_command с новыми командами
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
        elif any(word in command_lower for word in ["время", "час", "времени", "сколько времени", "который час"]):
            natural_time = self.get_natural_time()
            current_time = datetime.now().strftime("%H:%M")
            self.log_message(f"Текущее время: {current_time}", "Система")
            return natural_time
        
        # Дата
        elif any(word in command_lower for word in ["дата", "число", "числа", "какое число", "какое сегодня число"]):
            natural_date = self.get_natural_date()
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
        
        # Telegram
        elif any(word in command_lower for word in ["телеграм", "telegram", "тг"]):
            return self.open_application("telegram", "Telegram")
        
        # Spotify
        elif any(word in command_lower for word in ["спотифай", "spotify"]):
            return self.open_application("spotify", "Spotify")
        
        # Steam
        elif any(word in command_lower for word in ["стим", "steam"]):
            return self.open_application("steam", "Steam")
        
        # OBS Studio
        elif any(word in command_lower for word in ["обс", "obs", "обс студио", "obs studio"]):
            return self.open_application("obs", "OBS Studio")
        
        # Unity
        elif any(word in command_lower for word in ["юнити", "unity"]):
            return self.open_application("unity", "Unity")
        
        # Roblox
        elif any(word in command_lower for word in ["роблокс", "roblox"]):
            webbrowser.open("https://www.roblox.com")
            return "Запускаю Roblox"
        
        # НОВЫЕ КОМАНДЫ:
        
        # Скриншот
        elif any(word in command_lower for word in ["скриншот", "сделай скриншот"]):
            return self.take_screenshot()
        
        # Шутка
        elif any(word in command_lower for word in ["шутка", "пошути", "рассмеши"]):
            return self.tell_joke()
        
        # Калькулятор
        elif any(word in command_lower for word in ["посчитай", "вычисли", "сколько будет"]):
            expression = command_lower.replace("посчитай", "").replace("вычисли", "").replace("сколько будет", "").strip()
            return self.calculate_expression(expression)
        
        # Системная информация
        elif any(word in command_lower for word in ["системная информация", "информация о системе", "статус системы"]):
            return self.get_system_info()
        
        # Таймер
        elif any(word in command_lower for word in ["таймер", "засеки время"]):
            if "на " in command_lower:
                minutes = command_lower.split("на ")[1].split()[0]
                return self.set_timer(minutes)
            else:
                return "Укажите время для таймера, например: таймер на 5 минут"
        
        # Сворачивание окон
        elif any(word in command_lower for word in ["сверни все", "сверни всё", "сверни все окна", "минимизируй все", "спрячь все окна", "скрой все окна", "сверни окна"]):
            return self.minimize_all_windows()
        
        elif any(word in command_lower for word in ["сверни браузер", "минимизируй браузер", "спрячь браузер"]):
            return self.minimize_browser_windows()
        
        # Закрытие программ
        elif any(word in command_lower for word in ["закрой", "заверши", "выключи"]):
            return self.close_programs(command_lower)
        
        # Запуск игр через Steam
        elif any(word in command_lower for word in ["кс", "cs", "контр страйк", "counter strike", "кс2", "cs2"]):
            return self.launch_steam_game("Counter-Strike 2", 730)
        
        elif any(word in command_lower for word in ["раст", "rust"]):
            return self.launch_steam_game("Rust", 252490)
        
        elif any(word in command_lower for word in ["доту", "dota", "dota 2"]):
            return self.launch_steam_game("Dota 2", 570)
        
        # ... остальные оригинальные команды игр
        
        # Выключение
        elif any(word in command_lower for word in ["выход", "выключись", "пока"]):
            self.safe_exit()
            return "До свидания!"
        
        else:
            return "Не понял команду. Попробуйте еще раз."

    # Остальные оригинальные методы остаются БЕЗ ИЗМЕНЕНИЙ:
    # get_natural_time, get_natural_date, find_app_path, open_application, 
    # load_config, save_config, setup_gui, create_header, create_status_panel,
    # create_quick_commands, create_log_section, create_control_panel, 
    # create_info_panel, minimize_all_windows, minimize_browser_windows,
    # setup_tts, setup_stt, log_message, speak, listen, process_direct_command,
    # process_command, close_programs, terminate_processes, force_close_cs2,
    # launch_steam_game, activate, deactivate, update_gui_status, 
    # start_listening, stop_listening, safe_exit, show_settings, 
    # calibrate_microphone, toggle_tts, toggle_activation, change_volume,
    # change_rate, clear_logs, export_logs, save_settings, show_games_list,
    # show_commands_list

# Главная функция остается без изменений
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