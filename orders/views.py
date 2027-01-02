from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from support.models import Conversation

from . import cart as cart_utils
from .models import Order, Product, RefundRequest


def home(request):
    products = Product.objects.filter(in_stock=True).order_by('name')
    context = {
        'products': products,
    }
    return render(request, 'home.html', context)


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, in_stock=True)
    cart_utils.add_product(request.session, product.id)
    messages.success(request, f'Added “{product.name}” to your cart.')
    next_url = request.POST.get('next') or 'home'
    if next_url.startswith('/'):
        return redirect(next_url)
    return redirect('home')


def cart_detail(request):
    items, total = cart_utils.get_cart_items(request.session)
    context = {
        'cart_items': items,
        'cart_total': total,
    }
    return render(request, 'cart.html', context)


@require_POST
def update_cart(request, product_id):
    get_object_or_404(Product, id=product_id)
    quantity = request.POST.get('quantity', '1')
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = 1
    cart_utils.set_quantity(request.session, product_id, quantity)
    return redirect('cart_detail')


@require_POST
def remove_from_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_utils.remove_product(request.session, product.id)
    messages.success(request, f'Removed “{product.name}” from your cart.')
    return redirect('cart_detail')


@login_required
def orders_list(request):
    orders = Order.objects.filter(user=request.user).select_related('product')
    context = {
        'orders': orders,
    }
    return render(request, 'orders_list.html', context)

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order.objects.select_related('product'),
        id=order_id,
        user=request.user,
    )
    conversation = (
        Conversation.objects
        .filter(user=request.user, order=order)
        .prefetch_related('messages')
        .first()
    )
    previous_messages = (
        conversation.messages.order_by('created_at')
        if conversation
        else []
    )
    refunds = (
        RefundRequest.objects
        .filter(order=order, user=request.user)
        .order_by('-created_at')
    )
    context = {
        'order': order,
        'conversation': conversation,
        'previous_messages': previous_messages,
        'refunds': refunds,
    }
    return render(request, 'order_detail.html', context)