from lang_scripts.functions import process_language_data

def process_telugu_data(df):
    app_path = r"C:\GeoVision - Telugu\PL9\PL9.exe"
    country_coordinates = (372, 328)
    state_coordinates = (368, 354)
    coord_dropdown_click = (549, 426)

    process_language_data(df, app_path, country_coordinates, state_coordinates, coord_dropdown_click)
