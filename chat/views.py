from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import ChatMessage

@login_required
def chat_list(request):
    sent_users = User.objects.filter(sent_messages__sender=request.user).distinct()
    received_users = User.objects.filter(received_messages__receiver=request.user).distinct()
    users = (sent_users | received_users).distinct()
    return render(request, 'core/chat_list.html', {'users': users})

@login_required
def chat_detail(request, username):
    other_user = get_object_or_404(User, username=username)
    messages = ChatMessage.objects.filter(
        sender__in=[request.user, other_user],
        receiver__in=[request.user, other_user]
    ).order_by('created_at')
    
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            ChatMessage.objects.create(
                sender=request.user,
                receiver=other_user,
                content=content
            )
    
    ChatMessage.objects.filter(sender=other_user, receiver=request.user, is_read=False).update(is_read=True)
    
    return render(request, 'core/chat_detail.html', {
        'other_user': other_user,
        'messages': messages
    })