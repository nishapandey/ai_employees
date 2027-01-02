from decimal import Decimal

from .models import Product

CART_SESSION_KEY = 'cart'


def _get_cart(session):
    cart = session.get(CART_SESSION_KEY)
    if cart is None:
        cart = {}
        session[CART_SESSION_KEY] = cart
    return cart


def add_product(session, product_id, quantity=1):
    cart = _get_cart(session)
    key = str(product_id)
    cart[key] = cart.get(key, 0) + max(1, int(quantity))
    session[CART_SESSION_KEY] = cart
    session.modified = True
    return cart[key]


def set_quantity(session, product_id, quantity):
    cart = _get_cart(session)
    key = str(product_id)
    quantity = int(quantity)
    if quantity <= 0:
        cart.pop(key, None)
    else:
        cart[key] = quantity
    session[CART_SESSION_KEY] = cart
    session.modified = True


def remove_product(session, product_id):
    cart = _get_cart(session)
    cart.pop(str(product_id), None)
    session[CART_SESSION_KEY] = cart
    session.modified = True


def clear_cart(session):
    session[CART_SESSION_KEY] = {}
    session.modified = True


def cart_item_count(session):
    cart = session.get(CART_SESSION_KEY) or {}
    return sum(int(qty) for qty in cart.values())


def get_cart_items(session):
    cart = session.get(CART_SESSION_KEY) or {}
    if not cart:
        return [], Decimal('0.00')

    product_ids = [int(pid) for pid in cart.keys()]
    products = {
        product.id: product
        for product in Product.objects.filter(id__in=product_ids)
    }

    items = []
    total = Decimal('0.00')
    for product_id, quantity in cart.items():
        product = products.get(int(product_id))
        if not product:
            continue
        quantity = int(quantity)
        line_total = product.price * quantity
        total += line_total
        items.append({
            'product': product,
            'quantity': quantity,
            'line_total': line_total,
        })
    return items, total
