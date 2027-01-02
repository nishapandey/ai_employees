from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from support.models import Conversation

from . import cart as cart_utils
from .forms import RegisterForm
from .models import Order, Product, RefundRequest


def home(request):
    products = Product.objects.filter(in_stock=True).order_by('name')
    return render(request, 'home.html', {'products': products})


def register(request):
    if request.user.is_authenticated:
        return redirect('orders_list')

    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Welcome to Harper Studio — your account is ready.')
        next_url = request.GET.get('next') or request.POST.get('next') or ''
        if next_url.startswith('/'):
            return redirect(next_url)
        return redirect('orders_list')

    return render(request, 'register.html', {'form': form})


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, in_stock=True)
    cart_utils.add_product(request.session, product.id)
    messages.success(request, f'Added “{product.name}” to your cart.')

    next_url = request.POST.get('next') or ''
    if next_url.startswith('/'):
        return redirect(next_url)
    return redirect('home')


def cart_detail(request):
    items, total = cart_utils.get_cart_items(request.session)
    return render(request, 'cart.html', {
        'cart_items': items,
        'cart_total': total,
    })


@require_POST
def update_cart(request, product_id):
    get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get('quantity', '1'))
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
@require_POST
def place_order(request):
    items, _total = cart_utils.get_cart_items(request.session)
    if not items:
        messages.error(request, 'Your cart is empty.')
        return redirect('cart_detail')

    delivery = (request.POST.get('delivery') or '').strip()
    orders_to_create = []
    for item in items:
        product = item['product']
        for _ in range(item['quantity']):
            orders_to_create.append(Order(
                user=request.user,
                product=product,
                product_name=product.name,
                amount=product.price,
                status='pending',
                carrier='',
                tracking_number='',
                delivery=delivery,
            ))

    with transaction.atomic():
        created_orders = Order.objects.bulk_create(orders_to_create)
        cart_utils.clear_cart(request.session)

    count = len(created_orders)
    messages.success(
        request,
        f'Placed {count} order{"s" if count != 1 else ""}. '
        f'You can track them under My Orders.',
    )
    if count == 1:
        return redirect('order_detail', order_id=created_orders[0].id)
    return redirect('orders_list')


@login_required
def orders_list(request):
    orders = (
        Order.objects
        .filter(user=request.user)
        .select_related('product')
        .order_by('-created_at')
    )
    return render(request, 'orders_list.html', {'orders': orders})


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
        list(conversation.messages.order_by('created_at'))
        if conversation
        else []
    )
    refunds = (
        RefundRequest.objects
        .filter(order=order, user=request.user)
        .order_by('-created_at')
    )
    return render(request, 'order_detail.html', {
        'order': order,
        'conversation': conversation,
        'previous_messages': previous_messages,
        'refunds': refunds,
    })
