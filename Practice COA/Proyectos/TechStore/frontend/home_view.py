from types import SimpleNamespace

import flet as ft
from backend import cart as carrito_backend
from backend.filtros import ORDENES, filtrar_productos
from backend.productos import obtener_todos_los_productos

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
    {"label": "PCs",         "icon": ft.Icons.DESKTOP_WINDOWS, "key": "PCs"},
    {"label": "Componentes", "icon": ft.Icons.MEMORY,  "key": "Componentes"},
    {"label": "Monitores",   "icon": ft.Icons.MONITOR, "key": "Monitores"},
    {"label": "Gaming",      "icon": ft.Icons.SPORTS_ESPORTS, "key": "Gaming"},
]

# Fondo de cada tarjeta, en el mismo orden que los productos (se repite a partir del séptimo).
CARD_BACKGROUNDS = ["#DBEAFE", "#FCE7F3", "#EDE9FE", "#DCFCE7", "#FEF3C7", "#E0F2FE"]

# Icono de respaldo por id de producto: se muestra si su imagen no puede cargarse.
# Los productos que no están aquí usan el icono de su categoría.
FALLBACK_ICONS = {
    1: ft.Icons.LAPTOP_MAC,
    2: ft.Icons.PHONE_IPHONE,
    3: ft.Icons.HEADPHONES,
    4: ft.Icons.MOUSE,
    5: ft.Icons.KEYBOARD,
    6: ft.Icons.TABLET_MAC,
    7: ft.Icons.LAPTOP,
    8: ft.Icons.PHONE_ANDROID,
    9: ft.Icons.SPEAKER,
    10: ft.Icons.VIDEOCAM,
}


def _fallback_icon(product):
    category_icons = {cat["key"]: cat["icon"] for cat in CATEGORIES}
    return FALLBACK_ICONS.get(product["id"], category_icons.get(product["categoria"], ft.Icons.DEVICES))


def build_home(page: ft.Page):
    cart = carrito_backend.crear_carrito()  # un carrito propio para cada visitante
    favorites = set()  # ids de los productos favoritos (se pierden al recargar la página)
    filters = SimpleNamespace(category="Todos", search="", only_offers=False, only_favorites=False, order=ORDENES[0])

    page_column = ft.Ref[ft.Column]()
    search_field = ft.Ref[ft.TextField]()
    categories_row = ft.Ref[ft.Row]()
    products_title = ft.Ref[ft.Text]()
    products_grid = ft.Ref[ft.Row]()
    cart_items_column = ft.Ref[ft.Column]()
    cart_total_text = ft.Ref[ft.Text]()
    cart_count_badge = ft.Ref[ft.Text]()
    cart_button = ft.Ref[ft.IconButton]()

    def notify(message):
        """Muestra un mensaje breve en la parte inferior de la página."""
        page.show_dialog(ft.SnackBar(content=ft.Text(message), duration=1500))

    # ---------- Productos: búsqueda, filtros y favoritos ----------
    def visible_products():
        return filtrar_productos(
            obtener_todos_los_productos(),
            categoria=filters.category,
            busqueda=filters.search,
            solo_ofertas=filters.only_offers,
            favoritos=favorites if filters.only_favorites else None,
            orden=filters.order,
        )

    def product_controls():
        products = visible_products()
        if not products:
            return [_build_empty_message()]
        return [_build_product_card(p) for p in products]

    def section_title():
        if filters.search.strip():
            return f"Resultados para “{filters.search.strip()}”"
        if filters.only_favorites:
            return "Tus favoritos"
        if filters.only_offers:
            return "Ofertas"
        return "Nuestros productos" if filters.category == "Todos" else filters.category

    def refresh_products():
        products_title.current.value = section_title()
        categories_row.current.controls = _build_chips()
        products_grid.current.controls = product_controls()
        page.update()

    def change_filter(**changes):
        """Cambia uno o varios filtros, por ejemplo change_filter(category="Audio")."""
        for name, value in changes.items():
            setattr(filters, name, value)
        refresh_products()

    def reset_filters(only_offers=False):
        search_field.current.value = ""
        change_filter(category="Todos", search="", only_offers=only_offers, only_favorites=False)

    def toggle_favorite(product):
        if product["id"] in favorites:
            favorites.remove(product["id"])
            message = f"{product['nombre']} se quitó de favoritos"
        else:
            favorites.add(product["id"])
            message = f"{product['nombre']} se agregó a favoritos"
        refresh_products()
        notify(message)

    # ---------- Navegación dentro de la página ----------
    async def scroll_to_section(key):
        await page_column.current.scroll_to(scroll_key=key, duration=400)

    async def go_home(e):
        reset_filters()
        await page_column.current.scroll_to(offset=0, duration=400)

    async def go_products(e):
        reset_filters()
        await scroll_to_section("productos")

    async def go_offers(e):
        reset_filters(only_offers=True)
        await scroll_to_section("productos")

    async def go_contact(e):
        await scroll_to_section("contacto")

    async def go_search(e):
        await scroll_to_section("productos")
        await search_field.current.focus()

    # ---------- Carrito ----------
    def cart_controls():
        items = carrito_backend.obtener_articulos(cart)
        if not items:
            return [ft.Text("Tu carrito está vacío", size=14, color=COLORS["muted"])]
        return [_build_cart_row(item) for item in items]

    def refresh_cart():
        count = carrito_backend.contar_unidades(cart)
        cart_items_column.current.controls = cart_controls()
        cart_total_text.current.value = f"${carrito_backend.calcular_total(cart):,.2f}"
        cart_count_badge.current.value = str(count)
        cart_button.current.tooltip = f"Carrito ({count})"
        page.update()

    def add_to_cart(product_id, quantity=1):
        if not carrito_backend.agregar_producto(cart, product_id, quantity):
            notify("No se pudo agregar el producto al carrito.")
            return
        cart_panel.visible = True
        refresh_cart()

    def change_cart(operation, product_id):
        """Ejecuta una operación del backend (aumentar, disminuir o eliminar) y actualiza el panel."""
        if not operation(cart, product_id):
            notify("No se pudo actualizar el carrito.")
        refresh_cart()

    def toggle_cart(e):
        cart_panel.visible = not cart_panel.visible
        page.update()

    def close_cart(e):
        cart_panel.visible = False
        page.update()

    def checkout(e):
        if carrito_backend.contar_unidades(cart) == 0:
            page.show_dialog(ft.AlertDialog(title=ft.Text("Carrito vacío"), content=ft.Text("Agrega productos antes de pagar.")))
            return
        total = carrito_backend.calcular_total(cart)
        carrito_backend.vaciar_carrito(cart)
        refresh_cart()
        close_cart(None)
        page.show_dialog(ft.AlertDialog(title=ft.Text("¡Compra realizada!"), content=ft.Text(f"Pagaste ${total:,.2f}. Gracias por tu compra en Tech Store.")))

    def open_product_detail(product):
        quantity_text = ft.Text("1", size=16, weight=ft.FontWeight.BOLD)

        def adjust_qty(delta):
            quantity_text.value = str(max(1, int(quantity_text.value) + delta))
            page.update()

        def confirm(e):
            page.pop_dialog()
            add_to_cart(product["id"], int(quantity_text.value))

        dlg = ft.AlertDialog(
            title=ft.Text(product["nombre"]),
            content=ft.Column([
                ft.Row([ft.Icon(_fallback_icon(product), size=48, color=COLORS["primary"]), ft.Text(f"${product['precio']:,.2f}", size=20, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Text(f"Categoría: {product['categoria']}", size=14, color=COLORS["muted"]),
                ft.Text(product["descripcion"], size=14, color=COLORS["dark"]),
                ft.Divider(),
                ft.Text("¿Cuántos deseas agregar al carrito?", size=14, weight=ft.FontWeight.W_500),
                ft.Row([
                    ft.IconButton(ft.Icons.REMOVE, icon_color=COLORS["primary"], on_click=lambda _: adjust_qty(-1)),
                    quantity_text,
                    ft.IconButton(ft.Icons.ADD, icon_color=COLORS["primary"], on_click=lambda _: adjust_qty(1)),
                ], alignment=ft.MainAxisAlignment.CENTER),
            ], tight=True),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: page.pop_dialog()),
                ft.Button("Agregar al carrito", bgcolor=COLORS["primary"], color=ft.Colors.WHITE, on_click=confirm),
            ],
        )
        page.show_dialog(dlg)

    def _build_header():
        nav_items = [("Inicio", go_home), ("Productos", go_products), ("Ofertas", go_offers), ("Contacto", go_contact)]
        return ft.Container(
            bgcolor=COLORS["white"],
            padding=ft.Padding.symmetric(horizontal=40, vertical=14),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                        # LOGOTIPO: para usar una imagen, reemplaza este ft.Icon por
                        # ft.Image(src="images/logo.png", height=28, fit=ft.BoxFit.CONTAIN)
                        ft.Icon(ft.Icons.BOLT, color=COLORS["primary"], size=28),
                        ft.Text("Tech Store", size=22, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                    ]),
                    ft.Row(spacing=28, controls=[
                        ft.Container(on_click=action, content=ft.Text(label, color=COLORS["muted"], size=14, weight=ft.FontWeight.W_500))
                        for label, action in nav_items
                    ]),
                    ft.Row(spacing=16, controls=[
                        ft.IconButton(ft.Icons.SEARCH, icon_color=COLORS["muted"], icon_size=22, tooltip="Buscar", on_click=go_search),
                        ft.IconButton(
                            ref=cart_button,
                            tooltip="Carrito (0)",
                            on_click=toggle_cart,
                            icon=ft.Stack(clip_behavior=ft.ClipBehavior.NONE, controls=[
                                ft.Icon(ft.Icons.SHOPPING_CART_OUTLINED, color=COLORS["dark"], size=22),
                                ft.Container(
                                    content=ft.Text("0", ref=cart_count_badge, color=ft.Colors.WHITE, size=10, weight=ft.FontWeight.BOLD),
                                    bgcolor=COLORS["accent"],
                                    border_radius=10,
                                    alignment=ft.Alignment.CENTER,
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
            padding=ft.Padding.symmetric(horizontal=40, vertical=48),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(spacing=16, controls=[
                        ft.Container(
                            content=ft.Text("NUEVA COLECCIÓN 2026", size=11, color="white", weight=ft.FontWeight.BOLD),
                            bgcolor=COLORS["accent"],
                            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
                            border_radius=20,
                        ),
                        ft.Text("Tecnología que impulsa\ntu día a día", size=36, weight=ft.FontWeight.BOLD, color="white"),
                        ft.Text("Descubre laptops, celulares y accesorios con envío rápido.", size=15, color="#CBD5E1"),
                        ft.Button("Ver productos", bgcolor=COLORS["primary"], color="white", on_click=go_products,
                                          style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8))),
                    ]),
                    # IMAGEN DEL BANNER PRINCIPAL: para cambiarla, copia otra foto en assets/images/
                    # y modifica la ruta de "src". Si no carga, se muestra el icono de respaldo.
                    ft.Container(width=360, height=230, bgcolor="#1E293B", border_radius=16,
                                 alignment=ft.Alignment.CENTER,
                                 content=ft.Image(
                                     src="images/banner_principal.jpg", width=360, height=230,
                                     fit=ft.BoxFit.COVER, border_radius=16,
                                     error_content=ft.Icon(ft.Icons.LAPTOP_MAC, size=120, color=COLORS["primary"]),
                                 )),
                ],
            ),
        )

    def _build_chip(label, icon, selected, on_click):
        return ft.Container(
            content=ft.Row(spacing=8, tight=True, controls=[
                ft.Icon(icon, size=18, color=COLORS["white"] if selected else COLORS["primary"]),
                ft.Text(label, color=COLORS["white"] if selected else COLORS["dark"], size=13, weight=ft.FontWeight.W_600),
            ]),
            bgcolor=COLORS["primary"] if selected else COLORS["white"],
            padding=ft.Padding.symmetric(horizontal=16, vertical=10),
            border_radius=24,
            border=ft.Border.all(1, COLORS["primary"]),
            on_click=on_click,
        )

    def _build_chips():
        chips = [
            _build_chip(cat["label"], cat["icon"], cat["key"] == filters.category,
                        lambda _, k=cat["key"]: change_filter(category=k))
            for cat in CATEGORIES
        ]
        chips.append(_build_chip("Ofertas", ft.Icons.LOCAL_OFFER, filters.only_offers,
                                 lambda _: change_filter(only_offers=not filters.only_offers)))
        chips.append(_build_chip(f"Favoritos ({len(favorites)})", ft.Icons.FAVORITE, filters.only_favorites,
                                 lambda _: change_filter(only_favorites=not filters.only_favorites)))
        return chips

    def _build_filters():
        return ft.Container(
            key=ft.ScrollKey("productos"),
            padding=ft.Padding.symmetric(horizontal=40, vertical=20),
            content=ft.Column(spacing=16, controls=[
                ft.Row(spacing=12, run_spacing=12, wrap=True, controls=[
                    ft.TextField(ref=search_field, hint_text="Buscar productos...", prefix_icon=ft.Icons.SEARCH,
                                 width=320, bgcolor=COLORS["white"],
                                 border=ft.OutlineInputBorder(border_radius=24, side=ft.BorderSide(1, COLORS["primary"])),
                                 on_change=lambda e: change_filter(search=e.control.value)),
                    ft.Dropdown(label="Ordenar", value=filters.order, width=200,
                                border=ft.OutlineInputBorder(border_radius=24),
                                options=[ft.DropdownOption(key=o, text=o) for o in ORDENES],
                                on_select=lambda e: change_filter(order=e.control.value)),
                ]),
                ft.Row(ref=categories_row, spacing=12, wrap=True, run_spacing=12, controls=_build_chips()),
            ]),
        )

    def _build_empty_message():
        no_favorites = filters.only_favorites and not favorites
        return ft.Column(spacing=8, controls=[
            ft.Icon(ft.Icons.FAVORITE_BORDER if no_favorites else ft.Icons.SEARCH_OFF, size=48, color=COLORS["muted"]),
            ft.Text("Todavía no tienes favoritos. Pulsa el corazón de un producto." if no_favorites
                    else "No encontramos productos con esos filtros.", size=15, color=COLORS["muted"]),
            ft.TextButton("Ver todos los productos", on_click=lambda _: reset_filters()),
        ])

    def _build_product_card(product):
        is_favorite = product["id"] in favorites
        # Etiqueta sobre la imagen: el descuento si existe; si no, la etiqueta del catálogo.
        badge = f"-{product['descuento']}%" if product["descuento"] else product["etiqueta"]
        old_price = f"${product['precio_anterior']:,.2f}" if product["precio_anterior"] else ""
        return ft.Container(
            width=220, bgcolor=COLORS["white"], border_radius=12, padding=14,
            content=ft.Column(spacing=10, controls=[
                ft.Stack(width=192, height=140, controls=[
                    ft.Container(width=192, height=140, bgcolor=CARD_BACKGROUNDS[(product["id"] - 1) % len(CARD_BACKGROUNDS)], border_radius=10,
                                 alignment=ft.Alignment.CENTER,
                                 on_click=lambda _: open_product_detail(product),
                                 # IMAGEN DEL PRODUCTO: se cambia en la columna "imagen" de la base de datos.
                                 # COVER llena el recuadro sin deformar la foto (recorta lo que sobra);
                                 # error_content es el icono de respaldo.
                                 content=ft.Image(
                                     src=product["imagen"], width=192, height=140, fit=ft.BoxFit.COVER, border_radius=10,
                                     error_content=ft.Icon(_fallback_icon(product), size=64, color=COLORS["primary"]),
                                 )),
                    ft.Container(top=8, left=8, visible=bool(badge), bgcolor=COLORS["accent"], border_radius=10,
                                 padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                                 content=ft.Text(badge or "", size=11, weight=ft.FontWeight.BOLD, color=COLORS["dark"])),
                    ft.IconButton(top=6, right=6, width=32, height=32, padding=0, icon_size=18, bgcolor=COLORS["white"],
                                  icon=ft.Icons.FAVORITE if is_favorite else ft.Icons.FAVORITE_BORDER,
                                  icon_color="#DC2626" if is_favorite else COLORS["muted"],
                                  tooltip="Quitar de favoritos" if is_favorite else "Agregar a favoritos",
                                  on_click=lambda _: toggle_favorite(product)),
                ]),
                ft.Text(product["categoria"], size=11, color=COLORS["muted"]),
                ft.Text(product["nombre"], size=15, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                       vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                    ft.Column(spacing=0, controls=[
                        ft.Text(f"${product['precio']:,.2f}", size=16, weight=ft.FontWeight.BOLD, color=COLORS["primary"]),
                        ft.Text(old_price, size=12, color=COLORS["muted"],
                                style=ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH)),
                    ]),
                    ft.IconButton(icon=ft.Icons.ADD_SHOPPING_CART, icon_color=COLORS["white"],
                                  bgcolor=COLORS["primary"], icon_size=18, tooltip="Agregar al carrito",
                                  on_click=lambda _: add_to_cart(product["id"])),
                ]),
            ]),
        )

    def _build_products_section():
        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=40, vertical=20),
            content=ft.Column(spacing=16, controls=[
                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                    ft.Text(section_title(), ref=products_title, size=22, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                    ft.Container(on_click=lambda _: reset_filters(),
                                 content=ft.Text("Ver todos", size=13, color=COLORS["primary"], weight=ft.FontWeight.W_600)),
                ]),
                ft.Row(ref=products_grid, wrap=True, spacing=16, run_spacing=16,
                       controls=product_controls()),
            ]),
        )

    def _build_cart_row(item):
        return ft.Container(
            bgcolor=COLORS["white"], border_radius=8, padding=10, margin=ft.Margin.only(bottom=8),
            content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER, controls=[
                ft.Column(spacing=2, expand=True, controls=[
                    ft.Text(item["nombre"], size=14, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                    ft.Text(f"${item['precio']:,.2f} x {item['cantidad']}", size=12, color=COLORS["muted"]),
                    ft.Text(f"Subtotal: ${item['subtotal']:,.2f}", size=12, color=COLORS["dark"]),
                ]),
                ft.Row(spacing=0, controls=[
                    ft.IconButton(ft.Icons.REMOVE, icon_size=16, icon_color=COLORS["primary"], tooltip="Quitar uno",
                                  disabled=item["cantidad"] == 1,
                                  on_click=lambda _: change_cart(carrito_backend.disminuir_cantidad, item["id"])),
                    ft.IconButton(ft.Icons.ADD, icon_size=16, icon_color=COLORS["primary"], tooltip="Agregar uno",
                                  on_click=lambda _: change_cart(carrito_backend.aumentar_cantidad, item["id"])),
                    ft.IconButton(ft.Icons.DELETE, icon_size=16, icon_color=COLORS["muted"], tooltip="Eliminar",
                                  on_click=lambda _: change_cart(carrito_backend.eliminar_producto, item["id"])),
                ]),
            ]),
        )

    def _build_footer():
        return ft.Container(
            key=ft.ScrollKey("contacto"),
            bgcolor=COLORS["dark"],
            padding=ft.Padding.symmetric(horizontal=40, vertical=24),
            content=ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Text("© 2026 Tech Store — Proyecto del curso COA", size=12, color="#94A3B8"),
                # CONTACTO: reemplaza este correo de ejemplo por el tuyo.
                ft.Text("Contacto: hola@techstore.example", size=12, color="#94A3B8"),
                ft.Text("Hecho con Python y Flet", size=12, color="#94A3B8"),
            ]),
        )

    cart_panel = ft.Container(
        visible=False,
        bgcolor=COLORS["white"],
        right=0, top=0, bottom=0, width=340,
        padding=ft.Padding.all(20),
        content=ft.Column(spacing=16, controls=[
            ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Text("Tu carrito", size=20, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                ft.IconButton(ft.Icons.CLOSE, icon_color=COLORS["muted"], on_click=close_cart),
            ]),
            ft.Divider(),
            ft.Container(
                content=ft.Column(ref=cart_items_column, spacing=0, scroll=ft.ScrollMode.AUTO, controls=cart_controls()),
                height=300,
            ),
            ft.Divider(),
            ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                ft.Text("Total:", size=16, weight=ft.FontWeight.BOLD, color=COLORS["dark"]),
                ft.Text(ref=cart_total_text, value="$0.00", size=16, weight=ft.FontWeight.BOLD, color=COLORS["primary"]),
            ]),
            ft.Button("Finalizar compra", bgcolor=COLORS["primary"], color=ft.Colors.WHITE,
                              style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
                              on_click=checkout, width=300),
        ]),
    )

    return ft.Stack(expand=True, controls=[
        ft.Column(ref=page_column, scroll=ft.ScrollMode.AUTO, expand=True, controls=[
            _build_header(),
            _build_banner(),
            # BANNERS SECUNDARIOS: todavía no existen; si se agregan, este es su lugar.
            _build_filters(),
            _build_products_section(),
            _build_footer(),
        ]),
        cart_panel,
    ])
