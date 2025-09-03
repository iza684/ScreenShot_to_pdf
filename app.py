import tkinter as tk
import pyautogui
import keyboard
import threading
from PIL import Image
import time
from tkinter import filedialog
import os

screenshots = []
running = False


selected_area = None

def take_screenshots():
    global running
    count = 0
    while running:
        if keyboard.is_pressed("ctrl+alt+s"):
            name = f"s_{count}.png"
            img = pyautogui.screenshot()
            img.save(name)
            screenshots.append(name)
            print(f"{name} saved")
            count += 1
            time.sleep(1)  

def select_area():
    sel_win = tk.Toplevel(root)
    sel_win.attributes("-fullscreen", True)
    sel_win.attributes("-alpha", 0.3)  
    sel_win.config(cursor="cross")

    start_x = start_y = 0
    rect_id = None

    def on_button_press(event):
        nonlocal start_x, start_y, rect_id
        start_x, start_y = event.x, event.y
        if rect_id:
            sel_canvas.delete(rect_id)
        rect_id = None

    def on_move(event):
        nonlocal rect_id
        curX, curY = event.x, event.y
        if rect_id:
            sel_canvas.delete(rect_id)
        rect_id = sel_canvas.create_rectangle(start_x, start_y, curX, curY, outline='red', width=2)

    def on_button_release(event):
        global selected_area
        end_x, end_y = event.x, event.y
        sel_win.destroy()
        left = min(start_x, end_x)
        top = min(start_y, end_y)
        width = abs(end_x - start_x)
        height = abs(end_y - start_y)
        if width > 0 and height > 0:
            selected_area = (left, top, width, height)
            take_custom_screenshot(selected_area)
        else:
            print("Invalid area selected")

    sel_canvas = tk.Canvas(sel_win, cursor="cross")
    sel_canvas.pack(fill=tk.BOTH, expand=True)

    sel_canvas.bind("<ButtonPress-1>", on_button_press)
    sel_canvas.bind("<B1-Motion>", on_move)
    sel_canvas.bind("<ButtonRelease-1>", on_button_release)

def take_custom_screenshot(region):
    img = pyautogui.screenshot(region=region)
    file_name = f"custom_screenshot_{int(time.time())}.png"
    img.save(file_name)
    screenshots.append(file_name)
    print(f"Custom screenshot saved as {file_name}")

def on_prtsc_press():
   
    root.after(0, select_area)

def listen_prtsc():
    while True:
        if keyboard.is_pressed("print screen"):
            on_prtsc_press()
            time.sleep(1) 

def start_tool():
    global running
    running = True
    threading.Thread(target=take_screenshots, daemon=True).start()
    message_label.config(text="Tool Started! Press Ctrl+Alt+S for fullscreen screenshot, Press PRT SCR for area selection.")

def stop_tool():
    global running
    running = False
    if screenshots:
        save_path = filedialog.asksaveasfilename(
            title="Save PDF",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )

        if save_path:
            imgs = [Image.open(p).convert("RGB") for p in screenshots]
            imgs[0].save(save_path, save_all=True, append_images=imgs[1:])
            message_label.config(text=f"PDF Created: {save_path}")

            for file in screenshots:
                try:
                    os.remove(file)
                except Exception as e:
                    print(f"Error deleting file {file}: {e}")

            screenshots.clear()

        else:
            message_label.config(text="Save cancelled!")
    else:
        message_label.config(text="No screenshots taken!")

root = tk.Tk()
root.title("Screenshot to PDF Tool")
root.geometry("550x500")

start_btn = tk.Button(root, text="Start", command=start_tool, width=15)
start_btn.pack(pady=10)

stop_btn = tk.Button(root, text="Stop", command=stop_tool, width=15)
stop_btn.pack(pady=10)

message_label = tk.Label(root, text="", fg="green")
message_label.pack(pady=20)


threading.Thread(target=listen_prtsc, daemon=True).start()

root.mainloop()
