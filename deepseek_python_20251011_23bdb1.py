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
        
        # Словарь игр и их AppID в Steam (ДОБАВЛЕНЫ НОВЫЕ ИГРЫ)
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
            
            # НОВЫЕ ИГРЫ ИЗ ВАШЕГО СПИСКА
            'амонг ас': 945360,      # Among Us
            'among us': 945360,       # Among Us
            'ассасин крид': 341800,   # Assassin's Creed (Unity как пример)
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
            'бакшот': 1782210,       # Buckshot Roulette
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
            'гранни': None,          # Granny Remake (не в Steam)
            'granny': None,           # Granny Remake
            'хеллдайверс': 394510,   # HELLDIVERS™
            'helldivers': 394510,     # HELLDIVERS™
            'хотлайн майами': 219150, # Hotline Miami
            'hotline miami': 219150,  # Hotline Miami
            'хотлайн майами 2': 274170, # Hotline Miami 2
            'hotline miami 2': 274170, # Hotline Miami 2
        }
        
        # Словарь процессов для закрытия (ДОБАВЛЕНЫ НОВЫЕ ПРОЦЕССЫ)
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
            
            # НОВЫЕ ПРОЦЕССЫ ДЛЯ ЗАКРЫТИЯ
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
            
            # Игры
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
            "Buckshot Roulette": ["бакшот", "buckshot", "включи бакшот"],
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
            "Granny Remake": ["гранни", "granny", "включи гранни", "запусти гранни"],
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
            
            # Команды сворачивания окон
            "Свернуть все окна": ["сверни все", "сверни все окна", "минимизируй все", "спрячь все окна", "скрой все окна"],
            "Свернуть браузер": ["сверни браузер", "минимизируй браузер", "спрячь браузер"],
            
            # Шуточные команды
            "Про Олега": ["знаешь ли ты кто такой олег", "кто такой олег", "расскажи про олега"],
        }
        
        # Цветовая схема
        self.colors = {
            'bg_dark': '#0f0f23',
            'bg_medium': '#1a1a2e',
            'bg_light': '#252545',
            'accent': '#00d4ff',
            'accent_hover': '#00a8cc',
            'success': '#00ff88',
            'warning': '#ffaa00',
            'error': '#ff4444',
            'text_primary': '#ffffff',
            'text_secondary': '#b0b0b0'
        }
        
        if self.root:
            self.setup_gui()
        
        self.setup_tts()
        self.setup_stt()
        
        # ЗАПУСКАЕМ ПРОСЛУШИВАНИЕ СРАЗУ
        self.start_listening()
        
        self.speak("Голосовой помощник Декстер версия 1.9 готов к работе! Говорите команды.")
        self.log_message("Система запущена и готова к работе", "Система")

    # В методе execute_command добавьте обработку новых игр:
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
        elif any(word in command_lower for word in ["время", "час", "времени"]):
            current_time = datetime.now().strftime("%H:%M")
            return f"Сейчас {current_time}"
        
        # Дата
        elif any(word in command_lower for word in ["дата", "число", "числа"]):
            current_date = datetime.now().strftime("%d.%m.%Y")
            return f"Сегодня {current_date}"
        
        # Музыка
        elif any(word in command_lower for word in ["музыка", "музыку"]):
            webbrowser.open("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
            return "Включаю музыку"
        
        # Discord
        elif any(word in command_lower for word in ["дискорд", "discord"]):
            return self.open_application("discord")
        
        # Telegram
        elif any(word in command_lower for word in ["телеграм", "telegram", "тг"]):
            return self.open_application("telegram")
        
        # Spotify
        elif any(word in command_lower for word in ["спотифай", "spotify"]):
            return self.open_application("spotify")
        
        # Steam
        elif any(word in command_lower for word in ["стим", "steam"]):
            return self.open_application("steam")
        
        # ЗАПУСК ИГР ЧЕРЕЗ STEAM (ДОБАВЛЕНЫ НОВЫЕ ИГРЫ)
        elif any(word in command_lower for word in ["кс", "cs", "контр страйк", "counter strike", "кс2", "cs2"]):
            return self.open_steam_game("cs")
        elif any(word in command_lower for word in ["раст", "rust"]):
            return self.open_steam_game("rust")
        elif any(word in command_lower for word in ["доту", "dota", "dota 2"]):
            return self.open_steam_game("dota")
        elif any(word in command_lower for word in ["гаррис", "gmod", "garrys mod"]):
            return self.open_steam_game("gmod")
        elif any(word in command_lower for word in ["апекс", "apex"]):
            return self.open_steam_game("apex")
        elif any(word in command_lower for word in ["пабг", "pubg"]):
            return self.open_steam_game("pubg")
        elif any(word in command_lower for word in ["роблокс", "roblox"]):
            return self.open_steam_game("roblox")
        elif any(word in command_lower for word in ["слайм ранчер", "slime rancher"]):
            return self.open_steam_game("slime rancher")
        elif any(word in command_lower for word in ["муд ранер", "mudrunner"]):
            return self.open_steam_game("mudrunner")
        elif any(word in command_lower for word in ["терария", "terraria"]):
            return self.open_steam_game("terraria")
        elif any(word in command_lower for word in ["андертейл", "undertale"]):
            return self.open_steam_game("undertale")
        elif any(word in command_lower for word in ["фар край 4", "far cry 4"]):
            return self.open_steam_game("far cry 4")
        elif any(word in command_lower for word in ["фростпанк", "frostpunk"]):
            return self.open_steam_game("frostpunk")
        elif any(word in command_lower for word in ["бакшот рулет", "buckshot roulette"]):
            return self.open_steam_game("buckshot roulette")
        elif any(word in command_lower for word in ["обс студио", "obs studio"]):
            return self.open_steam_game("obs studio")
        elif any(word in command_lower for word in ["пайдей 2", "payday 2"]):
            return self.open_steam_game("payday 2")
        elif any(word in command_lower for word in ["рафт", "raft"]):
            return self.open_steam_game("raft")
        elif any(word in command_lower for word in ["волпепер енджин", "wallpaper engine"]):
            return self.open_steam_game("wallpaper engine")
        elif any(word in command_lower for word in ["миндастри", "mindustry"]):
            return self.open_steam_game("mindustry")
        elif any(word in command_lower for word in ["майнкрафт", "minecraft"]):
            return "Minecraft не установлен через Steam. Запустите его вручную."
        elif any(word in command_lower for word in ["скайрим", "skyrim"]):
            return self.open_steam_game("skyrim")
        elif any(word in command_lower for word in ["фоллаут", "fallout"]):
            return self.open_steam_game("fallout")
        elif any(word in command_lower for word in ["витчер", "witcher"]):
            return self.open_steam_game("witcher")
        
        # НОВЫЕ ИГРЫ ИЗ СПИСКА
        elif any(word in command_lower for word in ["амонг ас", "among us"]):
            return self.open_steam_game("among us")
        elif any(word in command_lower for word in ["ассасин крид", "assassin creed"]):
            return self.open_steam_game("assassin creed")
        elif any(word in command_lower for word in ["бехолдер", "beholder"]):
            return self.open_steam_game("beholder")
        elif any(word in command_lower for word in ["блэк меса", "black mesa"]):
            return self.open_steam_game("black mesa")
        elif any(word in command_lower for word in ["бордерлендс", "borderlands"]):
            return self.open_steam_game("borderlands")
        elif any(word in command_lower for word in ["бридж конструктор", "bridge constructor", "констрактор портал"]):
            return self.open_steam_game("bridge constructor")
        elif any(word in command_lower for word in ["бакшот", "buckshot"]):
            return self.open_steam_game("buckshot")
        elif any(word in command_lower for word in ["контр страйк сорс", "counter strike source"]):
            return self.open_steam_game("counter strike source")
        elif any(word in command_lower for word in ["крю", "the crew"]):
            return self.open_steam_game("the crew")
        elif any(word in command_lower for word in ["дейз", "dayz"]):
            return self.open_steam_game("dayz")
        elif any(word in command_lower for word in ["девил мэй кри", "devil may cry"]):
            return self.open_steam_game("devil may cry")
        elif any(word in command_lower for word in ["дум", "doom"]):
            return self.open_steam_game("doom")
        elif any(word in command_lower for word in ["дайинг лайт", "dying light"]):
            return self.open_steam_game("dying light")
        elif any(word in command_lower for word in ["евро трак", "euro truck"]):
            return self.open_steam_game("euro truck")
        elif any(word in command_lower for word in ["фар край 3", "far cry 3"]):
            return self.open_steam_game("far cry 3")
        elif any(word in command_lower for word in ["форест", "the forest"]):
            return self.open_steam_game("the forest")
        elif any(word in command_lower for word in ["форза", "forza"]):
            return self.open_steam_game("forza")
        elif any(word in command_lower for word in ["гранни", "granny"]):
            return "Granny Remake не установлен через Steam. Запустите его вручную."
        elif any(word in command_lower for word in ["хеллдайверс", "helldivers"]):
            return self.open_steam_game("helldivers")
        elif any(word in command_lower for word in ["хотлайн майами", "hotline miami"]):
            return self.open_steam_game("hotline miami")
        elif any(word in command_lower for word in ["хотлайн майами 2", "hotline miami 2"]):
            return self.open_steam_game("hotline miami 2")
        
        # ЗАКРЫТИЕ ПРОГРАММ (ДОБАВЛЕНЫ НОВЫЕ ПРОГРАММЫ)
        elif any(word in command_lower for word in ["закрой браузер", "заверши браузер", "выключи браузер"]):
            return self.close_program("браузер")
        elif any(word in command_lower for word in ["закрой стим", "заверши стим", "выключи стим"]):
            return self.close_program("steam")
        elif any(word in command_lower for word in ["закрой дискорд", "заверши дискорд", "выключи дискорд"]):
            return self.close_program("discord")
        elif any(word in command_lower for word in ["закрой телеграм", "заверши телеграм", "выключи телеграм"]):
            return self.close_program("telegram")
        elif any(word in command_lower for word in ["закрой спотифай", "заверши спотифай", "выключи спотифай"]):
            return self.close_program("spotify")
        elif any(word in command_lower for word in ["закрой обс", "заверши обс", "выключи обс"]):
            return self.close_program("obs")
        
        # ЗАКРЫТИЕ ИГР (ДОБАВЛЕНЫ НОВЫЕ ИГРЫ)
        elif any(word in command_lower for word in ["закрой кс", "заверши кс", "выключи кс"]):
            return self.close_program("cs")
        elif any(word in command_lower for word in ["закрой раст", "заверши раст", "выключи раст"]):
            return self.close_program("rust")
        elif any(word in command_lower for word in ["закрой доту", "заверши доту", "выключи доту"]):
            return self.close_program("dota")
        elif any(word in command_lower for word in ["закрой гаррис", "заверши гаррис", "выключи гаррис"]):
            return self.close_program("gmod")
        elif any(word in command_lower for word in ["закрой апекс", "заверши апекс", "выключи апекс"]):
            return self.close_program("apex")
        elif any(word in command_lower for word in ["закрой пабг", "заверши пабг", "выключи пабг"]):
            return self.close_program("pubg")
        elif any(word in command_lower for word in ["закрой гта", "заверши гта", "выключи гта"]):
            return self.close_program("gta")
        elif any(word in command_lower for word in ["закрой роблокс", "заверши роблокс", "выключи роблокс"]):
            return self.close_program("roblox")
        elif any(word in command_lower for word in ["закрой слайм ранчер", "заверши слайм ранчер", "выключи слайм ранчер"]):
            return self.close_program("slime rancher")
        elif any(word in command_lower for word in ["закрой терарию", "заверши терарию", "выключи терарию"]):
            return self.close_program("terraria")
        elif any(word in command_lower for word in ["закрой андертейл", "заверши андертейл", "выключи андертейл"]):
            return self.close_program("undertale")
        elif any(word in command_lower for word in ["закрой фар край", "заверши фар край", "выключи фар край"]):
            return self.close_program("far cry")
        elif any(word in command_lower for word in ["закрой фростпанк", "заверши фростпанк", "выключи фростпанк"]):
            return self.close_program("frostpunk")
        elif any(word in command_lower for word in ["закрой бакшот рулет", "заверши бакшот рулет", "выключи бакшот рулет"]):
            return self.close_program("buckshot roulette")
        elif any(word in command_lower for word in ["закрой пайдей", "заверши пайдей", "выключи пайдей"]):
            return self.close_program("payday")
        elif any(word in command_lower for word in ["закрой рафт", "заверши рафт", "выключи рафт"]):
            return self.close_program("raft")
        elif any(word in command_lower for word in ["закрой миндастри", "заверши миндастри", "выключи миндастри"]):
            return self.close_program("mindustry")
        elif any(word in command_lower for word in ["закрой майнкрафт", "заверши майнкрафт", "выключи майнкрафт"]):
            return self.close_program("minecraft")
        elif any(word in command_lower for word in ["закрой скайрим", "заверши скайрим", "выключи скайрим"]):
            return self.close_program("skyrim")
        elif any(word in command_lower for word in ["закрой фоллаут", "заверши фоллаут", "выключи фоллаут"]):
            return self.close_program("fallout")
        elif any(word in command_lower for word in ["закрой витчер", "заверши витчер", "выключи витчер"]):
            return self.close_program("witcher")
        
        # НОВЫЕ КОМАНДЫ ЗАКРЫТИЯ
        elif any(word in command_lower for word in ["закрой амонг ас", "заверши амонг ас", "выключи амонг ас"]):
            return self.close_program("among us")
        elif any(word in command_lower for word in ["закрой ассасин крид", "заверши ассасин крид", "выключи ассасин крид"]):
            return self.close_program("assassin creed")
        elif any(word in command_lower for word in ["закрой бехолдер", "заверши бехолдер", "выключи бехолдер"]):
            return self.close_program("beholder")
        elif any(word in command_lower for word in ["закрой блэк меса", "заверши блэк меса", "выключи блэк меса"]):
            return self.close_program("black mesa")
        elif any(word in command_lower for word in ["закрой бордерлендс", "заверши бордерлендс", "выключи бордерлендс"]):
            return self.close_program("borderlands")
        elif any(word in command_lower for word in ["закрой бридж конструктор", "заверши бридж конструктор", "выключи бридж конструктор"]):
            return self.close_program("bridge constructor")
        elif any(word in command_lower for word in ["закрой контр страйк сорс", "заверши контр страйк сорс", "выключи контр страйк сорс"]):
            return self.close_program("counter strike source")
        elif any(word in command_lower for word in ["закрой крю", "заверши крю", "выключи крю"]):
            return self.close_program("the crew")
        elif any(word in command_lower for word in ["закрой дейз", "заверши дейз", "выключи дейз"]):
            return self.close_program("dayz")
        elif any(word in command_lower for word in ["закрой девил мэй кри", "заверши девил мэй кри", "выключи девил мэй кри"]):
            return self.close_program("devil may cry")
        elif any(word in command_lower for word in ["закрой дум", "заверши дум", "выключи дум"]):
            return self.close_program("doom")
        elif any(word in command_lower for word in ["закрой дайинг лайт", "заверши дайинг лайт", "выключи дайинг лайт"]):
            return self.close_program("dying light")
        elif any(word in command_lower for word in ["закрой евро трак", "заверши евро трак", "выключи евро трак"]):
            return self.close_program("euro truck")
        elif any(word in command_lower for word in ["закрой фар край 3", "заверши фар край 3", "выключи фар край 3"]):
            return self.close_program("far cry 3")
        elif any(word in command_lower for word in ["закрой форест", "заверши форест", "выключи форест"]):
            return self.close_program("the forest")
        elif any(word in command_lower for word in ["закрой форзу", "заверши форзу", "выключи форзу"]):
            return self.close_program("forza")
        elif any(word in command_lower for word in ["закрой хеллдайверс", "заверши хеллдайверс", "выключи хеллдайверс"]):
            return self.close_program("helldivers")
        elif any(word in command_lower for word in ["закрой хотлайн майами", "заверши хотлайн майами", "выключи хотлайн майами"]):
            return self.close_program("hotline miami")
        elif any(word in command_lower for word in ["закрой хотлайн майами 2", "заверши хотлайн майами 2", "выключи хотлайн майами 2"]):
            return self.close_program("hotline miami 2")
        
        elif any(word in command_lower for word in ["закрой все игры", "заверши все игры", "выключи все игры"]):
            return self.close_program("все игры")
        
        # Сворачивание окон
        elif any(word in command_lower for word in ["сверни все", "сверни все окна", "минимизируй все"]):
            self.minimize_all_windows()
            return "Сворачиваю все окна"
        
        elif any(word in command_lower for word in ["сверни браузер", "минимизируй браузер"]):
            self.minimize_browser()
            return "Сворачиваю браузер"
        
        # Шуточные команды
        elif any(word in command_lower for word in ["знаешь ли ты кто такой олег", "кто такой олег", "расскажи про олега"]):
            return "Олег - это легендарный человек! Он создал этот голосовой помощник и является гением программирования!"
        
        # Активация по имени
        elif any(word in command_lower for word in ["декстер здарова", "декстер привет", "декстер слушай", "декстер начни"]):
            self.need_activation = False
            return "Привет! Я слушаю вас"
        
        # Деактивация
        elif any(word in command_lower for word in ["декстер хватит", "декстер стоп", "декстер молчи", "декстер остановись"]):
            self.need_activation = True
            return "Хорошо, буду молчать. Для активации скажите 'Декстер привет'"
        
        # Выключение
        elif any(word in command_lower for word in ["выход", "выключись", "пока", "заверши работу"]):
            self.speak("До свидания!")
            self.is_active = False
            if self.root:
                self.root.quit()
            return "Завершение работы"
        
        else:
            return "Не понял команду. Попробуйте еще раз."

    # В методе open_steam_game добавьте новые игры:
    def open_steam_game(self, game_key):
        """Запуск игры через Steam"""
        if game_key in self.steam_games:
            app_id = self.steam_games[game_key]
            if app_id:
                try:
                    os.system(f"start steam://rungameid/{app_id}")
                    return f"Запускаю {game_key}"
                except Exception as e:
                    return f"Ошибка запуска {game_key}: {str(e)}"
            else:
                return f"{game_key} не установлена через Steam"
        else:
            return f"Игра {game_key} не найдена в списке"

    # В методе close_program добавьте новые процессы:
    def close_program(self, program_key):
        """Закрытие программы по имени процесса"""
        if program_key in self.process_names:
            processes = self.process_names[program_key]
            closed = 0
            for process in processes:
                try:
                    for proc in psutil.process_iter(['pid', 'name']):
                        if proc.info['name'] and process.lower() in proc.info['name'].lower():
                            proc.terminate()
                            closed += 1
                except Exception as e:
                    self.log_message(f"Ошибка закрытия {process}: {str(e)}", "Ошибка")
            
            if closed > 0:
                return f"Закрыто {closed} процессов {program_key}"
            else:
                return f"Процессы {program_key} не найдены"
        else:
            return f"Программа {program_key} не найдена в списке"

    # Остальные методы остаются без изменений...
    def setup_tts(self):
        """Настройка текстового преобразования речи"""
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', self.current_rate)
        self.tts_engine.setProperty('volume', self.current_volume)
        
        # Получаем доступные голоса
        voices = self.tts_engine.getProperty('voices')
        if voices:
            # Пытаемся найти русский голос
            for voice in voices:
                if 'russian' in voice.languages or 'ru' in str(voice.id).lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break

    def setup_stt(self):
        """Настройка распознавания речи"""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Калибровка микрофона для окружающего шума
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)

    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("Голосовой помощник Декстер v1.9")
        self.root.geometry("800x600")
        self.root.configure(bg=self.colors['bg_dark'])
        
        # Создание вкладок
        tab_control = ttk.Notebook(self.root)
        
        # Вкладка главная
        main_tab = ttk.Frame(tab_control)
        tab_control.add(main_tab, text='Главная')
        
        # Вкладка команды
        commands_tab = ttk.Frame(tab_control)
        tab_control.add(commands_tab, text='Команды')
        
        # Вкладка настройки
        settings_tab = ttk.Frame(tab_control)
        tab_control.add(settings_tab, text='Настройки')
        
        tab_control.pack(expand=1, fill='both')
        
        # Настройка главной вкладки
        self.setup_main_tab(main_tab)
        self.setup_commands_tab(commands_tab)
        self.setup_settings_tab(settings_tab)

    def setup_main_tab(self, parent):
        """Настройка главной вкладки"""
        # Заголовок
        title_label = tk.Label(parent, text="Декстер v1.9", 
                              font=("Arial", 24, "bold"),
                              fg=self.colors['accent'],
                              bg=self.colors['bg_dark'])
        title_label.pack(pady=10)
        
        # Статус
        self.status_label = tk.Label(parent, text="Статус: Активен", 
                                    font=("Arial", 12),
                                    fg=self.colors['success'],
                                    bg=self.colors['bg_dark'])
        self.status_label.pack(pady=5)
        
        # Лог
        log_frame = tk.Frame(parent, bg=self.colors['bg_medium'])
        log_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        log_label = tk.Label(log_frame, text="Лог действий:", 
                            font=("Arial", 10, "bold"),
                            fg=self.colors['text_primary'],
                            bg=self.colors['bg_medium'])
        log_label.pack(anchor='w', padx=5, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame,
                                                height=15,
                                                font=("Consolas", 9),
                                                bg=self.colors['bg_light'],
                                                fg=self.colors['text_primary'],
                                                insertbackground=self.colors['text_primary'])
        self.log_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Кнопки управления
        button_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        button_frame.pack(fill='x', padx=10, pady=10)
        
        self.listen_button = tk.Button(button_frame,
                                     text="🎤 Начать слушать",
                                     command=self.toggle_listening,
                                     font=("Arial", 12),
                                     bg=self.colors['accent'],
                                     fg='white',
                                     relief='flat',
                                     padx=20,
                                     pady=10)
        self.listen_button.pack(side='left', padx=5)
        
        tk.Button(button_frame,
                 text="🔊 Произнести тест",
                 command=lambda: self.speak("Тест голосового помощника"),
                 font=("Arial", 10),
                 bg=self.colors['bg_light'],
                 fg=self.colors['text_primary'],
                 relief='flat',
                 padx=15,
                 pady=5).pack(side='left', padx=5)
        
        tk.Button(button_frame,
                 text="❌ Выход",
                 command=self.root.quit,
                 font=("Arial", 10),
                 bg=self.colors['error'],
                 fg='white',
                 relief='flat',
                 padx=15,
                 pady=5).pack(side='right', padx=5)

    def setup_commands_tab(self, parent):
        """Настройка вкладки команд"""
        # Прокручиваемая область для команд
        canvas = tk.Canvas(parent, bg=self.colors['bg_dark'])
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Группировка команд по категориям
        categories = {
            "Основные команды": ["Браузер", "YouTube", "Поиск", "Время", "Дата", "Музыка"],
            "Приложения": ["Discord", "Telegram", "Spotify", "Steam"],
            "Игры": [key for key in self.all_commands.keys() if any(game_word in key.lower() for game_word in 
                    ['cs', 'rust', 'dota', 'gmod', 'apex', 'pubg', 'roblox', 'slime', 'mud', 'terraria', 
                     'undertale', 'far cry', 'frostpunk', 'buckshot', 'obs', 'payday', 'raft', 'wallpaper', 
                     'mindustry', 'minecraft', 'skyrim', 'fallout', 'witcher', 'among', 'assassin', 'beholder',
                     'black mesa', 'borderlands', 'bridge', 'the crew', 'dayz', 'devil may cry', 'doom',
                     'dying light', 'euro truck', 'the forest', 'forza', 'granny', 'helldivers', 'hotline miami'])],
            "Системные": ["Выключение", "Активация", "Деактивация"],
            "Закрытие программ": [key for key in self.all_commands.keys() if key.startswith("Закрыть")],
            "Шуточные": ["Про Олега"]
        }
        
        row = 0
        for category, commands in categories.items():
            if commands:  # Показываем только непустые категории
                # Заголовок категории
                cat_label = tk.Label(scrollable_frame, 
                                   text=category,
                                   font=("Arial", 12, "bold"),
                                   fg=self.colors['accent'],
                                   bg=self.colors['bg_dark'])
                cat_label.grid(row=row, column=0, sticky='w', padx=10, pady=(10, 5))
                row += 1
                
                # Команды категории
                for command in commands:
                    if command in self.all_commands:
                        cmd_text = f"{command}: {', '.join(self.all_commands[command][:3])}"
                        cmd_label = tk.Label(scrollable_frame,
                                           text=cmd_text,
                                           font=("Arial", 9),
                                           fg=self.colors['text_secondary'],
                                           bg=self.colors['bg_dark'],
                                           justify='left',
                                           wraplength=700)
                        cmd_label.grid(row=row, column=0, sticky='w', padx=20, pady=2)
                        row += 1
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def setup_settings_tab(self, parent):
        """Настройка вкладки настроек"""
        # Громкость
        volume_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        volume_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(volume_frame, 
                text="Громкость:",
                font=("Arial", 10),
                fg=self.colors['text_primary'],
                bg=self.colors['bg_dark']).pack(side='left')
        
        volume_scale = tk.Scale(volume_frame,
                               from_=0, to=100,
                               orient='horizontal',
                               command=self.change_volume,
                               bg=self.colors['bg_dark'],
                               fg=self.colors['text_primary'],
                               highlightbackground=self.colors['bg_dark'])
        volume_scale.set(self.current_volume * 100)
        volume_scale.pack(side='left', fill='x', expand=True, padx=10)
        
        # Скорость речи
        rate_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        rate_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(rate_frame,
                text="Скорость речи:",
                font=("Arial", 10),
                fg=self.colors['text_primary'],
                bg=self.colors['bg_dark']).pack(side='left')
        
        rate_scale = tk.Scale(rate_frame,
                             from_=100, to=300,
                             orient='horizontal',
                             command=self.change_rate,
                             bg=self.colors['bg_dark'],
                             fg=self.colors['text_primary'],
                             highlightbackground=self.colors['bg_dark'])
        rate_scale.set(self.current_rate)
        rate_scale.pack(side='left', fill='x', expand=True, padx=10)
        
        # Чекбокс TTS
        tts_var = tk.BooleanVar(value=self.tts_enabled)
        tts_check = tk.Checkbutton(parent,
                                  text="Воспроизводить речь",
                                  variable=tts_var,
                                  command=lambda: self.toggle_tts(tts_var.get()),
                                  font=("Arial", 10),
                                  fg=self.colors['text_primary'],
                                  bg=self.colors['bg_dark'],
                                  selectcolor=self.colors['bg_light'])
        tts_check.pack(anchor='w', padx=10, pady=10)
        
        # Статистика
        stats_frame = tk.Frame(parent, bg=self.colors['bg_medium'])
        stats_frame.pack(fill='x', padx=10, pady=10)
        
        self.stats_label = tk.Label(stats_frame,
                                  text="Статистика: 0 команд выполнено",
                                  font=("Arial", 10),
                                  fg=self.colors['text_secondary'],
                                  bg=self.colors['bg_medium'])
        self.stats_label.pack(pady=5)

    def change_volume(self, value):
        """Изменение громкости"""
        self.current_volume = float(value) / 100
        self.tts_engine.setProperty('volume', self.current_volume)

    def change_rate(self, value):
        """Изменение скорости речи"""
        self.current_rate = int(value)
        self.tts_engine.setProperty('rate', self.current_rate)

    def toggle_tts(self, enabled):
        """Включение/выключение TTS"""
        self.tts_enabled = enabled

    def log_message(self, message, message_type="Инфо"):
        """Логирование сообщений"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        if self.log_text:
            color_tag = ""
            color = self.colors['text_secondary']
            
            if message_type == "Ошибка":
                color = self.colors['error']
                color_tag = "error"
            elif message_type == "Успех":
                color = self.colors['success']
                color_tag = "success"
            elif message_type == "Команда":
                color = self.colors['accent']
                color_tag = "command"
            elif message_type == "Система":
                color = self.colors['warning']
                color_tag = "system"
            
            if color_tag and not self.log_text.tag_names().__contains__(color_tag):
                self.log_text.tag_configure(color_tag, foreground=color)
            
            log_entry = f"[{timestamp}] {message}\n"
            self.log_text.insert(tk.END, log_entry)
            if color_tag:
                self.log_text.tag_add(color_tag, f"end-2l", "end-1l")
            self.log_text.see(tk.END)
        
        print(f"[{timestamp}] [{message_type}] {message}")

    def speak(self, text):
        """Произнесение текста"""
        self.log_message(f"Озвучивание: {text}", "Система")
        if self.tts_enabled:
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                self.log_message(f"Ошибка TTS: {str(e)}", "Ошибка")

    def listen(self):
        """Прослушивание команды"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            text = self.recognizer.recognize_google(audio, language="ru-RU")
            return text.lower()
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except Exception as e:
            self.log_message(f"Ошибка распознавания: {str(e)}", "Ошибка")
            return ""

    def start_listening(self):
        """Запуск прослушивания в отдельном потоке"""
        def listen_loop():
            while self.is_active:
                if self.is_listening:
                    command = self.listen()
                    if command:
                        self.process_command(command)
                time.sleep(0.1)
        
        thread = threading.Thread(target=listen_loop, daemon=True)
        thread.start()

    def toggle_listening(self):
        """Переключение режима прослушивания"""
        self.is_listening = not self.is_listening
        if self.is_listening:
            self.listen_button.config(text="🔴 Остановить прослушивание", bg=self.colors['error'])
            self.status_label.config(text="Статус: Слушает...", fg=self.colors['warning'])
            self.speak("Слушаю вас")
        else:
            self.listen_button.config(text="🎤 Начать слушать", bg=self.colors['accent'])
            self.status_label.config(text="Статус: Активен", fg=self.colors['success'])
            self.speak("Прослушивание остановлено")

    def process_command(self, command):
        """Обработка команды"""
        self.log_message(f"Распознано: {command}", "Команда")
        
        # Проверка на активацию по имени
        if self.need_activation:
            if any(name in command for name in ["декстер", "dexter"]):
                self.need_activation = False
                self.speak("Привет! Я слушаю вас")
            return
        
        response = self.execute_command(command)
        
        if response:
            self.log_message(f"Выполнено: {response}", "Успех")
            self.speak(response)
            self.commands_history.append((command, response))
            self.commands_executed += 1
            
            # Обновление статистики
            if hasattr(self, 'stats_label'):
                uptime = int(time.time() - self.start_time)
                self.stats_label.config(
                    text=f"Статистика: {self.commands_executed} команд выполнено, время работы: {uptime} сек"
                )

    def open_application(self, app_name):
        """Открытие приложения"""
        if app_name in self.app_paths:
            for path in self.app_paths[app_name]:
                try:
                    if path.endswith(".exe"):
                        if "*" in path:
                            # Обработка путей с wildcards
                            import glob
                            matches = glob.glob(path)
                            if matches:
                                subprocess.Popen([matches[0]])
                                return f"Запускаю {app_name}"
                        else:
                            subprocess.Popen([path])
                            return f"Запускаю {app_name}"
                    else:
                        os.system(path)
                        return f"Запускаю {app_name}"
                except Exception as e:
                    continue
            return f"Не удалось запустить {app_name}"
        else:
            return f"Приложение {app_name} не найдено"

    def minimize_all_windows(self):
        """Сворачивание всех окон"""
        try:
            import win32gui
            import win32con
            
            def callback(hwnd, extra):
                if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd):
                    win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            
            win32gui.EnumWindows(callback, None)
        except ImportError:
            self.log_message("Для сворачивания окон установите pywin32", "Ошибка")

    def minimize_browser(self):
        """Сворачивание браузера"""
        try:
            import win32gui
            import win32con
            
            def callback(hwnd, extra):
                if win32gui.IsWindowVisible(hwnd):
                    window_text = win32gui.GetWindowText(hwnd)
                    if any(browser in window_text.lower() for browser in 
                          ['chrome', 'firefox', 'edge', 'opera', 'safari', 'браузер']):
                        win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
            
            win32gui.EnumWindows(callback, None)
        except ImportError:
            self.log_message("Для сворачивания окон установите pywin32", "Ошибка")

    def load_config(self):
        """Загрузка конфигурации"""
        self.config = configparser.ConfigParser()
        try:
            self.config.read(self.config_file, encoding='utf-8')
        except:
            # Создаем конфиг по умолчанию
            self.config['Settings'] = {
                'tts_enabled': 'True',
                'volume': '1.0',
                'rate': '150',
                'need_activation': 'False'
            }
            self.save_config()

    def save_config(self):
        """Сохранение конфигурации"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                self.config.write(f)
        except Exception as e:
            self.log_message(f"Ошибка сохранения конфигурации: {str(e)}", "Ошибка")

def main():
    """Основная функция"""
    try:
        root = tk.Tk()
        app = VoiceAssistant(root)
        root.mainloop()
    except KeyboardInterrupt:
        print("\nЗавершение работы...")
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    main()