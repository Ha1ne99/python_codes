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
        # Обновление Text через after, чтобы GUI не блокировался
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
        self.root.title("Code Editor")
        self.root.geometry("1200x850")
        self.root.configure(bg="#1e1e1e")

        self.current_file = None
        self.stop_flag = threading.Event()
        self.input_queue = queue.Queue()
        self.waiting_for_input = False

        # ────────────── ТУЛБАР ──────────────
        self.toolbar = tk.Frame(self.root, bg="#2d2d2d", height=40)
        self.toolbar.pack(fill="x")
        self.make_toolbar()

        # ────────────── РЕДАКТОР ──────────────
        self.text_frame = tk.Frame(self.root, bg="#1e1e1e")
        self.text_frame.pack(fill="both", expand=True)

        self.text_area = tk.Text(
            self.text_frame,
            wrap="none",
            bg="#1e1e1e",
            fg="white",
            insertbackground="white",
            undo=True,
            font=("Consolas", 14)
        )
        self.text_area.pack(side="left", fill="both", expand=True)

        # Скроллбары
        y_scroll = ttk.Scrollbar(self.text_frame, orient="vertical", command=self.text_area.yview)
        x_scroll = ttk.Scrollbar(self.text_frame, orient="horizontal", command=self.text_area.xview)
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")
        self.text_area.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        # Подсветка + авто-отступ
        self.text_area.bind("<KeyRelease>", self.highlight_syntax)
        self.text_area.bind("<Return>", self.auto_indent)

        # ────────────── КОНСОЛЬ ──────────────
        console_frame = tk.Frame(self.root, bg="#1e1e1e")
        console_frame.pack(fill="x", padx=10, pady=(10, 0))
        
        tk.Label(console_frame, text="Консоль:", fg="#ccc", bg="#1e1e1e", font=("Consolas", 12)).pack(anchor="w")

        self.console = tk.Text(
            console_frame,
            height=12,
            bg="#111",
            fg="#00ff00",
            font=("Consolas", 12),
            state="disabled",
            wrap="word"
        )
        self.console.pack(fill="x", pady=(5, 0))

        # Фрейм для ввода консоли
        input_frame = tk.Frame(self.root, bg="#1e1e1e")
        input_frame.pack(fill="x", padx=10, pady=(5, 10))
        
        tk.Label(input_frame, text="Ввод:", fg="#ccc", bg="#1e1e1e", font=("Consolas", 12)).pack(side="left")
        
        self.console_input = tk.Entry(
            input_frame, 
            bg="#222", 
            fg="white", 
            insertbackground="white", 
            font=("Consolas", 12),
            width=50
        )
        self.console_input.pack(side="left", fill="x", expand=True, padx=(5, 0))
        self.console_input.bind("<Return>", self.on_enter_console)
        
        # Кнопка отправки ввода
        self.send_btn = tk.Button(
            input_frame,
            text="Отправить",
            command=self.send_input,
            bg="#3a3a3a",
            fg="white",
            activebackground="#505050",
            relief="flat",
            font=("Consolas", 10)
        )
        self.send_btn.pack(side="right", padx=(5, 0))

        self.thread = None
        
        # Устанавливаем фокус на поле ввода консоли
        self.console_input.focus_set()

    # ────────────── ТУЛБАР ──────────────
    def make_toolbar(self):
        self.add_btn("📄", self.new_file)
        self.add_btn("📂", self.open_file)
        self.add_btn("💾", self.save_file)
        self.add_btn("▶", self.run_code)
        self.add_btn("⏹", self.stop_code)

    def add_btn(self, text, cmd):
        btn = tk.Button(
            self.toolbar, text=text, command=cmd, width=3, height=1,
            bg="#3a3a3a", fg="white", activebackground="#505050",
            relief="flat", font=("Segoe UI", 12)
        )
        btn.pack(side="left", padx=2, pady=4)
        return btn

    # ────────────── ФАЙЛЫ ──────────────
    def new_file(self):
        self.text_area.delete("1.0", "end")
        self.current_file = None

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("Python Files", "*.py")])
        if not path:
            return
        with open(path, "r", encoding="utf-8") as f:
            code = f.read()
        self.text_area.delete("1.0", "end")
        self.text_area.insert("1.0", code)
        self.current_file = path
        self.highlight_syntax()

    def save_file(self):
        if not self.current_file:
            path = filedialog.asksaveasfilename(defaultextension=".py")
            if not path:
                return
            self.current_file = path
        with open(self.current_file, "w", encoding="utf-8") as f:
            f.write(self.text_area.get("1.0", "end-1c"))
        messagebox.showinfo("Сохранено", "Файл сохранён.")

    # ────────────── ЗАПУСК КОДА ──────────────
    def run_code(self):
        if self.thread and self.thread.is_alive():
            messagebox.showwarning("Выполнение", "Код уже выполняется!")
            return
            
        # Очистка консоли перед запуском
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")
        
        code = self.text_area.get("1.0", "end-1c")
        self.stop_flag.clear()
        self.input_queue = queue.Queue()
        self.waiting_for_input = False
        self.thread = threading.Thread(target=self.execute_code, args=(code,))
        self.thread.daemon = True
        self.thread.start()
        
        # Устанавливаем фокус на поле ввода консоли
        self.console_input.focus_set()

    def stop_code(self):
        if self.thread and self.thread.is_alive():
            self.stop_flag.set()
            self.input_queue.put("")
            print("\n[Программа остановлена пользователем]")

    def execute_code(self, code):
        # Сохраняем оригинальные потоки
        original_stdout = sys.stdout
        original_stderr = sys.stderr
        original_input = builtins.input
        
        try:
            # Перенаправляем потоки
            sys.stdout = ConsoleOutput(self.console)
            sys.stderr = ConsoleOutput(self.console)
            
            # Переопределяем builtins.input
            def custom_input(prompt=""):
                if prompt:
                    sys.stdout.write(prompt)
                    sys.stdout.flush()
                
                self.waiting_for_input = True
                
                if self.stop_flag.is_set():
                    raise EOFError("Input interrupted")
                
                # Ждем ввод из очереди
                result = self.input_queue.get()
                
                self.waiting_for_input = False
                
                if self.stop_flag.is_set():
                    raise EOFError("Input interrupted")
                return result
            
            builtins.input = custom_input
            
            # Выполняем код
            exec(code, {})
            
        except EOFError:
            print("\n[Ввод прерван]")
        except Exception as e:
            print(f"\n{type(e).__name__}: {e}")
        finally:
            # Восстанавливаем оригинальные потоки
            sys.stdout = original_stdout
            sys.stderr = original_stderr
            builtins.input = original_input
            self.waiting_for_input = False

    def send_input(self):
        """Отправка ввода из консоли"""
        text = self.console_input.get()
        if text.strip():  # Отправляем только непустой текст
            self.on_enter_console(None)

    def on_enter_console(self, event):
        text = self.console_input.get().strip()
        if not text:
            return
            
        self.console_input.delete(0, "end")
        
        # Показываем ввод в консоли только если ожидается ввод
        if self.waiting_for_input:
            self.console.configure(state="normal")
            self.console.insert("end", text + "\n")
            self.console.see("end")
            self.console.configure(state="disabled")
        
        # Отправляем ввод в выполняемый код
        self.input_queue.put(text)

    # ────────────── АВТО-ОТСТУП ──────────────
    def auto_indent(self, event):
        line = self.text_area.get("insert linestart", "insert lineend")
        indent = re.match(r"^\s+", line)
        base = indent.group(0) if indent else ""
        if re.search(r"(if|else|elif|for|while|def|class).*:\s*$", line.strip()):
            self.text_area.insert("insert", "\n" + base + "    ")
        else:
            self.text_area.insert("insert", "\n" + base)
        return "break"

    # ────────────── ПОДСВЕТКА ──────────────
    def highlight_syntax(self, event=None):
        code = self.text_area.get("1.0", "end-1c")
        for tag in self.text_area.tag_names():
            self.text_area.tag_delete(tag)
        self.apply_regex(r"\"[^\"]*\"|'[^']*'", "#00ff00")  # строки
        self.apply_regex(r"#[^\n]*", "#57a64a")             # комментарии
        self.apply_regex(r"\bprint\b", "yellow")
        self.apply_regex(r"\binput\b", "yellow")
        self.apply_regex(r"\bif\b", "orange")
        self.apply_regex(r"\belse\b", "orange")
        kws = [kw for kw in keyword.kwlist if kw not in ("if", "else")]
        self.apply_regex(r"\b(" + "|".join(kws) + r")\b", "cyan")
        self.apply_regex(
            r"\b(?!print\b)(?!input\b)(?!if\b)(?!else\b)(?!"
            + "|".join(keyword.kwlist)
            + r"\b)[a-zA-Z_][a-zA-Z0-9_]*\b",
            "#a020f0"
        )

    def apply_regex(self, pattern, color):
        text = self.text_area.get("1.0", "end-1c")
        for m in re.finditer(pattern, text):
            start = f"1.0 + {m.start()} chars"
            end = f"1.0 + {m.end()} chars"
            tag = f"tag_{m.start()}"
            self.text_area.tag_add(tag, start, end)
            self.text_area.tag_config(tag, foreground=color)

# ────────────── RUN ──────────────
root = tk.Tk()
app = CodeEditor(root)
root.mainloop()