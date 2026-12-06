Ё        return self.launch_steam_game("The Crew 2", 646910)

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
        """Активация помощника - ДОБАВЛЕН ЗВУК"""
        self.is_active = True
        self.log_message("Система активирована", "Система")
        # Звук активации
        self.speak("Декстер активирован! Слушаю ваши команды")
        self.update_gui_status()

    def deactivate(self):
        """Деактивация помощника - ДОБАВЛЕН ЗВУК"""
        self.is_active = False
        self.log_message("Система деактивирована", "Система")
        # Звук деактивации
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
        self.speak("Декстер завершает работу! До свидания!")
        self.stop_listening()
        self.save_config()
        if self.root:
            self.root.quit()
        else:
            sys.exit(0)

    # Остальные методы (show_settings, show_games_list, show_commands_list) остаются без изменений
    def show_settings(self):
        """Окно настроек"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("⚙️ Настройки Декстера")
        settings_window.geometry("700x800")
        settings_window.configure(bg=self.colors['bg_dark'])
        settings_window.resizable(True, True)

        # Заголовок
        title_frame = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        title_frame.pack(fill=tk.X, pady=20)

        tk.Label(title_frame, text="⚙️ Настройки Декстера",
                font=('Arial', 20, 'bold'),
                fg=self.colors['accent'], bg=self.colors['bg_dark']).pack()

        # Основной контейнер с прокруткой
        main_container = tk.Frame(settings_window, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=25, pady=10)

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
        mic_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=20, pady=20)
        mic_frame.pack(fill=tk.X, pady=15)

        tk.Label(mic_frame, text="🎤 Настройки микрофона",
                font=('Arial', 16, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_medium']).pack(anchor=tk.W)

        tk.Button(mic_frame, text="Калибровать микрофон",
                 command=self.calibrate_microphone,
                 bg=self.colors['accent'], fg='white',
                 font=('Arial', 12), padx=20, pady=8,
                 activebackground=self.colors['accent_hover']).pack(anchor=tk.W, pady=10)

        # Настройки озвучки
        tts_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=20, pady=20)
        tts_frame.pack(fill=tk.X, pady=15)

        tk.Label(tts_frame, text="🔊 Настройки озвучки",
                font=('Arial', 16, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_medium']).pack(anchor=tk.W)

        self.tts_var = tk.BooleanVar(value=self.tts_enabled)
        tts_check = tk.Checkbutton(tts_frame, text="Включить озвучку",
                                  variable=self.tts_var,
                                  command=self.toggle_tts,
                                  font=('Arial', 12),
                                  fg=self.colors['text_primary'],
                                  bg=self.colors['bg_medium'],
                                  selectcolor=self.colors['bg_light'],
                                  activebackground=self.colors['bg_medium'])
        tts_check.pack(anchor=tk.W, pady=10)

        # Громкость
        volume_frame = tk.Frame(tts_frame, bg=self.colors['bg_medium'])
        volume_frame.pack(fill=tk.X, pady=15)

        tk.Label(volume_frame, text="Громкость:",
                font=('Arial', 12),
                fg=self.colors['text_primary'],
                bg=self.colors['bg_medium']).pack(anchor=tk.W)

        self.volume_scale = tk.Scale(volume_frame, from_=0.0, to=1.0, resolution=0.1,
                                   orient=tk.HORIZONTAL, command=self.change_volume,
                                   bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                                   troughcolor=self.colors['bg_light'],
                                   length=400,
                                   font=('Arial', 10))
        self.volume_scale.set(self.current_volume)
        self.volume_scale.pack(fill=tk.X, pady=10)

        # Скорость речи
        rate_frame = tk.Frame(tts_frame, bg=self.colors['bg_medium'])
        rate_frame.pack(fill=tk.X, pady=15)

        tk.Label(rate_frame, text="Скорость речи:",
                font=('Arial', 12),
                fg=self.colors['text_primary'],
                bg=self.colors['bg_medium']).pack(anchor=tk.W)

        self.rate_scale = tk.Scale(rate_frame, from_=100, to=300, resolution=10,
                                 orient=tk.HORIZONTAL, command=self.change_rate,
                                 bg=self.colors['bg_medium'], fg=self.colors['text_primary'],
                                 troughcolor=self.colors['bg_light'],
                                 length=400,
                                 font=('Arial', 10))
        self.rate_scale.set(self.current_rate)
        self.rate_scale.pack(fill=tk.X, pady=10)

        # Настройки активации
        activation_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=20, pady=20)
        activation_frame.pack(fill=tk.X, pady=15)

        tk.Label(activation_frame, text="🎯 Настройки активации",
                font=('Arial', 16, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_medium']).pack(anchor=tk.W)

        self.activation_var = tk.BooleanVar(value=self.need_activation)
        activation_check = tk.Checkbutton(activation_frame,
                                        text="Требовать активацию по имени (Декстер ...)",
                                        variable=self.activation_var,
                                        command=self.toggle_activation,
                                        font=('Arial', 12),
                                        fg=self.colors['text_primary'],
                                        bg=self.colors['bg_medium'],
                                        selectcolor=self.colors['bg_light'],
                                        activebackground=self.colors['bg_medium'])
        activation_check.pack(anchor=tk.W, pady=10)

        # Управление логами
        log_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=20, pady=20)
        log_frame.pack(fill=tk.X, pady=15)

        tk.Label(log_frame, text="📋 Управление логами",
                font=('Arial', 16, 'bold'),
                fg=self.colors['text_primary'], bg=self.colors['bg_medium']).pack(anchor=tk.W)

        log_buttons_frame = tk.Frame(log_frame, bg=self.colors['bg_medium'])
        log_buttons_frame.pack(fill=tk.X, pady=15)

        tk.Button(log_buttons_frame, text="🧹 Очистить логи",
                 command=self.clear_logs,
                 bg=self.colors['warning'], fg='white',
                 font=('Arial', 12), padx=20, pady=8,
                 activebackground=self.colors['accent_hover']).pack(side=tk.LEFT, padx=10)

        tk.Button(log_buttons_frame, text="📤 Экспорт логов",
                 command=self.export_logs,
                 bg=self.colors['success'], fg='white',
                 font=('Arial', 12), padx=20, pady=8,
                 activebackground=self.colors['accent_hover']).pack(side=tk.LEFT, padx=10)

        # Сохранение настроек
        save_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_medium'], padx=20, pady=25)
        save_frame.pack(fill=tk.X, pady=20)

        tk.Button(save_frame, text="💾 Сохранить настройки",
                 command=lambda: self.save_settings(settings_window),
                 bg=self.colors['accent'], fg='white',
                 font=('Arial', 14, 'bold'), padx=30, pady=12,
                 activebackground=self.colors['accent_hover']).pack(pady=15)

        tk.Button(save_frame, text="Закрыть",
                 command=settings_window.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['text_primary'],
                 font=('Arial', 12), padx=25, pady=8,
                 activebackground=self.colors['button_hover']).pack()

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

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