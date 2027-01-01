import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from orders.models import Order

from .agent import run_support_agent
from .models import Conversation, Message


@login_required
@require_POST
def chat(request, order_id):
    data = json.loads(request.body)
    user_message = data.get("message", "").strip()

    if not user_message:
        return JsonResponse({"error": "Empty message"}, status=400)

    order = get_object_or_404(Order, id=order_id, user=request.user)
    conversation, _created = Conversation.objects.get_or_create(
        user=request.user,
        order=order,
    )

    Message.objects.create(
        conversation=conversation,
        role="user",
        content=user_message,
    )

    reply = run_support_agent(
        user_message,
        conversation.id,
        order.id,
        request.user.id,
    )

    Message.objects.create(
        conversation=conversation,
        role="assistant",
        content=reply,
    )

    return JsonResponse({"reply": reply})



@staff_member_required
def dashboard(request):
    conversations = Conversation.objects.all().order_by("-created_at")
    print('conversations===>', conversations)
    context = {
        'conversations': conversations,
    }
    return render(request, "support/dashboard.html", context)


@staff_member_required
def conversation_detail(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id)
    messages = conversation.messages.order_by("created_at")
    agentlogs = conversation.agentlogs.order_by("created_at")

    context = {
        "conversation": conversation,
        "messages": messages,
        "agentlogs": agentlogs
    }
    return render(request, "support/conversation_detail.html", context)