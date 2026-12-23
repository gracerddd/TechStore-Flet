class CartItem:
    def __init__(self, product, quantity=1):
        self.product = product
        self.quantity = quantity

    @property
    def subtotal(self):
        return self.product["price"] * self.quantity


class Cart:
    def __init__(self):
        self.items = []

    def add(self, product, quantity=1):
        for item in self.items:
            if item.product["name"] == product["name"]:
                item.quantity += quantity
                return
        self.items.append(CartItem(product, quantity))

    def remove(self, product_name):
        self.items = [i for i in self.items if i.product["name"] != product_name]

    def clear(self):
        self.items = []

    @property
    def total(self):
        return sum(item.subtotal for item in self.items)

    @property
    def count(self):
        return sum(item.quantity for item in self.items)
