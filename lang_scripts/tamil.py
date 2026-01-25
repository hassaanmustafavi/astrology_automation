from lang_scripts.functions import process_language_data

def process_tamil_data(df):
    app_path = r"C:\GeoVision -Tamil\PL9\PL9.exe"
    country_coordinates = (329, 282)
    state_coordinates = (294, 305)
    coord_dropdown_click = (326, 366)

    process_language_data(df, app_path, country_coordinates, state_coordinates, coord_dropdown_click)
