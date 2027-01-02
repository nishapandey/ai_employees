from .cart import cart_item_count


def cart(request):
    return {
        'cart_item_count': cart_item_count(request.session),
    }
