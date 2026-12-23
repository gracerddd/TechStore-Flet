import flet as ft
from database.migracion import inicializar_base_de_datos
from frontend.home_view import build_home

def main(page: ft.Page):
    page.title = "Tech Store"
    page.padding = 0
    page.bgcolor = "#F5F7FA"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.add(build_home(page))

if __name__ == "__main__":
    inicializar_base_de_datos()
    # Puerto fijo: la tienda siempre se abre en http://127.0.0.1:8550
    ft.run(main, view=ft.AppView.WEB_BROWSER, assets_dir="assets", port=8550)
