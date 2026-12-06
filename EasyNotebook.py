import tkinter as tk
from tkinter import filedialog, colorchooser, font, messagebox
from PIL import Image, ImageTk

# ----------------- Основное окно -----------------
root = tk.Tk()
root.title("Easy Notepad")
root.geometry("1000x700")
root.configure(bg="#2b2b2b")

# ----------------- Панель инструментов -----------------
toolbar = tk.Frame(root, bg="#3c3f41", padx=5, pady=5)
toolbar.pack(fill="x")

# ----------------- Функции для кнопок -----------------
def new_file():
    if messagebox.askyesno("Новый файл", "Сохранить текущий файл перед созданием нового?"):
        save_file()
    text_area.delete(1.0, tk.END)

def open_file():
    file_path = filedialog.askopenfilename(filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")])
    if file_path:
        with open(file_path, "r", encoding="utf-8") as file:
            text_area.delete(1.0, tk.END)
            text_area.insert(tk.END, file.read())

def save_file():
    file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")])
    if file_path:
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(text_area.get(1.0, tk.END))

# ----------------- Кнопки с иконками -----------------
def create_icon_button(parent, img_path, command):
    img = Image.open(img_path).resize((24,24))
    photo = ImageTk.PhotoImage(img)
    btn = tk.Button(parent, image=photo, command=command, bg="#5a5a5a", relief="flat")
    btn.image = photo
    btn.pack(side="left", padx=2)
    return btn

btn_new = create_icon_button(toolbar, "icons/new.png", new_file)
btn_open = create_icon_button(toolbar, "icons/open.png", open_file)
btn_save = create_icon_button(toolbar, "icons/save.png", save_file)

# ----------------- Выбор шрифта и размера -----------------
fonts = [
    "Arial", "Courier", "Times New Roman", "Helvetica", "Verdana", "Comic Sans MS",
    "Impact", "Georgia", "Calibri", "Tahoma", "Lucida Console", "Trebuchet MS",
    "Palatino", "Garamond", "Bookman", "Candara", "Consolas", "Futura",
    "Franklin Gothic Medium", "Segoe UI", "Monaco", "Optima", "Didot"
]
font_var = tk.StringVar(value="Arial")
font_menu = tk.OptionMenu(toolbar, font_var, *fonts)
font_menu.config(width=20, bg="#5a5a5a", fg="white", highlightthickness=0)
font_menu["menu"].config(bg="#4a4a4a", fg="white")
font_menu.pack(side="left", padx=5)

size_var = tk.IntVar(value=12)
size_menu = tk.OptionMenu(toolbar, size_var, *[8, 10, 12, 14, 16, 18, 20, 22, 24, 28, 32, 36, 48])
size_menu.config(width=5, bg="#5a5a5a", fg="white", highlightthickness=0)
size_menu["menu"].config(bg="#4a4a4a", fg="white")
size_menu.pack(side="left", padx=5)

# ----------------- Цвет текста -----------------
def change_color():
    color = colorchooser.askcolor()[1]
    if color:
        apply_style(fg=color)

btn_color = create_icon_button(toolbar, "icons/color.png", change_color)

# ----------------- Стиль текста -----------------
bold_active = False
italic_active = False
underline_active = False

def toggle_bold():
    global bold_active
    bold_active = not bold_active
    update_button_state(btn_bold, bold_active)
    apply_current_styles()

def toggle_italic():
    global italic_active
    italic_active = not italic_active
    update_button_state(btn_italic, italic_active)
    apply_current_styles()

def toggle_underline():
    global underline_active
    underline_active = not underline_active
    update_button_state(btn_underline, underline_active)
    apply_current_styles()

def update_button_state(button, active):
    if active:
        button.config(bg="#6a9cff")
    else:
        button.config(bg="#5a5a5a")

def apply_current_styles():
    weight = "bold" if bold_active else "normal"
    slant = "italic" if italic_active else "roman"
    underline = 1 if underline_active else 0
    apply_style(weight=weight, slant=slant, underline=underline)

btn_bold = create_icon_button(toolbar, "icons/bold.png", toggle_bold)
btn_italic = create_icon_button(toolbar, "icons/italic.png", toggle_italic)
btn_underline = create_icon_button(toolbar, "icons/underline.png", toggle_underline)

# ----------------- Выравнивание текста -----------------
def align_left(): apply_alignment("left")
def align_center(): apply_alignment("center")
def align_right(): apply_alignment("right")

btn_left = create_icon_button(toolbar, "icons/align_left.png", align_left)
btn_center = create_icon_button(toolbar, "icons/align_center.png", align_center)
btn_right = create_icon_button(toolbar, "icons/align_right.png", align_right)

# ----------------- Вставка изображений -----------------
def insert_image():
    file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.gif")])
    if file_path:
        img = Image.open(file_path)
        img.thumbnail((300, 300))
        photo = ImageTk.PhotoImage(img)
        text_area.image_create("insert", image=photo)
        text_area.image = photo  # сохраняем ссылку

btn_image = create_icon_button(toolbar, "icons/image.png", insert_image)

# ----------------- Текстовое поле -----------------
text_area = tk.Text(root, wrap="word", undo=True, font=("Arial", 12), bg="#1e1e1e", fg="white", insertbackground="white")
text_area.pack(fill="both", expand=True, padx=5, pady=5)

# ----------------- Функция применения стиля -----------------
def apply_style(family=None, size=None, weight=None, slant=None, underline=None, fg=None):
    try:
        start = text_area.index("sel.first")
        end = text_area.index("sel.last")
    except tk.TclError:
        start = f"{text_area.index('insert').split('.')[0]}.0"
        end = f"{int(text_area.index('insert').split('.')[0])+1}.0"

    current_font = font.Font(text_area, text_area.cget("font"))
    current_family = family if family else current_font.actual()["family"]
    current_size = size if size else current_font.actual()["size"]
    current_weight = weight if weight else current_font.actual()["weight"]
    current_slant = slant if slant else current_font.actual()["slant"]
    current_underline = underline if underline is not None else current_font.actual()["underline"]

    new_font = font.Font(family=current_family, size=current_size, weight=current_weight, slant=current_slant, underline=current_underline)
    
    tag_name = f"tag_{start.replace('.', '_')}_{end.replace('.', '_')}"
    text_area.tag_add(tag_name, start, end)
    text_area.tag_config(tag_name, font=new_font)
    if fg:
        text_area.tag_config(tag_name, foreground=fg)

# ----------------- Выравнивание текста -----------------
def apply_alignment(alignment):
    try:
        start = text_area.index("sel.first")
        end = text_area.index("sel.last")
    except tk.TclError:
        start = f"{text_area.index('insert').split('.')[0]}.0"
        end = f"{int(text_area.index('insert').split('.')[0])+1}.0"
    tag_name = f"align_{start.replace('.', '_')}_{end.replace('.', '_')}"
    text_area.tag_add(tag_name, start, end)
    text_area.tag_config(tag_name, justify=alignment)

# ----------------- Обновление шрифта и размера -----------------
def update_font(*args): apply_current_styles(); apply_style(family=font_var.get())
def update_size(*args): apply_current_styles(); apply_style(size=size_var.get())

font_var.trace("w", update_font)
size_var.trace("w", update_size)

# ----------------- Запуск редактора -----------------
root.mainloop()
