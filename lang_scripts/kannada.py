from lang_scripts.functions import process_language_data

def process_kannada_data(df):
    app_path = r"C:\GeoVision - Kannada\PL9\PL9.exe"
    country_coordinates = (518, 341)
    state_coordinates = (513, 364)
    coord_dropdown_click = (578, 433)

    process_language_data(df, app_path, country_coordinates, state_coordinates, coord_dropdown_click)
