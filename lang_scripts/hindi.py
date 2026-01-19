import cv2
import pyautogui
import pyperclip
import time
import re
import subprocess
import pygetwindow as gw  # Import pygetwindow to handle window focus
from typing import Dict
import os 
import numpy as np
import string
import unicodedata

# Main function to handle Hindi-specific data entry workflow
def process_hindi_data(df):
    """Main entry point for processing Hindi data."""
    app_path = r"C:\GeoVisionBeta-Hindi\PL9\PL9.exe" # Path to the app

    # Open the app once at the start
    launch_app(app_path)
    
    # Focus the app window to make sure subsequent actions are performed on the correct window
    focus_app_window()
    
    # Loop through all the English entries
    for _, entry in df.iterrows():
        # Prepare the data to pass to the data entry function
        entry_data = {
            "Full Name": entry["Full Name"],
            "Gender": entry["Gender"],
            "Date of Birth": entry["Date of Birth"],
            "Time of Birth": entry["Time of Birth"],
            "Place of Birth": entry["Place of Birth"],
            "Birth District": entry["Birth District"],
            "Birth State": entry["Birth State"],
            "Birth Country": entry["Birth Country"],
            "Preferred Language": entry["Preferred Language"]
        }

        # Call the function to enter data
        fill_data(entry_data)
        print_function(entry_data)  # Call this to trigger the printing process
    pyautogui.hotkey('ctrl', 'e')

# Function to launch the app
def launch_app(app_path: str):
    """Launch the application using its own folder as working directory."""
    app_dir = os.path.dirname(app_path)

    # This is the key: cwd makes the app behave like launching from its shortcut folder.
    subprocess.Popen([app_path], cwd=app_dir)

    print(f"App launched from: {app_path}")
    print(f"Working directory set to: {app_dir}")

    time.sleep(2)  # small buffer; keep your existing wait_for_app_load() too
    wait_for_app_load()
    
# Function to focus on the app window (bring to the front)
def focus_app_window():
    """Bring the application window to the front to make sure it's focused."""
    # Get the window with the title 'Parashara's Light 9.0' (or part of it)
    app_window = gw.getWindowsWithTitle("Parashara's Light 9.0")
    
    if app_window:
        # Bring the first matching window to the front
        app_window[0].activate()
        print("App window is now focused.")
    else:
        print("App window not found.")

# Function to wait for the app to fully load
def wait_for_app_load():
    """Wait for the app to fully load."""
    print("Waiting for the app window to appear...")
    time.sleep(10)  # Wait for the app to load completely
    # Wait for the window with 'Parashara's Light 9.0' or part of the name
    while True:
        time.sleep(1)
        # Check if the window is present by matching the window title (adjust this based on your window)
        if pyautogui.getWindowsWithTitle("Parashara's Light 9.0"):
            print("App is loaded and ready.")
            break

# Function to press Ctrl+N to open the data entry form
def open_data_entry_form():
    """Simulate pressing Ctrl + N to open the data entry form."""
    pyautogui.hotkey('ctrl', 'n')
    print("Data entry form opened.")

# Function to fill in data for one entry
def fill_data(entry_data: Dict):
    open_data_entry_form()
    time.sleep(1)  # Wait for the form to open
    print("Filling data...")

    """Fill in data into the app."""
    # Copy name from the data and paste it into the name field
    print(f"Entering Full Name: {entry_data['Full Name']}")
    pyperclip.copy(entry_data["Full Name"])
    pyautogui.hotkey('ctrl', 'v')  # Paste name
    pyautogui.press('tab')  # Move to the next field
    
    # Handle gender (if female, press right arrow)
    print(f"Entering Gender: {entry_data['Gender']}")
    if entry_data["Gender"].lower() == "female":
        pyautogui.press('right')  # Move right to change gender
    
    # Handle Date of Birth
    print(f"Entering Date of Birth: {entry_data['Date of Birth']}")
    pyautogui.press('tab')
    pyperclip.copy(entry_data["Date of Birth"])
    pyautogui.hotkey('ctrl', 'v')  # Paste Date of Birth
    pyautogui.press('tab')  # Move to the next field

    # Handle Time of Birth
    print(f"Entering Time of Birth: {entry_data['Time of Birth']}")
    pyperclip.copy(entry_data["Time of Birth"])
    pyautogui.hotkey('ctrl', 'v')  # Paste Time of Birth
    pyautogui.press('tab')  # Move to the next field

    # Handle Country (Click coordinates and scroll to select country)
    print(f"Selecting Birth Country: {entry_data['Birth Country']}")
    country_coordinates = (544, 387)  # Coordinates for Country dropdown
    state_coordinates = (525, 418)  # Coordinates for State dropdown

    # Scroll and select for both country and state
    scroll_to_select(entry_data["Birth Country"], country_coordinates)
    scroll_to_select_state(entry_data["Birth State"], state_coordinates)

    # Handle City (paste city and select)
    pyautogui.press('tab', presses=2, interval=0.1)  # Tab twice to city selection popup
    print(f"Entering Place of Birth (City): {entry_data['Place of Birth']}")
    pyperclip.copy(entry_data["Place of Birth"])
    pyautogui.hotkey('ctrl', 'v')  # Paste city name
    time.sleep(2)  # Wait for suggestions to load
    pyautogui.press('enter')  # Select city
    pyautogui.press('tab')  # Move to the next field

    # Handle Coordinates (Click coordinates and select value)
    print(f"Selecting Coordinates for {entry_data['Place of Birth']}")
    pyautogui.click(x=530, y=479)  # Click on the dropdown
    time.sleep(2)  # Wait for the dropdown to open
    pyautogui.press('down')  # Select the first option
    pyautogui.press('enter')  # Confirm the selection

    # Final Submit (Enter to complete entry)
    print("Submitting the entry...")
    pyautogui.press('enter')  # Press Enter to submit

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

    # Read starting position (e.g., India)
    current = copy_current_entry()
    current_norm = normalize(current)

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
        time.sleep(0.15)

        # Copy next entry
        current = copy_current_entry()
        current_norm = normalize(current)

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
        time.sleep(0.12)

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

def print_function(entry_data: dict):
    """Handle the printing process for the entry."""
    # Step 1: Press F7 to start the process
    pyautogui.press('f7')
    print("Pressed F7.")
    time.sleep(2)  # Wait for 2 seconds to allow any UI changes
    
    # Step 2: Press Tab once
    pyautogui.press('tab')
    print("Pressed Tab once.")
    time.sleep(1)  # Wait for 1 second
    
    # Step 3: Press Down 21 times
    for _ in range(21):
        pyautogui.press('down')
        time.sleep(0.1)  # Small delay between presses
    print("Pressed Down 21 times.")
    
    # Step 4: Press Tab 8 times
    for _ in range(8):
        pyautogui.press('tab')
        time.sleep(0.1)  # Small delay between presses
    print("Pressed Tab 8 times.")
    
    # Step 5: Press Enter to confirm
    time.sleep(1)  # Wait for 1 second
    pyautogui.press('enter')
    print("Pressed Enter.")

    # Step 6: Wait for 3 seconds then press Enter again
    time.sleep(3)
    pyautogui.press('enter')
    print("Pressed Enter again after 3 seconds.")

    # Step 7: Wait for the first popup image to appear
    popup_image_path_1 = 'lang_scripts/imgs/popup1.png' # Adjust the filename as needed
    wait_for_image_and_press_enter(popup_image_path_1)

    # Step 8: Wait for the second popup image to appear
    popup_image_path_2 = 'lang_scripts/imgs/popup2.png'  # Adjust the filename as needed
    wait_for_image_and_press_enter(popup_image_path_2)

    # Step 9: Check the app and popup window count
    popup_image_path_3 = 'lang_scripts/imgs/popup3.png'  # Adjust the filename as needed
    wait_for_image_and_press_enter(popup_image_path_3)

    # Step 10: Press Ctrl + E, Right Arrow, then Enter
    pyautogui.hotkey('ctrl', 'e')
    print("Pressed Ctrl + E.")
    pyautogui.press('right')
    print("Pressed Right Arrow.")
    pyautogui.press('enter')
    print("Pressed Enter after Right Arrow.")

    print(f"Processing for {entry_data['Full Name']} completed.")

def wait_for_image_and_press_enter(image_name: str, timeout: int = 10*60, confidence: float = 0.8):
    """Wait for the image to appear and press Enter once detected, using OpenCV for better matching."""
    
    # Construct the full path to the image in the imgs directory
    image_path = image_name
    
    # Print the path to confirm it's correct
    print(f"Looking for image at path: {image_path}")

    # Check if the image exists in the directory
    if not os.path.exists(image_path):
        print(f"Error: Image file {image_path} not found!")
        return
    
    # Load the image to be matched
    target_image = cv2.imread(image_path)
    
    # Get the screen capture
    start_time = time.time()

    while time.time() - start_time < timeout:
        # Take a screenshot
        screenshot = pyautogui.screenshot()
        screenshot = np.array(screenshot)  # Convert the screenshot to a numpy array
        screenshot = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)  # Convert to BGR (OpenCV format)

        # Match the image on the screen using OpenCV's template matching
        result = cv2.matchTemplate(screenshot, target_image, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        if max_val >= confidence:  # If the confidence is greater than the threshold, image is found
            print(f"Popup image {image_name} found!")
            time.sleep(3)  # Wait for 1 second before pressing Enter
            pyautogui.press('enter')  # Press Enter when the popup is detected
            time.sleep(3)  # Wait for 3 seconds after pressing Enter
            return
        else:
            #print(f"Popup image {image_name} not found, retrying...")
            time.sleep(1)  # Retry after 1 second
    
    print(f"Popup image {image_name} not found within timeout.")
