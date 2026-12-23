import flet as ft
from backend.cart import Cart

COLORS = {
    "primary": "#2563EB",
    "dark":    "#0F172A",
    "light":   "#F5F7FA",
    "white":   "#FFFFFF",
    "muted":   "#64748B",
    "accent":  "#F59E0B",
}

CATEGORIES = [
    {"label": "Todos",       "icon": ft.Icons.APPS,    "key": "Todos"},
    {"label": "Laptops",     "icon": ft.Icons.LAPTOP,  "key": "Laptops"},
    {"label": "Celulares",   "icon": ft.Icons.PHONE_IPHONE, "key": "Celulares"},
    {"label": "Audio",       "icon": ft.Icons.HEADPHONES, "key": "Audio"},
    {"label": "Accesorios",  "icon": ft.Icons.MOUSE,   "key": "Accesorios"},
]

PRODUCTS = [
    {"name": "Laptop Pro 14",       "price": 1299.00, "category": "Laptops",    "icon": ft.Icons.LAPTOP_MAC,    "bg": "#DBEAFE"},
    {"name": "Teléfono Ultra X",    "price":  899.00, "category": "Celulares",  "icon": ft.Icons.PHONE_IPHONE,  "bg": "#FCE7F3"},
    {"name": "Auriculares Studio",  "price":  199.00, "category": "Audio",      "icon": ft.Icons.HEADPHONES,    "bg": "#EDE9FE"},
    {"name": "Mouse Inalámbrico",   "price":   49.00, "category": "Accesorios", "icon": ft.Icons.MOUSE,         "bg": "#DCFCE7"},
    {"name": "Teclado Mecánico",    "price":  129.00, "category": "Accesorios", "icon": ft.Icons.KEYBOARD,      "bg": "#FEF3C7"},
    {"name": "Tablet Air 11",       "price":  649.00, "category": "Celulares",  "icon": ft.Icons.TABLET_MAC,    "bg": "#E0F2FE"},
]


def build_home(page: ft.Page):
    cart = Cart()
    selected_category = ft.Ref[str]()
    selected_category.current = "Todos"

    products_grid = ft.Ref[ft.Row]()
    cart_items_column = ft.Ref[ft.Column]()
    cart_total_text = ft.Ref[ft.Text]()
    cart_count_badge = ft.Ref[ft.IconButton]()

    def refresh_products():
        products_grid.current.controls.clear()
        key = selected_category.current
        filtered = [p for p in PRODUCTS if key == "Todos" or p["category"] == key]
        for p in filtered:
            products_grid.current.controls.append(_build_product_card(p, cart))
        page.update()

    def refresh_cart():
        cart_items_column.current.controls.clear()
        for item in cart.items:
            cart_items_column.current.controls.append(_build_cart_row(item, cart, cart_total_text, cart_count_badge))
        cart_total_text.current.value = f"Total: ${cart.total:,.2f}"
        cart_count_badge.current.content = ft.Text(str(cart.count), color=ft.Colors.WHITE, size=12, weight=ft.FontWeight.BOLD)
        page.update()

    def toggle_cart(e):
        cart_panel.visible = not cart_panel.visible
        page.update()

    def close_cart(e):
        cart_panel.visible = False
        page.update()

    def checkout(e):
        if cart.count == 0:
            page.open(ft.AlertDialog(title=ft.Text("Carrito vacío"), content=ft.Text("Agrega productos antes de pagar.")))
            return
        cart.clear()
        refresh_cart()
        close_cart(None)
        page.open(ft.AlertDialog(title=ft.Text("¡Compra realizada!"), content=ft.Text("Gracias por tu compra en Tech Store.")))

    def open_product_detail(e, product):
        dlg = ft.AlertDialog(
            title=ft.Text(product["name"]),
            content=ft.Column([
                ft.Row([ft.Icon(product["icon"], size=48, color=COLORS["primary"]), ft.Text(f"${product['price']:,.2f}", size=20, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Text(f"Categoría: {product['category']}", size=14, color=COLORS["muted"]),
                ft.Divider(),
                ft.Text("¿Cuántos deseas agregar al carrito?", size=14, weight=ft.FontWeight.W_500),
                ft.Row([
                    ft.IconButton(ft.Icons.REMOVE, icon_color=COLORS["primary"], on_click=lambda _: adjust_qty(-1)),
                    ft.Text("1", size=16, weight=ft.FontWeight.BOLD),
                    ft.IconButton(ft.Icons.ADD, icon_color=COLORS["primary"], on_click=lambda _: adjust_qty(1)),
                ], alignment=ft.MainAxisAlignment.CENTER),
            ], tight=True),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: page.close(dlg)),
                ft.ElevatedButton("Agregar al carrito", bgcolor=COLORS["primary"], color=ft.Colors.WHITE, on_click=lambda _: (cart.add(product, 1), refresh_cart(), page.close(dlg))),
            ],
        )
        page.open(dlg)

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
                        ft.IconButton(
                            icon=ft.Icons.SHOPPING_CART_OUTLINED,
                            icon_color=COLORS["dark"],
                            icon_size=22,
                            tooltip=f"Carrito ({cart.count})",
                            on_click=toggle_cart,
                            ref=cart_count_badge,
                            content=ft.Stack([
                                ft.Icon(ft.Icons.SHOPPING_CART_OUTLINED, color=COLORS["dark"], size=22),
                                ft.Container(
                                    content=ft.Text("0", color=ft.Colors.WHITE, size=10, weight=ft.FontWeight.BOLD),
                                    bgcolor=COLORS["accent"],
                                    border_radius=10,
                                    alignment=ft.alignment.center,
                                    width=18, height=18,
                                    top=-6, right=-6,
                                ),
                            ]),
                        ),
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
            selected = (cat["key"] == selected_category.current)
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
                on_click=lambda _, k=cat["key"]: (setattr(selected_category, 'current', k), refresh_products()),
            ))
        return ft.Container(
            padding=ft.padding.symmetric(horizontal=40, vertical=20),
            content=ft.Row(spacing=12, wrap=True, run_spacing=12, controls=chips),
        )

    def _build_product_card(product, cart):
        return ft.Container(
            width=220, bgcolor=COLORS["white"], border_radius=12, padding=14,
            content=ft.Column(spacing=10, controls=[
                ft.Container(height=140, bgcolor=product["bg"], border_radius=10,
                             alignment=ft.alignment.center,
                             content=ft.IconButton(
                                 icon=product["icon"], icon_size=64,
                                 icon_color=COLORS["primary"],
                                 on_click=lambda _, p=product: open_product_detail(None, p),
                             )),
                ft.Text(product["category"], size=11, color=COLORS["muted"]),
                ft.Text(product["name"], size=15, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                    ft.Text(f"${product['price']:,.2f}", size=16, weight=ft.FontWeight.BOLD, color=COLORS["primary"]),
                    ft.IconButton(icon=ft.Icons.ADD_SHOPPING_CART, icon_color=COLORS["white"],
                                  bgcolor=COLORS["primary"], icon_size=18, tooltip="Agregar al carrito",
                                  on_click=lambda _, p=product: (cart.add(p, 1), refresh_cart())),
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
                ft.Row(ref=products_grid, wrap=True, spacing=16, run_spacing=16),
            ]),
        )

    def _build_cart_row(item, cart, cart_total_text, cart_count_badge):
        return ft.Container(
            bgcolor=COLORS["white"], border_radius=8, padding=10, margin=ft.margin.only(bottom=8),
            content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ft.Column(spacing=2, controls=[
                    ft.Text(item.product["name"], size=14, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                    ft.Text(f"${item.product['price']:,.2f} x {item.quantity}", size=12, color=COLORS["muted"]),
                ]),
                ft.Row(spacing=8, controls=[
                    ft.IconButton(ft.Icons.REMOVE, icon_size=16, icon_color=COLORS["primary"],
                                  on_click=lambda _: (cart.remove(item.product["name"]), refresh_cart())),
                    ft.IconButton(ft.Icons.DELETE, icon_size=16, icon_color=COLORS["muted"],
                                  on_click=lambda _: (cart.remove(item.product["name"]), refresh_cart())),
                ]),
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

    cart_panel = ft.Container(
        visible=False,
        bgcolor=COLORS["white"],
        right=0, top=0, bottom=0, width=340,
        padding=ft.padding.all(20),
        content=ft.Column(spacing=16, controls=[
            ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Text("Tu carrito", size=20, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                ft.IconButton(ft.Icons.CLOSE, icon_color=COLORS["muted"], on_click=close_cart),
            ]),
            ft.Divider(),
            ft.Container(
                content=ft.Column(ref=cart_items_column, spacing=0, scroll=ft.ScrollMode.AUTO),
                height=300,
            ),
            ft.Divider(),
            ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Text("Total:", size=16, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                ft.Text(ref=cart_total_text, value="$0.00", size=16, weight=ft.FontWeight.BOLD, color=COLORS["primary"]),
            ]),
            ft.ElevatedButton("Finalizar compra", bgcolor=COLORS["primary"], color=ft.Colors.WHITE,
                              style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                              on_click=checkout, expand=True),
        ]),
    )

    return ft.Stack([
        ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, controls=[
            _build_header(),
            _build_banner(),
            _build_categories(),
            _build_products_section(),
            _build_footer(),
        ]),
        cart_panel,
    ])
