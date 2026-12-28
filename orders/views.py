from django.shortcuts import render
from .models import Order, RefundRequest
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from support.models import Conversation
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