from django.shortcuts import render
from .models import Order, RefundRequest
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
# Create your views here.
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
    refund_request = RefundRequest.objects.filter(order=order).first()
    context = {
        'order': order,
    }
    return render(request, 'order_detail.html', context)