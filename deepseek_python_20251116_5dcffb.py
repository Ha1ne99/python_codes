import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import keyword
import re
import threading
import queue
import sys
import builtins

class ConsoleOutput:
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, s):
        def append():
            self.text_widget.configure(state="normal")
            self.text_widget.insert("end", s)
            self.text_widget.see("end")
            self.text_widget.configure(state="disabled")
        self.text_widget.after(0, append)

    def flush(self):
        pass

class CodeEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Editor - Dark Theme")
        self.root.geometry("1400x900")
        
        # Черная тема
        self.set_dark_theme()
        
        self.current_file = None
        self.stop_flag = threading.Event()
        self.input_queue = queue.Queue()
        self.waiting_for_input = False
        self.font_size = 14
        self.font_family = "Consolas"
        
        # Цвета для подсветки синтаксиса (темная тема)
        self.syntax_colors = {
            "keywords": "#569cd6",      # Синий
            "strings": "#ce9178",       # Оранжевый
            "comments": "#6a9955",      # Зеленый
            "functions": "#dcdcaa",     # Бежевый
            "numbers": "#b5cea8",       # Светло-зеленый
            "builtins": "#4ec9b0",      # Бирюзовый
            "classes": "#4ec9b0",       # Бирюзовый
            "operators": "#d4d4d4",     # Светло-серый
            "variables": "#9cdcfe",     # Голубой
            "definitions": "#c586c0",   # Фиолетовый
            "constants": "#569cd6",     # Синий
            "self_cls": "#9cdcfe"       # Голубой
        }

        # Создаем основные элементы интерфейса
        self.create_widgets()
        self.create_menu()
        self.setup_bindings()
        self.update_line_numbers()
        self.console_input.focus_set()

    def set_dark_theme(self):
        """Устанавливает темную тему для всех элементов"""
        self.root.configure(bg="#1e1e1e")
        
        # Стиль для ttk элементов
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Настройка стилей для темной темы
        self.style.configure(".", background="#2d2d2d", foreground="white", fieldbackground="#3c3c3c")
        self.style.configure("TFrame", background="#1e1e1e")
        self.style.configure("TLabel", background="#1e1e1e", foreground="white")
        self.style.configure("TButton", background="#3c3c3c", foreground="white")
        self.style.configure("TEntry", fieldbackground="#3c3c3c", foreground="white", insertcolor="white")
        self.style.configure("TScrollbar", background="#404040", troughcolor="#2d2d2d", bordercolor="#2d2d2d")
        self.style.configure("Treeview", background="#252526", foreground="white", fieldbackground="#252526")
        self.style.map("Treeview", background=[('selected', '#007acc')])
        
        # Стиль для скроллбаров
        self.style.configure("Vertical.TScrollbar", 
                           background="#404040", 
                           troughcolor="#2d2d2d",
                           arrowcolor="white",
                           bordercolor="#2d2d2d")
        self.style.configure("Horizontal.TScrollbar", 
                           background="#404040", 
                           troughcolor="#2d2d2d",
                           arrowcolor="white",
                           bordercolor="#2d2d2d")

    def create_widgets(self):
        # ────────────── ТУЛБАР ──────────────
        self.toolbar = tk.Frame(self.root, bg="#2d2d2d", height=45)
        self.toolbar.pack(fill="x", padx=0, pady=0)
        self.create_toolbar()

        # ────────────── ОСНОВНОЙ КОНТЕЙНЕР ──────────────
        main_container = tk.PanedWindow(self.root, orient="horizontal", bg="#1e1e1e", sashrelief="raised", 
                                       sashwidth=4, sashpad=2, handlesize=8, bd=0, relief="flat")
        main_container.pack(fill="both", expand=True, padx=5, pady=5)

        # ────────────── ЛЕВАЯ ПАНЕЛЬ (РЕДАКТОР) ──────────────
        self.editor_frame = tk.Frame(main_container, bg="#1e1e1e")
        main_container.add(self.editor_frame)

        # Нумерация строк
        self.line_numbers = tk.Text(
            self.editor_frame,
            width=5,
            padx=8,
            takefocus=0,
            border=0,
            background="#252526",
            foreground="#858585",
            state="disabled",
            font=(self.font_family, self.font_size),
            relief="flat",
            highlightthickness=0
        )
        self.line_numbers.pack(side="left", fill="y")

        # Текстовая область
        self.text_frame = tk.Frame(self.editor_frame, bg="#1e1e1e")
        self.text_frame.pack(side="left", fill="both", expand=True)

        self.text_area = tk.Text(
            self.text_frame,
            wrap="none",
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="#ffffff",
            undo=True,
            font=(self.font_family, self.font_size),
            selectbackground="#264f78",
            inactiveselectbackground="#264f78",
            relief="flat",
            padx=10,
            pady=10,
            border=0,
            highlightthickness=0
        )
        self.text_area.pack(side="left", fill="both", expand=True)

        # Скроллбары - ТЕМНЫЕ
        self.y_scroll = ttk.Scrollbar(self.text_frame, orient="vertical", command=self.sync_scroll, style="Vertical.TScrollbar")
        self.x_scroll = ttk.Scrollbar(self.text_frame, orient="horizontal", command=self.text_area.xview, style="Horizontal.TScrollbar")
        self.y_scroll.pack(side="right", fill="y")
        self.x_scroll.pack(side="bottom", fill="x")
        self.text_area.configure(yscrollcommand=self.on_text_scroll, xscrollcommand=self.x_scroll.set)

        # ────────────── ПРАВАЯ ПАНЕЛЬ (ФАЙЛЫ/КОНСОЛЬ) ──────────────
        self.right_panel = tk.PanedWindow(main_container, orient="vertical", bg="#1e1e1e", 
                                         sashrelief="raised", sashwidth=4, sashpad=2, bd=0, relief="flat")
        main_container.add(self.right_panel)

        # Панель файлов
        self.file_frame = tk.Frame(self.right_panel, bg="#1e1e1e")
        self.right_panel.add(self.file_frame, height=200)

        file_header = tk.Frame(self.file_frame, bg="#2d2d2d", height=25)
        file_header.pack(fill="x")
        file_header.pack_propagate(False)
        
        tk.Label(file_header, text="📁 ФАЙЛЫ ПРОЕКТА", fg="#cccccc", bg="#2d2d2d", 
                font=("Consolas", 9, "bold")).pack(side="left", padx=8, pady=4)
        
        # Дерево файлов с темным скроллбаром
        tree_frame = tk.Frame(self.file_frame, bg="#1e1e1e")
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.file_tree = ttk.Treeview(tree_frame, show="tree", height=8)
        self.file_tree.pack(side="left", fill="both", expand=True)
        
        # Скроллбар для дерева файлов
        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.file_tree.yview, style="Vertical.TScrollbar")
        tree_scroll.pack(side="right", fill="y")
        self.file_tree.configure(yscrollcommand=tree_scroll.set)

        # Заполняем дерево файлов примерами
        self.file_tree.insert("", "end", text="main.py", values=("main.py",))
        self.file_tree.insert("", "end", text="utils.py", values=("utils.py",))
        self.file_tree.insert("", "end", text="config.py", values=("config.py",))

        # Консоль
        self.console_frame = tk.Frame(self.right_panel, bg="#1e1e1e")
        self.right_panel.add(self.console_frame)

        console_header = tk.Frame(self.console_frame, bg="#2d2d2d", height=25)
        console_header.pack(fill="x")
        console_header.pack_propagate(False)
        
        tk.Label(console_header, text="🖥️ КОНСОЛЬ", fg="#cccccc", bg="#2d2d2d", 
                font=("Consolas", 9, "bold")).pack(side="left", padx=8, pady=4)
        
        self.clear_console_btn = tk.Button(
            console_header, text="🗑", command=self.clear_console,
            bg="#3a3a3a", fg="white", relief="flat", font=("Segoe UI", 8),
            activebackground="#505050", border=0, highlightthickness=0
        )
        self.clear_console_btn.pack(side="right", padx=4, pady=2)

        self.console = tk.Text(
            self.console_frame,
            height=10,
            bg="#0d0d0d",
            fg="#00ff00",
            font=("Consolas", 11),
            state="disabled",
            wrap="word",
            relief="flat",
            padx=10,
            pady=10,
            highlightthickness=0,
            insertbackground="#00ff00"
        )
        self.console.pack(fill="both", expand=True, padx=5, pady=(0, 5))

        # Ввод консоли
        input_frame = tk.Frame(self.console_frame, bg="#1e1e1e")
        input_frame.pack(fill="x", padx=5, pady=(0, 5))
        
        tk.Label(input_frame, text="➤", fg="#00ff00", bg="#1e1e1e", 
                font=("Consolas", 12)).pack(side="left", padx=(5, 0))
        
        self.console_input = tk.Entry(
            input_frame, 
            bg="#2d2d2d", 
            fg="#ffffff", 
            insertbackground="#ffffff", 
            font=("Consolas", 11),
            relief="flat",
            border=0,
            highlightthickness=1,
            highlightcolor="#007acc",
            highlightbackground="#404040"
        )
        self.console_input.pack(side="left", fill="x", expand=True, padx=5)
        self.console_input.bind("<Return>", self.on_enter_console)
        
        self.send_btn = tk.Button(
            input_frame,
            text="▶",
            command=self.send_input,
            bg="#007acc",
            fg="white",
            relief="flat",
            font=("Segoe UI", 10),
            width=3,
            activebackground="#005a9e",
            border=0,
            highlightthickness=0
        )
        self.send_btn.pack(side="right", padx=(5, 0))

        # ────────────── СТРОКА СТАТУСА ──────────────
        self.status_bar = tk.Frame(self.root, bg="#007acc", height=22)
        self.status_bar.pack(fill="x", side="bottom")
        
        self.status_label = tk.Label(
            self.status_bar,
            text="Готов | Строка 1, Колонка 1 | Python 3.x | UTF-8", 
            anchor="w",
            bg="#007acc",
            fg="white",
            font=("Consolas", 9)
        )
        self.status_label.pack(fill="x", padx=10)

    def create_menu(self):
        # Создаем темное меню
        menubar = tk.Menu(self.root, bg="#2d2d2d", fg="white", relief="flat", bd=0)
        
        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0, bg="#2d2d2d", fg="white", 
                          activebackground="#3c3c3c", activeforeground="white",
                          bd=0, relief="flat")
        file_menu.add_command(label="Новый", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Открыть", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Сохранить", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Сохранить как", command=self.save_as_file, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)

        # Меню Правка
        edit_menu = tk.Menu(menubar, tearoff=0, bg="#2d2d2d", fg="white",
                          activebackground="#3c3c3c", activeforeground="white",
                          bd=0, relief="flat")
        edit_menu.add_command(label="Отменить", command=self.undo_text, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Повторить", command=self.redo_text, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Вырезать", command=self.cut_text, accelerator="Ctrl+X")
        edit_menu.add_command(label="Копировать", command=self.copy_text, accelerator="Ctrl+C")
        edit_menu.add_command(label="Вставить", command=self.paste_text, accelerator="Ctrl+V")
        edit_menu.add_separator()
        edit_menu.add_command(label="Выделить все", command=self.select_all, accelerator="Ctrl+A")
        edit_menu.add_command(label="Найти", command=self.find_text, accelerator="Ctrl+F")
        edit_menu.add_command(label="Заменить", command=self.replace_text, accelerator="Ctrl+H")
        menubar.add_cascade(label="Правка", menu=edit_menu)

        # Меню Вид
        view_menu = tk.Menu(menubar, tearoff=0, bg="#2d2d2d", fg="white",
                          activebackground="#3c3c3c", activeforeground="white",
                          bd=0, relief="flat")
        
        font_menu = tk.Menu(view_menu, tearoff=0, bg="#2d2d2d", fg="white",
                          activebackground="#3c3c3c", activeforeground="white")
        font_menu.add_command(label="Увеличить шрифт", command=self.increase_font, accelerator="Ctrl++")
        font_menu.add_command(label="Уменьшить шрифт", command=self.decrease_font, accelerator="Ctrl+-")
        font_menu.add_command(label="Сбросить шрифт", command=self.reset_font)
        view_menu.add_cascade(label="Шрифт", menu=font_menu)
        
        view_menu.add_separator()
        view_menu.add_command(label="Полный экран", command=self.toggle_fullscreen, accelerator="F11")
        menubar.add_cascade(label="Вид", menu=view_menu)

        # Меню Выполнение
        run_menu = tk.Menu(menubar, tearoff=0, bg="#2d2d2d", fg="white",
                          activebackground="#3c3c3c", activeforeground="white",
                          bd=0, relief="flat")
        run_menu.add_command(label="Запуск", command=self.run_code, accelerator="F5")
        run_menu.add_command(label="Остановка", command=self.stop_code, accelerator="Ctrl+F2")
        menubar.add_cascade(label="Выполнение", menu=run_menu)

        self.root.config(menu=menubar)

    def create_toolbar(self):
        buttons = [
            ("📄", "Новый файл (Ctrl+N)", self.new_file),
            ("📂", "Открыть (Ctrl+O)", self.open_file),
            ("💾", "Сохранить (Ctrl+S)", self.save_file),
            ("", "", None),
            ("▶", "Запуск (F5)", self.run_code),
            ("⏹", "Остановка", self.stop_code),
            ("", "", None),
            ("🔍", "Найти (Ctrl+F)", self.find_text),
        ]
        
        for text, tooltip, cmd in buttons:
            if text == "":
                sep = tk.Frame(self.toolbar, bg="#404040", width=1, height=20)
                sep.pack(side='left', fill='y', padx=3, pady=2)
            else:
                btn = tk.Button(
                    self.toolbar, text=text, command=cmd,
                    bg="#3a3a3a", fg="white", activebackground="#007acc",
                    relief="flat", font=("Segoe UI", 11),
                    width=4, height=1, border=0, highlightthickness=0
                )
                btn.pack(side="left", padx=1, pady=2)

    def setup_bindings(self):
        self.text_area.bind("<KeyRelease>", self.on_key_release)
        self.text_area.bind("<Return>", self.auto_indent)
        self.text_area.bind("<Tab>", self.auto_tab)
        self.text_area.bind("<Control-z>", lambda e: self.undo_text())
        self.text_area.bind("<Control-y>", lambda e: self.redo_text())
        self.text_area.bind("<Control-a>", self.select_all)
        self.text_area.bind("<Control-f>", self.find_text)
        self.text_area.bind("<Control-plus>", self.increase_font)
        self.text_area.bind("<Control-minus>", self.decrease_font)
        self.text_area.bind("<F5>", lambda e: self.run_code())
        self.text_area.bind("<F11>", self.toggle_fullscreen)

    def sync_scroll(self, *args):
        self.text_area.yview(*args)
        self.line_numbers.yview(*args)

    def on_text_scroll(self, *args):
        self.line_numbers.yview_moveto(args[0])
        self.y_scroll.set(*args)

    def update_line_numbers(self, event=None):
        lines = self.text_area.get('1.0', 'end-1c').split('\n')
        line_numbers_text = '\n'.join(str(i) for i in range(1, len(lines) + 1))
        self.line_numbers.configure(state='normal')
        self.line_numbers.delete('1.0', 'end')
        self.line_numbers.insert('1.0', line_numbers_text)
        self.line_numbers.configure(state='disabled')
        
        # Обновление статус бара
        cursor_position = self.text_area.index(tk.INSERT)
        self.status_label.config(text=f"Готов | {cursor_position} | Python 3.x | UTF-8")

    def on_key_release(self, event=None):
        self.update_line_numbers()
        self.highlight_syntax()

    # ────────────── МЕТОДЫ ДЛЯ МЕНЮ ПРАВКА ──────────────
    def undo_text(self):
        try:
            self.text_area.edit_undo()
        except tk.TclError:
            pass

    def redo_text(self):
        try:
            self.text_area.edit_redo()
        except tk.TclError:
            pass

    def cut_text(self):
        self.text_area.event_generate("<<Cut>>")

    def copy_text(self):
        self.text_area.event_generate("<<Copy>>")

    def paste_text(self):
        self.text_area.event_generate("<<Paste>>")

    def select_all(self, event=None):
        self.text_area.tag_add('sel', '1.0', 'end')
        return "break"

    # ────────────── ФУНКЦИИ ФАЙЛОВ ──────────────
    def new_file(self):
        self.text_area.delete("1.0", "end")
        self.current_file = None
        self.update_line_numbers()

    def open_file(self):
        # Настраиваем диалог открытия файла под темную тему
        path = filedialog.askopenfilename(
            filetypes=[("Python Files", "*.py"), ("All Files", "*.*")],
            title="Открыть файл"
        )
        if not path:
            return
        with open(path, "r", encoding="utf-8") as f:
            code = f.read()
        self.text_area.delete("1.0", "end")
        self.text_area.insert("1.0", code)
        self.current_file = path
        self.update_line_numbers()
        self.highlight_syntax()

    def save_file(self):
        if not self.current_file:
            self.save_as_file()
        else:
            with open(self.current_file, "w", encoding="utf-8") as f:
                f.write(self.text_area.get("1.0", "end-1c"))
            messagebox.showinfo("Сохранено", "Файл сохранён.")

    def save_as_file(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".py", 
            filetypes=[("Python Files", "*.py")],
            title="Сохранить как"
        )
        if not path:
            return
        self.current_file = path
        self.save_file()

    def find_text(self, event=None):
        find_window = tk.Toplevel(self.root)
        find_window.title("Найти")
        find_window.geometry("300x120")
        find_window.configure(bg="#2d2d2d")
        find_window.transient(self.root)
        
        tk.Label(find_window, text="Найти:", bg="#2d2d2d", fg="white").pack(pady=5)
        find_entry = tk.Entry(find_window, width=30, bg="#3c3c3c", fg="white", 
                            insertbackground="white", relief="flat", bd=1)
        find_entry.pack(pady=5)
        find_entry.focus_set()
        
        def find():
            text = find_entry.get()
            if text:
                self.text_area.tag_remove('found', '1.0', tk.END)
                start = '1.0'
                while True:
                    start = self.text_area.search(text, start, stopindex=tk.END)
                    if not start:
                        break
                    end = f"{start}+{len(text)}c"
                    self.text_area.tag_add('found', start, end)
                    start = end
                self.text_area.tag_config('found', background='#515151', foreground='white')
        
        tk.Button(find_window, text="Найти", command=find, bg="#007acc", fg="white",
                 relief="flat", border=0).pack(pady=5)

    def replace_text(self, event=None):
        replace_window = tk.Toplevel(self.root)
        replace_window.title("Заменить")
        replace_window.geometry("300x150")
        replace_window.configure(bg="#2d2d2d")
        replace_window.transient(self.root)
        
        tk.Label(replace_window, text="Найти:", bg="#2d2d2d", fg="white").pack(pady=2)
        find_entry = tk.Entry(replace_window, width=30, bg="#3c3c3c", fg="white", 
                            insertbackground="white", relief="flat", bd=1)
        find_entry.pack(pady=2)
        
        tk.Label(replace_window, text="Заменить на:", bg="#2d2d2d", fg="white").pack(pady=2)
        replace_entry = tk.Entry(replace_window, width=30, bg="#3c3c3c", fg="white", 
                               insertbackground="white", relief="flat", bd=1)
        replace_entry.pack(pady=2)
        
        def replace_all():
            find_text = find_entry.get()
            replace_text = replace_entry.get()
            if find_text:
                content = self.text_area.get('1.0', tk.END)
                new_content = content.replace(find_text, replace_text)
                self.text_area.delete('1.0', tk.END)
                self.text_area.insert('1.0', new_content)
        
        tk.Button(replace_window, text="Заменить все", command=replace_all, bg="#007acc", fg="white",
                 relief="flat", border=0).pack(pady=5)

    def increase_font(self, event=None):
        self.font_size += 1
        self.text_area.configure(font=(self.font_family, self.font_size))
        self.line_numbers.configure(font=(self.font_family, self.font_size))
        return "break"

    def decrease_font(self, event=None):
        if self.font_size > 8:
            self.font_size -= 1
            self.text_area.configure(font=(self.font_family, self.font_size))
            self.line_numbers.configure(font=(self.font_family, self.font_size))
        return "break"

    def reset_font(self):
        self.font_size = 14
        self.text_area.configure(font=(self.font_family, self.font_size))
        self.line_numbers.configure(font=(self.font_family, self.font_size))

    def toggle_fullscreen(self, event=None):
        self.root.attributes("-fullscreen", not self.root.attributes("-fullscreen"))
        return "break"

    # ────────────── ВЫПОЛНЕНИЕ КОДА ──────────────
    def run_code(self):
        if hasattr(self, 'thread') and self.thread and self.thread.is_alive():
            messagebox.showwarning("Выполнение", "Код уже выполняется!")
            return
            
        self.clear_console()
        code = self.text_area.get("1.0", "end-1c")
        self.stop_flag.clear()
        self.input_queue = queue.Queue()
        self.waiting_for_input = False
        self.thread = threading.Thread(target=self.execute_code, args=(code,))
        self.thread.daemon = True
        self.thread.start()
        self.console_input.focus_set()

    def stop_code(self):
        if hasattr(self, 'thread') and self.thread and self.thread.is_alive():
            self.stop_flag.set()
            self.input_queue.put("")
            print("\n[Программа остановлена пользователем]")

    def execute_code(self, code):
        original_stdout = sys.stdout
        original_stderr = sys.stderr
        original_input = builtins.input
        
        try:
            sys.stdout = ConsoleOutput(self.console)
            sys.stderr = ConsoleOutput(self.console)
            
            def custom_input(prompt=""):
                if prompt:
                    sys.stdout.write(prompt)
                    sys.stdout.flush()
                
                self.waiting_for_input = True
                
                if self.stop_flag.is_set():
                    raise EOFError("Input interrupted")
                
                result = self.input_queue.get()
                self.waiting_for_input = False
                
                if self.stop_flag.is_set():
                    raise EOFError("Input interrupted")
                return result
            
            builtins.input = custom_input
            exec(code, {})
            
        except EOFError:
            print("\n[Ввод прерван]")
        except Exception as e:
            print(f"\n{type(e).__name__}: {e}")
        finally:
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            builtins.input = original_input
            self.waiting_for_input = False

    def clear_console(self):
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")

    def send_input(self):
        text = self.console_input.get()
        if text.strip():
            self.on_enter_console(None)

    def on_enter_console(self, event):
        text = self.console_input.get().strip()
        if not text:
            return
            
        self.console_input.delete(0, "end")
        
        if self.waiting_for_input:
            self.console.configure(state="normal")
            self.console.insert("end", text + "\n")
            self.console.see("end")
            self.console.configure(state="disabled")
        
        self.input_queue.put(text)

    # ────────────── АВТО-ФОРМАТИРОВАНИЕ ──────────────
    def auto_indent(self, event):
        line = self.text_area.get("insert linestart", "insert lineend")
        indent = re.match(r"^\s+", line)
        base = indent.group(0) if indent else ""
        
        # Авто-отступ для различных конструкций
        if re.search(r"(if|else|elif|for|while|def|class|with).*:\s*$", line.strip()):
            self.text_area.insert("insert", "\n" + base + "    ")
        else:
            self.text_area.insert("insert", "\n" + base)
        
        self.update_line_numbers()
        return "break"

    def auto_tab(self, event):
        # Умная табуляция - вставка 4 пробелов
        self.text_area.insert("insert", "    ")
        return "break"

    # ────────────── ПОДСВЕТКА СИНТАКСИСА ──────────────
    def highlight_syntax(self, event=None):
        code = self.text_area.get("1.0", "end-1c")
        
        # Очистка предыдущих тегов
        for tag in self.text_area.tag_names():
            if tag.startswith("tag_"):
                self.text_area.tag_delete(tag)

        # Применение подсветки для разных элементов
        patterns = [
            (r"\"\"\".*?\"\"\"|\'\'\'.*?\'\'\'", self.syntax_colors["strings"]),  # Многострочные строки
            (r"\"[^\"]*\"|'[^']*'", self.syntax_colors["strings"]),  # Строки
            (r"#[^\n]*", self.syntax_colors["comments"]),  # Комментарии
            (r"\b(print|input|len|str|int|float|list|dict|set|tuple|range|type|dir|format)\b", self.syntax_colors["builtins"]),
            (r"\b(if|else|elif|for|while|break|continue|return|yield|pass|raise|try|except|finally|with|assert|del)\b", self.syntax_colors["keywords"]),
            (r"\b(def|class|lambda|import|from|as|global|nonlocal)\b", self.syntax_colors["definitions"]),
            (r"\b(True|False|None)\b", self.syntax_colors["constants"]),
            (r"\b(self|cls)\b", self.syntax_colors["self_cls"]),
            (r"\b([0-9]+(\.[0-9]*)?|\.[0-9]+)\b", self.syntax_colors["numbers"]),
            (r"(\+|\-|\*|\/\/|\/|\%|\*\*|\=|\=\=|\!\=|\<|\>|\<\=|\>\=|\&|\||\^|\~|\<\<|\>\>|and|or|not|in|is)\b", self.syntax_colors["operators"]),
            (r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(", self.syntax_colors["functions"]),
        ]
        
        for pattern, color in patterns:
            self.apply_regex(pattern, color)

    def apply_regex(self, pattern, color):
        text = self.text_area.get("1.0", "end-1c")
        
        for match in re.finditer(pattern, text, re.MULTILINE | re.DOTALL):
            start = match.start()
            end = match.end()
            
            start_pos = f"1.0 + {start} chars"
            end_pos = f"1.0 + {end} chars"
            
            tag = f"tag_{start}_{end}"
            self.text_area.tag_add(tag, start_pos, end_pos)
            self.text_area.tag_config(tag, foreground=color)

# ────────────── ЗАПУСК ──────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = CodeEditor(root)
    root.mainloop()