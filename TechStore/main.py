import flet as ft
from frontend.home_view import build_home

def main(page: ft.Page):
    page.title = "Tech Store"
    page.padding = 0
    page.bgcolor = "#F5F7FA"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.add(build_home(page))

if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.WEB_BROWSER)