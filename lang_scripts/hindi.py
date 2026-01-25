from lang_scripts.functions import process_language_data

def process_hindi_data(df):
    app_path = r"C:\GeoVisionBeta-Hindi\PL9\PL9.exe"
    country_coordinates = (368, 370)
    state_coordinates = (330, 405)
    coord_dropdown_click = (421, 476)

    process_language_data(df, app_path, country_coordinates, state_coordinates, coord_dropdown_click)
