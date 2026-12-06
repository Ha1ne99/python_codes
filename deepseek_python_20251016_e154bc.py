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
        self.tts_enabled = False  # ОЗВУЧКА ВЫКЛЮЧЕНА ПРИ ЗАПУСКЕ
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
            'дип сик': 1693980,      # Deep Rock Galactic
            'deep rock galactic': 1693980, # Deep Rock Galactic
            'дип рок': 1693980,      # Deep Rock Galactic
            'deep rock': 1693980,    # Deep Rock Galactic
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
            'дип сик': ['deeprock'],
            'deep rock': ['deeprock'],
            'все игры': ['cs2', 'csgo', 'counter-strike', 'rust', 'dota2', 'gmod', 'r5apex', 'pubg', 'gta5', 'gtav', 'roblox', 
                        'slimerancher', 'terraria', 'undertale', 'farcry', 'frostpunk', 'buckshot', 'payday2', 
                        'raft', 'mindustry', 'skyrim', 'fallout', 'witcher', 'minecraft', 'javaw', 'among us',
                        'acunity', 'assassin', 'beholder', 'blackmesa', 'borderlands2', 'bridge', 'hl2', 'source',
                        'thecrew2', 'dayz', 'devilmaycry5', 'doometernal', 'dyinglight', 'eurotruck2', 'farcry3',
                        'theforest', 'forza', 'helldivers', 'hotlinemiami', 'hotlinemiami2', 'deeprock'],
            'all games': ['cs2', 'csgo', 'counter-strike', 'rust', 'dota2', 'gmod', 'r5apex', 'pubg', 'gta5', 'gtav', 'roblox', 
                         'slimerancher', 'terraria', 'undertale', 'farcry', 'frostpunk', 'buckshot', 'payday2', 
                         'raft', 'mindustry', 'skyrim', 'fallout', 'witcher', 'minecraft', 'javaw', 'among us',
                         'acunity', 'assassin', 'beholder', 'blackmesa', 'borderlands2', 'bridge', 'hl2', 'source',
                         'thecrew2', 'dayz', 'devilmaycry5', 'doometernal', 'dyinglight', 'eurotruck2', 'farcry3',
                         'theforest', 'forza', 'helldivers', 'hotlinemiami', 'hotlinemiami2', 'deeprock']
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
            ],
            'gta5': [
                r"C:\Program Files\Rockstar Games\Grand Theft Auto V\PlayGTAV.exe",
                r"D:\Games\Grand Theft Auto V\PlayGTAV.exe",
                r"E:\Games\Grand Theft Auto V\PlayGTAV.exe",
                r"C:\Program Files (x86)\Steam\steamapps\common\Grand Theft Auto V\PlayGTAV.exe"
            ]
        }
        
        # Полный список команд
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
            "GTA 5": ["гта", "gta", "гта 5", "gta 5", "grand theft auto", "включи гта", "запусти гта"],
            "Deep Rock Galactic": ["дип сик", "deep rock galactic", "дип рок", "deep rock", "включи дип сик", "запусти дип сик"],
            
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
            "Закрыть Deep Rock Galactic": ["закрой дип сик", "заверши дип сик", "выключи дип сик"],
            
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
        
        # НЕ ОЗВУЧИВАЕМ ПРИ ЗАПУСКЕ
        self.log_message("Система запущена и готова к работе", "Система")
    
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
        elif hour < 10:
            hour_text = f"ноль {hour} часов"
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
        
    def find_app_path(self, app_name):
        """Поиск пути к приложению"""
        if app_name in self.app_paths:
            for path_template in self.app_paths[app_name]:
                try:
                    # Заменяем звездочку на любые символы
                    if '*' in path_template:
                        import glob
                        paths = glob.glob(path_template)
                        if paths:
                            return paths[0]
                    else:
                        if os.path.exists(path_template):
                            return path_template
                except:
                    continue
        
        # Если путь не найден, возвращаем имя приложения для запуска через консоль
        return app_name
    
    def open_application(self, app_name, display_name):
        """Открытие приложения с поиском пути и через консоль"""
        try:
            app_path = self.find_app_path(app_name)
            self.log_message(f"Пытаюсь открыть {display_name} по пути: {app_path}", "Система")
            
            if os.path.exists(app_path):
                subprocess.Popen([app_path])
                return f"Запускаю {display_name}"
            else:
                # Пытаемся запустить через консольную команду
                try:
                    # Для разных приложений используем разные команды
                    console_commands = {
                        'discord': ['discord'],
                        'telegram': ['telegram'],
                        'spotify': ['spotify'],
                        'steam': ['steam'],
                        'obs': ['obs64'],
                        'unity': ['unityhub']
                    }
                    
                    if app_name in console_commands:
                        command = console_commands[app_name]
                        self.log_message(f"Запускаю через консоль: {command}", "Система")
                        subprocess.Popen(command, shell=True)
                        return f"Запускаю {display_name} через консоль"
                    else:
                        # Пытаемся запустить по имени как есть
                        self.log_message(f"Пытаюсь запустить: {app_name}", "Система")
                        subprocess.Popen(app_name, shell=True)
                        return f"Запускаю {display_name}"
                        
                except Exception as console_error:
                    self.log_message(f"Ошибка при запуске через консоль: {console_error}", "Ошибка")
                    # Последняя попытка - через start команду Windows
                    try:
                        subprocess.Popen(f"start {app_name}", shell=True)
                        return f"Запускаю {display_name} через системную команду"
                    except Exception as start_error:
                        self.log_message(f"Ошибка при запуске через start: {start_error}", "Ошибка")
                        raise console_error
                    
        except Exception as e:
            self.log_message(f"Ошибка при открытии {display_name}: {e}", "Ошибка")
            return f"Не удалось запустить {display_name}"
    
    def load_config(self):
        """Загрузка конфигурации из файла"""
        self.config = configparser.ConfigParser()
        if os.path.exists(self.config_file):
            self.config.read(self.config_file, encoding='utf-8')
            # Загружаем настройки
            if 'Settings' in self.config:
                self.tts_enabled = self.config['Settings'].getboolean('tts_enabled', False)  # По умолчанию выключено
                self.current_volume = float(self.config['Settings'].get('volume', '1.0'))
                self.current_rate = int(self.config['Settings'].get('rate', '150'))
                self.need_activation = self.config['Settings'].getboolean('activation_required', False)
        else:
            # Создаем конфиг по умолчанию
            self.config['Settings'] = {
                'tts_enabled': 'False',  # По умолчанию выключено
                'volume': '1.0',
                'rate': '150',
                'activation_required': 'False',
                'microphone_index': '0'
            }
            self.save_config()
    
    def save_config(self):
        """Сохранение конфигурации в файл"""
        with open(self.config_file, 'w', encoding='utf-8') as configfile:
            self.config.write(configfile)
    
    def setup_gui(self):
        """Настройка графического интерфейса"""
        self.root.title("🎤 Декстер - Голосовой помощник v1.9")
        self.root.geometry("1200x900")
        self.root.configure(bg=self.colors['bg_dark'])
        self.root.resizable(True, True)
        
        # Главный контейнер
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Заголовок
        self.create_header(main_container)
        
        # Статус панель
        self.create_status_panel(main_container)
        
        # Быстрые команды
        self.create_quick_commands(main_container)
        
        # Лог сообщений
        self.create_log_section(main_container)
        
        # Панель управления
        self.create_control_panel(main_container)
        
        # Информационная панель
        self.create_info_panel(main_container)
        
        self.update_gui_status()
    
    def create_header(self, parent):
        """Создание заголовка"""
        header_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(header_frame, text="🎤 Декстер v1.9", 
                              font=('Arial', 24, 'bold'), 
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
    
    def create_status_panel(self, parent):
        """Создание панели статуса"""
        status_frame = tk.Frame(parent, bg=self.colors['bg_medium'], 
                               relief='flat', bd=1, padx=15, pady=10)
        status_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.status_indicator = tk.Label(status_frame, text="●", 
                                        font=('Arial', 20),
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
    
    def create_quick_commands(self, parent):
        """Создание панели быстрых команд"""
        quick_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        quick_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(quick_frame, text="🚀 Быстрые команды", 
                font=('Arial', 12, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
        
        # Первый ряд кнопок
        buttons_frame1 = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame1.pack(fill=tk.X, pady=5)
        
        commands1 = [
            ("🌐 Браузер", "браузер"),
            ("📺 YouTube", "ютуб"),
            ("🎮 CS2", "кс2"),
            ("🎮 Rust", "раст"),
            ("🎮 Dota 2", "доту"),
            ("🎮 GMod", "гаррис"),
            ("⏰ Время", "время"),
            ("📅 Дата", "дата")
        ]
        
        for text, cmd in commands1:
            btn = tk.Button(buttons_frame1, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                          font=('Arial', 9), relief='flat', padx=10, pady=5,
                          activebackground=self.colors['button_hover'])
            btn.pack(side=tk.LEFT, padx=2)
        
        # Второй ряд кнопок
        buttons_frame2 = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame2.pack(fill=tk.X, pady=5)
        
        commands2 = [
            ("🎮 GTA 5", "гта"),
            ("🎮 Deep Rock", "дип сик"),
            ("🎵 Spotify", "спотифай"),
            ("📱 Telegram", "телеграм"),
            ("💬 Discord", "дискорд"),
            ("🎮 Among Us", "амонг ас"),
            ("🎮 Assassin's Creed", "ассасин крид"),
            ("❌ Выход", "выход")
        ]
        
        for text, cmd in commands2:
            btn = tk.Button(buttons_frame2, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                          font=('Arial', 9), relief='flat', padx=10, pady=5,
                          activebackground=self.colors['button_hover'])
            btn.pack(side=tk.LEFT, padx=2)
        
        # Третий ряд кнопок (закрытие программ)
        buttons_frame3 = tk.Frame(quick_frame, bg=self.colors['bg_dark'])
        buttons_frame3.pack(fill=tk.X, pady=5)
        
        commands3 = [
            ("❌ Браузер", "закрой браузер"),
            ("❌ Steam", "закрой стим"),
            ("❌ Discord", "закрой дискорд"),
            ("❌ Telegram", "закрой телеграм"),
            ("❌ Spotify", "закрой спотифай"),
            ("❌ OBS", "закрой обс"),
            ("❌ CS2", "закрой кс2"),
            ("⬇️ Свернуть все", "сверни всё")
        ]
        
        for text, cmd in commands3:
            btn = tk.Button(buttons_frame3, text=text, 
                          command=lambda c=cmd: self.process_direct_command(c),
                          bg=self.colors['error'] if '❌' in text else self.colors['warning'],
                          fg='white',
                          font=('Arial', 9), relief='flat', padx=10, pady=5,
                          activebackground=self.colors['accent_hover'])
            btn.pack(side=tk.LEFT, padx=2)
    
    def create_log_section(self, parent):
        """Создание секции лога сообщений"""
        log_container = tk.Frame(parent, bg=self.colors['bg_dark'])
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
        self.log_text.config(state=tk.DISABLED)
    
    def create_control_panel(self, parent):
        """Создание панели управления"""
        control_frame = tk.Frame(parent, bg=self.colors['bg_medium'],
                               relief='flat', bd=1, padx=15, pady=15)
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        main_controls = tk.Frame(control_frame, bg=self.colors['bg_medium'])
        main_controls.pack(fill=tk.X)
        
        self.activate_btn = tk.Button(main_controls, text="✅ Активировать", 
                                     command=self.activate,
                                     bg=self.colors['success'], fg='black',
                                     font=('Arial', 10, 'bold'), padx=15,
                                     activebackground=self.colors['success'])
        self.activate_btn.pack(side=tk.LEFT, padx=5)
        
        self.deactivate_btn = tk.Button(main_controls, text="⏸️ Пауза", 
                                      command=self.deactivate,
                                      bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                                      font=('Arial', 10), padx=15,
                                      activebackground=self.colors['button_hover'])
        self.deactivate_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="🎮 Игры", 
                 command=self.show_games_list,
                 bg=self.colors['accent'], fg='white',
                 font=('Arial', 10), padx=15,
                 activebackground=self.colors['accent_hover']).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="📋 Команды", 
                 command=self.show_commands_list,
                 bg=self.colors['warning'], fg='white',
                 font=('Arial', 10), padx=15,
                 activebackground=self.colors['accent_hover']).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="⚙️ Настройки", 
                 command=self.show_settings,
                 bg=self.colors['accent'], fg='white',
                 font=('Arial', 10), padx=15,
                 activebackground=self.colors['accent_hover']).pack(side=tk.LEFT, padx=5)
        
        tk.Button(main_controls, text="❌ Выход", 
                 command=self.safe_exit,
                 bg=self.colors['error'], fg='white',
                 font=('Arial', 10, 'bold'), padx=15,
                 activebackground=self.colors['accent_hover']).pack(side=tk.RIGHT, padx=5)
    
    def create_info_panel(self, parent):
        """Создание информационной панели"""
        info_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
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
        
        version_label = tk.Label(info_frame, text="Версия 1.9", 
                                font=('Arial', 9, 'bold'),
                                fg=self.colors['accent'], 
                                bg=self.colors['bg_dark'])
        version_label.pack(side=tk.RIGHT)
    
    def minimize_all_windows(self):
        """Сворачивание всех окон Windows - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
        try:
            # Способ 1: Через PowerShell команду
            try:
                subprocess.run([
                    "powershell", "-command", 
                    "(New-Object -ComObject Shell.Application).MinimizeAll()"
                ], capture_output=True, timeout=5)
                self.log_message("Все окна свернуты через PowerShell", "Система")
                return "Сворачиваю все окна"
            except:
                pass
            
            # Способ 2: Через Win+D комбинацию (более надежный способ)
            try:
                import pyautogui
                pyautogui.hotkey('win', 'd')
                self.log_message("Все окна свернуты через Win+D", "Система")
                return "Сворачиваю все окна"
            except Exception as e:
                self.log_message(f"Ошибка при сворачивании окон через pyautogui: {e}", "Ошибка")
            
            # Способ 3: Через ctypes
            try:
                import ctypes
                ctypes.windll.user32.keybd_event(0x5B, 0, 0, 0)  # Win
                ctypes.windll.user32.keybd_event(0x44, 0, 0, 0)  # D
                ctypes.windll.user32.keybd_event(0x44, 0, 2, 0)  # D release
                ctypes.windll.user32.keybd_event(0x5B, 0, 2, 0)  # Win release
                self.log_message("Все окна свернуты через ctypes", "Система")
                return "Сворачиваю все окна"
            except Exception as e:
                self.log_message(f"Ошибка при сворачивании окон через ctypes: {e}", "Ошибка")
            
            return "Не удалось свернуть окна"
                
        except Exception as e:
            self.log_message(f"Общая ошибка при сворачивании окон: {e}", "Ошибка")
            return "Ошибка при сворачивании окон"
    
    def minimize_browser_windows(self):
        """Сворачивание окон браузера"""
        try:
            # Находим процессы браузера и минимизируем их окна
            browser_processes = ['chrome', 'firefox', 'msedge', 'opera', 'iexplore']
            minimized_count = 0
            
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name'].lower()
                    for browser in browser_processes:
                        if browser in proc_name:
                            # Используем PowerShell для минимизации окон процесса
                            pid = proc.info['pid']
                            subprocess.run([
                                "powershell", "-command", 
                                f"Get-Process -Id {pid} | ForEach-Object {{ $_.MainWindowHandle }} | ForEach-Object {{ if ($_ -ne 0) {{ Add-Type -Name Window -Namespace Console -UsingNamespace System.Windows; [Console.Window]::ShowWindow($_, 2) }} }}"
                            ], capture_output=True, timeout=3)
                            minimized_count += 1
                            self.log_message(f"Свернуто окно браузера: {proc_name}", "Система")
                except (psutil.NoSuchProcess, psutil.AccessDenied, subprocess.TimeoutExpired):
                    continue
            
            if minimized_count > 0:
                return f"Свернуто {minimized_count} окон браузера"
            else:
                return "Не найдено окон браузера для сворачивания"
                
        except Exception as e:
            self.log_message(f"Ошибка при сворачивании браузера: {e}", "Ошибка")
            return "Не удалось свернуть браузер"
    
    def setup_tts(self):
        """Настройка синтеза речи"""
        try:
            self.tts_engine = pyttsx3.init()
            voices = self.tts_engine.getProperty('voices')
            if voices:
                self.tts_engine.setProperty('voice', voices[0].id)
            self.tts_engine.setProperty('rate', self.current_rate)
            self.tts_engine.setProperty('volume', self.current_volume)
        except Exception as e:
            self.log_message(f"Ошибка инициализации TTS: {e}", "Ошибка")
    
    def setup_stt(self):
        """Настройка распознавания речи"""
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Калибровка микрофона
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                
        except Exception as e:
            self.log_message(f"Ошибка инициализации STT: {e}", "Ошибка")
    
    def log_message(self, message, category="Инфо"):
        """Логирование сообщений"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] [{category}] {message}"
        
        print(formatted_message)  # Всегда в консоль
        
        # Записываем в GUI лог если он доступен
        if hasattr(self, 'log_text') and self.log_text:
            try:
                self.log_text.config(state=tk.NORMAL)
                self.log_text.insert(tk.END, formatted_message + "\n")
                self.log_text.see(tk.END)
                self.log_text.config(state=tk.DISABLED)
            except Exception as e:
                print(f"Ошибка записи в лог GUI: {e}")
    
    def speak(self, text):
        """Озвучивание текста - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
        if not self.tts_enabled:
            return
            
        try:
            self.log_message(f"Озвучка: {text}", "TTS")
            # Очищаем очередь перед новым сообщением
            self.tts_engine.stop()
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.log_message(f"Ошибка озвучки: {e}", "Ошибка")
    
    def listen(self):
        """Прослушивание команд"""
        try:
            with self.microphone as source:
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
    
    def process_direct_command(self, command):
        """Обработка прямой команды (из кнопки)"""
        self.log_message(f"Прямая команда: {command}", "Система")
        self.process_command(command)
    
    def process_command(self, command):
        """Обработка голосовой команды"""
        if not command:
            return
            
        self.commands_executed += 1
        self.commands_history.append(command)
        
        # Проверка команд активации/деактивации (работают всегда)
        if any(phrase in command for phrase in ["декстер хватит", "декстер стоп", "декстер молчи", "декстер остановись"]):
            self.deactivate()
            return
            
        if any(phrase in command for phrase in ["декстер здарова", "декстер привет", "декстер слушай", "декстер начни"]):
            self.activate()
            return
        
        # Если система не активна - игнорируем обычные команды
        if not self.is_active:
            self.log_message(f"Игнорирую команду '{command}' - система неактивна", "Система")
            return
        
        # Обработка команд (только если система активна)
        response = self.execute_command(command)
        if response and self.tts_enabled:  # ОЗВУЧКА ТОЛЬКО ЕСЛИ ВКЛЮЧЕНА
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
        elif any(word in command_lower for word in ["время", "час", "времени", "сколько времени", "который час"]):
            natural_time = self.get_natural_time()
            # Также показываем точное время в логе
            current_time = datetime.now().strftime("%H:%M")
            self.log_message(f"Текущее время: {current_time}", "Система")
            return natural_time
        
        # Дата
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
        
        # GTA 5 - ДОБАВЛЕНО
        elif any(word in command_lower for word in ["гта", "gta", "гта 5", "gta 5", "grand theft auto"]):
            try:
                gta_path = self.find_app_path('gta5')
                if os.path.exists(gta_path):
                    subprocess.Popen([gta_path])
                    return "Запускаю GTA 5"
                else:
                    # Если не нашли путь, запускаем через Steam
                    return self.launch_steam_game("GTA 5", 271590)
            except Exception as e:
                self.log_message(f"Ошибка запуска GTA 5: {e}", "Ошибка")
                return "Не удалось запустить GTA 5"
        
        # Deep Rock Galactic - ДОБАВЛЕНО
        elif any(word in command_lower for word in ["дип сик", "deep rock galactic", "дип рок", "deep rock"]):
            return self.launch_steam_game("Deep Rock Galactic", 1693980)
        
        # Roblox
        elif any(word in command_lower for word in ["роблокс", "roblox"]):
            webbrowser.open("https://www.roblox.com")
            return "Запускаю Roblox"
        
        # Команды сворачивания окон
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
        
        elif any(word in command_lower for word in ["гаррис", "gmod", "garrys mod"]):
            return self.launch_steam_game("Garry's Mod", 4000)
        
        elif any(word in command_lower for word in ["апекс", "apex", "apex legends"]):
            return self.launch_steam_game("Apex Legends", 1172470)
        
        elif any(word in command_lower for word in ["пабг", "pubg"]):
            return self.launch_steam_game("PUBG", 578080)
        
        elif any(word in command_lower for word in ["слайм ранчер", "slime rancher"]):
            return self.launch_steam_game("Slime Rancher", 433340)
        
        elif any(word in command_lower for word in ["терария", "terraria"]):
            return self.launch_steam_game("Terraria", 105600)
        
        elif any(word in command_lower for word in ["андертейл", "undertale"]):
            return self.launch_steam_game("Undertale", 391540)
        
        elif any(word in command_lower for word in ["фар край 4", "far cry 4"]):
            return self.launch_steam_game("Far Cry 4", 298110)
        
        elif any(word in command_lower for word in ["фростпанк", "frostpunk"]):
            return self.launch_steam_game("Frostpunk", 323190)
        
        elif any(word in command_lower for word in ["бакшот рулет", "buckshot roulette"]):
            return self.launch_steam_game("Buckshot Roulette", 1782210)
        
        elif any(word in command_lower for word in ["пайдей 2", "payday 2"]):
            return self.launch_steam_game("Payday 2", 218620)
        
        elif any(word in command_lower for word in ["рафт", "raft"]):
            return self.launch_steam_game("Raft", 648800)
        
        elif any(word in command_lower for word in ["миндастри", "mindustry"]):
            return self.launch_steam_game("Mindustry", 555160)
        
        elif any(word in command_lower for word in ["майнкрафт", "minecraft"]):
            try:
                subprocess.Popen("minecraft:")
                return "Запускаю Minecraft"
            except:
                webbrowser.open("https://www.minecraft.net")
                return "Открываю Minecraft в браузере"
        
        # НОВЫЕ ИГРЫ ИЗ СПИСКА
        elif any(word in command_lower for word in ["амонг ас", "among us"]):
            return self.launch_steam_game("Among Us", 945360)
        
        elif any(word in command_lower for word in ["ассасин крид", "assassin creed"]):
            return self.launch_steam_game("Assassin's Creed", 341800)
        
        elif any(word in command_lower for word in ["бехолдер", "beholder"]):
            return self.launch_steam_game("Beholder", 475550)
        
        elif any(word in command_lower for word in ["блэк меса", "black mesa"]):
            return self.launch_steam_game("Black Mesa", 362890)
        
        elif any(word in command_lower for word in ["бордерлендс", "borderlands"]):
            return self.launch_steam_game("Borderlands 2", 49520)
        
        elif any(word in command_lower for word in ["бридж конструктор", "bridge constructor", "констрактор портал"]):
            return self.launch_steam_game("Bridge Constructor Portal", 684410)
        
        elif any(word in command_lower for word in ["контр страйк сорс", "counter strike source"]):
            return self.launch_steam_game("Counter-Strike: Source", 240)
        
        elif any(word in command_lower for word in ["крю", "the crew"]):
            return self.launch_steam_game("The Crew 2", 646910)
        
        elif any(word in command_lower for word in ["дейз", "dayz"]):
            return self.launch_steam_game("DayZ", 221100)
        
        elif any(word in command_lower for word in ["девил мэй кри", "devil may cry"]):
            return self.launch_steam_game("Devil May Cry 5", 601150)
        
        elif any(word in command_lower for word in ["дум", "doom"]):
            return self.launch_steam_game("DOOM Eternal", 379720)
        
        elif any(word in command_lower for word in ["дайинг лайт", "dying light"]):
            return self.launch_steam_game("Dying Light", 239140)
        
        elif any(word in command_lower for word in ["евро трак", "euro truck"]):
            return self.launch_steam_game("Euro Truck Simulator 2", 227300)
        
        elif any(word in command_lower for word in ["фар край 3", "far cry 3"]):
            return self.launch_steam_game("Far Cry 3", 220240)
        
        elif any(word in command_lower for word in ["форест", "the forest"]):
            return self.launch_steam_game("The Forest", 242760)
        
        elif any(word in command_lower for word in ["форза", "forza"]):
            return self.launch_steam_game("Forza Horizon 4", 1293830)
        
        elif any(word in command_lower for word in ["хеллдайверс", "helldivers"]):
            return self.launch_steam_game("HELLDIVERS", 394510)
        
        elif any(word in command_lower for word in ["хотлайн майами", "hotline miami"]):
            return self.launch_steam_game("Hotline Miami", 219150)
        
        elif any(word in command_lower for word in ["хотлайн майами 2", "hotline miami 2"]):
            return self.launch_steam_game("Hotline Miami 2", 274170)
        
        # Выключение
        elif any(word in command_lower for word in ["выход", "выключись", "пока"]):
            self.safe_exit()
            return "До свидания!"
        
        else:
            return "Не понял команду. Попробуйте еще раз."
    
    def close_programs(self, command):
        """Закрытие программ"""
        try:
            # Браузер
            if any(word in command for word in ['браузер', 'хром', 'firefox', 'edge', 'оперу']):
                self.terminate_processes(self.process_names['браузер'])
                return "Закрываю браузер"
            
            elif 'стим' in command:
                self.terminate_processes(self.process_names['стим'])
                return "Закрываю Steam"
            
            elif 'дискорд' in command:
                self.terminate_processes(self.process_names['дискорд'])
                return "Закрываю Discord"
            
            elif 'телеграм' in command:
                self.terminate_processes(self.process_names['телеграм'])
                return "Закрываю Telegram"
            
            elif 'спотифай' in command:
                self.terminate_processes(self.process_names['спотифай'])
                return "Закрываю Spotify"
            
            elif 'обс' in command:
                self.terminate_processes(self.process_names['обс'])
                return "Закрываю OBS"
            
            elif 'юнити' in command:
                self.terminate_processes(self.process_names['юнити'])
                return "Закрываю Unity"
            
            # Закрытие игр
            elif any(word in command for word in ['кс', 'cs', 'counter strike', 'кс2']):
                result = self.terminate_processes(self.process_names['кс'])
                if "не найдено" in result.lower():
                    # Пытаемся принудительно закрыть CS2
                    return self.force_close_cs2()
                return "Закрываю Counter-Strike"
            
            elif 'раст' in command:
                self.terminate_processes(self.process_names['раст'])
                return "Закрываю Rust"
            
            elif 'доту' in command:
                self.terminate_processes(self.process_names['доту'])
                return "Закрываю Dota 2"
            
            elif any(word in command for word in ['гаррис', 'gmod']):
                self.terminate_processes(self.process_names['гаррис'])
                return "Закрываю Garry's Mod"
            
            elif 'апекс' in command:
                self.terminate_processes(self.process_names['апекс'])
                return "Закрываю Apex Legends"
            
            elif 'пабг' in command:
                self.terminate_processes(self.process_names['пабг'])
                return "Закрываю PUBG"
            
            elif any(word in command for word in ['гта', 'gta']):
                self.terminate_processes(self.process_names['гта'])
                return "Закрываю GTA 5"
            
            elif any(word in command for word in ['дип сик', 'deep rock']):
                self.terminate_processes(self.process_names['дип сик'])
                return "Закрываю Deep Rock Galactic"
            
            # НОВЫЕ КОМАНДЫ ЗАКРЫТИЯ
            elif any(word in command for word in ['амонг ас', 'among us']):
                self.terminate_processes(self.process_names['амонг ас'])
                return "Закрываю Among Us"
            
            elif any(word in command for word in ['ассасин крид', 'assassin creed']):
                self.terminate_processes(self.process_names['ассасин крид'])
                return "Закрываю Assassin's Creed"
            
            elif any(word in command for word in ['бехолдер', 'beholder']):
                self.terminate_processes(self.process_names['бехолдер'])
                return "Закрываю Beholder"
            
            elif any(word in command for word in ['блэк меса', 'black mesa']):
                self.terminate_processes(self.process_names['блэк меса'])
                return "Закрываю Black Mesa"
            
            elif any(word in command for word in ['бордерлендс', 'borderlands']):
                self.terminate_processes(self.process_names['бордерлендс'])
                return "Закрываю Borderlands 2"
            
            elif any(word in command for word in ['бридж конструктор', 'bridge constructor']):
                self.terminate_processes(self.process_names['бридж конструктор'])
                return "Закрываю Bridge Constructor"
            
            elif any(word in command for word in ['контр страйк сорс', 'counter strike source']):
                self.terminate_processes(self.process_names['контр страйк сорс'])
                return "Закрываю Counter-Strike Source"
            
            elif any(word in command for word in ['крю', 'the crew']):
                self.terminate_processes(self.process_names['крю'])
                return "Закрываю The Crew 2"
            
            elif any(word in command for word in ['дейз', 'dayz']):
                self.terminate_processes(self.process_names['дейз'])
                return "Закрываю DayZ"
            
            elif any(word in command for word in ['девил мэй кри', 'devil may cry']):
                self.terminate_processes(self.process_names['девил мэй кри'])
                return "Закрываю Devil May Cry"
            
            elif any(word in command for word in ['дум', 'doom']):
                self.terminate_processes(self.process_names['дум'])
                return "Закрываю DOOM"
            
            elif any(word in command for word in ['дайинг лайт', 'dying light']):
                self.terminate_processes(self.process_names['дайинг лайт'])
                return "Закрываю Dying Light"
            
            elif any(word in command for word in ['евро трак', 'euro truck']):
                self.terminate_processes(self.process_names['евро трак'])
                return "Закрываю Euro Truck"
            
            elif any(word in command for word in ['фар край 3', 'far cry 3']):
                self.terminate_processes(self.process_names['фар край 3'])
                return "Закрываю Far Cry 3"
            
            elif any(word in command for word in ['форест', 'the forest']):
                self.terminate_processes(self.process_names['форест'])
                return "Закрываю The Forest"
            
            elif any(word in command for word in ['форза', 'forza']):
                self.terminate_processes(self.process_names['форза'])
                return "Закрываю Forza"
            
            elif any(word in command for word in ['хеллдайверс', 'helldivers']):
                self.terminate_processes(self.process_names['хеллдайверс'])
                return "Закрываю HELLDIVERS"
            
            elif any(word in command for word in ['хотлайн майами', 'hotline miami']):
                self.terminate_processes(self.process_names['хотлайн майами'])
                return "Закрываю Hotline Miami"
            
            elif any(word in command for word in ['хотлайн майами 2', 'hotline miami 2']):
                self.terminate_processes(self.process_names['хотлайн майами 2'])
                return "Закрываю Hotline Miami 2"
            
            elif 'все игры' in command:
                self.terminate_processes(self.process_names['все игры'])
                return "Закрываю все игры"
            
            else:
                return "Не понял, какую программу закрыть"
                
        except Exception as e:
            error_msg = f"Ошибка при закрытии программ: {e}"
            self.log_message(error_msg, "Ошибка")
            return error_msg
    
    def terminate_processes(self, process_list):
        """Завершение процессов по списку имен"""
        try:
            terminated = []
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    process_name = proc.info['name'].lower()
                    for target_name in process_list:
                        if target_name in process_name:
                            proc.terminate()
                            terminated.append(process_name)
                            self.log_message(f"Завершен процесс: {process_name}", "Система")
                            break
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if terminated:
                self.log_message(f"Завершены процессы: {', '.join(terminated)}", "Система")
                return "Успешно"
            else:
                self.log_message("Не найдено процессов для завершения", "Система")
                return "Не найдено процессов"
                
        except Exception as e:
            self.log_message(f"Ошибка завершения процессов: {e}", "Ошибка")
            return f"Ошибка: {e}"
    
    def force_close_cs2(self):
        """Принудительное закрытие CS2"""
        try:
            # Дополнительные попытки закрыть CS2
            cs_processes = ['cs2.exe', 'cs2', 'counter-strike']
            killed = 0
            
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name'].lower()
                    for cs_proc in cs_processes:
                        if cs_proc in proc_name:
                            proc.terminate()
                            killed += 1
                            self.log_message(f"Принудительно завершен процесс: {proc.info['name']}", "Система")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if killed > 0:
                return f"Успешно закрыто {killed} процессов Counter-Strike"
            else:
                return "Counter-Strike не запущен"
                
        except Exception as e:
            self.log_message(f"Ошибка принудительного закрытия CS: {e}", "Ошибка")
            return "Ошибка при закрытии Counter-Strike"
    
    def launch_steam_game(self, game_name, app_id):
        """Запуск игры через Steam"""
        try:
            steam_url = f"steam://rungameid/{app_id}"
            webbrowser.open(steam_url)
            self.log_message(f"Запускаю {game_name} (AppID: {app_id})", "Игры")
            return f"Запускаю {game_name}"
        except Exception as e:
            error_msg = f"Не удалось запустить {game_name}: {e}"
            self.log_message(error_msg, "Ошибка")
            return error_msg
    
    def activate(self):
        """Активация помощника"""
        self.is_active = True
        self.log_message("Система активирована", "Система")
        # Звук активации
        if self.tts_enabled:
            self.speak("Декстер активирован! Слушаю ваши команды")
        self.update_gui_status()
    
    def deactivate(self):
        """Деактивация помощника"""
        self.is_active = False
        self.log_message("Система деактивирована", "Система")
        # Звук деактивации
        if self.tts_enabled:
            self.speak("Декстер переходит в режим ожидания")
        self.update_gui_status()
    
    def update_gui_status(self):
        """Обновление статуса в GUI"""
        if self.is_active:
            self.status_indicator.config(fg=self.colors['success'])
            self.status_label.config(text="СИСТЕМА АКТИВНА")
            self.status_subtitle.config(text="Скажите 'Декстер стоп' для паузы")
            self.stats_label.config(text="✅ Активен", fg=self.colors['success'])
            self.activate_btn.config(bg=self.colors['success'], fg='white')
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
        self.root.after(1000, self.update_gui_status)
    
    def start_listening(self):
        """Запуск прослушивания в отдельном потоке"""
        self.is_listening = True
        
        def listen_loop():
            while self.is_listening:
                command = self.listen()
                if command:
                    self.process_command(command)
                time.sleep(0.1)
        
        self.listen_thread = threading.Thread(target=listen_loop, daemon=True)
        self.listen_thread.start()
        self.log_message("Прослушивание запущено", "Система")
    
    def stop_listening(self):
        """Остановка прослушивания"""
        self.is_listening = False
        self.log_message("Прослушивание остановлено", "Система")
    
    def safe_exit(self):
        """Безопасный выход из программы"""
        self.log_message("Завершение работы...", "Система")
        if self.tts_enabled:
            self.speak("Декстер завершает работу! До свидания!")
        self.stop_listening()
        self.save_config()
        if self.root:
            self.root.quit()
        else:
            sys.exit(0)

    def show_settings(self):
        """Окно настроек - УМЕНЬШЕНА ШИРИНА"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("⚙️ Настройки Декстера")
        settings_window.geometry("500x700")  # УМЕНЬШЕНА ШИРИНА
        settings_window.configure(bg=self.colors['bg_dark'])
        settings_window.resizable(False, True)
        
        # Заголовок
        title_frame = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(title_frame, text="⚙️ Настройки Декстера", 
                font=('Arial', 20, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()
        
        # Основной контейнер с прокруткой
        main_container = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)  # УМЕНЬШЕНЫ ОТСТУПЫ
        
        # Canvas для прокрутки
        canvas = tk.Canvas(main_container, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_dark'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Настройки микрофона
        mic_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=15, pady=15)  # УМЕНЬШЕНЫ ОТСТУПЫ
        mic_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(mic_frame, text="🎤 Настройки микрофона", 
                font=('Arial', 14, 'bold'),  # УМЕНЬШЕН ШРИФТ
                fg=self.colors['text_primary'], bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        tk.Button(mic_frame, text="Калибровать микрофон", 
                 command=self.calibrate_microphone,
                 bg=self.colors['accent'], fg='white',
                 font=('Arial', 10), padx=15, pady=6,  # УМЕНЬШЕНЫ РАЗМЕРЫ
                 activebackground=self.colors['accent_hover']).pack(anchor=tk.W, pady=8)
        
        # Настройки озвучки
        tts_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=15, pady=15)
        tts_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(tts_frame, text="🔊 Настройки озвучки", 
                font=('Arial', 14, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        self.tts_var = tk.BooleanVar(value=self.tts_enabled)
        tts_check = tk.Checkbutton(tts_frame, text="Включить озвучку", 
                                  variable=self.tts_var,
                                  command=self.toggle_tts,
                                  font=('Arial', 10),  # УМЕНЬШЕН ШРИФТ
                                  fg=self.colors['text_primary'], 
                                  bg=self.colors['bg_medium'],
                                  selectcolor=self.colors['bg_light'],
                                  activebackground=self.colors['bg_medium'])
        tts_check.pack(anchor=tk.W, pady=8)
        
        # Громкость
        volume_frame = tk.Frame(tts_frame, bg=self.colors['bg_medium'])
        volume_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(volume_frame, text="Громкость:", 
                font=('Arial', 10),
                fg=self.colors['text_primary'], 
                bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        self.volume_scale = tk.Scale(volume_frame, from_=0.0, to=1.0, resolution=0.1,
                                   orient=tk.HORIZONTAL, command=self.change_volume,
                                   bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                                   troughcolor=self.colors['bg_light'],
                                   length=300,  # УМЕНЬШЕНА ДЛИНА
                                   font=('Arial', 9))
        self.volume_scale.set(self.current_volume)
        self.volume_scale.pack(fill=tk.X, pady=8)
        
        # Скорость речи
        rate_frame = tk.Frame(tts_frame, bg=self.colors['bg_medium'])
        rate_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(rate_frame, text="Скорость речи:", 
                font=('Arial', 10),
                fg=self.colors['text_primary'], 
                bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        self.rate_scale = tk.Scale(rate_frame, from_=100, to=300, resolution=10,
                                 orient=tk.HORIZONTAL, command=self.change_rate,
                                 bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                                 troughcolor=self.colors['bg_light'],
                                 length=300,  # УМЕНЬШЕНА ДЛИНА
                                 font=('Arial', 9))
        self.rate_scale.set(self.current_rate)
        self.rate_scale.pack(fill=tk.X, pady=8)
        
        # Настройки активации
        activation_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=15, pady=15)
        activation_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(activation_frame, text="🎯 Настройки активации", 
                font=('Arial', 14, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        self.activation_var = tk.BooleanVar(value=self.need_activation)
        activation_check = tk.Checkbutton(activation_frame, 
                                        text="Требовать активацию по имени (Декстер ...)", 
                                        variable=self.activation_var,
                                        command=self.toggle_activation,
                                        font=('Arial', 10),
                                        fg=self.colors['text_primary'], 
                                        bg=self.colors['bg_medium'],
                                        selectcolor=self.colors['bg_light'],
                                        activebackground=self.colors['bg_medium'])
        activation_check.pack(anchor=tk.W, pady=8)
        
        # Управление логами
        log_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=15, pady=15)
        log_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(log_frame, text="📋 Управление логами", 
                font=('Arial', 14, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        log_buttons_frame = tk.Frame(log_frame, bg=self.colors['bg_medium'])
        log_buttons_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(log_buttons_frame, text="🧹 Очистить логи", 
                 command=self.clear_logs,
                 bg=self.colors['warning'], fg='white',
                 font=('Arial', 10), padx=15, pady=6,
                 activebackground=self.colors['accent_hover']).pack(side=tk.LEFT, padx=5)
        
        tk.Button(log_buttons_frame, text="📤 Экспорт логов", 
                 command=self.export_logs,
                 bg=self.colors['success'], fg='white',
                 font=('Arial', 10), padx=15, pady=6,
                 activebackground=self.colors['accent_hover']).pack(side=tk.LEFT, padx=5)
        
        # Сохранение настроек
        save_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=15, pady=20)
        save_frame.pack(fill=tk.X, pady=15)
        
        tk.Button(save_frame, text="💾 Сохранить настройки", 
                 command=lambda: self.save_settings(settings_window),
                 bg=self.colors['accent'], fg='white',
                 font=('Arial', 12, 'bold'), padx=20, pady=10,
                 activebackground=self.colors['accent_hover']).pack(pady=10)
        
        tk.Button(save_frame, text="Закрыть", 
                 command=settings_window.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                 font=('Arial', 10), padx=20, pady=6,
                 activebackground=self.colors['button_hover']).pack()
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # Остальные методы остаются без изменений...
    def calibrate_microphone(self):
        """Калибровка микрофона"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
            self.log_message("Микрофон откалиброван", "Система")
            messagebox.showinfo("Успех", "Микрофон успешно откалиброван!")
        except Exception as e:
            self.log_message(f"Ошибка калибровки микрофона: {e}", "Ошибка")
            messagebox.showerror("Ошибка", f"Не удалось откалибровать микрофон: {e}")
    
    def toggle_tts(self):
        """Включение/выключение озвучки"""
        self.tts_enabled = self.tts_var.get()
        self.config['Settings']['tts_enabled'] = str(self.tts_enabled)
        status = "включена" if self.tts_enabled else "выключена"
        self.log_message(f"Озвучка {status}", "Система")
    
    def toggle_activation(self):
        """Включение/выключение активации по имени"""
        self.need_activation = self.activation_var.get()
        self.config['Settings']['activation_required'] = str(self.need_activation)
        status = "включена" if self.need_activation else "выключена"
        self.log_message(f"Активация по имени {status}", "Система")
    
    def change_volume(self, value):
        """Изменение громкости"""
        self.current_volume = float(value)
        self.tts_engine.setProperty('volume', self.current_volume)
        self.config['Settings']['volume'] = str(self.current_volume)
    
    def change_rate(self, value):
        """Изменение скорости речи"""
        self.current_rate = int(value)
        self.tts_engine.setProperty('rate', self.current_rate)
        self.config['Settings']['rate'] = str(self.current_rate)
    
    def clear_logs(self):
        """Очистка логов"""
        if self.log_text:
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete(1.0, tk.END)
            self.log_text.config(state=tk.DISABLED)
            self.log_message("Логи очищены", "Система")
    
    def export_logs(self):
        """Экспорт логов в файл"""
        try:
            filename = f"dexter_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                if self.log_text:
                    logs = self.log_text.get(1.0, tk.END)
                    f.write(logs)
            self.log_message(f"Логи экспортированы в {filename}", "Система")
            messagebox.showinfo("Успех", f"Логи экспортированы в файл: {filename}")
        except Exception as e:
            self.log_message(f"Ошибка экспорта логов: {e}", "Ошибка")
            messagebox.showerror("Ошибка", f"Не удалось экспортировать логи: {e}")
    
    def save_settings(self, window):
        """Сохранение настроек"""
        try:
            self.save_config()
            self.log_message("Настройки сохранены", "Система")
            messagebox.showinfo("Успех", "Настройки успешно сохранены!")
            window.destroy()
        except Exception as e:
            self.log_message(f"Ошибка сохранения настроек: {e}", "Ошибка")
            messagebox.showerror("Ошибка", f"Не удалось сохранить настройки: {e}")

    def show_games_list(self):
        """Показать список игр с прокруткой"""
        games_window = tk.Toplevel(self.root)
        games_window.title("🎮 Доступные игры")
        games_window.geometry("500x600")
        games_window.configure(bg=self.colors['bg_dark'])
        
        # Заголовок
        title_frame = tk.Frame(games_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(title_frame, text="🎮 Доступные игры", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()
        
        # Контейнер с прокруткой
        container = tk.Frame(games_window, bg=self.colors['bg_dark'])
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Canvas и Scrollbar
        canvas = tk.Canvas(container, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_dark'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Список игр
        games_list = [
            ("Counter-Strike 2", "кс, cs, контр страйк, counter strike, кс2, cs2"),
            ("Rust", "раст, rust"),
            ("Dota 2", "доту, dota, dota 2"),
            ("Garry's Mod", "гаррис, gmod, garrys mod"),
            ("Apex Legends", "апекс, apex, apex legends"),
            ("PUBG", "пабг, pubg"),
            ("Roblox", "роблокс, roblox"),
            ("Slime Rancher", "слайм ранчер, slime rancher"),
            ("Terraria", "терария, terraria"),
            ("Undertale", "андертейл, undertale"),
            ("Far Cry 4", "фар край 4, far cry 4"),
            ("Frostpunk", "фростпанк, frostpunk"),
            ("Buckshot Roulette", "бакшот рулет, buckshot roulette"),
            ("Payday 2", "пайдей 2, payday 2"),
            ("Raft", "рафт, raft"),
            ("Mindustry", "миндастри, mindustry"),
            ("Minecraft", "майнкрафт, minecraft"),
            ("Skyrim", "скайрим, skyrim"),
            ("Fallout 4", "фоллаут, fallout, fallout 4"),
            ("Witcher 3", "витчер, witcher, witcher 3"),
            ("GTA 5", "гта, gta, гта 5, gta 5, grand theft auto"),
            ("Deep Rock Galactic", "дип сик, deep rock galactic, дип рок, deep rock"),
            # НОВЫЕ ИГРЫ
            ("Among Us", "амонг ас, among us"),
            ("Assassin's Creed", "ассасин крид, assassin creed"),
            ("Beholder", "бехолдер, beholder"),
            ("Black Mesa", "блэк меса, black mesa"),
            ("Borderlands 2", "бордерлендс, borderlands"),
            ("Bridge Constructor Portal", "бридж конструктор, bridge constructor, констрактор портал"),
            ("Counter-Strike: Source", "контр страйк сорс, counter strike source"),
            ("The Crew 2", "крю, the crew"),
            ("DayZ", "дейз, dayz"),
            ("Devil May Cry 5", "девил мэй кри, devil may cry"),
            ("DOOM Eternal", "дум, doom"),
            ("Dying Light", "дайинг лайт, dying light"),
            ("Euro Truck Simulator 2", "евро трак, euro truck"),
            ("Far Cry 3", "фар край 3, far cry 3"),
            ("The Forest", "форест, the forest"),
            ("Forza Horizon 4", "форза, forza"),
            ("HELLDIVERS", "хеллдайверс, helldivers"),
            ("Hotline Miami", "хотлайн майами, hotline miami"),
            ("Hotline Miami 2", "хотлайн майами 2, hotline miami 2")
        ]
        
        for i, (game, commands) in enumerate(games_list):
            game_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], 
                                 relief='flat', bd=1, padx=10, pady=8)
            game_frame.pack(fill=tk.X, pady=3)
            
            tk.Label(game_frame, text=game, 
                    font=('Arial', 11, 'bold'),
                    fg=self.colors['text_primary'], 
                    bg=self.colors['bg_medium']).pack(anchor=tk.W)
            
            tk.Label(game_frame, text=f"Команды: {commands}", 
                    font=('Arial', 9),
                    fg=self.colors['text_secondary'], 
                    bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Кнопка закрытия
        close_btn = tk.Button(games_window, text="Закрыть", 
                             command=games_window.destroy,
                             bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                             font=('Arial', 10), padx=20, pady=5,
                             activebackground=self.colors['button_hover'])
        close_btn.pack(pady=10)
    
    def show_commands_list(self):
        """Показать список всех команд с прокруткой"""
        commands_window = tk.Toplevel(self.root)
        commands_window.title("📋 Все команды")
        commands_window.geometry("600x700")
        commands_window.configure(bg=self.colors['bg_dark'])
        
        # Заголовок
        title_frame = tk.Frame(commands_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(title_frame, text="📋 Все команды", 
                font=('Arial', 16, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()
        
        # Контейнер с прокруткой
        container = tk.Frame(commands_window, bg=self.colors['bg_dark'])
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Canvas и Scrollbar
        canvas = tk.Canvas(container, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_dark'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Список команд по категориям
        categories = {
            "🌐 Браузер и приложения": [
                ("Браузер", "браузер, интернет, открой браузер"),
                ("YouTube", "ютуб, youtube, включи ютуб"),
                ("Поиск", "найди, поиск, найди в интернете"),
                ("Discord", "дискорд, discord, открой дискорд"),
                ("Telegram", "телеграм, telegram, тг, включи телеграм"),
                ("Spotify", "спотифай, spotify, включи спотифай"),
                ("Steam", "стим, steam, открой стим"),
                ("OBS Studio", "обс, obs, обс студио, obs studio"),
                ("Unity", "юнити, unity")
            ],
            "🎮 Игры": [
                ("Counter-Strike 2", "кс, cs, контр страйк, counter strike, включи кс, кс2, cs2"),
                ("Rust", "раст, rust, включи раст"),
                ("Dota 2", "доту, dota, dota 2, включи доту"),
                ("Garry's Mod", "гаррис, gmod, garrys mod, включи гаррис"),
                ("Apex Legends", "апекс, apex, apex legends, включи апекс"),
                ("PUBG", "пабг, pubg, включи пабг"),
                ("Roblox", "роблокс, roblox, включи роблокс"),
                ("GTA 5", "гта, gta, гта 5, gta 5, включи гта"),
                ("Deep Rock Galactic", "дип сик, deep rock galactic, дип рок, включи дип сик"),
                ("Among Us", "амонг ас, among us, включи амонг ас"),
                ("Assassin's Creed", "ассасин крид, assassin creed, включи ассасин крид"),
                ("DOOM Eternal", "дум, doom, включи дум"),
                ("The Forest", "форест, the forest, включи форест"),
                ("Forza Horizon 4", "форза, forza, включи форзу")
            ],
            "❌ Закрытие программ": [
                ("Закрыть браузер", "закрой браузер, заверши браузер, выключи браузер, закрой хром, закрой edge"),
                ("Закрыть Steam", "закрой стим, заверши стим, выключи стим"),
                ("Закрыть Discord", "закрой дискорд, заверши дискорд, выключи дискорд"),
                ("Закрыть Telegram", "закрой телеграм, заверши телеграм, выключи телеграм"),
                ("Закрыть Spotify", "закрой спотифай, заверши спотифай, выключи спотифай"),
                ("Закрыть OBS", "закрой обс, заверши обс, выключи обс"),
                ("Закрыть Unity", "закрой юнити, заверши юнити, выключи юнити"),
                ("Закрыть CS", "закрой кс, заверши кс, выключи кс, закрой кс2"),
                ("Закрыть все игры", "закрой все игры, заверши все игры, выключи все игры")
            ],
            "⬇️ Управление окнами": [
                ("Свернуть все окна", "сверни все, сверни всё, сверни все окна, минимизируй все, спрячь все окна, сверни окна"),
                ("Свернуть браузер", "сверни браузер, минимизируй браузер, спрячь браузер")
            ],
            "📅 Система": [
                ("Время", "время, который час, сколько времени"),
                ("Дата", "дата, какое число, какое сегодня число"),
                ("Музыка", "музыка, включи музыку, включи музыку в ютубе"),
                ("Выключение", "выход, выключись, пока, заверши работу"),
                ("Активация", "декстер здарова, декстер привет, декстер слушай"),
                ("Деактивация", "декстер хватит, декстер стоп, декстер молчи")
            ]
        }
        
        for category, commands in categories.items():
            # Категория
            cat_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_dark'])
            cat_frame.pack(fill=tk.X, pady=(15, 5))
            
            tk.Label(cat_frame, text=category, 
                    font=('Arial', 13, 'bold'),
                    fg=self.colors['accent'], bg=self.colors['bg_dark']).pack(anchor=tk.W)
            
            # Команды категории
            for command_name, triggers in commands:
                cmd_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], 
                                    relief='flat', bd=1, padx=10, pady=6)
                cmd_frame.pack(fill=tk.X, pady=2)
                
                tk.Label(cmd_frame, text=command_name, 
                        font=('Arial', 10, 'bold'),
                        fg=self.colors['text_primary'], 
                        bg=self.colors['bg_medium']).pack(anchor=tk.W)
                
                tk.Label(cmd_frame, text=f"🗣️ {triggers}", 
                        font=('Arial', 8),
                        fg=self.colors['text_secondary'], 
                        bg=self.colors['bg_medium']).pack(anchor=tk.W)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Кнопка закрытия
        close_btn = tk.Button(commands_window, text="Закрыть", 
                             command=commands_window.destroy,
                             bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                             font=('Arial', 10), padx=20, pady=5,
                             activebackground=self.colors['button_hover'])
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
        input("Нажмите Enter для выхода...")
        sys.exit(1)

if __name__ == "__main__":
    main()