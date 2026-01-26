import cv2
import pyautogui
import pyperclip
import time
import re
import subprocess
import pygetwindow as gw
from typing import Dict
import os
import numpy as np
import string
import unicodedata

FAILED_LOG_PATH = r"C:\Failed Entries.txt"

def process_language_data(df, app_path: str, country_coordinates: tuple, state_coordinates: tuple, coord_dropdown_click: tuple):
    """Main entry point for processing language data using shared workflow."""
    launch_app(app_path)

    required_fields = ["Birth District", "Birth State", "Birth Country", "Preferred Language", "Chart Style"]

    for _, entry in df.iterrows():
        entry_data = {
            "Full Name": entry["Full Name"],
            "Gender": entry["Gender"],
            "Date of Birth": entry["Date of Birth"],
            "Time of Birth": entry["Time of Birth"],
            "Place of Birth": entry["Place of Birth"],
            "Birth District": entry["Birth District"],
            "Birth State": entry["Birth State"],
            "Birth Country": entry["Birth Country"],
            "Preferred Language": entry["Preferred Language"],
            "Chart Style": entry["Chart Style"]
        }

        if any(is_missing(entry_data[k]) for k in required_fields):
            print(f"Skipping row due to missing required fields: {entry_data.get('Full Name','(unknown)')}")
            continue

        fill_data(entry_data, country_coordinates, state_coordinates, coord_dropdown_click)
        if wait_for_image_and_press_enter("lang_scripts/imgs/popup3.png",timeout=10):
            print("Skipping this entry")
            log_failed_entry(entry_data, "city/birth district not found")
            #pyautogui.hotkey('enter')
            time.sleep(2)
            pyautogui.press('tab', presses=8, interval=0.15)
            time.sleep(2)
            pyautogui.hotkey('enter')
            continue
        select_chart_style(entry_data["Chart Style"],entry["Preferred Language"])
        print_function(entry_data, app_path)
        # Continue only if all popups succeeded
        pyautogui.hotkey('ctrl', 'e')
        print("Pressed Ctrl + E.")
        time.sleep(1)
        pyautogui.press('right')
        print("Pressed Right Arrow.")
        pyautogui.press('enter')
        print("Pressed Enter after Right Arrow.")
        time.sleep(1)

    pyautogui.hotkey('ctrl', 'e')

def select_chart_style(chart_style: str, pl: str):
    """
    Select chart style based on value.
    Expected values:
    - "South Indian"
    - "North Indian"
    """

    # Click chart style menu
    pyautogui.click(358, 36)
    time.sleep(0.5)

    # Open submenu
    pyautogui.click(420, 57)
    time.sleep(0.5)

    presses = 8 if pl in ("English", "Hindi") else 7

    # Navigate to chart style option
    pyautogui.press('tab', presses=presses, interval=0.15)
    pyautogui.press('down')
    time.sleep(3)

    style = str(chart_style).strip().lower()

    if style == "south indian":
        pyautogui.press('enter')
        print("Chart style selected: South Indian")

    elif style == "north indian":
        pyautogui.press('up')
        time.sleep(0.2)
        pyautogui.press('enter')
        print("Chart style selected: North Indian")

    else:
        print(f"Unknown chart style '{chart_style}', skipping selection.")

    time.sleep(3)

# Only proceed if all required fields are present (not null/empty)
def is_missing(v):
    if v is None:
        return True
    s = str(v).strip()
    return s == "" or s.lower() == "nan"

def kill_app_if_running(exe_name: str):
    """
    Force-close the app if it's already running.
    Windows-only. Safe if process is not running.
    """
    try:
        subprocess.run(
            ["taskkill", "/f", "/im", exe_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False
        )
        print(f"Checked and terminated existing process: {exe_name}")
    except Exception as e:
        print(f"Failed to terminate {exe_name}: {e}")


def launch_app(app_path: str):
    """Launch the application using its own folder as working directory."""
    app_dir = os.path.dirname(app_path)
    exe_name = os.path.basename(app_path)
    title = "Parashara's Light 9.0"

    # 1) Close ALL matching windows (not just one)
    close_all_windows_by_title(title)
    time.sleep(1)

    # 2) Kill process if still running
    kill_app_if_running(exe_name)
    time.sleep(7)  # allow Windows to release handles

    # 3) Launch fresh instance
    subprocess.Popen([app_path], cwd=app_dir)

    print(f"App launched from: {app_path}")
    print(f"Working directory set to: {app_dir}")

    # 4) Wait for UI then force focus
    wait_for_app_load()
    focus_app_window(title=title, timeout=30)

def close_all_windows_by_title(title: str):
    """Close all windows that match the title."""
    try:
        wins = gw.getWindowsWithTitle(title) or []
        for w in wins:
            try:
                # Restore if minimized so close works
                if w.isMinimized:
                    w.restore()
                    time.sleep(0.2)
                w.close()
                time.sleep(0.3)
            except Exception as _:
                pass
        print(f"Closed {len(wins)} window(s) with title: {title}")
    except Exception as e:
        print(f"Failed closing windows by title: {e}")


def focus_app_window(title: str = "Parashara's Light 9.0", timeout: int = 30) -> bool:
    """
    Force app window to foreground, restored (not minimized), visible on screen.
    Returns True if focused, False if not found.
    """
    start = time.time()

    while time.time() - start < timeout:
        wins = gw.getWindowsWithTitle(title) or []
        if not wins:
            time.sleep(0.5)
            continue

        # Prefer a non-minimized window, else pick the first
        win = None
        for w in wins:
            if not getattr(w, "isMinimized", False):
                win = w
                break
        if win is None:
            win = wins[0]

        try:
            # Make sure it is not minimized
            if win.isMinimized:
                win.restore()
                time.sleep(0.3)

            # Some apps start "hidden/minimized to taskbar"
            # restore() helps, then activate() brings front
            win.activate()
            time.sleep(0.3)

            # Extra nudge: click inside the window to ensure focus
            # (click near top-left inside window bounds)
            x = win.left + win.width // 2
            y = win.top + min(80, win.height // 2)
            pyautogui.click(x, y)
            time.sleep(0.2)

            # Verify we actually have focus (best-effort)
            print("App window focused and restored.")
            return True

        except Exception as e:
            print(f"Focus attempt failed: {e}")
            time.sleep(0.5)

    print("App window not found / could not focus within timeout.")
    return False



def wait_for_app_load():
    print("Waiting for the app window to appear...")
    time.sleep(10)
    while True:
        time.sleep(1)
        if pyautogui.getWindowsWithTitle("Parashara's Light 9.0"):
            print("App is loaded and ready.")
            break


def open_data_entry_form():
    pyautogui.hotkey('ctrl', 'n')
    print("Data entry form opened.")


def fill_data(entry_data: Dict, country_coordinates: tuple, state_coordinates: tuple, coord_dropdown_click: tuple):
    open_data_entry_form()
    time.sleep(2)
    print("Filling data...")

    print(f"Entering Full Name: {entry_data['Full Name']}")
    pyperclip.copy(entry_data["Full Name"])
    pyautogui.hotkey('ctrl', 'v') 
    pyautogui.press('tab')  

    # Handle gender (if female, press right arrow)
    print(f"Entering Gender: {entry_data['Gender']}")
    if entry_data["Gender"].lower() == "female":
        pyautogui.press('right') 
        time.sleep(1)

    # Handle Date of Birth
    print(f"Entering Date of Birth: {entry_data['Date of Birth']}")
    pyautogui.press('tab')
    pyperclip.copy(entry_data["Date of Birth"])
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(1.5)
    pyautogui.press('tab') 

    # Handle Time of Birth
    print(f"Entering Time of Birth: {entry_data['Time of Birth']}")
    pyperclip.copy(entry_data["Time of Birth"])
    pyautogui.hotkey('ctrl', 'v')
    time.sleep(1.5)
    pyautogui.press('tab')

    # Handle Country + State (coords are different per language install)
    print(f"Selecting Birth Country: {entry_data['Birth Country']}")
    scroll_to_select(entry_data["Birth Country"], country_coordinates)
    time.sleep(1)

    print(f"Selecting Birth State: {entry_data['Birth State']}")
    scroll_to_select_state(entry_data["Birth State"], state_coordinates)
    time.sleep(1)

    # ---- Handle City / District logic ----
    place_of_birth = entry_data.get("Place of Birth")
    birth_district = entry_data.get("Birth District")

    # If Place of Birth is missing, fallback to Birth District
    primary_city_value = birth_district if is_missing(place_of_birth) else place_of_birth

    pyautogui.press('tab')  # go to city selection popup/field
    print(f"Entering Place of Birth (City): {primary_city_value}")

    pyperclip.copy(str(primary_city_value))
    pyautogui.hotkey('ctrl', 'v')
    pyautogui.press('backspace')
    pyautogui.press('tab')  # move to suggestions / confirm
    time.sleep(5)
    pyautogui.press('enter')  # select

    # If BOTH Place of Birth and Birth District exist, run extra flow
    if (not is_missing(place_of_birth)) and (not is_missing(birth_district)):
        # 1) Put 1234 in clipboard
        pyperclip.copy("1234")

        # 2) Press Tab 16 times
        pyautogui.press('tab', presses=15, interval=0.15)

        # 3) Ctrl+C and check clipboard
        pyautogui.hotkey('ctrl', 'c')
        time.sleep(0.5)
        last_clip = str(pyperclip.paste()).strip()

        # 4) If clipboard is still 1234, paste/select Birth District
        if last_clip == "1234":
            print(f"Clipboard still 1234 after Ctrl+C. Entering Birth District: {birth_district}")
            pyperclip.copy(str(birth_district))
            pyautogui.hotkey('ctrl', 'v')
            pyautogui.press('backspace')
            pyautogui.press('tab')
            time.sleep(5)
            pyautogui.press('enter')
            time.sleep(2)
        else:
            print(f"'{last_clip}' is already there, skipping Birth District second entry.")


    # Handle Coordinates dropdown click (coords are different per language install)
    print(f"Selecting Coordinates for Roddens Rating")
    pyautogui.click(x=coord_dropdown_click[0], y=coord_dropdown_click[1])  # Click on the dropdown
    time.sleep(1)  # Wait for the dropdown to open
    pyautogui.press('down')  # Select the first option
    pyautogui.press('enter')  # Confirm the selection
    time.sleep(2)
    # Final Submit (Enter to complete entry)
    print("Submitting the entry.")
    pyautogui.press('enter')  # Press Enter to submit
    time.sleep(2)

    print(f"Data entry for {entry_data['Full Name']} completed.")


def normalize(text: str) -> str:
    """
    Normalize text for reliable comparison:
    - Unicode normalization (remove accents/diacritics)
    - lowercase
    - remove punctuation
    - collapse spaces
    """
    if not text:
        return ""

    # Normalize Unicode (ā → a)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))

    # Lowercase
    text = text.lower()

    # Remove punctuation
    text = text.translate(str.maketrans("", "", string.punctuation))

    # Normalize spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


def copy_current_entry() -> str:
    """Copy the currently selected dropdown entry."""
    pyautogui.hotkey("ctrl", "c")
    time.sleep(0.15)
    return pyperclip.paste()


def scroll_to_select(target_value: str, dropdown_coordinates: tuple):
    """Scroll a sorted dropdown list and select the target value."""

    # Open dropdown
    pyautogui.click(dropdown_coordinates)
    time.sleep(1)

    target_norm = normalize(target_value)
    visited = set()
    if target_norm:
        jump_key = "a" if target_norm == "usa" else target_norm[0]
        pyautogui.press(jump_key)
        time.sleep(0.2)  # brief pause for the dropdown to reposition
    # Read starting position (e.g. India)
    current = copy_current_entry()
    current_norm =normalize(current)

    # Decide scroll direction correctly
    if target_norm == "usa":
        go_up = True
    else:
        go_up = target_norm < current_norm

    while True:
        # Prevent infinite loops
        if current_norm in visited:
            break
        visited.add(current_norm)

        # Match found
        if current_norm == target_norm:
            pyautogui.press("enter")
            return

        # Hard stop conditions
        if go_up and current_norm == "usa":
            break
        if not go_up and current_norm == "zimbabwe":
            break

        # Scroll
        pyautogui.press("up" if go_up else "down")
        time.sleep(0.1)

        # Copy next entry
        current = copy_current_entry()
        current_norm =normalize(current)

    # Target not found
    pyautogui.press("esc")


def scroll_to_select_state(target_value: str, dropdown_coordinates: tuple):
    """
    Scroll downward from the first entry of a state dropdown
    and select the matching state if found.
    """

    # Open dropdown
    pyautogui.click(dropdown_coordinates)
    time.sleep(1)

    target_norm = normalize(target_value)
    visited = set()

    # Copy first entry
    current = copy_current_entry()
    current_norm = normalize(current)

    # Check first entry explicitly
    if current_norm == target_norm:
        pyautogui.press("enter")
        return

    visited.add(current_norm)

    # Downward-only scan
    while True:
        pyautogui.press("down")
        time.sleep(0.1)

        current = copy_current_entry()
        current_norm = normalize(current)

        # Stop if list cycles / ends
        if current_norm in visited:
            break
        visited.add(current_norm)

        # Match found
        if current_norm == target_norm:
            pyautogui.press("enter")
            return

    # Target not found
    pyautogui.press("esc")


def print_function(entry_data: dict, app_path: str):
    """Handle the printing process for the entry.
    If any required popup image is not found, restart the app and abort this print attempt.
    """
    pyautogui.press('f7')
    print("Pressed F7.")
    time.sleep(2)

    pyautogui.press('tab')
    print("Pressed Tab once.")
    time.sleep(1)

    for _ in range(21):
        pyautogui.press('down')
        time.sleep(0.1)
    print("Pressed Down 21 times.")

    for _ in range(8):
        pyautogui.press('tab')
        time.sleep(0.1)
    print("Pressed Tab 8 times.")

    time.sleep(1)
    pyautogui.press('enter')
    print("Pressed Enter.")

    time.sleep(3)
    pyautogui.press('enter')
    print("Pressed Enter again after 3 seconds.")

    # --- popup checks (restart on any failure) ---
    popup_image_path_1 = 'lang_scripts/imgs/popup1.png'
    if not wait_for_image_and_press_enter(popup_image_path_1):
        print("Popup1 failed. Restarting app...")
        log_failed_entry(entry_data, "popup1_not_found")
        launch_app(app_path)
        return

    popup_image_path_2 = 'lang_scripts/imgs/popup2.png'
    if not wait_for_image_and_press_enter(popup_image_path_2):
        print("Popup2 failed. Restarting app...")
        log_failed_entry(entry_data, "popup2_not_found")
        launch_app(app_path)
        return

    popup_image_path_3 = 'lang_scripts/imgs/popup3.png'
    if not wait_for_image_and_press_enter(popup_image_path_3):
        print("Popup3 failed. Restarting app...")
        log_failed_entry(entry_data, "popup3_not_found")
        launch_app(app_path)
        return

    print(f"Processing for {entry_data['Full Name']} completed.")



def wait_for_image_and_press_enter(image_name: str, timeout: int = 15*60, confidence: float = 0.8) -> bool:
    """Wait for the image to appear and press Enter once detected, using OpenCV for better matching.
    Returns True if found, False if not found or image missing.
    """

    image_path = image_name
    print(f"Looking for image at path: {image_path}")

    if not os.path.exists(image_path):
        print(f"Error: Image file {image_path} not found!")
        return False

    target_image = cv2.imread(image_path)
    start_time = time.time()

    while time.time() - start_time < timeout:
        screenshot = pyautogui.screenshot()
        screenshot = np.array(screenshot)
        screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)

        result = cv2.matchTemplate(screenshot, target_image, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        if max_val >= confidence:
            print(f"Popup image {image_name} found!")
            time.sleep(3)
            pyautogui.press('enter')
            time.sleep(3)
            return True
        else:
            time.sleep(1)

    print(f"Popup image {image_name} not found within timeout.")
    return False


def log_failed_entry(entry_data: dict, reason: str):
    """
    Append failed entry info to a file.
    One entry per line.
    """
    try:
        line = (
            f"{entry_data.get('Full Name','')} | "
            f"{entry_data.get('Date of Birth','')} | "
            f"{entry_data.get('Time of Birth','')} | "
            f"{entry_data.get('Place of Birth','')} | "
            f"{entry_data.get('Birth Country','')} | "
            f"{entry_data.get('Birth State','')} | "
            f"REASON: {reason}\n"
        )
        with open(FAILED_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception as e:
        print(f"Failed to log entry: {e}")




