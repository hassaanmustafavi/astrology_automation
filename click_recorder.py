import tkinter as tk
from tkinter import messagebox
from pynput import mouse, keyboard
import csv
import os
from datetime import datetime
import time
import threading
import queue

# ==============================
# Global state
# ==============================

CSV_FILENAME = "global_clicks.csv"

click_queue = queue.Queue()
stop_flag = False          # set to True when 'q' pressed twice
q_press_count = 0          # how many times 'q' has been pressed

mouse_listener = None
keyboard_listener = None

root = None                # Tk root, created in main thread

# new flags
suspend_clicks = False     # ignore mouse clicks while dialog is open
dialog_open = False        # True while a dialog is visible


# ==============================
# CSV helper
# ==============================

def save_to_csv(timestamp, x, y, description):
    file_exists = os.path.exists(CSV_FILENAME)

    with open(CSV_FILENAME, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "x", "y", "description"])
        writer.writerow([timestamp, x, y, description])


# ==============================
# Pynput callbacks (run in background threads)
# ==============================

def on_click(x, y, button, pressed):
    """Mouse callback: push click events into queue."""
    global stop_flag, suspend_clicks

    if stop_flag:
        # returning False stops the mouse listener
        return False

    # if dialog is open, ignore this click
    if suspend_clicks:
        return

    if pressed:
        click_queue.put((x, y))


def on_press(key):
    """Keyboard callback: count 'q' presses."""
    global q_press_count, stop_flag, mouse_listener

    try:
        if key.char == "q":
            q_press_count += 1
            print(f"'q' pressed {q_press_count} time(s)")

            if q_press_count >= 2:
                print("Detected 'q' pressed twice. Stopping recording...")
                stop_flag = True

                if mouse_listener is not None:
                    mouse_listener.stop()

                # returning False stops the keyboard listener
                return False

    except AttributeError:
        # Non-character keys (Ctrl, Alt, etc.) do not have .char
        pass


def start_listeners():
    """Wait 5 seconds, then start global listeners."""
    global mouse_listener, keyboard_listener

    print("Waiting 5 seconds before listening...")
    time.sleep(5)
    print("Listening for clicks. Press 'q' twice to stop.")

    mouse_listener = mouse.Listener(on_click=on_click)
    keyboard_listener = keyboard.Listener(on_press=on_press)

    mouse_listener.start()
    keyboard_listener.start()


# ==============================
# Tkinter dialog for each click
# ==============================

def show_click_dialog(x, y):
    """
    Create a small panel after a click.
    - Waited 1 second already.
    - Focus is on the text field.
    - Pressing Enter submits and closes.
    """
    global suspend_clicks, dialog_open

    dialog_open = True
    suspend_clicks = True   # ignore further global clicks while this is open

    root.deiconify()
    root.lift()

    dialog = tk.Toplevel(root)
    dialog.title("Click description")
    dialog.transient(root)
    dialog.grab_set()       # modal dialog

    # bring to front
    dialog.attributes("-topmost", True)
    dialog.update_idletasks()
    dialog.attributes("-topmost", False)

    label = tk.Label(
        dialog,
        text=f"Global click at (x={x}, y={y}).\n\nEnter a short description:"
    )
    label.pack(padx=10, pady=(10, 5))

    entry = tk.Entry(dialog, width=40)
    entry.pack(padx=10, pady=(0, 10))
    entry.focus_set()       # focus on the text field

    def submit(event=None):
        global suspend_clicks, dialog_open

        description = entry.get()
        timestamp = datetime.now().isoformat(timespec="seconds")

        save_to_csv(timestamp, x, y, description)

        dialog.destroy()
        root.withdraw()     # hide main window again

        dialog_open = False
        suspend_clicks = False

    ok_button = tk.Button(dialog, text="OK", command=submit)
    ok_button.pack(pady=(0, 10))

    # pressing Enter submits and closes
    entry.bind("<Return>", submit)


# ==============================
# Tkinter side (main thread only)
# ==============================

def process_click_queue():
    """
    Periodically called in the Tk event loop.
    Processes click events from the queue and opens dialogs.
    """
    global root, stop_flag, dialog_open

    # If user pressed 'q' twice and no more clicks waiting → exit
    if stop_flag and click_queue.empty() and not dialog_open:
        messagebox.showinfo(
            "Done",
            f"Recording stopped.\nData saved in '{CSV_FILENAME}'."
        )
        root.quit()
        return

    # Only start a new dialog if none is open
    if not dialog_open:
        try:
            # Take one click from the queue
            x, y = click_queue.get_nowait()

            # Wait 1 second before showing the panel
            root.after(1000, lambda x_=x, y_=y: show_click_dialog(x_, y_))

        except queue.Empty:
            pass

    # Schedule the next check
    root.after(100, process_click_queue)


def main():
    global root

    # Create root in main thread, but keep it hidden
    root = tk.Tk()
    root.withdraw()

    listener_thread = threading.Thread(target=start_listeners, daemon=True)
    listener_thread.start()

    root.after(100, process_click_queue)
    root.mainloop()


if __name__ == "__main__":
    main()
