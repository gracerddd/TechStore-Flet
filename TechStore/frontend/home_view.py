import flet as ft

COLORS = {
    "primary": "#2563EB",
    "dark":    "#0F172A",
    "light":   "#F5F7FA",
    "white":   "#FFFFFF",
    "muted":   "#64748B",
    "accent":  "#F59E0B",
}

CATEGORIES = [
    {"label": "Todos",       "icon": ft.Icons.APPS},
    {"label": "Laptops",     "icon": ft.Icons.LAPTOP},
    {"label": "Celulares",   "icon": ft.Icons.PHONE_IPHONE},
    {"label": "Audio",       "icon": ft.Icons.HEADPHONES},
    {"label": "Accesorios",  "icon": ft.Icons.MOUSE},
]

PRODUCTS = [
    {"name": "Laptop Pro 14",       "price": 1299.00, "category": "Laptops",    "icon": ft.Icons.LAPTOP_MAC,    "bg": "#DBEAFE"},
    {"name": "Teléfono Ultra X",    "price":  899.00, "category": "Celulares",  "icon": ft.Icons.PHONE_IPHONE,  "bg": "#FCE7F3"},
    {"name": "Auriculares Studio",  "price":  199.00, "category": "Audio",      "icon": ft.Icons.HEADPHONES,    "bg": "#EDE9FE"},
    {"name": "Mouse Inalámbrico",   "price":   49.00, "category": "Accesorios", "icon": ft.Icons.MOUSE,         "bg": "#DCFCE7"},
    {"name": "Teclado Mecánico",    "price":  129.00, "category": "Accesorios", "icon": ft.Icons.KEYBOARD,      "bg": "#FEF3C7"},
    {"name": "Tablet Air 11",       "price":  649.00, "category": "Celulares",  "icon": ft.Icons.TABLET_MAC,    "bg": "#E0F2FE"},
]

def _build_header():
    nav_items = ["Inicio", "Productos", "Ofertas", "Contacto"]
    return ft.Container(
        bgcolor=COLORS["white"],
        padding=ft.padding.symmetric(horizontal=40, vertical=14),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                    ft.Icon(ft.Icons.BOLT, color=COLORS["primary"], size=28),
                    ft.Text("Tech Store", size=22, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                ]),
                ft.Row(spacing=28, controls=[
                    ft.Text(item, color=COLORS["muted"], size=14, weight=ft.FontWeight.W_500)
                    for item in nav_items
                ]),
                ft.Row(spacing=16, controls=[
                    ft.Icon(ft.Icons.SEARCH, color=COLORS["muted"], size=22),
                    ft.Icon(ft.Icons.SHOPPING_CART_OUTLINED, color=COLORS["dark"], size=22),
                ]),
            ],
        ),
    )

def _build_banner():
    return ft.Container(
        bgcolor=COLORS["dark"],
        padding=ft.padding.symmetric(horizontal=40, vertical=48),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(spacing=16, controls=[
                    ft.Container(
                        content=ft.Text("NUEVA COLECCIÓN 2026", size=11, color="white", weight=ft.FontWeight.BOLD),
                        bgcolor=COLORS["accent"],
                        padding=ft.padding.symmetric(horizontal=12, vertical=6),
                        border_radius=20,
                    ),
                    ft.Text("Tecnología que impulsa\ntu día a día", size=36, weight=ft.FontWeight.BOLD, color="white"),
                    ft.Text("Descubre laptops, celulares y accesorios con envío rápido.", size=15, color="#CBD5E1"),
                    ft.ElevatedButton("Ver productos", bgcolor=COLORS["primary"], color="white",
                                      style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8))),
                ]),
                ft.Container(width=260, height=200, bgcolor="#1E293B", border_radius=16,
                             alignment=ft.alignment.center,
                             content=ft.Icon(ft.Icons.LAPTOP_MAC, size=120, color=COLORS["primary"])),
            ],
        ),
    )

def _build_categories():
    chips = []
    for i, cat in enumerate(CATEGORIES):
        selected = (i == 0)
        chips.append(ft.Container(
            content=ft.Row(spacing=8, controls=[
                ft.Icon(cat["icon"], size=18, color=COLORS["white"] if selected else COLORS["primary"]),
                ft.Text(cat["label"], color=COLORS["white"] if selected else COLORS["dark"],
                        size=13, weight=ft.FontWeight.W_600),
            ]),
            bgcolor=COLORS["primary"] if selected else COLORS["white"],
            padding=ft.padding.symmetric(horizontal=16, vertical=10),
            border_radius=24,
            border=None if selected else ft.border.all(1, COLORS["primary"]),
        ))
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=40, vertical=20),
        content=ft.Row(spacing=12, wrap=True, run_spacing=12, controls=chips),
    )

def _build_product_card(product):
    return ft.Container(
        width=220, bgcolor=COLORS["white"], border_radius=12, padding=14,
        content=ft.Column(spacing=10, controls=[
            ft.Container(height=140, bgcolor=product["bg"], border_radius=10,
                         alignment=ft.alignment.center,
                         content=ft.Icon(product["icon"], size=64, color=COLORS["primary"])),
            ft.Text(product["category"], size=11, color=COLORS["muted"]),
            ft.Text(product["name"], size=15, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
            ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                   vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ft.Text(f"${product['price']:,.2f}", size=16, weight=ft.FontWeight.BOLD, color=COLORS["primary"]),
                ft.IconButton(icon=ft.Icons.ADD_SHOPPING_CART, icon_color=COLORS["white"],
                              bgcolor=COLORS["primary"], icon_size=18, tooltip="Agregar al carrito"),
            ]),
        ]),
    )

def _build_products_section():
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=40, vertical=20),
        content=ft.Column(spacing=16, controls=[
            ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Text("Productos destacados", size=22, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                ft.Text("Ver todos", size=13, color=COLORS["primary"], weight=ft.FontWeight.W_600),
            ]),
            ft.Row(wrap=True, spacing=16, run_spacing=16,
                   controls=[_build_product_card(p) for p in PRODUCTS]),
        ]),
    )

def _build_footer():
    return ft.Container(
        bgcolor=COLORS["dark"],
        padding=ft.padding.symmetric(horizontal=40, vertical=24),
        content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
            ft.Text("© 2026 Tech Store — Proyecto del curso COA", size=12, color="#94A3B8"),
            ft.Text("Hecho con Python y Flet", size=12, color="#94A3B8"),
        ]),
    )

def build_home(page: ft.Page):
    return ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, controls=[
        _build_header(),
        _build_banner(),
        _build_categories(),
        _build_products_section(),
        _build_footer(),
    ])
