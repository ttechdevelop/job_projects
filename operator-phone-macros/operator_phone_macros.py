import pyperclip
import webbrowser
import keyboard
import json
import tkinter as tk
from tkinter import messagebox
from pystray import Icon, MenuItem, Menu
from PIL import Image, ImageDraw
import threading
import sys
import os
import re  

# файл для сохранения настроек
CONFIG_FILE = "config.json"

# переменная для хранения идентификатора горячей клавиши
current_hotkey = None
tray_icon = None  # глобальная переменная для иконки трея

# ф-ция для удаления нежелательных символов из текста, если это телефонный номер
def clean_text(text):
    if re.match(r"[^a-zA-Zа-яА-Я]+", text):  # если текст содержит только цифры и спецсимволы
        cleaned_text = re.sub(r"[^\d]", "", text)  # оставляем только цифры
        return cleaned_text
    return text  # если это не номер телефона, возвращаем без изменений

# ф-ция для открытия ссылки с номером телефона
def open_phone_link():
    clipboard_text = pyperclip.paste()
    cleaned_text = clean_text(clipboard_text)  # очищаем текст, если это номер телефона
    if cleaned_text != clipboard_text:  # если были изменения, открываем ссылку
        url = f"https://delivery.ucs.ru/call-center/customer/{cleaned_text}"
        webbrowser.open(url)
    else:  # если текст не был изменён (не номер телефона), ничего не делаем
        print(f"Не телефонный номер: {clipboard_text}")

# ф-ция для сохранения горячей клавиши
def save_hotkey(hotkey):
    config = {"hotkey": hotkey}
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f)

# ф-ция для загрузки горячей клавиши
def load_hotkey():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            config = json.load(f)
            return config.get("hotkey", "ctrl+shift+c")
    return "ctrl+shift+c"

# ф-ция для установки горячей клавиши
def set_hotkey(hotkey):
    global current_hotkey
    if current_hotkey:
        keyboard.remove_hotkey(current_hotkey)
    current_hotkey = keyboard.add_hotkey(hotkey, open_phone_link)

# ф-ция создание иконки для трея
def create_tray_icon():
    image = Image.new('RGB', (64, 64), color=(255, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 63, 63), outline=(0, 0, 0))

    # меню для выхода из приложения
    menu = Menu(MenuItem("Выход", on_exit))
    icon = Icon("phone_macro", image, menu=menu)
    return icon

# завершение приложения через системный трей
def on_exit(icon, item):
    icon.stop()  # останавливаем иконку
    os._exit(0)  # завершаем программу
    

# основная ф-ция для запуска GUI
def show_gui():
    global hotkey_entry

    def on_save():
        hotkey = hotkey_entry.get()
        save_hotkey(hotkey)
        set_hotkey(hotkey)
        messagebox.showinfo("Сохранено", f"Горячая клавиша установлена: {hotkey}")
        root.withdraw()

    root = tk.Tk()
    root.title("Настройка горячей клавиши")
    root.geometry("300x150")

    # создаем интерфейс
    tk.Label(root, text="Нажмите горячую клавишу:").pack(pady=10)
    hotkey_entry = tk.Entry(root, justify="center")
    hotkey_entry.pack(pady=5)
    hotkey_entry.insert(0, load_hotkey())

    # кнопка для сохранения
    save_button = tk.Button(root, text="Сохранить", command=on_save)
    save_button.pack(pady=10)

    # переопределяем поведение при закрытии окна
    root.protocol("WM_DELETE_WINDOW", lambda: root.withdraw())

    # запускаем иконку трея в отдельном потоке
    global tray_icon
    tray_icon = create_tray_icon()
    threading.Thread(target=tray_icon.run).start()

    root.mainloop()

# запуск программы
if __name__ == "__main__":
    hotkey = load_hotkey()
    set_hotkey(hotkey)
    show_gui()