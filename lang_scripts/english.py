from lang_scripts.functions import process_language_data

def process_english_data(df):
    app_path = r"C:\GeoVisionBeta-English\PL9\PL9.exe"
    country_coordinates = (369, 358)
    state_coordinates = (310, 394)
    coord_dropdown_click = (390, 454)

    process_language_data(df, app_path, country_coordinates, state_coordinates, coord_dropdown_click)
